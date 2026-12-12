"""PJSK 谱面渲染 —— 混合方案（完整开场 + 高速正片）。

渲染内核来自 sekai-mmw-preview-web
    https://github.com/watagashi-uni/sekai-mmw-preview-web
    by watagashi-uni, AGPL-3.0
画面、HUD、白光过渡、AP 演出全部由该项目实现，本脚本只负责录制与合成。

开场 0~9 秒：逐帧 seek + CDP 截图（老版方式），完整驱动 WASM 的
             info 卡 / 白光滚动 / 淡出过渡动画。
正片 9~end：实时 captureStream 录制，1:1 实时。
两段 concat 后统一混入 BGM + 打键音效。

用法：
    python render_hybrid.py <sus|zip> <out.mp4> [start_ms] [dur_ms] [bgm] [cover] [title] [settings]
"""

from __future__ import annotations

import asyncio
import base64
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


EDGE = _EDGE
BASE = os.environ.get("PJSK_PREVIEW_BASE", "http://127.0.0.1:3901")
FFMPEG = _FFMPEG
PROFILE = str(_MMW / "render_profile")

GPU_ARGS = [
    "--ignore-gpu-blocklist", "--enable-gpu-rasterization", "--enable-zero-copy",
    "--autoplay-policy=no-user-gesture-required", "--mute-audio",
    "--window-size=1920,1140",
]

FPS = 60            # 拼接输出帧率
INTRO_FPS = 60      # 开场逐帧采样率（与输出一致，避免补帧重复）
WIDTH, HEIGHT = 1920, 1080

# 开场只保留 info 卡 + 白光，即 WASM 的 HUD_INTRO_DURATION_SEC (4.0s)。
# 之后到 lead-in 的 5 秒画面几乎是空的（info 卡已结束、音符还在高空），
# 若整段 9 秒都放进开场，正片接上来时音符已经落在半空 —— 这就是"从半空下落"。
INTRO_SEC = 4.0
JPEG_Q = 92

# lead-in 总长（WASM effectiveLeadInSec）。BGM 仍按这个值延后对齐。
LEAD_IN_SEC = 9.0


def unpack(p: Path, out: Path):
    if p.suffix.lower() != ".zip":
        return p, None, None, p.parent
    d = out.parent / (out.stem + "_src")
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(p) as z:
        for i in z.infolist():
            if i.is_dir() or "__MACOSX" in i.filename:
                continue
            with z.open(i) as f, open(d / Path(i.filename).name, "wb") as o:
                shutil.copyfileobj(f, o)
    sus = bgm = cover = None
    for f in sorted(d.rglob("*")):
        if not f.is_file():
            continue
        e = f.suffix.lower()
        if sus is None and e in (".sus", ".json") and f.name.lower() != "meta.json":
            sus = f
        elif bgm is None and e in (".mp3", ".wav", ".ogg", ".flac", ".m4a", ".aac"):
            bgm = f
        elif cover is None and e in (".png", ".jpg", ".jpeg", ".webp"):
            cover = f
    return sus, bgm, cover, d


async def prepare_page(ctx):
    """打开上传页、清 PWA 缓存、填表、进入预览，返回 page。"""
    page = ctx.pages[0] if ctx.pages else await ctx.new_page()
    try:
        cdp = await ctx.new_cdp_session(page)
        await cdp.send("Network.clearBrowserCache")
        await cdp.send("Storage.clearDataForOrigin", {
            "origin": BASE,
            "storageTypes": "cache_storage,service_workers,indexeddb,local_storage",
        })
        await cdp.detach()
    except Exception:
        pass
    await page.goto(f"{BASE}/upload", wait_until="domcontentloaded", timeout=120000)
    await page.wait_for_selector("input[type=file]", timeout=60000)
    return page


