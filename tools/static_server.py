"""静态文件服务器：为 dist 目录提供 HTTP 服务（替代 vite preview）。

不依赖 node/npm，用 Python 标准库即可。支持 SPA 路由回退和正确的 MIME。
"""

from __future__ import annotations

import functools
import http.server
import mimetypes
import os
import socket
import socketserver
import sys
import threading
from pathlib import Path

# 补充常见 MIME
mimetypes.add_type("application/wasm", ".wasm")
mimetypes.add_type("application/manifest+json", ".webmanifest")
mimetypes.add_type("font/woff2", ".woff2")
mimetypes.add_type("font/ttf", ".ttf")
mimetypes.add_type("font/otf", ".otf")
mimetypes.add_type("audio/mpeg", ".mp3")
mimetypes.add_type("audio/mp4", ".m4a")


class Handler(http.server.SimpleHTTPRequestHandler):
    """SPA 回退 + Range 支持（音频/字体分段加载需要）。"""

    # HTTP/1.1：支持 keep-alive，否则 120+ 个资源并发时会被阻塞
    protocol_version = "HTTP/1.1"
    server_version = "PJSKStatic/1.0"

    def __init__(self, *args, directory: str | None = None, **kwargs):
        super().__init__(*args, directory=directory, **kwargs)

    def do_GET(self):  # noqa: N802
        path = self.translate_path(self.path)
        if not os.path.exists(path) and not self.path.startswith(("/api", "/__")):
            idx = Path(self.directory) / "index.html"
            if idx.exists():
                self.path = "/index.html"
        return super().do_GET()

    def send_head(self):
        """支持 HTTP Range，否则音频/大文件在部分浏览器上会卡住。"""
        rng = self.headers.get("Range")
        path = self.translate_path(self.path)
        if not rng or not os.path.isfile(path):
            return super().send_head()

        try:
            size = os.path.getsize(path)
            spec = rng.strip().replace("bytes=", "")
            start_s, _, end_s = spec.partition("-")
            start = int(start_s) if start_s else 0
            end = int(end_s) if end_s else size - 1
            end = min(end, size - 1)
            if start > end:
                self.send_error(416)
                return None
            f = open(path, "rb")  # noqa: SIM115
            f.seek(start)
            self.send_response(206)
            self.send_header("Content-Type", self.guess_type(path))
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
            self.send_header("Content-Length", str(end - start + 1))
            self.end_headers()
            self._range = (end - start + 1)
            return f
        except Exception:
            return super().send_head()

    def copyfile(self, source, outputfile):
        remain = getattr(self, "_range", None)
        if remain is None:
            return super().copyfile(source, outputfile)
        try:
            while remain > 0:
                chunk = source.read(min(64 * 1024, remain))
                if not chunk:
                    break
                outputfile.write(chunk)
                remain -= len(chunk)
        except Exception:
            pass

    def guess_type(self, path):
        base, ext = os.path.splitext(str(path))
        ext = ext.lower()
        if ext == ".wasm":
            return "application/wasm"
        if ext == ".webmanifest":
            return "application/manifest+json"
        return super().guess_type(path)

    def log_message(self, fmt, *args):
        pass

    def end_headers(self):
        if not self.path.endswith((".png", ".jpg", ".woff2")):
            self.send_header("Cache-Control", "no-store, must-revalidate")
        self.send_header("Service-Worker-Allowed", "/")
        self.send_header("Accept-Ranges", "bytes")
        super().end_headers()


class ThreadingServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def port_open(port: int, timeout: float = 0.8) -> bool:
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=timeout):
            return True
    except OSError:
        return False


def serve(directory: Path, port: int) -> None:
    handler = functools.partial(Handler, directory=str(directory))
    with ThreadingServer(("127.0.0.1", port), handler) as httpd:
        print(f"[static] serving {directory} on http://127.0.0.1:{port}", flush=True)
        httpd.serve_forever()


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".").resolve()
    p = int(sys.argv[2]) if len(sys.argv) > 2 else 3901
    if not root.exists():
        print(f"[static] 目录不存在: {root}")
        sys.exit(1)
    serve(root, p)
