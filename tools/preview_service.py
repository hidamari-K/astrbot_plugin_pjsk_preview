"""预览服务（3901）生命周期管理。

插件加载时自动拉起，卸载时关闭。使用内置 Python 静态服务器，
不依赖 node / vite。

设计要点：
  - 端口已被占用（比如用户自己起过）就不重复启动
  - 启动失败不抛异常，只记日志，避免影响插件整体加载
  - 进程句柄保存在模块级，卸载时可精确清理
"""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import time
from pathlib import Path

PORT = 3901

_HERE = Path(__file__).resolve().parent
_WEB_DIST = Path(os.environ.get("PJSK_WEB_DIR", _HERE / "web")) / "dist"
_STATIC = _HERE / "static_server.py"
_LOG = _HERE / "mmw-server.log"

# 模块级持有子进程，卸载时清理
_proc: subprocess.Popen | None = None


def port_open(port: int = PORT, timeout: float = 1.0) -> bool:
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=timeout):
            return True
    except OSError:
        return False


def start(max_wait: int = 40, verbose: bool = True) -> tuple[bool, str]:
    """启动预览服务。返回 (成功, 说明)。"""
    global _proc

    if port_open():
        return True, f"3901 已在运行"

    if not _STATIC.exists():
        return False, f"缺少 static_server.py：{_STATIC}"
    if not _WEB_DIST.exists():
        return False, f"缺少前端文件：{_WEB_DIST}"

    flags = 0x08000000 if sys.platform == "win32" else 0
    try:
        _LOG.parent.mkdir(parents=True, exist_ok=True)
        with _LOG.open("ab") as f:
            _proc = subprocess.Popen(
                [sys.executable, str(_STATIC), str(_WEB_DIST), str(PORT)],
                cwd=str(_HERE),
                creationflags=flags,
                close_fds=True,
                stdin=subprocess.DEVNULL,
                stdout=f,
                stderr=f,
            )
    except Exception as e:  # noqa: BLE001
        return False, f"启动进程失败：{e}"

    deadline = time.time() + max_wait
    while time.time() < deadline:
        if port_open():
            # 进程可能立刻退出但端口被别的东西占着，再确认一次
            if _proc.poll() is None or port_open():
                if verbose:
                    print(f"[preview] 3901 就绪 (pid={_proc.pid})")
                return True, f"已启动 (pid={_proc.pid})"
        if _proc.poll() is not None:
            return False, f"进程已退出 (code={_proc.returncode})，详见 {_LOG.name}"
        time.sleep(1)

    return False, f"启动超时，详见 {_LOG.name}"


def stop() -> None:
    """关闭由本模块启动的服务进程。"""
    global _proc
    if _proc and _proc.poll() is None:
        try:
            _proc.terminate()
            _proc.wait(timeout=5)
        except Exception:  # noqa: BLE001
            try:
                _proc.kill()
            except Exception:  # noqa: BLE001
                pass
    _proc = None


def status() -> dict:
    return {
        "port": PORT,
        "running": port_open(),
        "managed": _proc is not None and _proc.poll() is None,
        "pid": _proc.pid if _proc and _proc.poll() is None else None,
        "dist": str(_WEB_DIST),
        "dist_ok": _WEB_DIST.exists(),
    }


if __name__ == "__main__":
    ok, msg = start()
    print(("ok " if ok else "fail ") + msg)
    print(status())
