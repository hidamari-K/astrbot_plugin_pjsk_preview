"""PJSK 谱面预览：群里发 zip/sus 自动渲染成预览视频。

渲染内核来自 sekai-mmw-preview-web
    https://github.com/watagashi-uni/sekai-mmw-preview-web
    by watagashi-uni, AGPL-3.0

3D 谱面渲染、HUD、白光过渡、AP 演出、SUS 解析、字体贴图音效均出自该项目。
本插件负责录制、音频合成、拼接封装与接入 AstrBot。详见 NOTICE.md
"""

import asyncio
import json
import shutil
import sys
import tempfile
import time
import zipfile
from pathlib import Path

from astrbot.api import logger
from astrbot.api.event import AstrMessageEvent, filter
from astrbot.api.message_components import File, Video
from astrbot.api.star import Context, Star, StarTools

# 插件自带的渲染脚本目录（打包在插件内的 tools/）
PLUGIN_DIR = Path(__file__).resolve().parent
TOOLS_DIR = PLUGIN_DIR / "tools"
sys.path.insert(0, str(TOOLS_DIR))

# 渲染用的 Python：默认与 AstrBot 同一个解释器
PY = sys.executable
RENDER_FRAMES = str(TOOLS_DIR / "render_hybrid.py")
ENSURE = str(TOOLS_DIR / "ensure_server.py")

# 持久化数据（任务目录、群设置、输出视频）放在 data/plugin_data 下，
# 避免插件更新/重装时被覆盖。运行时解析，兼容 AstrBot 的数据目录迁移。
DATA_DIR: Path | None = None


def get_work_dir() -> Path:
    """返回插件数据目录，首次调用时创建。"""
    global DATA_DIR
    if DATA_DIR is None:
        try:
            DATA_DIR = StarTools.get_data_dir("astrbot_plugin_pjsk_preview")
        except Exception as e:  # noqa: BLE001
            logger.warning(f"[pjsk_preview] get_data_dir 失败，回退到临时目录: {e}")
            DATA_DIR = Path(tempfile.gettempdir()) / "astrbot_plugin_pjsk_preview"
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        (DATA_DIR / "jobs").mkdir(exist_ok=True)
    return DATA_DIR


def get_jobs_dir() -> Path:
    d = get_work_dir() / "jobs"
    d.mkdir(parents=True, exist_ok=True)
    return d

# <=0 = 按谱面完整时长导出（开头 9s info + SUS 谱面 + 结尾 AP 演出）
VIDEO_SECONDS = 0
START_MS = 0
RENDER_TIMEOUT = 1200
IDLE_TIMEOUT = 300

SUS_EXT = {".sus", ".json"}
AUDIO_EXT = {".mp3", ".wav", ".ogg", ".flac", ".m4a", ".aac"}
IMG_EXT = {".png", ".jpg", ".jpeg", ".webp"}


