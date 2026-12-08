"""用 numpy 在内存里按时间点叠加音效采样点，生成音效轨 wav。

比 ffmpeg asplit+adelay 快几个数量级，且不会因几百条流挂死。
"""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import numpy as np

# --- 路径自适应（分发用）---
_HERE = Path(__file__).resolve().parent
_MMW = Path(os.environ.get("PJSK_MMW_DIR", _HERE))
_FFMPEG = os.environ.get("PJSK_FFMPEG") or shutil.which("ffmpeg") or "ffmpeg"
_EDGE = os.environ.get("PJSK_EDGE") or r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"


FFMPEG = _FFMPEG
SR = 48000          # 统一采样率
CH = 2              # 立体声


def decode_sfx(path: Path, gain: float = 1.0) -> np.ndarray:
    """把音效解码成 (n_samples, 2) 的 float32 数组。"""
    r = subprocess.run(
        [FFMPEG, "-v", "error", "-i", str(path),
         "-ac", str(CH), "-ar", str(SR), "-f", "f32le", "-"],
        capture_output=True,
    )
    data = np.frombuffer(r.stdout, dtype="<f4").reshape(-1, CH).copy()
    if gain != 1.0:
        data *= gain
    return data


def build_track(events: list[tuple[int, Path, float]], dur_s: float,
                out_wav: Path) -> tuple[bool, str]:
    """events: [(ms_offset, sfx_path, gain), ...]"""
    total = int(dur_s * SR) + SR
    track = np.zeros((total, CH), dtype=np.float32)

    cache: dict[tuple[Path, float], np.ndarray] = {}
    for ms, path, gain in events:
        key = (path, round(gain, 3))
        if key not in cache:
            cache[key] = decode_sfx(path, gain)
        samples = cache[key]
        start = int(ms / 1000.0 * SR)
        if start < 0 or start >= total:
            continue
        n = min(len(samples), total - start)
        if n <= 0:
            continue
        track[start:start + n] += samples[:n]

    peak = float(np.abs(track).max()) if len(track) else 0.0
    if peak > 0.95:
        track *= 0.95 / peak

    # 写 wav（16-bit PCM）
    pcm = (np.clip(track, -1.0, 1.0) * 32767).astype("<i2")
    header = (
        b"RIFF" + (len(pcm.tobytes()) + 36).to_bytes(4, "little")
        + b"WAVEfmt " + (16).to_bytes(4, "little")
        + (1).to_bytes(2, "little") + CH.to_bytes(2, "little")
        + SR.to_bytes(4, "little") + (SR * CH * 2).to_bytes(4, "little")
        + (CH * 2).to_bytes(2, "little") + (16).to_bytes(2, "little")
        + b"data" + len(pcm.tobytes()).to_bytes(4, "little")
    )
    out_wav.write_bytes(header + pcm.tobytes())
    return True, f"{len(events)} events, peak={peak:.3f}"


if __name__ == "__main__":
    import json
    import sys
    from collections import Counter

    hitlog = Path(sys.argv[1])
    out = Path(sys.argv[2])
    dur = float(sys.argv[3])

    SOUND_DIR = _MMW / "sekai-mmw-preview-web" / "public" / "assets" / "mmw" / "sound"
    AP = _MMW / "sekai-mmw-preview-web" / "public" / "assets" / "mmw" / "overlay" / "ap-native" / "all-perfect.m4a"
    KEY = {
        "perfect": ("se_live_perfect.mp3", 0.9),
        "criticalTap": ("se_live_critical.mp3", 0.9),
        "flick": ("se_live_flick.mp3", 0.9),
        "flickCritical": ("se_live_flick_critical.mp3", 0.95),
        "trace": ("se_live_trace.mp3", 0.9),
        "traceCritical": ("se_live_trace_critical.mp3", 0.95),
        "allPerfect": (AP, 1.2),
    }
    raw = json.loads(hitlog.read_text(encoding="utf-8"))
    rec_start = next((float(x["recStart"]) for x in raw if isinstance(x, dict) and x.get("recStart")), 0)
    evs = [x for x in raw if isinstance(x, dict) and "name" in x]
    print("events:", len(evs), Counter(x["name"] for x in evs))

    events = []
    last_ms = -10**9
    for e in sorted(evs, key=lambda x: float(x["wall"])):
        key = str(e.get("name", ""))
        if key not in KEY:
            continue
        ms = int(round(float(e["wall"]) - rec_start))
        if ms < 0 or ms > dur * 1000 or ms - last_ms < 60:
            continue
        last_ms = ms
        fn, gain = KEY[key]
        p = Path(fn) if Path(fn).is_absolute() else SOUND_DIR / fn
        events.append((ms, p, gain))

    ok, msg = build_track(events, dur, out)
    print("built:", ok, msg, "| size:", out.stat().st_size // 1024, "KB")
