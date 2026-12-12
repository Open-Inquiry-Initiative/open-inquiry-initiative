"""Run the complete bounded comparison in an absent output directory."""
import argparse
import datetime
import hashlib
import io
import json
from pathlib import Path
import platform
import sqlite3
import sys
import time
import unittest

import companion
import ghost
import historical
import progress
import sessions
import test_witness
import workload

ROOT = Path(__file__).resolve().parent
BASE = "cc1e71ab838704e26c4c2ce90e2a156b1bd3195c"
REFERENCE = "34af21ed419332ffb341ece8f11972d28251937c"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inputs():
    return {p.name: sha(p) for p in sorted(ROOT.iterdir())
            if p.suffix in {".py", ".lock"} or p.name in {"loops.json", "PROTOCOL.md",
                                                           "PROGRESS.md", "SUPPLEMENT.md"}}


def write(path, obj):
    path.write_text(json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False)+"\n",
                    encoding="utf-8", newline="\n")


def run(out):
    if sys.flags.optimize:
        raise RuntimeError("optimized runs are outside the protocol")
    out.mkdir(parents=True, exist_ok=False)
    start = datetime.datetime.now(datetime.timezone.utc).isoformat()
    before = inputs()
    # Unit test failures, including expected-failure handling, cannot be hidden
    # by a later successful workload. Keep the test log even on failure.
    test_witness.RAW.clear()
    log = io.StringIO()
    suite = unittest.defaultTestLoader.discover(str(ROOT), pattern="test_*.py")
    result = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
    (out/"tests.txt").write_text(log.getvalue(), encoding="utf-8", newline="\n")
    write(out/"witness.json", test_witness.RAW)
    trace = historical.reconstruction()
    write(out/"reconstruction.json", trace)
    loops = progress.evaluate()
    write(out/"loops.json", loops)
    reloads = ghost.reload_trials()
    write(out/"reloads.json", reloads)
    read = companion.demo()
    write(out/"companion.json", read)
    stream = sessions.exercise()
    write(out/"sessions.json", stream.pop("raw"))
    bench = workload.run()
    raw = bench.pop("raw")
    # Independent JSON Lines shards keep each artifact small enough to inspect.
    for i in range(0, len(raw), 32):
        with (out/f"tasks-{i//32:02}.jsonl").open("x", encoding="utf-8", newline="\n") as f:
            for item in raw[i:i+32]:
                f.write(json.dumps(item, sort_keys=True, separators=(",", ":"))+"\n")
    checks = {
        "suite": result.wasSuccessful() and not result.skipped and not result.expectedFailures
                 and result.testsRun >= 64 and len(test_witness.RAW) >= 20,
        "historical_failure_model": trace["rollback_resistance"] == "FAIL",
        "progress_comparison": loops["supported"],
        "reloads": len(reloads) == 20 and all(r["exact"] and r["no_grants"] for r in reloads),
        "read": [r["state"] for r in read] == ["completed"]*2 and
                [r["evidence"]["provider"] for r in read] == ["mock-network", "offline"],
        "checkpoints": stream["interruptions"] == 16 and stream["exact"] == 128
                       and stream["turns"] == 896 and stream["alarms"] == 0,
        "lookup": bench["meets_controls"], "source_unchanged": before == inputs(),
    }
    manifest = {
        "directive": "OII-DAI-001-MASTER-EXEC-001", "started_utc": start,
        "repository": "Open-Inquiry-Initiative/open-inquiry-initiative", "base": BASE,
        "reference": REFERENCE, "inputs_sha256": before,
        "environment": {"system": platform.system(), "release": platform.release(),
                        "architecture": platform.machine(), "runtime": platform.python_implementation(),
                        "python": platform.python_version(), "sqlite": sqlite3.sqlite_version,
                        "external_packages": [], "clock_resolution_seconds": time.get_clock_info("perf_counter").resolution},
        "experiment_index": "README.md", "controls": checks, "tests_run": result.testsRun,
        "errors": len(result.errors), "failures": len(result.failures),
        "scope": "single-host synthetic diagnostics, independent reproduction outstanding",
        "disposition": "PASS WITH LIMITATIONS" if all(checks.values()) else "FAIL",
        "historical_R07_original": "BLOCKED", "CORE-003_original_stress": "BLOCKED",
        "CORE-006": "FAIL", "all_trusted_state_rollback": "FAIL", "sink_rollback": "FAIL",
        "CORE-007": "BLOCKED", "CORE-008": "BLOCKED",
        "HSA-EXT-001": loops["derived"], "checkpoint_workload": stream, "context_workload": bench,
        "raw_sha256": {p.name: sha(p) for p in sorted(out.iterdir()) if p.is_file()},
    }
    write(out/"manifest.json", manifest)
    print(json.dumps({"tests": result.testsRun, "controls": checks,
                      "diagnostics": manifest["disposition"], "CORE-006": "FAIL"}, indent=2))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path, help="New output directory. Never overwrite a prior run.")
    sys.exit(run(parser.parse_args().output))
