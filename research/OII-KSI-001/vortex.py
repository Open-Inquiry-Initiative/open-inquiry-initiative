"""Reproduce the published 2D Taylor–Green decay in its invariant mode."""
import argparse
from hashlib import sha256
import json
from math import cos, exp, isfinite, log2, pi, sin
from pathlib import Path

from registry import load_registry
from run import write_json
from verify import Result, verify

CAPABILITY = "KSI-TAYLOR-GREEN-2D"
GRIDS = (8, 16, 32, 64, 128, 256)
END = 0.05
STEPS = 8000
NU = 1.0
ROOT = Path(__file__).resolve().parent


def compute(viscosity):
    rows = {}
    for n in GRIDS:
        h = 2*pi/n
        rate = viscosity * 8*sin(h/2)**2/h**2
        q = -rate*END/STEPS
        amplitude = 1.0
        for _ in range(STEPS):
            midpoint = amplitude + q*amplitude/2
            amplitude += q*midpoint
        rows[str(n)] = amplitude
    return {"version": 1, "grids": rows}


def verdict(payload):
    if payload.get("version") != 1 or set(payload["grids"]) != {str(n) for n in GRIDS}:
        return Result("FAIL", "Unexpected benchmark version or grids", {})
    metrics = {}
    errors = []
    # On the divergence-free Taylor–Green mode, pressure cancels nonlinear
    # transport and Navier–Stokes reduces to A'=-2*nu*A in the continuum.
    exact = exp(-2*NU*END)
    for n in GRIDS:
        actual = payload["grids"][str(n)]
        if type(actual) not in (float, int) or not isfinite(actual):
            return Result("FAIL", "Nonfinite or invalid amplitude", metrics)
        continuum_error = abs(actual - exact)
        errors.append(continuum_error)
        # Compute the semidiscrete eigenvalue independently via cos(h).
        h = 2*pi/n
        semidiscrete = exp(-4*NU*(1-cos(h))*END/h**2)
        discrete_error = abs(actual - semidiscrete)
        metrics.update({f"{n}_amplitude": actual, f"{n}_continuum_error": continuum_error,
                        f"{n}_semidiscrete_error": discrete_error})
        if discrete_error > 5e-10 or not 0 < continuum_error < 0.008*h*h:
            return Result("FAIL", "Decay inconsistent with the intended viscosity and grid", metrics)
    orders = [log2(a/b) for a, b in zip(errors, errors[1:])]
    metrics["min_spatial_order"] = min(orders)
    metrics["max_spatial_order"] = max(orders)
    metrics["exact_amplitude"] = exact
    if min(orders) < 1.96 or max(orders) > 2.02:
        return Result("FAIL", "Unexpected convergence order", metrics)
    return Result("PASS", "Intended Taylor–Green decay verified", metrics)


def reference(path):
    return {"location": path.name, "sha256": sha256(path.read_bytes()).hexdigest()}


def capability():
    registry = load_registry(ROOT / "registry.json")
    return next(item for item in registry["capabilities"] if item["id"] == CAPABILITY)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("build", "verify"))
    parser.add_argument("artifact", type=Path)
    parser.add_argument("--digest")
    args = parser.parse_args()
    capability()
    if args.mode == "build":
        write_json(args.artifact, compute(NU))
        print(json.dumps(reference(args.artifact)))
        return 0
    if args.digest is None:
        parser.error("--digest is required for verification")
    result = verify(args.artifact.parent, {"location": args.artifact.name, "sha256": args.digest}, verdict)
    print(result.status)
    return {"PASS": 0, "FAIL": 1, "BLOCKED": 2}[result.status]


if __name__ == "__main__":
    raise SystemExit(main())
