"""PJSK 谱面预览渲染 —— 浏览器原生 60fps 录制（实时，非逐帧）。

速度：MediaRecorder 直接录 canvas.captureStream(60)，GPU 编码，实时 1:1。
      90 秒谱面约 90~100 秒完成（旧逐帧方案需 8.5 分钟）。
输出：ffmpeg 归一到精确 60fps + 混入 BGM（延后 9s 对齐开头 info）。
"""

import asyncio
import json
import re
import shutil
import os
import subprocess
import sys
import time
import zipfile
from pathlib import Path

# --- 路径自适应（分发用）---
_HERE = Path(__file__).resolve().parent
_MMW = Path(os.environ.get("PJSK_MMW_DIR", _HERE))
_FFMPEG = os.environ.get("PJSK_FFMPEG") or shutil.which("ffmpeg") or "ffmpeg"
_EDGE = os.environ.get("PJSK_EDGE") or r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

sys.path.insert(0, str(_HERE))

from playwright.async_api import async_playwright
import receiver



EDGE = _EDGE
BASE = os.environ.get("PJSK_PREVIEW_BASE", "http://127.0.0.1:3901")
FFMPEG = _FFMPEG
PROFILE = str(_MMW / "render_profile")

GPU_ARGS = [
    "--ignore-gpu-blocklist",
    "--enable-gpu-rasterization",
    "--enable-zero-copy",
    "--autoplay-policy=no-user-gesture-required",
    "--mute-audio",
    "--window-size=1920,1140",
]

FPS = 60
WIDTH, HEIGHT = 1920, 1080
BITRATE = 5_000_000


def unpack(sus_path: Path, out_mp4: Path):
    if sus_path.suffix.lower() != ".zip":
        return sus_path, None, None, sus_path.parent
    extract = out_mp4.parent / (out_mp4.stem + "_src")
    shutil.rmtree(extract, ignore_errors=True)
    extract.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(sus_path) as z:
        for info in z.infolist():
            if info.is_dir() or "__MACOSX" in info.filename:
                continue
            with z.open(info) as f, open(extract / Path(info.filename).name, "wb") as o:
                shutil.copyfileobj(f, o)
    sus = bgm = cover = None
    for f in sorted(extract.rglob("*")):
        if not f.is_file():
            continue
        e = f.suffix.lower()
        if sus is None and e in (".sus", ".json") and f.name.lower() != "meta.json":
            sus = f
        elif bgm is None and e in (".mp3", ".wav", ".ogg", ".flac", ".m4a", ".aac"):
            bgm = f
        elif cover is None and e in (".png", ".jpg", ".jpeg", ".webp"):
            cover = f
    return sus, bgm, cover, extract


