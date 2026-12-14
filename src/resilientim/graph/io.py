"""Dataset edge-list loading and explicit preprocessing."""
from __future__ import annotations
from pathlib import Path
from typing import Any
import gzip
import inspect
import networkx as nx

def load_edge_list(path: str | Path, *, directed: bool, delimiter: str | None = None,
                   comments: str = "#", source_column: int = 0, target_column: int = 1,
                   weight_column: int | None = None,
                   duplicate_policy: str = "last", skip_lines: int = 0) -> nx.DiGraph | nx.Graph:
    """Load text edges; weights are raw_weight, never IC probabilities.

    Repeated edges use explicit ``first``, ``last``, ``max``, or ``mean`` handling.
    """
    if duplicate_policy not in {"first", "last", "max", "mean"}:
        raise ValueError("duplicate_policy must be first, last, max, or mean")
    if skip_lines < 0: raise ValueError("skip_lines cannot be negative")
    graph = nx.DiGraph() if directed else nx.Graph()
    duplicate_counts: dict[tuple[Any, Any, str], int] = {}
    path = Path(path)
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            if line_no <= skip_lines: continue
            line = line.strip()
            if not line or line.startswith(comments):
                continue
            fields = line.split(delimiter)
            needed = max(source_column, target_column, weight_column or 0)
            if len(fields) <= needed:
                raise ValueError(f"Malformed edge list at line {line_no}")
            u, v = fields[source_column], fields[target_column]
            attrs: dict[str, Any] = {}
            if weight_column is not None:
                attrs["raw_weight"] = float(fields[weight_column])
            if not graph.has_edge(u, v):
                graph.add_edge(u, v, **attrs)
                for key in attrs: duplicate_counts[(u, v, key)] = 1
            elif duplicate_policy == "last":
                graph[u][v].update(attrs)
            elif duplicate_policy in {"max", "mean"} and attrs:
                current = graph[u][v]
                for key, value in attrs.items():
                    if key in current and isinstance(value, (int, float)) and isinstance(current[key], (int, float)):
                        if duplicate_policy == "max":
                            current[key] = max(current[key], value)
                        else:
                            marker = (u, v, key); count = duplicate_counts.get(marker, 1)
                            current[key] = (current[key]*count+value)/(count+1)
                            duplicate_counts[marker] = count+1
                    else:
                        current.setdefault(key, value)
    graph.graph.update(source=str(Path(path)), directed=directed, loader="edge_list")
    return graph

def preprocess_graph(graph: nx.Graph, *, directed: bool, remove_self_loops: bool = True,
                     duplicate_policy: str = "first") -> nx.DiGraph | nx.Graph:
    """Copy graph with explicit directedness and duplicate policy (first/max/mean)."""
    if duplicate_policy not in {"first", "last", "max", "mean"}:
        raise ValueError("duplicate_policy must be first, last, max, or mean")
    if graph.is_directed() != directed:
        raise ValueError("Input directedness differs from requested directedness")
    out: nx.DiGraph | nx.Graph = nx.DiGraph() if directed else nx.Graph()
    out.graph.update(graph.graph)
    out.add_nodes_from((n, dict(a)) for n, a in graph.nodes(data=True))
    if graph.is_multigraph():
        grouped: dict[tuple[Any, Any], list[dict[str, Any]]] = {}
        for u, v, _, attrs in graph.edges(keys=True, data=True):
            grouped.setdefault((u, v), []).append(dict(attrs))
        for (u, v), rows in grouped.items():
            if remove_self_loops and u == v: continue
            merged = dict(rows[-1] if duplicate_policy == "last" else rows[0])
            if duplicate_policy == "last":
                out.add_edge(u, v, **merged)
                continue
            for key in set().union(*(row.keys() for row in rows)):
                vals = [row[key] for row in rows if key in row]
                if vals and all(isinstance(x, (int, float)) for x in vals):
                    merged[key] = max(vals) if duplicate_policy == "max" else (sum(vals)/len(vals) if duplicate_policy == "mean" else vals[0])
            out.add_edge(u, v, **merged)
    else:
        for u, v, attrs in graph.edges(data=True):
            if not (remove_self_loops and u == v): out.add_edge(u, v, **dict(attrs))
    return out

def graph_to_node_link_data(graph: nx.Graph) -> dict:
    """Serialize with the NetworkX 3.2/3.3 `link` and newer `edges` APIs."""
    parameter = "edges" if "edges" in inspect.signature(nx.node_link_data).parameters else "link"
    return nx.node_link_data(graph, **{parameter: "links"})

def graph_from_node_link_data(data: dict) -> nx.Graph:
    """Read node-link JSON across supported NetworkX minor versions."""
    parameter = "edges" if "edges" in inspect.signature(nx.node_link_graph).parameters else "link"
    return nx.node_link_graph(data, **{parameter: "links"})
