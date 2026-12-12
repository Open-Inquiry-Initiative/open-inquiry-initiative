"""Local consistency checks only. Always establish a trusted external package digest first."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def check(ok, label):
    if not ok:
        raise ValueError(label)


def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def inventory():
    files = [f for f in ROOT.iterdir() if f.is_file() and f.name != "SHA256SUMS"]
    files.extend((ROOT/"evidence").glob("*"))
    return {f.relative_to(ROOT).as_posix(): digest(f) for f in sorted(files) if f.is_file()}


def verify(out):
    manifest = json.loads((out/"manifest.json").read_text(encoding="utf-8"))
    for base, key in ((ROOT, "inputs_sha256"), (out, "raw_sha256")):
        for name, expected in manifest[key].items():
            check(Path(name).name == name and digest(base/name) == expected, name)
    check(set(manifest["raw_sha256"]) == {p.name for p in out.iterdir()} - {"manifest.json"}, "raw inventory")
    check(manifest["CORE-006"] == "FAIL" and manifest["CORE-007"] == manifest["CORE-008"] == "BLOCKED",
          "gate invariant")
    check(manifest["disposition"] == "PASS WITH LIMITATIONS" and all(manifest["controls"].values()), "diagnostics")
    log = (out/"tests.txt").read_text(encoding="utf-8")
    check(log.count(" ... ok\n") == manifest["tests_run"] >= 64 and log.rstrip().endswith("OK"), "test log")
    read = lambda key: json.loads((out/key).read_text(encoding="utf-8"))
    loops = read("loops.json")
    check(len(loops["raw"]) == 20, "loop cases")
    for engine in ("candidate", "baseline"):
        counts = Counter(("t" if (r[engine] is not None) == r["loop"] else "f") +
                         ("p" if r[engine] is not None else "n") for r in loops["raw"])
        check(all(counts[k] == manifest["HSA-EXT-001"][engine][k] for k in ("tp","tn","fp","fn")), engine)
    trials = read("reloads.json")
    check(len(trials) == 20 and all(r["exact"] and r["no_grants"] for r in trials), "continuity")
    cases = read("witness.json")
    check(len(cases) >= 20 and sum("rollback_resistance" in str(c["observations"])
                                   for c in cases) >= 3, "negative controls")
    check(any(row.get("live_reaccepted") and row.get("fresh_session_resigned_id_reaccepted")
              for c in cases for row in c["observations"]), "witness rollback")
    stream = read("sessions.json")
    check(len(stream) == 128 and sum(r["interrupted"] for r in stream) == 16 and
          all(r["turns"] == 7 and r["alarms"] == 0 and r["exact"] for r in stream), "session recovery")
    rows = [json.loads(line) for p in sorted(out.glob("tasks-*.jsonl"))
            for line in p.read_text(encoding="utf-8").splitlines()]
    check(len(rows) == 256, "workload count")
    for arm in ("unaided", "stateless", "disabled", "persistent"):
        group = [r for r in rows if r["arm"] == arm]
        check(sorted(r["i"] for r in group) == list(range(64)), arm)
        check(all(r["result"]["answer"] == (r["expected"] if arm == "persistent" else None)
                  for r in group), "exact recall")
        if arm != "unaided":
            check(all(r["result"]["classification"] == r["injected"] and
                      r["result"]["switched"] == (r["injected"] != "none") for r in group), "routing")
    print("Consistent synthetic run.", manifest["tests_run"], "tests. CORE-006 FAIL. CORE-007/008 BLOCKED.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("run", nargs="?", type=Path, default=ROOT/"evidence")
    args = parser.parse_args()
    expected = {line.split("  ",1)[1]: line.split("  ",1)[0]
                for line in (ROOT/"SHA256SUMS").read_text(encoding="ascii").splitlines()}
    check(inventory() == expected, "source, reference evidence or inventory changed")
    verify(args.run)
