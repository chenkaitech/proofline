"""A loopback-only review desk. Every session works on a disposable copy."""
import argparse
import json
import secrets
import shutil
import tempfile
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import proofline as app


def serve(source, port=0, launch=True):
    with tempfile.TemporaryDirectory() as tmp:
        store = Path(tmp) / "session.rl"
        shutil.copyfile(source, store)
        token = secrets.token_urlsafe(24)
        build = app.CAT["candidate"]

        def state():
            with app.relate.connect(str(store), read_only=True) as db:
                rows = app.review(db, build)
                for row in rows:
                    row["paths"] = app.impact(db, row["test"])
                    report = app.ROOT / "reports" / f"{row['run']}.json"
                    if report.is_file():
                        meta, _ = app.read_report(report)
                        row["source"] = (report.parent / meta["junit"]).read_text(encoding="utf-8")
            return {"build":build, "sha":app.artifact(build), "checks":rows,
                    "query":app.query("review.cypher"), "impact_query":app.query("impact.cypher")}

        class Review(BaseHTTPRequestHandler):
            def send(self, content, kind):
                payload = content.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", kind + "; charset=utf-8")
                self.send_header("Content-Length", str(len(payload)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(payload)

            def do_GET(self):
                if self.path == "/":
                    page = (app.ROOT / "demo/desk.html").read_text(encoding="utf-8")
                    self.send(page.replace("__TOKEN__", token), "text/html")
                elif self.path == "/state":
                    self.send(json.dumps(state()), "application/json")
                else:
                    self.send_error(404)

            def do_POST(self):
                if self.path != "/import" or self.headers.get("X-Proofline-Session") != token:
                    self.send_error(403)
                    return
                try:
                    app.write_store(store, app.ROOT / "reports/103.json")
                    self.send(json.dumps(state()), "application/json")
                except (ValueError, OSError, app.relate.Error) as exc:
                    self.send_error(409, str(exc))

            def log_message(self, fmt, *args):
                pass

        with HTTPServer(("127.0.0.1", port), Review) as server:
            url = f"http://127.0.0.1:{server.server_port}/"
            print(f"Proofline desk: {url}  |  Ctrl+C to close", flush=True)
            if launch:
                threading.Timer(0.2, webbrowser.open, args=(url,)).start()
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=0)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    serve(app.SAMPLE, args.port, not args.no_browser)
