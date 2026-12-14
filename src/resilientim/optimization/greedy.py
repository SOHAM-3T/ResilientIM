"""Greedy welfare, cover, and conditional influence completion heuristics."""
from __future__ import annotations
from collections.abc import Callable, Iterable

def greedy_maximize(nodes: Iterable, budget: int, objective: Callable[[set], float], *, initial=()) -> set:
    chosen = set(initial)
    if budget < len(chosen): raise ValueError("initial set exceeds budget")
    for _ in range(budget-len(chosen)):
        candidates = [v for v in nodes if v not in chosen]
        if not candidates: break
        best = max(candidates, key=lambda v: objective(chosen | {v}) - objective(chosen))
        chosen.add(best)
    return chosen

def greedy_cover(nodes: Iterable, budget: int, objective: Callable[[set], float], threshold: float,
                 *, initial=()) -> set:
    """Return a greedy welfare cover candidate; failure is not an infeasibility proof."""
    chosen: set = set(initial)
    if len(chosen) > budget: raise ValueError("initial set exceeds budget")
    while len(chosen) < budget and objective(chosen) < threshold:
        candidates = [v for v in nodes if v not in chosen]
        if not candidates: break
        chosen.add(max(candidates, key=lambda v: objective(chosen | {v})-objective(chosen)))
    return chosen

def influence_completion(nodes: Iterable, initial: Iterable, budget: int,
                         influence: Callable[[set], float]) -> set:
    """Greedily complete a feasible start; guarantee concerns additional gain only."""
    return greedy_maximize(nodes, budget, influence, initial=initial)
