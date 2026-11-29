"""Run the bounded qualification fixture and preserve its evidence."""
from dataclasses import asdict
from hashlib import sha256
import json
from math import pi, sin
from pathlib import Path
import platform
import tempfile
from time import perf_counter

from poisson import GRIDS, REPORTED, residual, solve, stencil_errors, validate
from verify import verify


def write_json(path, value):
    path.write_bytes((json.dumps(value, indent=2, allow_nan=False) + "\n").encode())


def run(root):
    start = perf_counter()
    artifact = root / "poisson-solutions.json"
    clean = {str(n): solve(n) for n in GRIDS}
    write_json(artifact, clean)
    reference = {"location": artifact.name, "sha256": sha256(artifact.read_bytes()).hexdigest()}
    outcomes = {"clean": asdict(verify(root, reference, validate))}
    with tempfile.TemporaryDirectory() as temporary:
        scratch = Path(temporary)
        trial = scratch / artifact.name
        wrong = dict(clean)
        wrong["16"] = clean["16"].copy()
        wrong["16"][8] += 0.01
        correlated = {str(n): solve(n, scale=1.01) for n in GRIDS}
        for name, document in (("incorrect_solution", wrong), ("correlated_forcing", correlated)):
            write_json(trial, document)
            updated = dict(reference, sha256=sha256(trial.read_bytes()).hexdigest())
            outcomes[name] = asdict(verify(scratch, updated, validate))
        outcomes["corrupted_evidence"] = asdict(verify(scratch, reference, validate))
        outcomes["missing_evidence"] = asdict(verify(scratch, dict(reference, location="absent"), validate))

    def missing_dependency(_):
        raise ModuleNotFoundError("synthetic missing numerical dependency")

    def interrupted(_):
        raise KeyboardInterrupt

    outcomes["missing_dependency"] = asdict(verify(root, reference, missing_dependency))
    outcomes["interrupted_validator"] = asdict(verify(root, reference, interrupted))
    errors = stencil_errors()
    replay_delta = max(abs(a - b) for a, b in zip(errors, REPORTED))
    shared_residual = max(residual(n, correlated[str(n)], 1.01) for n in GRIDS)
    # Second discretized solver and residual share the intentionally wrong forcing.
    shared_modal = max(
        abs(correlated[str(n)][i] - 1.01 * pi**2 * sin(pi*i/n)
            / (4*n**2*sin(pi/(2*n))**2))
        for n in GRIDS for i in range(n+1)
    )
    expected = ["PASS", "FAIL", "FAIL", "FAIL", "BLOCKED", "BLOCKED", "BLOCKED"]
    passed = ([item["status"] for item in outcomes.values()] == expected
              and replay_delta < 1e-9 and shared_residual < 1e-8 and shared_modal < 1e-11)
    write_json(root / "benchmark.json", {
        "version": 1, "python": platform.python_version(), "platform": platform.system(),
        "elapsed_seconds": perf_counter() - start, "cycle_001_stencil_errors": errors,
        "stencil_max_difference_from_report": replay_delta,
        "shared_wrong_forcing_residual_inf": shared_residual,
        "shared_wrong_forcing_solver_difference_inf": shared_modal,
        "evidence": reference, "controls": outcomes, "passed": passed,
    })
    return 0 if passed else 1


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    raise SystemExit(run(args.output))
