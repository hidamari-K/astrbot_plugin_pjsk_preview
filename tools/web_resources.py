"""前端资源管理：检测/下载/解压 sekai-mmw-preview-web 的 dist。

设计：
  - 核心包（插件市场）自带 dist 的骨架：index.html、JS、CSS、wasm、sound
  - 重资源包（字体 22MB + overlay 13MB + effects 2.5MB）单独放网盘
  - 首次渲染前若检测到资源缺失，从配置的 URL 下载并解压

资源包结构（zip 根目录即 dist 目录，可直接覆盖）：
  assets/mmw/font/*.ttf
  assets/mmw/overlay/**
  assets/mmw/effects/**
"""

from __future__ import annotations

import os
import shutil
import socket
import subprocess
import sys
import time
import zipfile
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen

_HERE = Path(__file__).resolve().parent
# 前端根目录：优先环境变量，其次插件内的 web/
WEB_DIR = Path(os.environ.get("PJSK_WEB_DIR", _HERE / "web"))
DIST = WEB_DIR / "dist"
RES_MARKER = DIST / ".assets_ok"

PORT = 3901
LOG = _HERE / "mmw-server.log"

# 需要重资源才能正常渲染的关键路径（相对 dist）
REQUIRED = [
    "assets/mmw/font/NotoSansCJKSC-Black.ttf",
    "assets/mmw/font/FOT-RodinNTLGPro-DB.ttf",
    "assets/mmw/overlay/score",
    "assets/mmw/stage.png",
]


def missing_assets() -> list[str]:
    """返回缺失的资源（用于提示用户下载）。"""
    return [p for p in REQUIRED if not (DIST / p).exists()]


def download_assets(url: str, timeout: int = 1800) -> tuple[bool, str]:
    """下载资源包并解压到 dist/。支持 http(s) 和本地 file://。"""
    if not url:
        return False, "未配置资源包地址"
    try:
        DIST.mkdir(parents=True, exist_ok=True)
        tmp = _HERE / "_assets_download.zip"
        scheme = urlparse(url).scheme.lower()
        if scheme in ("http", "https"):
            req = Request(url, headers={"User-Agent": "AstrBot-pjsk-preview/2.0"})
            with urlopen(req, timeout=timeout) as resp, tmp.open("wb") as f:
                shutil.copyfileobj(resp, f)
        elif scheme == "file":
            shutil.copy2(urlparse(url).path.lstrip("/"), tmp)
        else:
            # 当作本地路径
            src = Path(url)
            if not src.exists():
                return False, f"资源包不存在: {url}"
            shutil.copy2(src, tmp)

        size_mb = tmp.stat().st_size / 1024 / 1024
        print(f"[assets] downloaded {size_mb:.1f}MB, extracting...")
        with zipfile.ZipFile(tmp) as z:
            z.extractall(DIST)
        tmp.unlink(missing_ok=True)
        RES_MARKER.write_text("ok", encoding="utf-8")
        left = missing_assets()
        if left:
            return False, f"解压后仍缺: {left[:3]}"
        return True, f"资源就绪（{size_mb:.1f}MB）"
    except Exception as e:  # noqa: BLE001
        return False, f"下载失败: {e}"


def port_open(port: int = PORT, timeout: float = 1.0) -> bool:
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=timeout):
            return True
    except OSError:
        return False


def ensure_server(max_wait: int = 90) -> bool:
    """启动前端服务。优先用内置 Python 静态服务器（无需 node）。"""
    if port_open():
        return True
    if not DIST.exists():
        print("[web] dist 不存在:", DIST)
        return False

    flags = 0x08000000 if sys.platform == "win32" else 0  # CREATE_NO_WINDOW
    logs: list[str] = []

    # 方案 1：内置 Python 静态服务器（推荐，零依赖）
    static_py = _HERE / "static_server.py"
    if static_py.exists():
        with LOG.open("ab") as log:
            subprocess.Popen(
                [sys.executable, str(static_py), str(DIST), str(PORT)],
                cwd=str(_HERE), creationflags=flags, close_fds=True,
                stdin=subprocess.DEVNULL, stdout=log, stderr=log,
            )
        logs.append("static_server")

    # 方案 2：vite preview（若用户装了 node）
    if not logs:
        node = shutil.which("node")
        vite = WEB_DIR / "node_modules" / "vite" / "bin" / "vite.js"
        if node and vite.exists():
            with LOG.open("ab") as log:
                subprocess.Popen(
                    [node, str(vite), "preview", "--port", str(PORT),
                     "--host", "127.0.0.1"],
                    cwd=str(WEB_DIR), creationflags=flags, close_fds=True,
                    stdin=subprocess.DEVNULL, stdout=log, stderr=log,
                )
            logs.append("vite")

    if not logs:
        print("[web] 无法启动服务：static_server.py 缺失且未找到 node/vite")
        return False

    print(f"[web] 启动方式: {logs[0]}")
    deadline = time.time() + max_wait
    while time.time() < deadline:
        if port_open():
            return True
        time.sleep(1)
    return False


if __name__ == "__main__":
    print("dist:", DIST, "exists:", DIST.exists())
    print("missing:", missing_assets())
    print("server:", ensure_server())
