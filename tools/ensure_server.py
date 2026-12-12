"""确保谱面预览服务（3901）在跑；崩溃则重启。

由 AstrBot 插件在每次渲染前调用，避免用户手动启服务。
优先使用内置的 Python 静态服务器（tools/static_server.py），不依赖 node/vite。
"""

import os
import sys
from pathlib import Path

# --- 路径自适应（分发用）---
_HERE = Path(__file__).resolve().parent

sys.path.insert(0, str(_HERE))


def port_open(port: int = 3901, timeout: float = 1.0) -> bool:
    import socket

    try:
        with socket.create_connection(("127.0.0.1", port), timeout=timeout):
            return True
    except OSError:
        return False


def ensure_server(max_wait: int = 90) -> bool:
    """确保 3901 可用。返回 True 表示服务就绪。"""
    if port_open():
        return True

    # 交给 web_resources 统一处理（内置静态服务器 > vite）
    try:
        import web_resources as wr

        return wr.ensure_server(max_wait=max_wait)
    except Exception as e:  # noqa: BLE001
        print(f"[ensure] web_resources 调用失败: {e}")

    # 兜底：直接拉起静态服务器
    import subprocess
    import time

    static_py = _HERE / "static_server.py"
    dist = Path(os.environ.get("PJSK_WEB_DIR", _HERE / "web")) / "dist"
    if not static_py.exists() or not dist.exists():
        return False

    flags = 0x08000000 if sys.platform == "win32" else 0
    log = _HERE / "mmw-server.log"
    with log.open("ab") as f:
        subprocess.Popen(
            [sys.executable, str(static_py), str(dist), "3901"],
            cwd=str(_HERE), creationflags=flags, close_fds=True,
            stdin=subprocess.DEVNULL, stdout=f, stderr=f,
        )
    deadline = time.time() + max_wait
    while time.time() < deadline:
        if port_open():
            return True
        time.sleep(1)
    return False


if __name__ == "__main__":
    print("ok" if ensure_server() else "fail")
