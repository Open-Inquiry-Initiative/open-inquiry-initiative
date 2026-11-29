"""Serve a read-only synthetic Observatory. Uses the local ledger API."""
import hashlib
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from ledger import Ledger
from scale import AI, HUMAN, KEY, event

def run(port=8784, database=":memory:"):
    ledger = Ledger(database, KEY)
    ledger.verify()
    source = b"No improvement observed in synthetic fixture"
    source_digest = hashlib.sha256(source).hexdigest()
    ledger.append(HUMAN, [
        event(1, text="Increasing the batch size improves throughput"),
        event(2, kind="experiment", text="Compare two batch sizes", deps=["r1"]),
        event(3, kind="outcome", text="No improvement observed", deps=["r2"],
              result="negative", source_sha256=source_digest, **{"class": "evidence"}),
        event(4, text="Caching may affect the comparison", uncertainty=0.75),
    ], sources={source_digest: source})
    ledger.append(AI, [event(5, kind="association", deps=["r3", "r4"],
                             text="Fixture activity: proposed relationship",
                             uncertainty=0.8, **{"class": "inference"})])

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            request = urlsplit(self.path)
            if request.path == "/":
                data = Path(__file__).with_name("observatory.html").read_bytes()
                mime = "text/html; charset=utf-8"
            elif request.path == "/records":
                try:
                    args = parse_qs(request.query)
                    head = ledger.head()[0]
                    as_of = min(head, max(0, int(args.get("at", [head])[0])))
                    after = max(0, int(args.get("after", [0])[0]))
                except ValueError:
                    self.send_error(400)
                    return
                data = json.dumps(dict(head=head, at=as_of, rows=ledger.page(None, as_of, after))).encode()
                mime = "application/json"
            else:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

    try:
        with HTTPServer(("127.0.0.1", port), Handler) as server:
            print(f"http://127.0.0.1:{server.server_port}", flush=True)
            server.serve_forever()
    finally:
        ledger.db.close()

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8784)
    parser.add_argument("--fixture-db", default=":memory:")
    args = parser.parse_args()
    run(args.port, args.fixture_db)

