"""用自己的临时 Unix 套接字给历史 Pouch CLI 提供两份只读列表。"""
from http.server import BaseHTTPRequestHandler
from socketserver import UnixStreamServer
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, urlsplit
import json
import subprocess
import threading

rows = [
    {"Id":"a"*64, "Names":["/book"], "State":"running", "Status":"Up",
     "Image":"demo/book:1", "Created":1700000000, "HostConfig":{"Runtime":"runc"}},
    {"Id":"b"*64, "Names":["/batch"], "State":"exited", "Status":"Exited (0)",
     "Image":"demo/batch:1", "Created":1700000001, "HostConfig":{"Runtime":"runc"}}
]

class ReadList(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path)
        if not path.path.endswith("/containers/json"):
            self.send_error(404)
            return
        all_items = parse_qs(path.query).get("all") == ["true"]
        payload = json.dumps(rows if all_items else rows[:1]).encode()
        self.send_response(200)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, fmt, *args):
        print(fmt % args)

with TemporaryDirectory() as folder:
    sock = str(Path(folder) / "study.sock")
    with UnixStreamServer(sock, ReadList) as server:
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            def ids(flags):
                result = subprocess.run(
                    ["pouch","-H","unix://" + sock,"ps","-q","--no-trunc",*flags],
                    capture_output=True, text=True, timeout=8, check=True)
                print(result.stdout)
                return {v.strip() for v in result.stdout.splitlines() if v.strip()}
            current, every = ids([]), ids(["-a"])
            assert current == {"a"*64} and every == {"a"*64, "b"*64}
        finally:
            server.shutdown()
            worker.join()
