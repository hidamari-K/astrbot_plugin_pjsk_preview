"""离线音效混合（支持完整谱面 800+ 音效点 + AP 演出音）。

不再用超长 filter_complex（Windows 命令行 8191 上限），改为：
  1) 用 ffmpeg 的 adelay + amix，但把同一音效文件的所有触发点先
     用 concat/adelay 生成一条独立 wav（分批处理，避免命令行过长）
  2) 各音效轨 + AP 音 + BGM 最后一次性 amix
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

# --- 路径自适应（分发用）---
_HERE = Path(__file__).resolve().parent
_MMW = Path(os.environ.get("PJSK_MMW_DIR", _HERE))
_FFMPEG = os.environ.get("PJSK_FFMPEG") or shutil.which("ffmpeg") or "ffmpeg"
_EDGE = os.environ.get("PJSK_EDGE") or r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

sys.path.insert(0, str(_HERE))

from sus_notes import parse_sus_notes



FFMPEG = _FFMPEG


def _find_assets_dir() -> Path:
    """定位 mmw 静态资源目录，兼容两种布局：
      1) 插件分发：tools/web/dist/assets/mmw
      2) 源码开发：tools/sekai-mmw-preview-web/public/assets/mmw
    """
    candidates = [
        _MMW / "web" / "dist" / "assets" / "mmw",
        _HERE / "web" / "dist" / "assets" / "mmw",
        _MMW / "sekai-mmw-preview-web" / "public" / "assets" / "mmw",
        _MMW / "sekai-mmw-preview-web" / "dist" / "assets" / "mmw",
    ]
    for c in candidates:
        if (c / "sound").exists():
            return c
    # 都没找到就返回第一个，让上层报错时路径可读
    return candidates[0]


ASSETS = _find_assets_dir()
SOUND_DIR = ASSETS / "sound"
AP_SOUND = ASSETS / "overlay" / "ap-native" / "all-perfect.m4a"
LEAD_IN_SEC = 9.0


def _bgm_lead_silence(bgm: Path, max_scan: float = 8.0) -> float:
    """测出 BGM 开头静音有多长（秒），用于把淡入放在真实起音处。

    做法：解码成 PCM，按 20ms 窗口找第一个超过阈值的样本。
    失败时返回 0（不淡入也不影响正确性）。
    """
    try:
        import numpy as np

        r = subprocess.run(
            [FFMPEG, "-v", "error", "-i", str(bgm),
             "-ac", "1", "-ar", "8000", "-f", "f32le", "-"],
            capture_output=True, timeout=30,
        )
        data = np.frombuffer(r.stdout, dtype="<f4")
        if data.size == 0:
            return 0.0
        threshold = 0.005          # 约 -46 dB
        win = 160                  # 8000Hz * 20ms
        limit = min(data.size, int(max_scan * 8000))
        for i in range(0, limit, win):
            if float(np.abs(data[i:i + win]).max()) > threshold:
                return round(i / 8000.0, 3)
        return 0.0
    except Exception:
        return 0.0

SFX_MAP = {
    "1": "se_live_perfect.mp3",
    "2": "se_live_critical.mp3",
    "3": "se_live_flick.mp3",
    "4": "se_live_flick_critical.mp3",
    "5": "se_live_trace.mp3",
    "6": "se_live_trace_critical.mp3",
}

# WASM 的 jsAudioTriggerOneShot 用的 key -> 音效文件
HIT_KEY_MAP = {
    "perfect": "se_live_perfect.mp3",
    "criticalTap": "se_live_critical.mp3",
    "flick": "se_live_flick.mp3",
    "flickCritical": "se_live_flick_critical.mp3",
    "trace": "se_live_trace.mp3",
    "traceCritical": "se_live_trace_critical.mp3",
    "tick": "se_live_connect.mp3",
    "tickCritical": "se_live_connect_critical.mp3",
    "holdLoop": "se_live_long.mp3",
    "holdLoopCritical": "se_live_long_critical.mp3",
}


def collect_from_hitlog(hitlog_path: Path, dur_s: float, min_gap_ms: int = 60) -> dict[str, list[int]]:
    """从页面 hook 抓到的 WASM 真实音效事件表生成时间点。

    hitLog 里 wall 是录制开始后的真实毫秒（performance.now 相对值）。
    正片录制从 WASM t=0 开始，拼接时裁掉前 9 秒后再接在 9 秒的
    intro 段之后 —— 两者相抵，视频时间 == wall 相对值。
    因此这里直接用 wall 相对第一个事件的差值，不做额外偏移。
    """
    events = json.loads(hitlog_path.read_text(encoding="utf-8"))
    if not events:
        return {}
    rec_start = None
    for e in events:
        if isinstance(e, dict) and e.get("recStart"):
            rec_start = float(e["recStart"])
            break
    if rec_start is None:
        # 兼容旧日志：用第一个事件作基准（会整体偏早）
        rec_start = min(float(e["wall"]) for e in events if isinstance(e, dict))
    out: dict[str, list[int]] = {}
    last_ms = -10**9
    for e in sorted((x for x in events if isinstance(x, dict) and "name" in x),
                    key=lambda x: float(x["wall"])):
        key = str(e.get("name", ""))
        sfx = HIT_KEY_MAP.get(key)
        if not sfx or not (SOUND_DIR / sfx).exists():
            continue
        ms = int(round(float(e["wall"]) - rec_start))
        if ms > dur_s * 1000 or ms - last_ms < min_gap_ms:
            continue
        last_ms = ms
        out.setdefault(sfx, []).append(ms)
    return out


def collect(sus_path: Path, dur_s: float, start_ms: int, min_gap_ms: int = 110):
    """返回 {音效文件: [触发毫秒(相对视频起点)]}。

    SUS 一行常把同一击打拆成多个 tick（如 121212...），全播会变成机械
    密集噪音。用全局最小间隔去重：过近的多个音符只保留第一个。
    """
    info = parse_sus_notes(sus_path.read_text(encoding="utf-8", errors="replace"))
    wave_off = abs(info["waveoffset"] or LEAD_IN_SEC)
    start_s = start_ms / 1000.0
    out: dict[str, list[int]] = {}
    last_global_ms = -10**9
    for n in info["notes"]:
        t = n["time"] + wave_off - start_s
        if t < 0 or t > dur_s:
            continue
        sfx = SFX_MAP.get(n["type"])
        if not sfx or not (SOUND_DIR / sfx).exists():
            continue
        ms = int(round(t * 1000))
        if ms - last_global_ms < min_gap_ms:
            continue
        last_global_ms = ms
        out.setdefault(sfx, []).append(ms)
    return out


def _make_track(sfx: Path, times: list[int], out_wav: Path, dur_s: float, vol: float):
    """把同一个音效按时间点铺成一条完整 wav 轨。"""
    # 分批：每批最多 60 个延迟点，避免命令行过长
    batch_wavs = []
    for bi in range(0, len(times), 60):
        batch = times[bi:bi + 60]
        bw = out_wav.parent / f"{out_wav.stem}_b{bi//60}.wav"
        # 每个延迟点一条输入，用 amix 合并
        cmd = [FFMPEG, "-y"]
        for _ in batch:
            cmd += ["-i", str(sfx)]
        parts = []
        labels = []
        for k, ms in enumerate(batch):
            parts.append(f"[{k}:a]adelay={ms}|{ms},volume={vol}[d{k}]")
            labels.append(f"[d{k}]")
        parts.append("".join(labels) +
                     f"amix=inputs={len(batch)}:duration=longest:normalize=0[a]")
        cmd += ["-filter_complex", ";".join(parts), "-map", "[a]",
                "-t", str(dur_s), "-ar", "48000", "-ac", "2", str(bw)]
        r = subprocess.run(cmd, capture_output=True)
        if r.returncode != 0:
            return False, r.stderr.decode("utf-8", "replace")[-200:]
        batch_wavs.append(bw)

    if len(batch_wavs) == 1:
        batch_wavs[0].replace(out_wav)
        return True, "ok"

    cmd = [FFMPEG, "-y"]
    for bw in batch_wavs:
        cmd += ["-i", str(bw)]
    lbl = "".join(f"[{k}:a]" for k in range(len(batch_wavs)))
    cmd += ["-filter_complex",
            lbl + f"amix=inputs={len(batch_wavs)}:duration=longest:normalize=0[a]",
            "-map", "[a]", "-t", str(dur_s), str(out_wav)]
    r = subprocess.run(cmd, capture_output=True)
    for bw in batch_wavs:
        bw.unlink(missing_ok=True)
    return (r.returncode == 0 and out_wav.exists()), \
        ("" if r.returncode == 0 else r.stderr.decode("utf-8", "replace")[-200:])


def build(video: Path, sus: Path, bgm: Path, out: Path,
          dur_s: float, start_ms: int, bgm_delay_ms: int,
          sfx_volume: float = 0.9, ap_start_ms: int | None = None,
          hitlog_path: Path | None = None, intro_sec: float = 9.0):
    """生成 video + (BGM + 打键音效 + AP 音) 的最终 mp4。

    优先用 hitlog_path（页面 hook 抓到的 WASM 真实音效事件，与谱面/画面
    完全同步）；没有才退回 SUS 推算。
    """
    if hitlog_path and hitlog_path.exists():
        groups = collect_from_hitlog(hitlog_path, dur_s)
        source = "wasm hitLog"
    else:
        groups = collect(sus, dur_s, start_ms)
        source = "SUS 推算"
    total = sum(len(v) for v in groups.values())
    print(f"sfx source: {source} ({total} hits)")
    work = out.parent / (out.stem + "_mix")
    work.mkdir(exist_ok=True)
    for f in work.glob("*"):
        f.unlink()

    # 用 numpy 一次性生成完整音效轨（含 AP），避免 ffmpeg asplit 在
    # 几百个事件时挂死。音效时间点来自 WASM 的真实 hitLog，与画面对齐。
    try:
        from fast_sfx import build_track, decode_sfx
        import numpy as np
    except Exception as e:  # noqa: BLE001
        return False, f"fast_sfx 不可用: {e}", 0

    rec_start = 0.0
    if hitlog_path and hitlog_path.exists():
        raw = json.loads(hitlog_path.read_text(encoding="utf-8"))
        rec_start = next(
            (float(x["recStart"]) for x in raw
             if isinstance(x, dict) and x.get("recStart")), 0.0)
        evs = [x for x in raw if isinstance(x, dict) and "name" in x]
    else:
        # 无 hitLog：用 SUS 推算出的 groups 造事件
        evs = []
        for sfx, times in groups.items():
            for ms in times:
                evs.append({"name": sfx, "wall": rec_start + ms / 1000.0})

    KEY = {
        "perfect": "se_live_perfect.mp3",
        "criticalTap": "se_live_critical.mp3",
        "flick": "se_live_flick.mp3",
        "flickCritical": "se_live_flick_critical.mp3",
        "trace": "se_live_trace.mp3",
        "traceCritical": "se_live_trace_critical.mp3",
        "tick": "se_live_connect.mp3",
        "tickCritical": "se_live_connect_critical.mp3",
        "allPerfect": AP_SOUND,
    }
    sfx_events = []
    # 按音效类型分别去重：同一个音符被拆成多个 tick 时只播一次，
    # 但同一时刻的不同类型音符（flick + tap）必须都播出来。
    #
    # 时间对齐：hitLog 的 wall 相对"录制启动时刻"，而录制从 WASM t=0
    # 开始，对应视频的 intro_sec 秒（开场段占 0~intro_sec）。
    # 所以视频时间 = (wall - rec_start) + intro_sec。
    # 旧版 intro_sec=9 且裁掉 9s，两者抵消；现在 intro_sec=4，
    # 必须显式加上偏移，否则音效会提前 4 秒。
    intro_off_ms = int(round(intro_sec * 1000))
    last_by_key: dict[str, int] = {}
    for e in sorted(evs, key=lambda x: float(x["wall"])):
        key = str(e.get("name", ""))
        fn = KEY.get(key)
        # groups 里的值是文件名（SUS 回退分支）
        if fn is None and key in [str(x) for x in groups.keys()]:
            fn = key
        if not fn:
            continue
        ms = int(round(float(e["wall"]) - rec_start)) + intro_off_ms
        if ms < 0 or ms > dur_s * 1000:
            continue
        if ms - last_by_key.get(key, -10**9) < 60:
            continue
        last_by_key[key] = ms
        p = Path(fn) if Path(fn).is_absolute() else SOUND_DIR / fn
        if p.exists():
            sfx_events.append((ms, p, sfx_volume))

    sfx_wav = work / "sfx_all.wav"
    ok, msg = build_track(sfx_events, dur_s, sfx_wav)
    print(f"sfx track: {msg}")
    if not ok or not sfx_wav.exists():
        return False, "音效轨生成失败", 0

    # 最终混音：视频 + BGM + 一条音效轨（只有 3 路输入，不会挂）
    cmd = [FFMPEG, "-y", "-i", str(video), "-i", str(bgm), "-i", str(sfx_wav)]

    # BGM 淡入：很多 BGM 开头有 2 秒左右前奏静音，静音结束瞬间音乐会
    # "啪"地出现。在真实起音处做 1.5s 淡入，听感更自然。
    # 注意：绝不能裁剪静音，否则 BGM 整体提前，与音符错位。
    lead_silence = _bgm_lead_silence(bgm)
    fade = 1.5
    fade_at = (bgm_delay_ms / 1000.0) + lead_silence
    bgm_filter = (
        f"[1:a]afade=t=in:st={fade_at:.3f}:d={fade:.2f},"
        f"adelay={bgm_delay_ms}|{bgm_delay_ms},volume=0.78,apad"
    )
    print(f"bgm: lead silence {lead_silence:.2f}s, fade-in at {fade_at:.2f}s")
    if ap_start_ms is not None:
        t0 = max(0, (ap_start_ms - start_ms) / 1000.0)
        t1 = min(dur_s, t0 + 10.3)
        if t1 > t0:
            bgm_filter += f",volume=0.40:enable='between(t,{t0:.2f},{t1:.2f})'"
    bgm_filter += "[bgm]"
    parts = [bgm_filter, "[2:a]apad[sfx]",
             "[bgm][sfx]amix=inputs=2:duration=first:normalize=0,"
             "alimiter=limit=0.98[aout]"]
    cmd += ["-filter_complex", ";".join(parts),
            "-map", "0:v", "-map", "[aout]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
            "-t", str(dur_s), "-movflags", "+faststart", str(out)]
    r = subprocess.run(cmd, capture_output=True)
    try:
        sfx_wav.unlink(missing_ok=True)
        work.rmdir()
    except Exception:
        pass
    if r.returncode != 0 or not out.exists():
        return False, r.stderr.decode("utf-8", "replace")[-400:], len(sfx_events)
    return True, f"{out} ({len(sfx_events)} sfx + AP)", len(sfx_events)


def main() -> None:
    video, sus, bgm, out = (Path(sys.argv[i]) for i in range(1, 5))
    dur_s = float(sys.argv[5]) if len(sys.argv) > 5 else 20.0
    start_ms = int(sys.argv[6]) if len(sys.argv) > 6 else 0
    bgm_delay = int(sys.argv[7]) if len(sys.argv) > 7 else 9000
    ap = int(sys.argv[8]) if len(sys.argv) > 8 else None
    ok, msg, n = build(video, sus, bgm, out, dur_s, start_ms, bgm_delay,
                       sfx_volume=0.9, ap_start_ms=ap)
    print("OK" if ok else "FAIL", msg)


if __name__ == "__main__":
    main()