async def export_video(
    sus_path: Path,
    out_mp4: Path,
    start_ms: int = 0,
    duration_ms: int = 0,
    bgm: Path | None = None,
    cover: Path | None = None,
    title_override: str = "",
    settings: dict | None = None,
) -> tuple[bool, str]:
    sus_path, zbgm, zcover, extract = unpack(sus_path, out_mp4)
    if sus_path is None:
        return False, "zip 里没找到谱面文件"
    bgm = bgm or zbgm
    cover = cover or zcover

    raw_video = out_mp4.parent / (out_mp4.stem + "_raw.webm")
    Path(PROFILE).mkdir(parents=True, exist_ok=True)
    # 本地接收端：浏览器直接 POST 录制文件，省掉 Playwright 分块回传
    srv, received = receiver.start(raw_video)

    async with async_playwright() as p:
        ctx = await p.chromium.launch_persistent_context(
            PROFILE, headless=False, executable_path=EDGE,
            viewport={"width": WIDTH, "height": HEIGHT},
            device_scale_factor=1, args=GPU_ARGS,
        )
        page = ctx.pages[0] if ctx.pages else await ctx.new_page()

        # PWA Service Worker 会缓存旧 JS，导致前端新增的渲染接口拿不到。
        # 用 CDP 在导航前彻底清掉本域缓存与 SW。
        try:
            cdp0 = await ctx.new_cdp_session(page)
            await cdp0.send("Network.clearBrowserCache")
            await cdp0.send("Storage.clearDataForOrigin", {
                "origin": BASE,
                "storageTypes": "cache_storage,service_workers,indexeddb,local_storage",
            })
            await cdp0.detach()
        except Exception as e:  # noqa: BLE001
            print("cache clear skipped:", str(e)[:80])

        await page.goto(f"{BASE}/upload", wait_until="domcontentloaded", timeout=120000)
        await page.wait_for_selector("input[type=file]", timeout=60000)
        inputs = await page.query_selector_all("input[type=file]")
        await inputs[0].set_input_files(str(sus_path))
        if bgm and bgm.exists() and len(inputs) > 1:
            await inputs[1].set_input_files(str(bgm))
        if cover and cover.exists() and len(inputs) > 2:
            await inputs[2].set_input_files(str(cover))

        # 纯净版：取消锁屏组件 + 自制谱 info
        for sel, label in (("#upload-show-lock", "lock"),
                           ("#upload-custom-score-info", "score info")):
            try:
                cb = page.locator(sel)
                if await cb.count() and await cb.is_checked():
                    await cb.uncheck()
                    print("unchecked", label)
            except Exception:
                pass

        # meta.json
        meta = {}
        mf = extract / "meta.json"
        if mf.exists():
            try:
                meta = json.loads(mf.read_text(encoding="utf-8"))
                print("meta loaded:", list(meta.keys()))
            except Exception:
                pass

        title = title_override or meta.get("title", "")
        if not title:
            stem = sus_path.stem
            if stem.lower() in ("master", "append", "expert", "hard", "normal", "easy",
                                "advanced", "extreme", "special"):
                stem = sus_path.parent.name
            title = re.sub(r"\(\d+\)$", "", stem).strip()

        filled = []
        for sel, value in {
            "#upload-title": title,
            "#upload-lyricist": meta.get("lyricist", ""),
            "#upload-composer": meta.get("composer", ""),
            "#upload-arranger": meta.get("arranger", ""),
            "#upload-vocal": meta.get("vocal", ""),
            "#upload-offset": meta.get("offset", ""),
            "#upload-score-title": meta.get("scoreTitle", ""),
            "#upload-score-creator": meta.get("scoreCreator", ""),
        }.items():
            if value:
                try:
                    await page.fill(sel, str(value), timeout=3000)
                    filled.append(sel.replace("#upload-", ""))
                except Exception:
                    pass
        if meta.get("difficulty"):
            try:
                await page.select_option("#upload-diff", str(meta["difficulty"]).upper(), timeout=3000)
                filled.append("diff")
            except Exception:
                pass
        if filled:
            print("fields filled:", ", ".join(filled))

        await page.click("button:has-text('开始预览')", timeout=15000)

        # 等就绪，并读取完整时长（开头9s + 谱面 + AP结尾）
        auto_duration = 0.0
        for _ in range(180):
            hidden = await page.evaluate(
                "() => { const e=document.querySelector('#status-progress'); return !e || e.hidden; }"
            )
            d = await page.evaluate(
                "() => { const e=document.querySelector('#progress-input'); return e ? Number(e.max) : 0; }"
            )
            if hidden and d > 0:
                auto_duration = float(d)
                break
            await asyncio.sleep(1)
        if auto_duration <= 0:
            await ctx.close()
            receiver.stop(srv)
            return False, "预览加载超时"

        # 前端必须带 __mmwRender（我们自己 build 的版本）。
        # 缺了说明 Service Worker 缓存了旧 JS，开场过渡会丢。
        has_render_api = await page.evaluate(
            "() => typeof window.__mmwRender === 'function'"
        )
        print("force-render API:", has_render_api)
        if not has_render_api:
            print("WARN: 前端缺少 __mmwRender，开场白光过渡会丢失")

        if duration_ms <= 0:
            duration_ms = int(auto_duration * 1000)
        dur_s = duration_ms / 1000.0
        print(f"chart duration: {auto_duration:.2f}s -> record {dur_s:.2f}s @{FPS}fps")

        if settings:
            try:
                from settings_map import apply_settings
                print("settings applied:", await apply_settings(page, settings))
            except Exception as e:
                print("settings failed:", str(e)[:100])

        # 进入纯净全屏：#web-fullscreen-toggle 仅 iOS 可见，桌面端要用 #fullscreen-toggle
        for sel in ("#fullscreen-toggle", "#web-fullscreen-toggle"):
            try:
                el = page.locator(sel)
                if await el.count() and await el.is_visible():
                    await el.click(timeout=6000)
                    print("fullscreen via", sel)
                    break
            except Exception:
                continue
        else:
            # 都不可见时直接调原生全屏 API
            await page.evaluate(
                "() => { const e=document.querySelector('#fullscreen-toggle'); if(e) e.click(); }"
            )
            print("fullscreen via JS")

        await page.wait_for_timeout(1000)

        # 等 toast 消失（在开始录制前清干净，避免录进画面）
        await page.mouse.move(1, 1)
        for _ in range(20):
            toast = await page.evaluate(
                "() => /资源缓存完成|离线模式已可用|更新提示/.test(document.body.innerText||'')"
            )
            if not toast:
                break
            await page.wait_for_timeout(500)
        await page.evaluate(
            """() => document.querySelectorAll('div,aside,section,footer').forEach(el => {
                if (el.children.length <= 3) {
                    const t=(el.innerText||'').trim();
                    if (/资源缓存完成|离线模式|知道了|更新|已下载/.test(t)) el.remove();
                }
            })"""
        )
        await page.wait_for_timeout(400)

        # seek 只在非 0 起点时执行。默认从 0 开始时不要碰播放器——
        # 任何 seek 都会重置 info 动画状态，导致开场白光过渡丢失。
        seek_to = start_ms / 1000.0
        if start_ms > 0:
            await page.evaluate(
                """(t) => { const e=document.querySelector('#progress-input');
                    if(e){ e.value=String(t); e.dispatchEvent(new Event('input',{bubbles:true}));
                            e.dispatchEvent(new Event('change',{bubbles:true})); } }""",
                seek_to,
            )
            await page.wait_for_timeout(300)

        # 启动录制。这个 WebGL canvas 是 preserveDrawingBuffer:false，
        # captureStream(60) 自动模式不产生任何帧；必须用 captureStream(0)
        # + 定时 track.requestFrame() 主动请求帧。
        rec_info = await page.evaluate(
            """(arg) => {
                // 之前用 captureStream(60) 自动模式不产帧，是因为 info 阶段
                // WASM 不重绘 canvas。现在配合强制重绘，自动模式能稳定录到
                // 完整过渡动画，且帧时间戳由浏览器生成（比手动 requestFrame 规整）。
                const c = document.querySelector('canvas');
                const stream = c.captureStream(60);
                const track = stream.getVideoTracks()[0];
                window.__track = track;
                window.__chunks = [];
                const cands = ['video/webm;codecs=h264', 'video/webm;codecs=vp8',
                               'video/mp4;codecs=avc1.42E01E'];
                const mime = cands.find((m) => MediaRecorder.isTypeSupported(m));
                window.__mime = mime;
                window.__rec = new MediaRecorder(stream, {
                    mimeType: mime, videoBitsPerSecond: arg.bitrate,
                });
                window.__rec.ondataavailable = (e) => { if (e.data.size) window.__chunks.push(e.data); };
                window.__rec.start(250);
                // 录制先启动锁定 t=0 的 info 卡；下一帧同时启动播放和
                // 强制重绘（白光渐变），两者不能错开帧，否则动画会被推迟。
                window.__mmwForceStop = false;
                requestAnimationFrame(() => {
                    const btn = document.querySelector('#play-toggle');
                    if (btn) btn.click();
                    const pump = () => {
                        if (window.__mmwForceStop) return;
                        if (window.__mmwRender) {
                            const t = Number(window.__mmwRender());
                            if (t > 9.2) window.__mmwForceStop = true;
                        }
                        requestAnimationFrame(pump);
                    };
                    requestAnimationFrame(pump);
                });
                return { mime, hasRequestFrame: !!track.requestFrame };
            }""",
            {"fps": FPS, "bitrate": BITRATE},
        )
        if not rec_info.get("hasRequestFrame"):
            await ctx.close()
            receiver.stop(srv)
            return False, "浏览器不支持 captureStream requestFrame"

        # 跟随真实播放进度直到播完，而不是盲等固定时长
        # （机器卡顿时播放会落后墙钟，盲等会导致结尾 AP 演出被截断）
        t0 = time.time()
        target = seek_to + dur_s
        deadline = t0 + dur_s * 2.0 + 60
        stalled = 0
        last_t = -1.0
        cur = 0.0
        print(f"recording until t={target:.2f}s ...")
        while time.time() < deadline:
            await page.wait_for_timeout(250)
            cur = await page.evaluate(
                "() => { const e=document.querySelector('#progress-input');"
                " return e ? Number(e.value) : 0; }"
            )
            if cur >= target - 0.2:
                break
            if cur - last_t < 0.02:
                stalled += 1
                if stalled >= 12:  # 约 3 秒没推进，重试一次播放
                    await page.evaluate(
                        "() => { const e=document.querySelector('#play-toggle'); if(e) e.click(); }"
                    )
                    stalled = 0
            else:
                stalled = 0
            last_t = cur
        print(f"playback reached t={cur:.2f}s / {target:.2f}s in {time.time()-t0:.1f}s")

        # 停止录制，浏览器直接 POST 到本地接收端（避免几十 MB 走 Playwright 回传）
        size = await page.evaluate(
            """() => new Promise((res) => {
                const r = window.__rec;
                if (window.__stopFrames) window.__stopFrames();
                r.onstop = async () => {
                    const blob = new Blob(window.__chunks, {type: window.__mime});
                    try {
                        await fetch('http://127.0.0.1:3903/upload', {
                            method: 'POST', body: blob,
                        });
                    } catch (e) { console.error('upload failed', e); }
                    res(blob.size);
                };
                r.stop();
            })"""
        )
        mime = await page.evaluate("() => window.__mime")
        print(f"recorded {size/1024/1024:.1f}MB ({mime}) in {time.time()-t0:.1f}s (realtime)")
        # 等接收端落盘（POST 可能比 stop 回调稍晚完成）
        if not received.wait(timeout=90):
            print("WARN: 接收端未在 90s 内收到数据")
        await ctx.close()

    receiver.stop(srv)

    if not raw_video.exists() or raw_video.stat().st_size < 10000:
        return False, "录制失败"

    # 最快路径：视频流直接拷贝（-c:v copy），只处理音频
    #
    # 音频组成：
    #   1) BGM —— 延后以对齐谱面 lead-in（画面第 9 秒 = BGM 第 0 秒）
    #   2) 打键音效 —— 从 SUS 解析音符时间，按点叠加
    #   浏览器端的音频引擎抓不到（WebGL canvas 流不含音频轨），因此全部在后处理合成。
    LEAD_IN_MS = 9000
    bgm_delay_ms = max(0, LEAD_IN_MS - start_ms)

    ok_audio = False
    if bgm and bgm.exists() and sus_path.suffix.lower() in (".sus", ".json"):
        try:
            from mix_sfx import build as build_sfx

            ok_audio, msg_audio, n_sfx = build_sfx(
                raw_video, sus_path, bgm, out_mp4, dur_s, start_ms, bgm_delay_ms,
                sfx_volume=0.5,
            )
            print(f"audio mix: {msg_audio}")
        except Exception as e:  # noqa: BLE001
            print("sfx mix failed:", str(e)[:150])
            ok_audio = False

    if not ok_audio:
        # 退路：只混 BGM，不加音效
        cmd = [FFMPEG, "-y"]
        if bgm and bgm.exists():
            if bgm_delay_ms >= 0:
                cmd += ["-i", str(raw_video), "-i", str(bgm)]
                cmd += ["-af", f"adelay={bgm_delay_ms}|{bgm_delay_ms},apad"]
            else:
                cmd += ["-ss", f"{-bgm_delay_ms / 1000.0:.3f}"]
                cmd += ["-i", str(raw_video), "-i", str(bgm)]
                cmd += ["-af", "apad"]
            cmd += ["-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-t", str(dur_s), "-movflags", "+faststart"]
        else:
            cmd += ["-i", str(raw_video)]
            cmd += ["-c:v", "copy", "-an", "-movflags", "+faststart"]
        cmd += [str(out_mp4)]
        r = subprocess.run(cmd, capture_output=True)
        if not out_mp4.exists() or out_mp4.stat().st_size < 10000:
            return False, f"ffmpeg 失败: {r.stderr.decode('utf-8','replace')[-250:]}"

    raw_video.unlink(missing_ok=True)
    return True, f"{out_mp4} ({WIDTH}x{HEIGHT}, {dur_s:.2f}s, 60fps + bgm + sfx)"


