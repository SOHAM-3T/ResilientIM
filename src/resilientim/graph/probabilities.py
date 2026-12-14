"""Explicit IC edge-probability assignment rules."""
from __future__ import annotations
import random
import networkx as nx

def assign_probabilities(graph: nx.DiGraph, model: str, *, value: float | None = None,
                         weight_attribute: str = "weight", seed: int = 0,
                         minimum: float = 0.0, maximum: float = 1.0) -> None:
    """Assign activation_probability by constant, validated weight, degree, or uniform model."""
    if not graph.is_directed(): raise ValueError("IC probability assignment expects a directed graph")
    if model == "constant" and (value is None or not 0 <= value <= 1):
        raise ValueError("constant model requires value in [0,1]")
    if model == "uniform" and not 0 <= minimum <= maximum <= 1:
        raise ValueError("uniform bounds must satisfy 0 <= minimum <= maximum <= 1")
    if model not in {"constant", "weight", "degree", "uniform"}:
        raise ValueError("model must be constant, weight, degree, or uniform")
    rng = random.Random(seed)
    for u, v, attrs in graph.edges(data=True):
        if model == "constant": p = float(value)
        elif model == "weight":
            if weight_attribute not in attrs: raise ValueError(f"edge {(u,v)} has no {weight_attribute!r} attribute")
            p = float(attrs[weight_attribute])
        elif model == "degree": p = 1.0 / max(graph.in_degree(v), 1)
        else: p = rng.uniform(minimum, maximum)
        if not 0 <= p <= 1: raise ValueError(f"probability for edge {(u,v)} is outside [0,1]")
        attrs["activation_probability"] = p
    graph.graph["probability_model"] = {"name": model, "seed": seed, "weight_attribute": weight_attribute}
