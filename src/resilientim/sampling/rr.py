"""Global and community-rooted reverse-reachable sampling."""
from __future__ import annotations
import random
from collections import deque
from collections.abc import Mapping
import networkx as nx
from resilientim.graph.validation import validate_partition

def rr_set(graph: nx.DiGraph, target, *, rng: random.Random | None = None) -> frozenset:
    """Generate one RR set with on-demand live-edge flips during reverse traversal.

    This is distributionally equivalent to sampling the full live-edge graph but
    avoids scanning/copying edges outside the reverse-reachable region.
    """
    if not graph.is_directed():
        raise ValueError("RR sampling expects a directed graph")
    rng = rng or random.Random()
    seen, queue = {target}, deque([target])
    while queue:
        v = queue.popleft()
        for u, data in graph.pred[v].items():
            if "activation_probability" not in data:
                raise ValueError(f"Edge {(u,v)} lacks activation_probability")
            probability = float(data["activation_probability"])
            if not 0 <= probability <= 1:
                raise ValueError(f"Invalid probability on edge {(u,v)}")
            if u not in seen and rng.random() < probability:
                seen.add(u); queue.append(u)
    return frozenset(seen)

def sample_global_rr(graph: nx.DiGraph, count: int, *, seed: int = 0) -> list[frozenset]:
    if count <= 0 or graph.number_of_nodes() == 0: raise ValueError("count and graph size must be positive")
    rng = random.Random(seed); nodes = list(graph.nodes)
    return [rr_set(graph, rng.choice(nodes), rng=rng) for _ in range(count)]

def sample_community_rr(graph: nx.DiGraph, labels: Mapping | None, community, count: int,
                        *, seed: int = 0, validated_labels: bool = False,
                        target_nodes: list | None = None) -> list[frozenset]:
    labels = labels if validated_labels else validate_partition(graph, labels)
    targets = target_nodes if target_nodes is not None else [v for v in graph if labels[v] == community]
    if not targets: raise ValueError(f"Community {community!r} is empty or unknown")
    if count <= 0: raise ValueError("count must be positive")
    rng = random.Random(seed)
    return [rr_set(graph, rng.choice(targets), rng=rng) for _ in range(count)]

def estimate_influence(seeds, rr_sets, n: int) -> float:
    if not rr_sets or n <= 0: raise ValueError("nonempty RR sets and positive n required")
    s = set(seeds)
    return n * sum(bool(s.intersection(r)) for r in rr_sets) / len(rr_sets)

def estimate_coverage(seeds, rr_sets) -> float:
    if not rr_sets: raise ValueError("RR sets must be nonempty")
    s = set(seeds)
    return sum(bool(s.intersection(r)) for r in rr_sets) / len(rr_sets)
