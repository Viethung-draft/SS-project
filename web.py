import shutil
import subprocess
import sys
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parent
ADDRESS = "127.0.0.1:8765"


class Studio(BaseHTTPRequestHandler):
    def send_file(self, path, mime):
        with path.open("rb") as stream:
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(path.stat().st_size))
            self.end_headers()
            shutil.copyfileobj(stream, self.wfile)

    def do_GET(self):
        if self.path == "/":
            self.send_file(ROOT / "index.html", "text/html; charset=utf-8")
        elif self.path == "/sample.wav":
            self.send_file(ROOT / "mau-thu/guitar-co-tieng-u.wav", "audio/wav")
        elif self.path == "/live.js":
            self.send_file(ROOT / "live.js", "text/javascript; charset=utf-8")
        else:
            self.send_error(404)

    def do_POST(self):
        url = urlsplit(self.path)
        if url.path != "/process" or self.headers.get("Origin") != "http://" + ADDRESS:
            return self.send_error(403)
        try:
            size = int(self.headers["Content-Length"])
            params = parse_qs(url.query)
            fmt = params["format"][0]
            mime = {"wav": "audio/wav", "mp4": "video/mp4"}[fmt]
            gains = [int(params[key][0]) for key in ("bass", "mid", "treble")]
            notes = [int(x) for x in params.get("notch", [])]
            noise = int(params.get("noise", [0])[0])
            if not 0 <= noise <= 100:
                raise ValueError
            if len(notes) > 12 or any(not 20 <= n <= 20000 for n in notes):
                raise ValueError
            if any(abs(g) > 12 for g in gains):
                raise ValueError
        except (TypeError, KeyError, ValueError):
            return self.send_error(400)
        if not 0 < size <= 250 * 1024**2:
            return self.send_error(413)
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "input"
            result = Path(folder) / ("output." + fmt)
            with source.open("wb") as stream:
                while size:
                    chunk = self.rfile.read(min(size, 1024**2))
                    if not chunk:
                        return
                    stream.write(chunk)
                    size -= len(chunk)
            command = [sys.executable, ROOT / "xu_ly.py", "--web", source, result, "--noise", str(noise),
                       "--bass", str(gains[0]), "--mid", str(gains[1]), "--treble", str(gains[2])]
            if notes:
                command.extend(["--notch", *map(str, notes)])
            if subprocess.run(command).returncode:
                return self.send_error(422)
            self.send_file(result, mime)


if __name__ == "__main__":
    print("http://" + ADDRESS, flush=True)
    ThreadingHTTPServer(("127.0.0.1", 8765), Studio).serve_forever()
