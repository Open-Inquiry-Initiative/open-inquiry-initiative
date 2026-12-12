"""Historical source gate plus an explicitly separate synthetic trace reconstruction."""
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
from contextlib import closing

# Published R06 source and R07 harness in the R07 report, unchanged bytes only.
REQUIRED = {
    "baseline.py": "d45aa9d95e6c31344b5c5ef709327e46e3d77499805b12eca9630ed25d7dece1",
    "test_r07.py": "8e5c216c5adc1193cc2b793aa87a7045ab7f29d7bb2b801f3f15c7fd62470f48",
}


def verify_sources(folder):
    checks = {}
    for name, wanted in REQUIRED.items():
        src = Path(folder) / name
        digest = hashlib.sha256(src.read_bytes()).hexdigest() if src.is_file() else None
        checks[name] = {"expected": wanted, "observed": digest, "match": wanted == digest}
    return checks


def reproduce(folder):
    """Only run explicitly supplied, pinned sources in a fresh disposable directory."""
    checks = verify_sources(folder)
    if not all(x["match"] for x in checks.values()):
        return {"original": "BLOCKED", "checks": checks}
    with TemporaryDirectory() as tmp:
        for name, wanted in REQUIRED.items():
            data = (Path(folder) / name).read_bytes()
            if hashlib.sha256(data).hexdigest() != wanted:
                raise ValueError("source changed during copy")
            (Path(tmp) / name).write_bytes(data)
        result = subprocess.run([sys.executable, "-E", "-s", "-B", "test_r07.py"],
                                cwd=tmp, capture_output=True, text=True, timeout=90)
        return {"checks": checks, "returncode": result.returncode, "stdout": result.stdout,
                "stderr": result.stderr, "review": "inspect both negative controls manually"}


def reconstruction():
    """Model published R07 sequence semantics only. No R06 code or service transport."""
    def read(db):
        # Fixed previously authorized synthetic read with sequence 1 in epoch 1.
        with db:
            return db.execute("update ledger set last=1 where epoch=1 and last<1").rowcount == 1

    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "sequence.db"
        with closing(sqlite3.connect(path)) as db:
            with db:
                db.execute("create table ledger(epoch integer, last integer)")
                db.execute("insert into ledger values (1,0)")
            snapshot = path.read_bytes()
            accepted = {"first": read(db), "immediate": read(db)}
        with closing(sqlite3.connect(path)) as db:
            accepted["reopened"] = read(db)
        path.write_bytes(snapshot)
        with closing(sqlite3.connect(path)) as db:
            accepted["same_epoch_restore"] = read(db)
            with db:
                db.execute("update ledger set last=0")
            accepted["sequence_reset"] = read(db)
        return {"accepted": accepted, "rollback_resistance":
                "FAIL" if accepted["same_epoch_restore"] or accepted["sequence_reset"] else "NOT EXECUTED",
                "scope": "reconstructed trace only, database reopen, no original source"}


if __name__ == "__main__":
    if len(sys.argv) == 2:
        result = reproduce(sys.argv[1])
        print(json.dumps(result, indent=2))
        sys.exit(result.get("returncode", 2))
    print(json.dumps(reconstruction(), indent=2))
