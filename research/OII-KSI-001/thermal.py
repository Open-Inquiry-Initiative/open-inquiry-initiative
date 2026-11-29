"""Transient heat equation with a fixed continuum reference and explicit Euler."""
import argparse
from dataclasses import asdict
from hashlib import sha256
from math import exp, isfinite, log2, pi, sin
from pathlib import Path

from run import write_json
from verify import Result, verify

ALPHA = 0.2
TIME = 0.1
CASES = ((16, 512), (32, 2048), (64, 8192), (64, 16384))


def evolve(n, steps, alpha):
    state = [0.0, *(sin(pi*i/n) for i in range(1, n)), 0.0]
    ratio = alpha*TIME*n*n/steps
    for _ in range(steps):
        state = [0.0, *(state[i] + ratio*(state[i-1] - 2*state[i] + state[i+1])
                        for i in range(1, n)), 0.0]
    return state


def validate(payload):
    metrics = {}
    errors = []
    for n, steps in CASES:
        key = f"{n}/{steps}"
        values = payload[key]
        if (not isinstance(values, list) or len(values) != n+1
                or not all(type(v) in (int, float) and isfinite(v) for v in values)
                or values[0] != 0 or values[-1] != 0):
            return Result("FAIL", "Invalid thermal grid or boundary", metrics)
        spatial_rate = 4*ALPHA*n*n*sin(pi/(2*n))**2
        semidiscrete = exp(-spatial_rate*TIME)
        continuum = exp(-ALPHA*pi*pi*TIME)
        modal_euler = (1 - spatial_rate*TIME/steps)**steps
        difference = max(abs(values[i] - modal_euler*sin(pi*i/n)) for i in range(n+1))
        temporal_error = max(abs(values[i] - semidiscrete*sin(pi*i/n)) for i in range(n+1))
        spatial_error = abs(semidiscrete - continuum)
        errors.append(spatial_error)
        metrics.update({f"{key}_modal_difference": difference,
                        f"{key}_time_error": temporal_error,
                        f"{key}_space_error": spatial_error,
                        f"{key}_continuum_error": abs(values[n//2] - continuum)})
        if difference > 1e-10 or not 0 < temporal_error < 0.1*spatial_error:
            return Result("FAIL", "Discrete mode or temporal budget exceeded", metrics)
    orders = [log2(coarse/fine) for coarse, fine in zip(errors[:2], errors[1:3])]
    dt_ratio = metrics["64/8192_time_error"] / metrics["64/16384_time_error"]
    metrics["minimum_space_order"] = min(orders)
    metrics["maximum_space_order"] = max(orders)
    metrics["time_refinement_ratio"] = dt_ratio
    if not (1.98 <= min(orders) <= max(orders) <= 2.02 and 1.98 <= dt_ratio <= 2.02):
        return Result("FAIL", "Heat discretization did not refine as expected", metrics)
    return Result("PASS", "Transient heat fixture verified", metrics)


def run(root):
    root.mkdir(parents=True, exist_ok=False)
    results = {}
    for name, alpha in (("thermal-solutions", ALPHA), ("thermal-biased", 1.01*ALPHA)):
        path = root / (name + ".json")
        write_json(path, {f"{n}/{steps}": evolve(n, steps, alpha) for n, steps in CASES})
        reference = {"location": path.name, "sha256": sha256(path.read_bytes()).hexdigest()}
        results[name] = {"reference": reference, **asdict(verify(root, reference, validate))}
    passed = [record["status"] for record in results.values()] == ["PASS", "FAIL"]
    write_json(root / "thermal-results.json", {"version": 1, "alpha": ALPHA, "time": TIME,
                                               "cases": results, "passed": passed})
    return 0 if passed else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    raise SystemExit(run(parser.parse_args().output))
