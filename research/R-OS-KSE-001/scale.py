import json
import platform
import tempfile
from pathlib import Path
from time import perf_counter

from ledger import Ledger

KEY = b"synthetic-only-key-material-00000"
HUMAN = ("fixture-reviewer", "human")
AI = ("hydra-fixture", "ai")

def event(index, **fields):
    return dict(id=f"r{index}", kind="hypothesis", scope="shared", consent="share",
                license="CC0-1.0", text=f"Synthetic research record {index}",
                deps=[], uncertainty=0.4, **{"class": "speculation"}) | fields

def scale():
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder, "scale.sqlite")
        ledger = Ledger(path, KEY)
        previous = 0
        rows = []
        for size in (1000, 10000, 100000, 1000000):
            start = perf_counter()
            for offset in range(previous, size, 1000):
                ledger.append(HUMAN, (event(i, deps=[f"r{i-1}"] if i else [])
                                      for i in range(offset, min(size, offset + 1000))))
            ingest = perf_counter() - start
            start = perf_counter()
            checkpoint = ledger.verify()
            verify = perf_counter() - start
            assert checkpoint[0] == size
            start = perf_counter()
            page = ledger.page(None, size, max(0, size - 200))
            payload = json.dumps(page).encode()
            query = perf_counter() - start
            assert len(page) == 200 and page[-1]["seq"] == size
            rows.append(dict(records=size, added=size-previous, ingest_s=ingest,
                             verify_s=verify, page_and_json_s=query,
                             payload_bytes=len(payload), checkpoint=checkpoint))
            previous = size
        ledger.db.close()
    return {"python": platform.python_version(), "platform": platform.platform(), "rows": rows}

if __name__ == "__main__":
    print(json.dumps(scale(), indent=2))
