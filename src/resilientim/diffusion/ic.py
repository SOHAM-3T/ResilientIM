"""Independent Cascade diffusion and Monte Carlo estimators."""
from __future__ import annotations
import random
from collections.abc import Mapping, Iterable
import networkx as nx
from resilientim.graph.validation import validate_partition

def _prob(data: Mapping, u, v) -> float:
    if "activation_probability" not in data:
        raise ValueError(f"Edge {(u,v)} lacks activation_probability")
    p = float(data["activation_probability"])
    if not 0 <= p <= 1: raise ValueError(f"Invalid probability on edge {(u,v)}")
    return p

def ic_diffusion(graph: nx.DiGraph, seeds: Iterable, *, seed: int | None = None,
                 rng: random.Random | None = None) -> set:
    """Run one independent-cascade realization; supplying both RNG options is invalid."""
    if not graph.is_directed():
        raise ValueError("IC diffusion expects a directed graph; explicitly bidirect inputs if intended")
    if rng is not None and seed is not None: raise ValueError("pass seed or rng, not both")
    rng = rng or random.Random(seed)
    active, frontier = set(seeds), list(dict.fromkeys(seeds))
    unknown = active - set(graph.nodes)
    if unknown: raise ValueError(f"Unknown seed nodes: {unknown}")
    while frontier:
        newly = []
        for u in frontier:
            for v, data in graph[u].items():
                if v not in active and rng.random() < _prob(data, u, v):
                    active.add(v); newly.append(v)
        frontier = newly
    return active

def monte_carlo(graph: nx.DiGraph, seeds: Iterable, trials: int, *, seed: int = 0,
                communities: Mapping | None = None) -> dict:
    """Estimate expected influence and community coverage using independent trials."""
    if trials <= 0: raise ValueError("trials must be positive")
    seed_list = list(seeds); rng = random.Random(seed)
    labels = (validate_partition(graph, communities) if communities is not None else
              ({v: d["community"] for v, d in graph.nodes(data=True)}
               if graph.number_of_nodes() and all("community" in d for _, d in graph.nodes(data=True)) else {}))
    counts = {c: 0 for c in set(labels.values())}
    total = 0
    total_square = 0
    community_squares = {c: 0.0 for c in counts}
    for _ in range(trials):
        active = ic_diffusion(graph, seed_list, rng=rng)
        spread = len(active); total += spread; total_square += spread**2
        trial_counts = {c: 0 for c in counts}
        for v in active:
            if v in labels:
                counts[labels[v]] += 1; trial_counts[labels[v]] += 1
        for c in counts:
            community_squares[c] += trial_counts[c]**2
    sizes = {c: sum(1 for v in labels if labels[v] == c) for c in counts}
    influence_mean = total / trials
    influence_variance = max(0.0, (total_square - trials*influence_mean**2) / max(trials-1, 1))
    coverage = {c: (counts[c] / trials / sizes[c]) for c in counts}
    coverage_se = {}
    for c in counts:
        mean_count = counts[c]/trials
        variance = max(0.0, (community_squares[c]-trials*mean_count**2)/max(trials-1,1))
        coverage_se[c] = (variance/trials)**.5/sizes[c]
    return {"influence": total / trials,
            "influence_standard_error": (influence_variance/trials)**.5,
            "community_counts": {c: x / trials for c, x in counts.items()},
            "coverage": coverage, "coverage_standard_error": coverage_se,
            "trials": trials, "seed": seed}