async def render(sus_path: Path, out_mp4: Path, start_ms: int, duration_ms: int,
                 bgm: Path | None, cover: Path | None, title_override: str,
                 settings: dict | None) -> tuple[bool, str]:
    sus_path, zbgm, zcover, extract = unpack(sus_path, out_mp4)
    if sus_path is None:
        return False, "zip 里没找到谱面文件"
    bgm = bgm or zbgm
    cover = cover or zcover

    work = out_mp4.parent / (out_mp4.stem + "_work")
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True, exist_ok=True)

    intro_frames = work / "intro"
    intro_frames.mkdir(exist_ok=True)
    intro_mp4 = work / "intro.mp4"
    main_webm = work / "main.webm"

    Path(PROFILE).mkdir(parents=True, exist_ok=True)

    # 全局计时：定位耗时瓶颈
    _T0 = time.time()

    def mark(label: str) -> None:
        print(f"[t+{time.time()-_T0:6.1f}s] {label}", flush=True)

    mark("开始阶段一：启动浏览器")

    # ---------- 阶段一：开场逐帧 ----------
    async with async_playwright() as p:
        ctx = await p.chromium.launch_persistent_context(
            PROFILE, headless=False, executable_path=EDGE,
            viewport={"width": WIDTH, "height": HEIGHT},
            device_scale_factor=1, args=GPU_ARGS,
        )
        mark("浏览器已启动")
        page = await prepare_page(ctx)
        mark("页面已加载")
        inputs = await page.query_selector_all("input[type=file]")
        await inputs[0].set_input_files(str(sus_path))
        if bgm and bgm.exists() and len(inputs) > 1:
            await inputs[1].set_input_files(str(bgm))
        if cover and cover.exists() and len(inputs) > 2:
            await inputs[2].set_input_files(str(cover))

        for sel in ("#upload-show-lock", "#upload-custom-score-info"):
            try:
                cb = page.locator(sel)
                if await cb.count() and await cb.is_checked():
                    await cb.uncheck()
            except Exception:
                pass

        meta = {}
        mf = extract / "meta.json"
        if mf.exists():
            try:
                meta = json.loads(mf.read_text(encoding="utf-8"))
            except Exception:
                pass
        title = title_override or meta.get("title", "")
        if not title:
            stem = sus_path.stem
            if stem.lower() in ("master", "append", "expert", "hard", "normal", "easy"):
                stem = sus_path.parent.name
            title = re.sub(r"\(\d+\)$", "", stem).strip()
        for sel, v in {
            "#upload-title": title,
            "#upload-lyricist": meta.get("lyricist", ""),
            "#upload-composer": meta.get("composer", ""),
            "#upload-arranger": meta.get("arranger", ""),
            "#upload-vocal": meta.get("vocal", ""),
            "#upload-offset": meta.get("offset", ""),
            "#upload-score-title": meta.get("scoreTitle", ""),
            "#upload-score-creator": meta.get("scoreCreator", ""),
        }.items():
            if v:
                try:
                    await page.fill(sel, str(v), timeout=3000)
                except Exception:
                    pass
        if meta.get("difficulty"):
            try:
                await page.select_option("#upload-diff", str(meta["difficulty"]).upper(), timeout=3000)
            except Exception:
                pass

        mark("表单已填写，点击开始预览")
        await page.click("button:has-text('开始预览')", timeout=15000)
        auto_duration = 0.0
        last_state = {}
        for i in range(180):
            hidden = await page.evaluate(
                "() => { const e=document.querySelector('#status-progress'); return !e || e.hidden; }")
            d = await page.evaluate(
                "() => { const e=document.querySelector('#progress-input'); return e ? Number(e.max) : 0; }")
            if i % 10 == 0:
                try:
                    st = await page.evaluate(
                        """() => { const s=document.querySelector('#status-progress');
                            const u=document.querySelector('#unlock-layer');
                            return { stxt: s ? (s.textContent||'').trim().slice(0,80) : null,
                                     shidden: s ? s.hidden : null,
                                     unlock: u ? getComputedStyle(u).display : null,
                                     url: location.href }; }""")
                    last_state = st
                    print(f"  wait {i}s: {st}")
                except Exception:
                    pass
            if hidden and d > 0:
                auto_duration = float(d)
                mark(f"预览就绪（等待 {i}s）")
                break
            await asyncio.sleep(1)
        if auto_duration <= 0:
            print("load timeout, last state:", last_state)
            try:
                await page.screenshot(path=str(out_mp4.parent / "timeout.png"))
            except Exception:
                pass
            await ctx.close()
            return False, "预览加载超时"
        if duration_ms <= 0:
            duration_ms = int(auto_duration * 1000)
        dur_s = duration_ms / 1000.0
        print(f"chart duration {auto_duration:.2f}s -> export {dur_s:.2f}s")

        # AP 演出起点：页面快照里的 apStartSec（= lead-in + chartEnd + 1）
        ap_start_ms = None
        try:
            snap = await page.evaluate(
                "() => { const p = window.__mmwPlayer;"
                " return p ? p.getStateSnapshot() : null; }"
            )
            if snap and isinstance(snap, dict):
                ap = float(snap.get("apStartSec") or 0)
                if ap > 0:
                    ap_start_ms = int(ap * 1000)
                    print(f"AP start: {ap:.2f}s")
        except Exception as e:  # noqa: BLE001
            print("AP start unavailable:", str(e)[:80])
        if ap_start_ms is None:
            # 兜底：用最后一个音符 + 1 秒
            try:
                from sus_notes import parse_sus_notes
                info = parse_sus_notes(sus_path.read_text(encoding="utf-8", errors="replace"))
                last = info["last"]["time"] if info["last"] else 0
                ap_start_ms = int((last + abs(info["waveoffset"] or 9.0) + 1.0) * 1000)
                print(f"AP start (fallback): {ap_start_ms/1000:.2f}s")
            except Exception:
                pass

        if settings:
            try:
                from settings_map import apply_settings
                print("settings applied:", await apply_settings(page, settings))
            except Exception as e:
                print("settings failed:", str(e)[:100])

        try:
            await page.click("#fullscreen-toggle", timeout=6000)
        except Exception:
            pass
        await page.wait_for_timeout(900)
        await page.mouse.move(1, 1)

        cdp = await ctx.new_cdp_session(page)
        n_intro = int(INTRO_SEC * INTRO_FPS)
        print(f"phase1: {n_intro} intro frames (seek + screenshot) @ {INTRO_FPS}fps")

        # ---- 采集优化 ----
        # 实测：CDP 截图 1080p 约 130ms/帧，是开场的瓶颈。
        # 对策：
        #   1. 用 scale 降分辨率采集（0.5x = 960x540），像素量少 4 倍，编码更快
        #   2. 只等 1 个 rAF（WASM frameLoop 本身每帧 renderFrame）
        #   3. JPEG 质量 85
        # 光带是大面积渐变，540p 放大回 1080p 肉眼几乎无差（比丢帧好得多）。
        CAP_SCALE = 0.5
        # seek + 截图 在同一个 evaluate 里完成，省一次 CDP 往返；
        # 之前的两次 rAF 等待是多余的 —— WASM 的 frameLoop 每帧都在 renderFrame，
        # seek 触发后下一帧就会重绘，截图直接取合成器内容即可。
        seek_js = """(t) => new Promise(res => {
            const e = document.querySelector('#progress-input');
            if (e) {
                e.value = String(t);
                e.dispatchEvent(new Event('input', {bubbles:true}));
                e.dispatchEvent(new Event('change', {bubbles:true}));
            }
            // 等 1 帧让 WASM 完成重绘，然后立刻返回
            requestAnimationFrame(() => res(true));
        })"""

        t0 = time.time()
        for i in range(n_intro):
            await page.evaluate(seek_js, i / INTRO_FPS)
            shot = await cdp.send("Page.captureScreenshot", {
                "format": "jpeg", "quality": JPEG_Q,
                "clip": {"x": 0, "y": 0, "width": WIDTH, "height": HEIGHT,
                         "scale": CAP_SCALE},
                "captureBeyondViewport": False,
            })
            (intro_frames / f"f{i:05d}.jpg").write_bytes(base64.b64decode(shot["data"]))
            if i % 60 == 0:
                print(f"  intro {i}/{n_intro}  ({i/max(1e-6, time.time()-t0):.1f} fps)")
        el = time.time() - t0
        print(f"intro frames in {el:.1f}s ({n_intro/el:.1f} fps, {CAP_SCALE}x capture)")
        await ctx.close()

    # intro 帧是 CDP 截图，尺寸受系统 DPI 影响（实测 2300x1294）。
    # 这里直接缩放到 1920x1080，使它与 main.webm 参数完全一致，
    # 后面就能用零重编码的 concat demuxer 拼接（省内存、秒级完成）。
    # intro 只有 15fps 的采样帧，输出时用 fps=30 补帧到与 main 一致
    t_intro_enc = time.time()
    r_intro = subprocess.run([
        FFMPEG, "-y", "-framerate", str(INTRO_FPS),
        "-i", str(intro_frames / "f%05d.jpg"),
        "-vf", f"scale={WIDTH}:{HEIGHT}:flags=lanczos",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "24",
        "-pix_fmt", "yuv420p", "-an", str(intro_mp4),
    ], capture_output=True)
    if r_intro.returncode != 0 or not intro_mp4.exists():
        return False, "开场编码失败: " + r_intro.stderr.decode("utf-8", "replace")[-300:]
    print(f"intro.mp4: {intro_mp4.stat().st_size // 1024} KB "
          f"({time.time()-t_intro_enc:.1f}s)")

    # ---------- 阶段二：正片实时录制（从 INTRO_SEC 开始） ----------
    import receiver
    srv, done = receiver.start(main_webm)
    hitlog_path = work / "hitlog.json"
    async with async_playwright() as p:
        ctx = await p.chromium.launch_persistent_context(
            PROFILE, headless=False, executable_path=EDGE,
            viewport={"width": WIDTH, "height": HEIGHT},
            device_scale_factor=1, args=GPU_ARGS,
        )
        # 注入 WASM 音效触发 hook：记录与谱面完全同步的真实击打事件
        try:
            from hit_hook import HOOK_JS
            await ctx.add_init_script(HOOK_JS)
        except Exception as e:  # noqa: BLE001
            print("hit hook unavailable:", str(e)[:80])
        page = await prepare_page(ctx)
        inputs = await page.query_selector_all("input[type=file]")
        await inputs[0].set_input_files(str(sus_path))
        if bgm and bgm.exists() and len(inputs) > 1:
            await inputs[1].set_input_files(str(bgm))
        if cover and cover.exists() and len(inputs) > 2:
            await inputs[2].set_input_files(str(cover))
        for sel in ("#upload-show-lock", "#upload-custom-score-info"):
            try:
                cb = page.locator(sel)
                if await cb.count() and await cb.is_checked():
                    await cb.uncheck()
            except Exception:
                pass
        # 复用上面的 meta/title 填充
        for sel, v in {
            "#upload-title": title,
            "#upload-lyricist": meta.get("lyricist", ""),
            "#upload-composer": meta.get("composer", ""),
            "#upload-arranger": meta.get("arranger", ""),
            "#upload-vocal": meta.get("vocal", ""),
        }.items():
            if v:
                try:
                    await page.fill(sel, str(v), timeout=3000)
                except Exception:
                    pass
        await page.click("button:has-text('开始预览')", timeout=15000)
        for _ in range(180):
            hidden = await page.evaluate(
                "() => { const e=document.querySelector('#status-progress'); return !e || e.hidden; }")
            d = await page.evaluate(
                "() => { const e=document.querySelector('#progress-input'); return e ? Number(e.max) : 0; }")
            if hidden and d > 0:
                break
            await asyncio.sleep(1)
        if settings:
            try:
                from settings_map import apply_settings
                await apply_settings(page, settings)
            except Exception:
                pass
        try:
            await page.click("#fullscreen-toggle", timeout=6000)
        except Exception:
            pass
        await page.wait_for_timeout(900)
        # 不 seek！让 WASM 从 t=0 自然播放。
        # 之前 seek(9) 后录制会导致画面冻结（currentTime 推进但音符不动），
        # 拼接时再用 -ss 裁掉前 INTRO_SEC 秒即可。
        main_dur = dur_s
        await page.evaluate(
            """(fps) => {
                window.__mmwHitLog = [];
                window.__mmwRecStart = performance.now();
                // 录制启动时 WASM 的播放时间（用于精确对齐裁剪点）
                window.__mmwRecT = window.__mmwPlayer
                    ? Number(window.__mmwPlayer.getStateSnapshot().currentTimeSec) : 0;
                const c = document.querySelector('canvas');
                // 手动帧 + 固定帧率定时器：rAF 会被浏览器节流导致掉帧，
                // 用 setInterval 保证稳定的帧请求节奏和准确的时长。
                // 绝不调 renderFrame——那会触发 WASM 的 resetHitCursor。
                const stream = c.captureStream(0);
                const track = stream.getVideoTracks()[0];
                window.__chunks = [];
                window.__rec = new MediaRecorder(stream, {
                    mimeType: 'video/webm;codecs=h264', videoBitsPerSecond: 8000000 });
                window.__rec.ondataavailable = (e) => { if(e.data.size) window.__chunks.push(e.data); };
                window.__rec.start(250);
                window.__frameReqs = 0;
                window.__frameTimer = setInterval(() => {
                    try { track.requestFrame(); window.__frameReqs++; } catch (e) {}
                }, 1000 / fps);
                // 播放：用真实用户手势，确保 WASM transport 正常启动
                const btn = document.querySelector('#play-toggle');
                if (btn) btn.click();
            }""",
            FPS,
        )
        t0 = time.time()
        target = main_dur   # 从 0 播到完整时长
        while time.time() - t0 < main_dur * 2 + 60:
            await page.wait_for_timeout(250)
            cur = await page.evaluate(
                "() => { const e=document.querySelector('#progress-input'); return e ? Number(e.value) : 0; }")
            if cur >= target - 0.2:
                break
        # 诊断：实际请求了多少帧（对比理论帧数，判断是否掉帧）
        try:
            stat = await page.evaluate(
                "() => ({ req: window.__frameReqs || 0, chunks: window.__chunks.length })")
            print(f"frame requests: {stat['req']} (expect ~{int(main_dur*FPS)}), "
                  f"chunks: {stat['chunks']}")
        except Exception:
            pass
        size = await page.evaluate(
            """() => new Promise(res => {
                const r = window.__rec;
                if (window.__frameTimer) clearInterval(window.__frameTimer);
                r.onstop = async () => {
                    const b = new Blob(window.__chunks, {type:'video/webm'});
                    try { await fetch('http://127.0.0.1:3903/upload', {method:'POST', body:b}); }
                    catch(e) {}
                    res(b.size);
                };
                r.stop();
            })"""
        )
        print(f"main recorded {size/1024/1024:.1f}MB in {time.time()-t0:.1f}s")
        # 保存 WASM 真实击打事件表（与画面帧同一时间轴）
        try:
            hits = await page.evaluate("() => window.__mmwHitLog || []")
            rec_start = await page.evaluate("() => window.__mmwRecStart || 0")
            rec_t = await page.evaluate("() => window.__mmwRecT || 0")
            print(f"recording started at WASM t={rec_t:.3f}s")
            import json as _json
            hitlog_path.write_text(
                _json.dumps([{"recStart": rec_start, "recT": rec_t}] + hits, ensure_ascii=False),
                encoding="utf-8",
            )
            print(f"hitLog: {len(hits)} events (hook ready: "
                  f"{await page.evaluate('() => window.__mmwHookReady')})")
        except Exception as e:  # noqa: BLE001
            print("hitLog save failed:", str(e)[:80])
        done.wait(timeout=90)
        await ctx.close()
    receiver.stop(srv)

    if not main_webm.exists() or main_webm.stat().st_size < 10000:
        return False, "正片录制失败"

    # ---------- 拼接 ----------
    # 优化思路：尽量少重编码。
    #   main.webm 是 H264，想零重编码裁剪只能用 input-side -ss（关键帧对齐，
    #   可能差几百毫秒）。为了不牺牲音画同步，这里仍用精确裁剪，
    #   但把 preset 提到 ultrafast + crf 28（肉眼几乎无差，速度快 2~3 倍）。
    joined = work / "joined.mp4"
    main_cut = work / "main_cut.mp4"
    t_post = time.time()

    rec_t = 0.0
    try:
        _h = json.loads(hitlog_path.read_text(encoding="utf-8"))
        rec_t = float(_h[0].get("recT", 0) or 0) if _h else 0.0
    except Exception:
        pass
    cut_sec = max(0, INTRO_SEC - rec_t)
    print(f"exact cut: {cut_sec:.3f}s (intro {INTRO_SEC}s - recT {rec_t:.3f}s)")

    # 并行：裁剪 main（重编码）与 转 TS（copy）同时跑，省一次串行等待
    intro_ts = work / "intro.ts"
    main_ts = work / "main.ts"

    cmd_cut = [
        FFMPEG, "-y", "-i", str(main_webm),
        "-ss", f"{cut_sec:.3f}",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "28",
        "-pix_fmt", "yuv420p", "-an", str(main_cut),
    ]
    cmd_i_ts = [
        FFMPEG, "-y", "-i", str(intro_mp4), "-c", "copy",
        "-bsf:v", "h264_mp4toannexb", "-f", "mpegts", str(intro_ts),
    ]

    p_cut = subprocess.Popen(cmd_cut, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    p_ts = subprocess.Popen(cmd_i_ts, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    err_ts = p_ts.communicate()[1]
    err_cut = p_cut.communicate()[1]
    if p_ts.returncode != 0:
        return False, "intro 转 TS 失败: " + err_ts.decode("utf-8", "replace")[-200:]
    if p_cut.returncode != 0 or not main_cut.exists():
        return False, "正片裁剪失败: " + err_cut.decode("utf-8", "replace")[-250:]
    print(f"  cut+intro_ts: {time.time()-t_post:.1f}s")

    # main 转 TS（取决于裁剪产物，必须等上面完成）
    t1 = time.time()
    rr = subprocess.run([
        FFMPEG, "-y", "-i", str(main_cut), "-c", "copy",
        "-bsf:v", "h264_mp4toannexb", "-f", "mpegts", str(main_ts),
    ], capture_output=True)
    if rr.returncode != 0:
        return False, "main 转 TS 失败: " + rr.stderr.decode("utf-8", "replace")[-200:]
    print(f"  main_ts: {time.time()-t1:.1f}s")

    concat_txt = work / "concat.txt"
    concat_txt.write_text(f"file '{intro_ts.as_posix()}'\nfile '{main_ts.as_posix()}'\n", encoding="utf-8")
    t1 = time.time()
    r = subprocess.run([
        FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c", "copy", "-bsf:a", "aac_adtstoasc", str(joined),
    ], capture_output=True)
    for f in (intro_ts, main_ts, main_cut, concat_txt):
        f.unlink(missing_ok=True)
    if r.returncode != 0 or not joined.exists() or joined.stat().st_size < 10000:
        return False, "拼接失败: " + r.stderr.decode("utf-8", "replace")[-500:]
    print(f"  concat: {time.time()-t1:.1f}s | 后期拼接合计 {time.time()-t_post:.1f}s")

    # ---------- 音频：BGM + 音效 ----------
    if bgm and bgm.exists():
        try:
            from mix_sfx import build as build_sfx
            # BGM 起点 = 视频 0 秒（delay=0）。
            #
            # 依据（从播放器运行时直接读出的真实值，不再靠推导）：
            #   audioStartOffsetSec = 0    BGM 从时间轴 0 点开始铺
            #   BGM 首个有声采样   = 2.207s
            #   effectiveLeadInSec = 9.567  （这是 WAVEOFFSET，不是 9.0）
            #   => 视频时间 == 谱面时间轴，BGM 从视频 0s 铺、2.2s 后出声
            #
            # 之前用 9000 / 6800 都是错的：那会让音乐整体后移，
            # 而音效按 hitLog 走的是正确时间轴，两者就错开了。
            bgm_delay_ms = 0
            print("bgm: delay 0ms (与播放器一致：BGM 从时间轴 0 开始铺)")
            ok, msg, n = build_sfx(joined, sus_path, bgm, out_mp4,
                                   dur_s, start_ms, bgm_delay_ms,
                                   sfx_volume=0.75, ap_start_ms=ap_start_ms,
                                   hitlog_path=hitlog_path, intro_sec=INTRO_SEC)
            print("audio:", msg)
        except Exception as e:
            print("sfx failed:", str(e)[:120])
            ok = False
        if not ok:
            subprocess.run([
                FFMPEG, "-y", "-i", str(joined), "-i", str(bgm),
                "-af", "adelay=9000|9000,apad", "-c:v", "copy",
                "-c:a", "aac", "-b:a", "192k", "-t", str(dur_s),
                "-movflags", "+faststart", str(out_mp4),
            ], capture_output=True)
    else:
        subprocess.run([FFMPEG, "-y", "-i", str(joined), "-c", "copy",
                        "-movflags", "+faststart", str(out_mp4)], capture_output=True)

    if out_mp4.exists() and out_mp4.stat().st_size > 10000:
        # 调试模式：保留中间文件用于分析拼接点
        if "--keep-work" not in sys.argv:
            shutil.rmtree(work, ignore_errors=True)
        return True, f"{out_mp4} (hybrid: intro逐帧 + 正片实时, {dur_s:.2f}s)"
    print("WARN: 中间文件保留在", work)
    return False, "输出失败"


async def main() -> None:
    sus, out = Path(sys.argv[1]), Path(sys.argv[2])

    def opt(i):
        v = sys.argv[i] if len(sys.argv) > i else ""
        return "" if v == "-" else v

    start_ms = int(opt(3) or 0)
    dur_ms = int(opt(4) or 0)
    bgm_s, cover_s = opt(5), opt(6)
    bgm = Path(bgm_s) if bgm_s else None
    cover = Path(cover_s) if cover_s else None
    title = opt(7)
    sj = opt(8)
    if sj.startswith("--settings-file="):
        try:
            sj = Path(sj.split("=", 1)[1]).read_text(encoding="utf-8")
        except Exception:
            sj = ""
    settings = json.loads(sj) if sj else None

    ok, msg = await render(sus, out, start_ms, dur_ms, bgm, cover, title, settings)
    print(("OK " if ok else "FAIL ") + msg)
    sys.exit(0 if ok else 1)


asyncio.run(main())
