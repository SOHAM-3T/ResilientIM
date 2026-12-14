"""Pareto candidate records and non-dominated set maintenance."""
from __future__ import annotations
from dataclasses import dataclass, field

@dataclass
class Candidate:
    seeds: frozenset
    influence: float
    welfare: float
    feasible: bool | None = None
    sampling: dict = field(default_factory=dict)
    estimate_uncertainty: bool = False

def dominates(a: Candidate, b: Candidate) -> bool:
    return (a.influence >= b.influence and a.welfare >= b.welfare and
            (a.influence > b.influence or a.welfare > b.welfare))

def pareto_update(frontier: list[Candidate], candidate: Candidate) -> list[Candidate]:
    duplicate = next((c for c in frontier if c.seeds == candidate.seeds), None)
    if duplicate is not None:
        # Same solution reached through another path; keep incumbent estimates, but
        # preserve any stronger feasibility evidence and record the repeated path.
        if candidate.feasible is True or duplicate.feasible is None:
            duplicate.feasible = candidate.feasible
        duplicate.sampling["duplicate_paths"] = duplicate.sampling.get("duplicate_paths", 1) + 1
        duplicate.estimate_uncertainty = duplicate.estimate_uncertainty or candidate.estimate_uncertainty
        return frontier
    if not candidate.estimate_uncertainty and any(
        dominates(c, candidate) and not c.estimate_uncertainty for c in frontier
    ):
        return frontier
    retained = [c for c in frontier if c.estimate_uncertainty or not dominates(candidate, c)]
    return retained + [candidate]

def select_feasible(frontier: list[Candidate], threshold: float) -> Candidate | None:
    feasible = [c for c in frontier if c.feasible is True and c.welfare >= threshold]
    return max(feasible, key=lambda c: c.influence, default=None)
