"""Matched local workflow and hard process-loss evidence collection."""
import argparse
from dataclasses import asdict
import json
from math import cos, exp, pi
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
from time import perf_counter, sleep

from run import write_json
from verify import verify
from vortex import END, GRIDS, NU, ROOT, compute, reference, verdict


def invoke(argv, timeout=10):
    start = perf_counter()
    process = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
    return process, perf_counter() - start


def collect(out, amp, hydra):
    out.mkdir(parents=True, exist_ok=False)
    artifact = out / "vortex.json"
    write_json(artifact, compute(NU))
    ref = reference(artifact)
    scientific = asdict(verify(out, ref, verdict))
    assert scientific["status"] == "PASS", scientific
    biased = out / "biased.json"
    write_json(biased, compute(1.02*NU))
    bias_verdict = asdict(verify(out, reference(biased), verdict))
    assert bias_verdict["status"] == "FAIL", bias_verdict
    # Same biased viscosity is internally consistent when shared by the reference.
    biased_fields = json.loads(biased.read_bytes())["grids"]
    shared_defect = max(
        abs(biased_fields[str(n)] - exp(-4*1.02*NU*(1-cos(2*pi/n))*END/(2*pi/n)**2))
        for n in GRIDS
    )
    assert shared_defect <= 5e-10
    write_json(out / "science.json", {"clean": scientific, "biased": bias_verdict,
                                     "shared_assumption_semidiscrete_error": shared_defect})
    direct = [sys.executable, "-B", str(ROOT / "vortex.py"), "verify"]
    hydra_cli = ["node", str(ROOT / "hydra_ksi.mjs"), str(hydra), sys.executable]
    host_trials = []
    for _ in range(5):
        for label, command in (("direct-cli", direct), ("hydra", hydra_cli)):
            for test, path, digest, expected in (
                ("clean", artifact, ref["sha256"], "PASS"),
                ("shared", biased, reference(biased)["sha256"], "FAIL"),
                ("corrupt", biased, ref["sha256"], "FAIL"),
                ("missing", out / "absent.json", ref["sha256"], "BLOCKED"),
            ):
                argv = command + [str(path)] + (["--digest", digest] if label == "direct-cli" else [digest])
                proc, seconds = invoke(argv)
                if label == "hydra":
                    report = json.loads(proc.stdout)
                    assert proc.returncode == 0 and report["attempts"] == 1, proc.stderr
                    observed = report["verdict"]
                else:
                    observed = proc.stdout.strip()
                    assert proc.returncode == {"PASS": 0, "FAIL": 1, "BLOCKED": 2}[expected], proc.stderr
                    report = {}
                assert observed == expected, (label, test, observed)
                host_trials.append({"lane": label, "case": test, "verdict": observed,
                                    "seconds": seconds, "hydra_record": report})
    workflow = []
    recovery = []
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        for repeat in range(5):
            for fault, expected in (("clean", "pass"), ("shared", "failed"),
                                    ("corrupt", "failed"), ("missing", "dependency")):
                for lane in (("amp", "direct") if repeat % 2 else ("direct", "amp")):
                    target = root / f"{repeat}-{lane}-{fault}"
                    argv = [sys.executable, "-B", str(ROOT / "runtime_ksi.py"),
                            lane, str(amp), str(target), fault]
                    proc, duration = invoke(argv)
                    assert proc.returncode == 0, proc.stderr
                    records = json.loads((target / "evidence.json").read_bytes())
                    assert records[-1]["signal"] == expected, records
                    workflow.append({"lane": lane, "fault": fault, "seconds": duration, "records": records})
        for lane in ("amp", "direct"):
            trial = root / f"{lane}-lost"
            base = [sys.executable, "-B", str(ROOT / "runtime_ksi.py"),
                    lane, str(amp), str(trial), "clean"]
            with subprocess.Popen(base, env={**os.environ, "KSI_PAUSE_BEFORE_VERIFY": "1"},
                                  stdout=subprocess.DEVNULL, stderr=subprocess.PIPE) as child:
                try:
                    deadline = perf_counter() + 10
                    while not (trial / "kill-ready").exists():
                        if child.poll() is not None or perf_counter() > deadline:
                            raise RuntimeError("Worker did not reach interruption point")
                        sleep(0.01)
                    assert (trial / "checkpoint.json").exists()
                    assert not (trial / "evidence.json").exists()
                finally:
                    if child.poll() is None:
                        child.kill()
                    killed = child.wait(timeout=5)
            before = reference(trial / "checkpoint.json")
            proc, elapsed = invoke(base + ["--resume"])
            assert proc.returncode == 0, proc.stderr
            clean = root / f"0-{lane}-clean"
            reconstructed = {}
            for name in ("checkpoint.json", "evidence.json", "vortex.json"):
                path = trial / name
                assert path.read_bytes() == (clean / name).read_bytes(), name
                reconstructed[name] = reference(path)["sha256"]
            recovery.append({"lane": lane, "termination_code": killed, "resume_seconds": elapsed,
                             "human_resume_commands": 1, "checkpoint_before_resume": before,
                             "reconstructed_sha256": reconstructed})
        for lane in ("amp", "direct"):
            target = root / f"{lane}-lost"
            path = target / "checkpoint.json"
            checkpoint = json.loads(path.read_bytes())
            checkpoint["tamper_marker"] = True
            key = "sha256" if lane == "amp" else "digest"
            checkpoint[key] = "0"*64
            write_json(path, checkpoint)
            argv = [sys.executable, "-B", str(ROOT / "runtime_ksi.py"), lane, str(amp),
                    str(target), "clean", "--resume"]
            proc, _ = invoke(argv)
            assert proc.returncode != 0 and "mismatch" in proc.stderr.lower(), proc.stderr
            recovery_item = next(item for item in recovery if item["lane"] == lane)
            recovery_item["checkpoint_corruption_control"] = "rejected"

    write_json(out / "trials.json", {"version": 1, "python": platform.python_version(),
                                    "platform": platform.system(), "host_trials": host_trials,
                                    "matched_workflows": workflow, "hard_process_loss": recovery})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("amp_export", type=Path)
    parser.add_argument("hydra_controller", type=Path)
    args = parser.parse_args()
    collect(args.output.resolve(), args.amp_export.resolve(), args.hydra_controller.resolve())
