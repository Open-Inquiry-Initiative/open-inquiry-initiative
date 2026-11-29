"""Reproduce the public FUS Poisson results in a fresh process."""
import argparse
import os
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

import numpy as np
import scipy
from scipy.sparse import diags, eye, kron
from scipy.sparse.linalg import cg, spsolve

from run import write_json

REFERENCE = [
    (0.003218964440078853, 0.021092870453288226),
    (0.0008035776793671179, 0.005293662451760772),
    (0.0002008218096949399, 0.001325605746607117),
    (5.020091590934861e-05, 0.00033144333935175574),
]


def replay():
    rows = []
    for n, (single_reference, multi_reference) in zip((15, 31, 63, 127), REFERENCE):
        h = 1 / (n + 1)
        x = np.arange(1, n + 1) * h
        d = diags([-np.ones(n-1), 2*np.ones(n), -np.ones(n-1)], [-1, 0, 1]) / h**2
        a = (kron(d, eye(n)) + kron(eye(n), d)).tocsr()

        def mode(i, j):
            return np.outer(np.sin(i*np.pi*x), np.sin(j*np.pi*x)).ravel()

        single = mode(1, 1)
        rhs = 2*np.pi**2*single
        v = spsolve(a, rhs)
        error = float(np.max(np.abs(v - single)))
        residual = float(np.linalg.norm(a @ v - rhs) / np.linalg.norm(rhs))
        first, second = mode(1, 2), 0.3*mode(3, 4)
        multi_rhs = np.pi**2*(5*first + 25*second)
        direct = spsolve(a, multi_rhs)
        iterative, info = cg(a, multi_rhs, rtol=1e-10)
        multi_error = float(np.max(np.abs(direct - (first + second))))
        difference = float(np.max(np.abs(direct - iterative)))
        cg_residual = float(np.linalg.norm(a @ iterative - multi_rhs) / np.linalg.norm(multi_rhs))
        rows.append(dict(n=n, single_error=error, single_residual=residual,
                         multi_error=multi_error, cross_solver_difference=difference,
                         cg_status=int(info), cg_residual=cg_residual,
                         passed=abs(error-single_reference) < 1e-10 and residual < 1e-9
                         and abs(multi_error-multi_reference) < 1e-10 and difference < 1e-9
                         and info == 0 and cg_residual <= 1e-10))
        if n == 31:
            local = v.copy()
            local[100] += 1e-3
            nan = v.copy()
            nan[0] = np.nan
            fixtures = (v, v*1.01, local, np.zeros_like(v), nan, v[:-1])
            controls = [
                bool(w.shape == rhs.shape and np.isfinite(w).all()
                     and np.linalg.norm(a @ w - rhs) / np.linalg.norm(rhs) <= 1e-9)
                for w in fixtures
            ]
    passed = all(row["passed"] for row in rows) and controls == [True, False, False, False, False, False]
    return dict(numpy=np.__version__, scipy=scipy.__version__, blas_threads=1, rows=rows,
                continuation_003_controls=dict(zip(
                    ("clean", "scaled", "local", "zero", "nan", "truncated"), controls)), passed=passed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = replay()
    write_json(args.output, result)
    raise SystemExit(0 if result["passed"] else 1)
