"""Hybrid feasibility-Pareto optimization heuristic."""
from __future__ import annotations
from collections.abc import Callable, Iterable
from resilientim.optimization.greedy import greedy_cover, influence_completion
from resilientim.optimization.pareto import Candidate, pareto_update, select_feasible

def run_hfpo(nodes: Iterable, budget: int, threshold: float,
             welfare_fn: Callable[[set], float], influence_fn: Callable[[set], float],
             *, feasibility: Callable[[set], bool | None] | None = None,
             initializations: Iterable[Iterable] = (), maintain_pareto: bool = True) -> dict:
    """Build welfare-first candidates, complete for influence, maintain a Pareto front.

    This hybrid search is a heuristic. Failure to find a feasible set is not proof
    that none exists; supplied feasibility callback may return None for unresolved.
    """
    nodes = list(nodes); starts = [set()] + [set(s) for s in initializations]
    front: list[Candidate] = []
    for start in starts:
        covered = greedy_cover(nodes, budget, welfare_fn, threshold, initial=start)
        if len(covered) > budget: continue
        completed = influence_completion(nodes, covered, budget, influence_fn)
        welfare_value = float(welfare_fn(completed))
        decision = feasibility(completed) if feasibility else welfare_value >= threshold
        c = Candidate(frozenset(completed), float(influence_fn(completed)), welfare_value,
                      decision, {"budget": budget, "initial_size": len(covered)})
        front = pareto_update(front, c) if maintain_pareto else front + [c]
    return {"frontier": front, "candidates": front, "selected": select_feasible(front, threshold),
            "status": "feasible_candidate_found" if any(c.feasible is True for c in front) else "no_certified_feasible_candidate"}
