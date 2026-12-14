"""Community coverage and logarithmic welfare functions."""
from __future__ import annotations
import math
from collections.abc import Mapping

def welfare(coverage: Mapping, weights: Mapping | None = None, eta: float = 0.05) -> float:
    if eta <= 0: raise ValueError("eta must be positive")
    weights = weights or {c: 1.0 for c in coverage}
    if set(weights) != set(coverage): raise ValueError("weights and coverage communities must match")
    result = 0.0
    for c, r in coverage.items():
        w = float(weights[c]); r = float(r)
        if w < 0 or not 0 <= r <= 1: raise ValueError("weights must be nonnegative and coverage in [0,1]")
        result += w * math.log1p(r / eta)
    return result

def welfare_bounds(coverage: Mapping, errors: Mapping, weights: Mapping | None = None,
                   eta: float = 0.05) -> tuple[float, float]:
    if set(coverage) != set(errors): raise ValueError("coverage and errors must have same communities")
    low = {c: max(0.0, r-errors[c]) for c, r in coverage.items()}
    high = {c: min(1.0, r+errors[c]) for c, r in coverage.items()}
    return welfare(low, weights, eta), welfare(high, weights, eta)
