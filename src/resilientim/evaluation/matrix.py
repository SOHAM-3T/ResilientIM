"""Reproducible parameter sweeps, repeated runs, and resource measurements."""
from __future__ import annotations
import csv
import json
import statistics
import tracemalloc
from itertools import product
from pathlib import Path
import yaml
from resilientim.evaluation.runner import run_experiment
from resilientim.graph import (assign_probabilities, graph_from_node_link_data,
                               make_synthetic_graph, validate_partition)

def _load_graph(base: dict, *, nodes: int | None, seed: int, probability_value=None,
                community_count: int | None = None):
    if base.get("graph_json"):
        graph = graph_from_node_link_data(json.loads(Path(base["graph_json"]).read_text(encoding="utf-8")))
    else:
        cfg = dict(base.get("graph", {})); communities = community_count or cfg.get("num_communities", 3)
        sizes = cfg.get("community_sizes")
        if nodes is not None:
            communities = min(communities, nodes)
            q, r = divmod(nodes, communities)
            sizes = [q + int(i < r) for i in range(communities)]
        graph = make_synthetic_graph(communities, cfg.get("nodes_per_community", 20),
            cfg.get("within_community_probability", .12), cfg.get("cross_community_probability", .02),
            seed, community_sizes=sizes)
    probability = base.get("probabilities")
    if probability:
        probability = dict(probability)
        if probability_value is not None and probability.get("model", "constant") != "weight":
            probability["value"] = probability_value
        elif probability_value is not None and probability.get("model") == "weight":
            raise ValueError("edge probability sweeps cannot override a weight-derived probability model")
        assign_probabilities(graph, probability.get("model", "constant"),
            value=probability.get("value"), weight_attribute=probability.get("weight_attribute", "raw_weight"), seed=seed)
    return graph, validate_partition(graph)

def run_matrix(config_path: str | Path, outdir: str | Path) -> dict:
    """Run each named one-factor group or a combined Cartesian sweep from YAML."""
    config = yaml.safe_load(Path(config_path).read_text(encoding="utf-8"))
    base = config.get("base", config)
    groups = config.get("sweep_groups") or [{"name": "combined", "sweeps": config.get("sweeps", {})}]
    repeats = int(config.get("repetitions", 1))
    if repeats <= 0: raise ValueError("repetitions must be positive")
    out = Path(outdir); out.mkdir(parents=True, exist_ok=True); rows = []
    for group in groups:
        name = group.get("name", "sweep")
        sweeps = group.get("sweeps", {})
        def vals(key, default):
            val = sweeps.get(key, [default])
            return val if isinstance(val, list) else [val]
        ks = vals("seed_budgets", base.get("seed_budget", 5))
        taus = vals("thresholds", base.get("welfare", {}).get("threshold", .5))
        rr_values = vals("rr_samples", base.get("sampling", {}).get("rr_samples", 500))
        eta_values = vals("eta_values", base.get("welfare", {}).get("eta", .05))
        probability_values = vals("edge_probabilities", (base.get("probabilities") or {}).get("value"))
        weights_values = vals("community_weights", base.get("welfare", {}).get("weights"))
        sizes = [n for n in vals("network_sizes", None) if n is not None] or [None]
        community_counts = vals("community_counts", base.get("graph", {}).get("num_communities", 3))
        if base.get("graph_json") and (any(n is not None for n in sizes) or len(community_counts)>1):
            raise ValueError("network size/community count sweeps require a synthetic graph configuration")
        settings = product(ks, taus, rr_values, eta_values, probability_values, weights_values, sizes, community_counts)
        for repetition in range(repeats):
            seed = int(base.get("seed", 7)) + repetition
            for k, tau, rr_count, eta, p_value, weight_map, n, community_count in settings:
                # Recreate product iterator per repetition below; this branch is reset after loop.
                graph, labels = _load_graph(base, nodes=n, seed=seed, probability_value=p_value,
                                            community_count=int(community_count))
                if isinstance(weight_map, list):
                    communities = sorted(set(labels.values()), key=repr)
                    if len(weight_map) != len(communities):
                        raise ValueError("community weight vector length must equal community count")
                    actual_weights = dict(zip(communities, weight_map))
                elif isinstance(weight_map, dict):
                    actual_weights = {next((c for c in labels.values() if str(c)==str(key)), key): val
                                      for key, val in weight_map.items()}
                else:
                    actual_weights = None
                tracemalloc.start()
                try:
                    result = run_experiment(graph, labels, k=int(k), tau=float(tau), eta=float(eta),
                        weights=actual_weights, rr_samples=int(rr_count),
                        trials=int(base.get("validation", {}).get("monte_carlo_simulations", 500)),
                        seed=seed, outdir=out / "runs", write_outputs=False,
                        monte_carlo_candidate_pool=base.get("monte_carlo_candidate_pool", 200),
                        welfare_candidate_pool=base.get("welfare_candidate_pool", 200),
                        monte_carlo_greedy_trials=int(base.get("monte_carlo_greedy_trials", 30)),
                        dataset_name=base.get("dataset", "synthetic"),
                        rfeas_initial_samples=int(base.get("sampling", {}).get("initial_rr_samples_per_community", 64)),
                        rfeas_max_samples=int(base.get("sampling", {}).get("max_rr_samples_per_community", 4096)))
                    _, peak = tracemalloc.get_traced_memory()
                finally:
                    tracemalloc.stop()
                for row in result:
                    row.update({"sweep_group": name, "repetition": repetition,
                        "network_size_requested": n, "edge_probability_sweep": p_value,
                        "community_count_sweep": community_count,
                        "peak_traced_memory_bytes": peak, "community_count": len(set(labels.values()))})
                    row["weights_json"] = json.dumps(row.get("weights"), sort_keys=True, default=str)
                    row["community_coverage_validation_json"] = json.dumps(
                        row.get("community_coverage_validation_mc"), sort_keys=True, default=str)
                    row["seeds_json"] = json.dumps(row.get("seeds"), default=str)
                    rows.append(row)
            settings = product(ks, taus, rr_values, eta_values, probability_values, weights_values, sizes, community_counts)
    (out / "matrix.json").write_text(json.dumps(rows, indent=2, default=str), encoding="utf-8")
    scalar_keys = {key for row in rows for key, value in row.items()
                   if isinstance(value, (str, int, float, bool)) or value is None}
    with (out / "matrix.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=sorted(scalar_keys)); writer.writeheader()
        writer.writerows({k: v for k, v in row.items() if k in scalar_keys} for row in rows)
    group_keys = ["dataset", "sweep_group", "algorithm", "k", "tau", "eta", "rr_samples",
                  "edge_probability_sweep", "community_count_sweep", "network_nodes", "network_size_requested"]
    grouped = {}
    for row in rows:
        key = tuple(row.get(k) for k in group_keys)+(json.dumps(row.get("weights"), sort_keys=True, default=str),)
        grouped.setdefault(key, []).append(row)
    summary = []
    for key, group in grouped.items():
        item = dict(zip(group_keys+["weights_signature"], key)); item["repetitions"] = len(group)
        for metric in ("influence_validation_mc", "welfare_validation_mc_plugin", "coverage_imbalance_validation",
                       "algorithm_runtime_seconds", "runtime_seconds_total", "peak_traced_memory_bytes"):
            values = [float(r[metric]) for r in group]
            item[f"{metric}_mean"] = statistics.mean(values)
            item[f"{metric}_sd"] = statistics.stdev(values) if len(values)>1 else 0.0
        summary.append(item)
    (out / "summary.json").write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
    return {"rows": len(rows), "groups": len(summary), "outdir": str(out.resolve())}
