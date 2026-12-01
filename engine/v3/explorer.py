"""Local web explorer for Taxonomy. Standard library only; read-only; listens on this machine alone.

    python3 taxonomy.py explore            # http://127.0.0.1:7810
    python3 taxonomy.py explore --port 8000

It serves one page (explorer/index.html) and a small JSON interface over engine/v3/tools.py:
/api/fields, /api/cores, /api/core, /api/pyramid, /api/study, /api/translate, /api/relax, /api/collide,
/api/holes, /api/transfer. No language model is called, nothing is written, and no outside address is contacted.
This is not the public site and is not part of the site build.
"""
import argparse
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tools  # noqa: E402
from rosetta import RosettaError  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
PAGE = ROOT / "explorer" / "index.html"
HOST = "127.0.0.1"
PORT = 7810
EXTRA = {"fields": (tools.fields, ()), "cores": (tools.cores, ()), "core": (tools.core, ("core",))}


def answer(path, query):
    """(status, payload) for an /api/ path. Bad input is a 400 with the reason."""
    name = path[len("/api/"):]
    try:
        if name in EXTRA:
            function, wanted = EXTRA[name]
            return 200, {"ok": True, "result": function(*[query.get(key, "") for key in wanted])}
        if name in tools.TOOLS:
            arguments = dict(query)
            if "words_only" in arguments:
                arguments["words_only"] = arguments["words_only"] in ("1", "true", "yes")
            return 200, {"ok": True, "result": tools.call(name, arguments)}
    except RosettaError as error:
        return 400, {"ok": False, "error": str(error)}
    except Exception as error:      # a bug is reported to the page as an error, never as an empty answer
        return 500, {"ok": False, "error": f"{type(error).__name__}: {error}"}
    return 404, {"ok": False, "error": f"no such interface: {name}"}


class Handler(BaseHTTPRequestHandler):
    server_version = "TaxonomyExplorer/0.4"

    def _send(self, status, body, kind):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parts = urlsplit(self.path)
        if parts.path in ("/", "/index.html"):
            try:
                self._send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
            except OSError as error:
                self._send(500, f"explorer page missing: {error}".encode(), "text/plain; charset=utf-8")
            return
        if parts.path.startswith("/api/"):
            status, payload = answer(parts.path, dict(parse_qsl(parts.query)))
            self._send(status, json.dumps(payload, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")
            return
        self._send(404, b"not found", "text/plain; charset=utf-8")

    def log_message(self, pattern, *args):
        sys.stderr.write("explorer: " + pattern % args + "\n")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="taxonomy.py explore", description="Browse the pyramids, cores and operators in a local web page.")
    parser.add_argument("--port", type=int, default=PORT)
    args = parser.parse_args(argv)
    try:
        server = ThreadingHTTPServer((HOST, args.port), Handler)
    except OSError as error:
        print(f"explore: cannot listen on {HOST}:{args.port}: {error}", file=sys.stderr)
        return 1
    print(f"Taxonomy explorer at http://{HOST}:{args.port}  (Ctrl-C to stop)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
