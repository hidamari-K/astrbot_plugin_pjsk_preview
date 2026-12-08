"""轻量接收端：浏览器把录好的视频 POST 过来，避免 Playwright 分块回传。"""

import http.server
import socketserver
import threading
from pathlib import Path

PORT = 3903
DEST: Path | None = None
_done = threading.Event()


class _Server(socketserver.ThreadingTCPServer):
    # 必须在 bind 前生效，否则异常退出后端口会 TIME_WAIT 占用
    allow_reuse_address = True
    daemon_threads = True


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        data = self.rfile.read(length)
        if DEST and data:
            DEST.write_bytes(data)
            print(f"saved {DEST} ({len(data)//1024//1024} MB)", flush=True)
            _done.set()
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", "2")
        self.end_headers()
        self.wfile.write(b"ok")


def start(dest: Path):
    """启动接收端，返回 (server, done_event)。"""
    global DEST
    DEST = dest
    _done.clear()  # 同一进程重复调用时不残留上一次的信号
    srv = _Server(("127.0.0.1", PORT), Handler)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    return srv, _done


def stop(srv) -> None:
    """安全关闭（可重复调用）。"""
    try:
        srv.shutdown()
    except Exception:
        pass
    try:
        srv.server_close()
    except Exception:
        pass


if __name__ == "__main__":
    print(f"receiver on {PORT}")
    start(_HERE / "_recv.webm")
    threading.Event().wait()
