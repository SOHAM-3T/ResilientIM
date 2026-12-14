"""Live-edge sampling for the IC model."""
from __future__ import annotations
import random
import networkx as nx

def sample_live_edge_graph(graph: nx.DiGraph, *, rng: random.Random | None = None,
                           seed: int | None = None) -> nx.DiGraph:
    if not graph.is_directed():
        raise ValueError("live-edge sampling expects a directed graph")
    if rng is not None and seed is not None: raise ValueError("pass seed or rng, not both")
    rng = rng or random.Random(seed)
    live = nx.DiGraph(); live.add_nodes_from(graph.nodes(data=True))
    for u, v, data in graph.edges(data=True):
        if "activation_probability" not in data: raise ValueError(f"Edge {(u,v)} lacks activation_probability")
        p = float(data["activation_probability"])
        if not 0 <= p <= 1: raise ValueError(f"Invalid probability on edge {(u,v)}")
        if rng.random() < p: live.add_edge(u, v)
    return live