class PjskPreview(Star):
    """PJSK 谱面预览视频生成。"""

    def __init__(self, context: Context):
        super().__init__(context)
        self._busy = False

    @filter.on_astrbot_loaded()
    async def on_loaded(self):
        """AstrBot 启动完成后自动拉起预览服务，避免首次渲染时临时启动失败。"""
        try:
            import preview_service

            def _start():
                return preview_service.start(verbose=False)

            ok, msg = await asyncio.to_thread(_start)
            if ok:
                logger.info(f"[pjsk_preview] 预览服务就绪：{msg}")
            else:
                logger.warning(f"[pjsk_preview] 预览服务启动失败：{msg}")
        except Exception as e:  # noqa: BLE001
            logger.warning(f"[pjsk_preview] 预览服务初始化异常：{e}")

    async def terminate(self):
        """插件卸载/重载时关闭预览服务。"""
        try:
            import preview_service

            await asyncio.to_thread(preview_service.stop)
            logger.info("[pjsk_preview] 预览服务已关闭")
        except Exception:  # noqa: BLE001
            pass

    @filter.event_message_type(filter.EventMessageType.ALL)
    async def on_command(self, event: AstrMessageEvent):
        """/noteSpeed 12、/背景亮度 80、/上隐 20 ... 调节渲染设置。"""
        text = (event.message_str or "").strip()
        if not text.startswith("/"):
            return
        body = text[1:].strip()
        parts = body.split()
        if len(parts) != 2:
            return

        name, value = parts[0], parts[1]
        from settings_map import resolve

        key = resolve(name)
        if not key:
            return

        gid = str(getattr(event.message_obj, "group_id", "") or event.get_sender_id())
        conf = self._load_settings()
        conf[gid] = conf.get(gid, {})
        if value.lower() in ("关", "off", "0", "false"):
            conf[gid].pop(name, None)
            conf[gid].pop(key, None)
            self._save_settings(conf)
            yield event.plain_result(f"✅ 已恢复 {name} 为默认")
            return
        conf[gid][key] = value
        self._save_settings(conf)
        yield event.plain_result(f"✅ 已设置 {name} = {value}（下次渲染生效）")

    def _settings_file(self) -> Path:
        return get_work_dir() / "settings.json"

    def _load_settings(self) -> dict:
        f = self._settings_file()
        if f.exists():
            try:
                return json.loads(f.read_text(encoding="utf-8"))
            except Exception:
                return {}
        return {}

    def _save_settings(self, conf: dict) -> None:
        try:
            self._settings_file().write_text(
                json.dumps(conf, ensure_ascii=False, indent=2), encoding="utf-8"
            )
        except Exception as e:  # noqa: BLE001
            logger.warning(f"[pjsk_preview] 保存设置失败: {e}")

    @filter.event_message_type(filter.EventMessageType.ALL)
    async def on_file(self, event: AstrMessageEvent):
        files = [
            c
            for c in event.get_messages()
            if isinstance(c, File) or getattr(c, "type", "") == "file"
        ]
        if not files:
            return

        for comp in files:
            name = str(getattr(comp, "name", "") or getattr(comp, "file", "") or "")
            low = name.lower()
            is_zip = low.endswith(".zip")
            is_sus = any(low.endswith(e) for e in SUS_EXT)
            if not (is_zip or is_sus):
                continue

            # busy 标记：单线程事件循环里检查+设置之间没有 await，天然原子的
            if self._busy:
                yield event.plain_result("⏳ 已有谱面正在渲染，请等它完成再发")
                return
            self._busy = True
            yield event.plain_result("📥 收到谱面文件，正在渲染预览视频…（约 3 分钟）")
            try:
                ok, msg = await self._handle(event, comp, name)
            except Exception as e:  # noqa: BLE001
                logger.exception("[pjsk_preview] 渲染异常")
                ok, msg = False, str(e)[:200]
            finally:
                self._busy = False
            if ok:
                try:
                    yield event.chain_result([Video.fromFileSystem(msg)])
                except Exception as e:  # noqa: BLE001
                    logger.warning(f"视频发送失败，改用文件: {e}")
                    yield event.chain_result([File(name=Path(msg).name, file=msg)])
            else:
                yield event.plain_result(f"❌ 渲染失败：{msg}")
            return

    async def _handle(self, event: AstrMessageEvent, comp, name: str) -> tuple[bool, str]:
        job = get_jobs_dir() / f"job_{int(time.time())}_{event.get_sender_id()}"
        job.mkdir(parents=True, exist_ok=True)
        try:
            src = await self._download(comp, job)
            if src is None:
                return False, "文件下载失败"

            sus, bgm, cover = self._pick(src, job)
            if sus is None:
                return False, "压缩包里没找到 .sus 或谱面 JSON 文件"

            out = job / "preview.mp4"
            # 首次运行：检查前端重资源（字体/overlay/effects）是否就位，
            # 缺则从配置的网盘地址下载。这些资源约 38MB，不随插件包分发。
            try:
                import web_resources as _wr

                miss = _wr.missing_assets()
                if miss:
                    assets_url = str(
                        (self.context.get_config().get("pjsk_preview", {}) or {})
                        .get("assets_url", "") or ""
                    ).strip()
                    if not assets_url:
                        return False, (
                            "缺少前端资源包（字体/overlay/effects 约 38MB）。\n"
                            "请在插件配置里填写 assets_url（网盘直链），"
                            "或手动解压到：\n"
                            f"{_wr.DIST}"
                        )
                    logger.info(f"[pjsk_preview] 下载资源包: {assets_url}")
                    ok_dl, msg_dl = await asyncio.to_thread(_wr.download_assets, assets_url)
                    if not ok_dl:
                        return False, f"资源包下载失败：{msg_dl}"
                    logger.info(f"[pjsk_preview] 资源包就绪: {msg_dl}")
            except Exception as e:  # noqa: BLE001
                logger.warning(f"[pjsk_preview] 资源检查异常: {e}")

            # 确保预览服务在跑（正常情况插件加载时已启动，这里是兜底重启）
            try:
                import preview_service

                svc_ok, svc_msg = await asyncio.to_thread(
                    preview_service.start, 90, True
                )
                if not svc_ok:
                    return False, f"预览服务启动失败：{svc_msg}"
            except Exception as e:  # noqa: BLE001
                return False, f"预览服务启动失败：{e}"
            # 60fps 实时录制：8 个固定位置参数，可选位用 "-" 占位
            # <sus> <out> <start_ms> <dur_ms> <bgm> <cover> <title> <settings>
            # dur_ms=0 表示按谱面完整时长（开头 9s info + 谱面 + AP 演出）
            gid = str(getattr(event.message_obj, "group_id", "") or event.get_sender_id())
            grp_settings = self._load_settings().get(gid) or {}
            settings_json = ""
            if grp_settings:
                sf = job / "settings.json"
                sf.write_text(
                    json.dumps(grp_settings, ensure_ascii=False), encoding="utf-8"
                )
                settings_json = "--settings-file=" + str(sf)
            cmd = [
                PY, RENDER_FRAMES, str(sus), str(out),
                str(START_MS), str(VIDEO_SECONDS * 1000),
                str(bgm) if bgm else "-",
                str(cover) if cover else "-",
                "-",
                settings_json or "-",
            ]
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.STDOUT,
            )
            # 流式读输出：超过 5 分钟没有任何输出（Edge 崩了/卡死）就杀掉，
            # 避免留下僵尸进程永远占着 busy 标记。
            async def _read_all(proc) -> bytes:
                chunks = []
                while True:
                    line = await asyncio.wait_for(proc.stdout.readline(), timeout=300)
                    if not line:
                        break
                    chunks.append(line)
                    text = line.decode("utf-8", "replace").strip()
                    if text:
                        logger.info(f"[pjsk_preview] {text[:200]}")
                return b"".join(chunks)

            try:
                stdout = await asyncio.wait_for(_read_all(proc), timeout=1500)
            except (asyncio.TimeoutError, asyncio.CancelledError):
                proc.kill()
                await proc.wait()
                return False, "渲染卡住（5 分钟无响应），已自动终止"
            await proc.wait()
            log = stdout.decode("utf-8", "replace")

            if proc.returncode != 0 or not out.exists():
                return False, log.strip().splitlines()[-1][:200] if log.strip() else "渲染进程失败"
            return True, str(out)
        except asyncio.TimeoutError:
            return False, "渲染超时（超过 20 分钟）"
        except Exception as e:  # noqa: BLE001
            logger.exception("pjsk_preview error")
            return False, str(e)[:200]
        finally:
            # 保留输出视频，清理其它临时文件
            for p in job.iterdir():
                if p.name != "preview.mp4" and p.is_file():
                    p.unlink(missing_ok=True)
                elif p.is_dir():
                    shutil.rmtree(p, ignore_errors=True)

    async def _fetch_url(self, url: str, target: Path) -> bool:
        """异步下载 url 到 target，失败返回 False。

        urlopen 是同步阻塞调用，会卡住事件循环，所以放到线程池里执行。
        """
        import urllib.request

        def _blocking() -> None:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=180) as resp:
                target.write_bytes(resp.read())

        try:
            await asyncio.to_thread(_blocking)
            return target.exists() and target.stat().st_size > 100
        except Exception as e:  # noqa: BLE001
            logger.warning(f"[pjsk_preview] url 下载失败: {e}")
            return False

    async def _download(self, comp, job: Path) -> Path | None:
        name = str(getattr(comp, "name", "") or "upload.bin")
        target = job / Path(name).name
        try:
            if hasattr(comp, "get_file"):
                data = await comp.get_file()
                if data:
                    # get_file() 可能返回 bytes / memoryview / bytearray / str(路径)
                    if isinstance(data, str):
                        # get_file() 返回的是已下载好的本地文件路径（可能带 file:// 前缀）
                        from astrbot.core.message.components import is_file_uri, file_uri_to_path

                        p = file_uri_to_path(data) if is_file_uri(data) else data
                        if Path(p).exists():
                            await asyncio.to_thread(shutil.copy2, p, target)
                            return target
                        # 也可能是 http 链接
                        if data.startswith("http"):
                            if await self._fetch_url(data, target):
                                return target
                    else:
                        target.write_bytes(bytes(data))
                        return target
        except Exception as e:  # noqa: BLE001
            logger.warning(f"[pjsk_preview] get_file 失败: {e}")

        # 兜底 1：File 组件自带的 url（QQ 群文件常给 HTTP 下载地址）
        url = str(getattr(comp, "url", "") or "")
        if url.startswith("http"):
            try:
                if await self._fetch_url(url, target):
                    logger.info(f"[pjsk_preview] 已通过 url 下载: {target.stat().st_size} B")
                    return target
            except Exception as e:  # noqa: BLE001
                logger.warning(f"[pjsk_preview] url 下载失败: {e}")

        # 兜底 2：本地路径
        p = getattr(comp, "file_", "") or ""
        if p:
            try:
                cand = p.replace("file:///", "").replace("/", "\\")
                if Path(cand).exists():
                    shutil.copy2(cand, target)
                    return target
            except Exception:
                pass
        return None

    def _pick(self, src: Path, job: Path) -> tuple[Path | None, Path | None, Path | None]:
        work = job / "extract"
        work.mkdir(exist_ok=True)
        if src.suffix.lower() == ".zip":
            try:
                with zipfile.ZipFile(src) as z:
                    for info in z.infolist():
                        if info.is_dir():
                            continue
                        fn = Path(info.filename)
                        if "__MACOSX" in fn.parts:
                            continue
                        out = work / fn.name
                        with z.open(info) as f, open(out, "wb") as o:
                            shutil.copyfileobj(f, o)
            except Exception as e:  # noqa: BLE001
                logger.warning(f"unzip failed: {e}")
                return None, None, None
            root = work
        else:
            root = src.parent
            work = src.parent

        sus = bgm = cover = None
        for f in sorted(root.rglob("*")):
            if not f.is_file():
                continue
            ext = f.suffix.lower()
            if sus is None and ext in SUS_EXT and f.name.lower() != "meta.json":
                sus = f
            elif bgm is None and ext in AUDIO_EXT:
                bgm = f
            elif cover is None and ext in IMG_EXT:
                cover = f
        return sus, bgm, cover