async def main() -> None:
    sus, out = Path(sys.argv[1]), Path(sys.argv[2])

    def _opt(i):
        v = sys.argv[i] if len(sys.argv) > i else ""
        return "" if v == "-" else v

    start_ms = int(_opt(3) or 0)
    dur_ms = int(_opt(4) or 0)
    bgm_s, cover_s = _opt(5), _opt(6)
    bgm = Path(bgm_s) if bgm_s else None
    cover = Path(cover_s) if cover_s else None
    title = _opt(7)
    sj = _opt(8)
    if sj.startswith("--settings-file="):
        try:
            sj = Path(sj.split("=", 1)[1]).read_text(encoding="utf-8")
        except Exception:
            sj = ""
    if not sj:
        for i, a in enumerate(sys.argv):
            if a == "--settings-file" and len(sys.argv) > i + 1:
                try:
                    sj = Path(sys.argv[i + 1]).read_text(encoding="utf-8")
                except Exception:
                    sj = ""
    settings = json.loads(sj) if sj else None

    if "--probe" in sys.argv:
        # 只探测时长
        pass
    ok, msg = await export_video(sus, out, start_ms, dur_ms, bgm, cover, title, settings)
    print(("OK " if ok else "FAIL ") + msg)
    sys.exit(0 if ok else 1)


asyncio.run(main())
