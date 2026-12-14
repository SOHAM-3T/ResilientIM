"""Graph and community partition validation."""
from __future__ import annotations
from collections.abc import Mapping, Sequence
from typing import Any
import networkx as nx

def validate_graph(graph: nx.Graph, *, require_directed: bool = True) -> None:
    if graph.is_multigraph():
        raise TypeError("MultiGraph inputs must be explicitly simplified before use")
    if require_directed and not graph.is_directed():
        raise ValueError("Expected a directed graph; pass an explicit conversion option")
    for u, v, data in graph.edges(data=True):
        if "activation_probability" in data:
            p = data["activation_probability"]
            if not isinstance(p, (float, int)) or not 0 <= p <= 1:
                raise ValueError(f"Invalid activation_probability on edge {(u, v)}")

def validate_partition(graph: nx.Graph, communities: Mapping[Any, Any] | Sequence[Sequence[Any]] | None = None) -> dict[Any, Any]:
    """Return node-to-community labels; require a complete, disjoint partition."""
    if communities is None:
        labels = {node: data.get("community") for node, data in graph.nodes(data=True)}
        if any(label is None for label in labels.values()):
            raise ValueError("Every node needs a community label or an explicit partition")
        return labels
    if isinstance(communities, Mapping):
        labels = dict(communities)
    else:
        labels = {}
        for cid, members in enumerate(communities):
            for node in members:
                if node in labels:
                    raise ValueError(f"Node {node!r} appears in multiple communities")
                labels[node] = cid
    if set(labels) != set(graph.nodes):
        raise ValueError(f"Partition must cover graph exactly (missing={set(graph.nodes)-set(labels)}, extra={set(labels)-set(graph.nodes)})")
    if not labels:
        raise ValueError("Community partition cannot be empty")
    return labels

def assign_communities(graph: nx.DiGraph, method: str = "louvain", *, seed: int = 0,
                       resolution: float = 1.0) -> dict[Any, int]:
    """Louvain uses an undirected projection for partitioning; graph stays directed."""
    if method == "louvain":
        if resolution <= 0:
            raise ValueError("Louvain resolution must be positive")
        projection = nx.Graph()
        projection.add_nodes_from(graph.nodes)
        projection.add_edges_from((u, v) for u, v in graph.edges if u != v)
        return validate_partition(graph, list(nx.community.louvain_communities(
            projection, seed=seed, resolution=resolution)))
    if method == "weak_components":
        return validate_partition(graph, list(nx.weakly_connected_components(graph)))
    raise ValueError("method must be 'louvain' or 'weak_components'")
