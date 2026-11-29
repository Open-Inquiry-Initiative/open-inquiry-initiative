"""Loopback API and Edge initial-render smoke test; set EDGE_BINARY if needed."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from urllib.request import urlopen

def run():
    edge = os.environ.get("EDGE_BINARY", r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
    with subprocess.Popen([sys.executable, "observatory.py", "--port", "0"],
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True) as server:
        try:
            root = server.stdout.readline().strip()
            assert root.startswith("http://127.0.0.1:")
            with urlopen(root + "/records?at=3&after=1", timeout=5) as response:
                rows = json.load(response)["rows"]
                assert [r["id"] for r in rows] == ["r2", "r3"]
                assert rows[-1]["result"] == "negative"
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
                start = time.perf_counter()
                browser = subprocess.run([edge, "--headless=new", "--disable-gpu", "--no-first-run",
                                          f"--user-data-dir={profile}", "--virtual-time-budget=5000",
                                          "--dump-dom", root], capture_output=True, timeout=25, check=True)
                duration = time.perf_counter() - start
                dom = browser.stdout.decode("utf-8", errors="replace")
                assert '<canvas' in dom and '5 visible records.' in dom, dom[:2000]
                assert 'aria-label="r5 inference Fixture activity' in dom
            return {"api_history": True, "negative_outcome_visible": True,
                    "cluster_dom": True, "advisory_activity_dom": True, "browser_wall_s": duration}
        finally:
            server.terminate()

if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
