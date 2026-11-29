"""Unit interval Dirichlet Poisson problem, -u'' = pi² sin(pi x), u(0)=u(1)=0."""
from math import isfinite, log2, pi, sin
from verify import Result

GRIDS = (16, 32, 64, 128)
REPORTED = (0.03166796754333845, 0.007924625748440661,
            0.0019816338616998053, 0.0004954383084019298)


def solve(n, scale=1.0):
    # Tridiagonal elimination after multiplying by h².
    diagonal = [2.0] * (n - 1)
    rhs = [scale * pi**2 * sin(pi * i / n) / n**2 for i in range(1, n)]
    for i in range(1, n - 1):
        diagonal[i] -= 1 / diagonal[i - 1]
        rhs[i] += rhs[i - 1] / diagonal[i - 1]
    rhs[-1] /= diagonal[-1]
    for i in reversed(range(n - 2)):
        rhs[i] = (rhs[i] + rhs[i + 1]) / diagonal[i]
    return [0.0, *rhs, 0.0]


def residual(n, values, scale=1.0):
    return max(abs(n**2 * (2 * values[i] - values[i-1] - values[i+1])
                   - scale * pi**2 * sin(pi * i / n)) for i in range(1, n))


def stencil_errors():
    return [residual(n, [sin(pi * i / n) for i in range(n + 1)]) for n in GRIDS]


def validate(document):
    if set(document) != {str(n) for n in GRIDS}:
        return Result("FAIL", "Unexpected Poisson grids", {})
    errors = []
    metrics = {}
    for n in GRIDS:
        values = document[str(n)]
        if (not isinstance(values, list) or len(values) != n + 1
                or not all(type(x) in (int, float) and isfinite(x) for x in values)
                or max(abs(values[0]), abs(values[-1])) > 1e-12):
            return Result("FAIL", "Invalid grid, values or Dirichlet boundary", metrics)
        discrete_gain = pi**2 / (4 * n**2 * sin(pi / (2 * n))**2)
        truth = [sin(pi * i / n) for i in range(n + 1)]
        error = max(abs(v - u) for v, u in zip(values, truth))
        disagreement = max(abs(v - discrete_gain * u) for v, u in zip(values, truth))
        defect = residual(n, values)
        metrics.update({f"{n}_error_inf": error, f"{n}_modal_difference_inf": disagreement,
                        f"{n}_residual_inf": defect})
        if disagreement > 1e-11 or defect > 1e-8 or not 0 < error < 1 / n**2:
            return Result("FAIL", "Poisson residual, modal reference or analytical error exceeded", metrics)
        errors.append(error)
    for n, coarse, fine in zip(GRIDS[1:], errors, errors[1:]):
        metrics[f"{n}_order"] = log2(coarse / fine)
        if not 1.98 <= metrics[f"{n}_order"] <= 2.02:
            return Result("FAIL", "Convergence order outside tolerance", metrics)
    return Result("PASS", "Poisson case verified", metrics)
