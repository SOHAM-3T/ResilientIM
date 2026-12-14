"""Sequential Hoeffding bounds for community welfare feasibility."""
from __future__ import annotations
import math
import random
from collections.abc import Mapping
from resilientim.sampling.rr import rr_set
from resilientim.objectives.welfare import welfare

def sample_count_bound(total_weight: float, eta: float, welfare_error: float,
                       communities: int, delta: float) -> int:
    """Sufficient equal-community sample count from the stated union-bound expression."""
    if total_weight < 0 or eta <= 0 or welfare_error <= 0 or communities <= 0 or not 0 < delta < 1:
        raise ValueError("invalid sample bound parameters")
    return math.ceil((total_weight**2 / (2*eta**2*welfare_error**2))*math.log(2*communities/delta))

def classify(coverage: Mapping, errors: Mapping, weights: Mapping, eta: float,
             threshold: float) -> tuple[str, float, float]:
    if set(coverage) != set(errors): raise ValueError("coverage and errors differ")
    lower = welfare({c: max(0, coverage[c]-errors[c]) for c in coverage}, weights, eta)
    upper = welfare({c: min(1, coverage[c]+errors[c]) for c in coverage}, weights, eta)
    status = "CERTIFIED_FEASIBLE" if lower >= threshold else (
        "CERTIFIED_INFEASIBLE" if upper < threshold else "UNCERTAIN")
    return status, lower, upper

def assess_candidate(graph, seeds, labels: Mapping, threshold: float, *, eta: float = 0.05,
                     weights: Mapping | None = None, delta: float = 0.05,
                     initial_samples: int = 64, max_samples: int = 8192,
                     refinement_factor: float = 2.0, seed: int = 0) -> dict:
    """Adaptively extend cumulative RR samples with summable stage error allocation.

    A fresh random stream is created for this fixed candidate. To cover adaptive
    candidate selection, call with independent validation data and divide its delta
    across the predeclared validation family/candidate count.
    """
    if not (0 < delta < 1) or initial_samples <= 0 or max_samples < initial_samples or refinement_factor <= 1:
        raise ValueError("invalid confidence or sample budget configuration")
    communities = sorted(set(labels.values()), key=repr)
    if not communities: raise ValueError("labels must define nonempty communities")
    weights = weights or {c: 1/len(communities) for c in communities}
    if set(weights) != set(communities): raise ValueError("weights must cover all communities")
    members = {c: [v for v in graph if labels[v] == c] for c in communities}
    if any(not x for x in members.values()): raise ValueError("empty communities are not supported")
    rng = random.Random(seed); samples = {c: [] for c in communities}; n = min(initial_samples, max_samples)
    stage = 0; history = []
    while True:
        stage += 1
        for c in communities:
            for _ in range(n-len(samples[c])):
                samples[c].append(rr_set(graph, rng.choice(members[c]), rng=rng))
        # Allocate delta over stages and communities. Sum_t 6/(pi^2 t^2) = 1.
        delta_stage = delta * 6 / (math.pi**2 * stage**2)
        delta_each = delta_stage / len(communities)
        coverage = {c: sum(bool(set(seeds) & r) for r in samples[c])/n for c in communities}
        eps = math.sqrt(math.log(2/delta_each)/(2*n))
        errors = {c: eps for c in communities}
        decision, low, high = classify(coverage, errors, weights, eta, threshold)
        history.append({"samples_per_community": n, "delta_stage": delta_stage,
                        "welfare_lower": low, "welfare_upper": high, "decision": decision})
        if decision != "UNCERTAIN" or n >= max_samples: break
        n = min(max_samples, max(n+1, math.ceil(n*refinement_factor)))
    return {"decision": decision if decision != "UNCERTAIN" else "UNCERTAIN_INSUFFICIENT_EVIDENCE",
            "coverage_estimate": coverage, "welfare_estimate": welfare(coverage, weights, eta),
            "welfare_lower": low, "welfare_upper": high, "samples_per_community": n,
            "delta": delta, "history": history, "seed": seed}
