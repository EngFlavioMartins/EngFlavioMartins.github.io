"""Preview the release files on localhost with byte ranges for video seeking."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import mimetypes
import re
import sys
from urllib.parse import urlsplit

from check_openonda_protected import ROOT, check


class Preview(BaseHTTPRequestHandler):
    public = set(check())

    def do_GET(self):
        path = urlsplit(self.path).path
        if path in ("/cv", "/publications"):
            self.send_response(301)
            self.send_header("Location", path + "/")
            self.end_headers()
            return
        name = path[1:] + ("index.html" if path.endswith("/") else "")
        if name not in self.public:
            self.send_error(404)
            return
        data = (ROOT / name).read_bytes()
        total = len(data)
        part = re.fullmatch(r"bytes=(\d+)-(\d*)", self.headers.get("Range", ""))
        if part:
            start = int(part[1])
            end = min(int(part[2] or total), total - 1)
            if start > end:
                self.send_error(416)
                return
            data = data[start:end + 1]
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {start}-{end}/{total}")
        else:
            self.send_response(200)
        self.send_header("Content-Type", mimetypes.guess_type(name)[0] or "application/octet-stream")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    do_HEAD = do_GET


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    with ThreadingHTTPServer(("127.0.0.1", port), Preview) as server:
        print(f"Preview at http://127.0.0.1:{port}/", flush=True)
        server.serve_forever()
