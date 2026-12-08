"""确保 mmw 预览服务（3901）在跑；崩溃则重启。

由 AstrBot 插件在每次渲染前调用，避免用户手动启服务。
"""

import socket
import os
import shutil
import subprocess
import time
from pathlib import Path

# --- 路径自适应（分发用）---
_HERE = Path(__file__).resolve().parent
_MMW = Path(os.environ.get("PJSK_MMW_DIR", _HERE))
_FFMPEG = os.environ.get("PJSK_FFMPEG") or shutil.which("ffmpeg") or "ffmpeg"
_EDGE = os.environ.get("PJSK_EDGE") or r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"


BAT = str(_MMW / "start_mmw.bat")
PORT = 3901
LOG = _MMW / "mmw-server.log"


def port_open(port: int = PORT, timeout: float = 1.0) -> bool:
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=timeout):
            return True
    except OSError:
        return False


def ensure_server(max_wait: int = 60) -> bool:
    if port_open():
        return True
    subprocess.Popen(
        ["cmd.exe", "/c", BAT],
        cwd=str(_MMW),
        creationflags=0x08000000,  # CREATE_NO_WINDOW
        close_fds=True,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    deadline = time.time() + max_wait
    while time.time() < deadline:
        if port_open():
            return True
        time.sleep(1)
    return False


if __name__ == "__main__":
    print("ok" if ensure_server() else "fail")
