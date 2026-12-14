"""Small reproducible experiment runner; stores only observed results."""
from __future__ import annotations
import json
import random
import time
from pathlib import Path
import networkx as nx
from resilientim.diffusion.ic import monte_carlo
from resilientim.graph.validation import validate_partition
from resilientim.objectives.welfare import welfare
from resilientim.optimization.greedy import greedy_maximize, greedy_cover, influence_completion
from resilientim.optimization.hfpo import run_hfpo
from resilientim.resilience.r_feas import assess_candidate
from resilientim.sampling.rr import sample_global_rr, sample_community_rr, estimate_coverage, estimate_influence

def run_experiment(graph: nx.DiGraph, labels: dict, *, k: int, tau: float, eta: float = .05,
                   weights: dict | None = None, rr_samples: int = 1000, trials: int = 500,
                   seed: int = 7, outdir: str | Path = "results",
                   monte_carlo_candidate_pool: int | None = 200,
                   welfare_candidate_pool: int | None = 200,
                   monte_carlo_greedy_trials: int = 30,
                   dataset_name: str | None = None, rfeas_initial_samples: int = 64,
                   rfeas_max_samples: int = 4096, write_outputs: bool = True) -> list[dict]:
    if not graph.is_directed():
        raise ValueError("experiment runner expects directed input; explicitly bidirect undirected data")
    labels = validate_partition(graph, labels)
    communities = sorted(set(labels.values()), key=repr)
    weights = weights or {c: 1/len(communities) for c in communities}
    nodes = list(graph.nodes); start = time.perf_counter()
    sampling_start = time.perf_counter()
    global_rr = sample_global_rr(graph, rr_samples, seed=seed+101)
    community_nodes = {c: [v for v in nodes if labels[v] == c] for c in communities}
    comm_rr = {c: sample_community_rr(graph, labels, c, rr_samples, seed=seed+202+i,
                                      validated_labels=True, target_nodes=community_nodes[c])
               for i, c in enumerate(communities)}
    sampling_runtime = time.perf_counter()-sampling_start
    def inf(s): return estimate_influence(s, global_rr, graph.number_of_nodes())
    def cov(s): return {c: estimate_coverage(s, comm_rr[c]) for c in communities}
    def wel(s): return welfare(cov(s), weights, eta)
    convergence_counts = sorted({min(rr_samples, x) for x in
                                 (max(1, rr_samples//8), max(1, rr_samples//4),
                                  max(1, rr_samples//2), rr_samples)})
    # All selection samples above are construction data; validation uses an unrelated seed.
    candidates: dict[str, set] = {}
    candidate_runtime: dict[str, float] = {}
    timer = time.perf_counter()
    candidates["random"] = set(random.Random(seed).sample(nodes, min(k, len(nodes))))
    candidate_runtime["random"] = time.perf_counter()-timer
    timer = time.perf_counter()
    candidates["degree"] = set(sorted(nodes, key=lambda v: graph.in_degree(v)+graph.out_degree(v), reverse=True)[:k])
    candidate_runtime["degree"] = time.perf_counter()-timer
    timer = time.perf_counter()
    candidates["greedy_global_rr"] = greedy_maximize(nodes, k, inf)
    candidate_runtime["greedy_global_rr"] = time.perf_counter()-timer
    welfare_nodes = nodes
    if welfare_candidate_pool is not None and welfare_candidate_pool < len(nodes):
        welfare_nodes = sorted(nodes, key=lambda v: graph.in_degree(v)+graph.out_degree(v), reverse=True)[:max(k, welfare_candidate_pool)]
    timer = time.perf_counter()
    candidates["greedy_welfare"] = greedy_maximize(welfare_nodes, k, wel)
    candidate_runtime["greedy_welfare"] = time.perf_counter()-timer
    timer = time.perf_counter()
    candidates["feasibility_first"] = influence_completion(welfare_nodes, greedy_cover(welfare_nodes, k, wel, tau), k, inf)
    candidate_runtime["feasibility_first"] = time.perf_counter()-timer
    # Monte Carlo greedy oracle baseline on common independent trial seeds per evaluation.
    cache = {}
    def mc_inf(s):
        key = frozenset(s)
        if key not in cache:
            cache[key] = monte_carlo(graph, key, max(1, min(trials, monte_carlo_greedy_trials)), seed=seed+707)["influence"]
        return cache[key]
    mc_nodes = nodes
    if monte_carlo_candidate_pool is not None and monte_carlo_candidate_pool < len(nodes):
        mc_nodes = sorted(nodes, key=lambda v: graph.in_degree(v)+graph.out_degree(v), reverse=True)[:max(k, monte_carlo_candidate_pool)]
    timer = time.perf_counter()
    candidates["greedy_monte_carlo"] = greedy_maximize(mc_nodes, k, mc_inf)
    candidate_runtime["greedy_monte_carlo"] = time.perf_counter()-timer
    degree_initial = set(sorted(welfare_nodes, key=lambda v: graph.in_degree(v)+graph.out_degree(v), reverse=True)[:1])
    random_initial = set(random.Random(seed+909).sample(welfare_nodes, min(1, len(welfare_nodes))))
    initializations = [degree_initial, random_initial]
    timer = time.perf_counter()
    hfpo = run_hfpo(welfare_nodes, k, tau, wel, inf, initializations=initializations)
    hfpo_no_pareto = run_hfpo(welfare_nodes, k, tau, wel, inf,
                              initializations=initializations, maintain_pareto=False)
    hfpo_runtime = time.perf_counter()-timer
    hfpo_seeds = set(hfpo["selected"].seeds) if hfpo["selected"] else set(
        max(hfpo["frontier"], key=lambda c: c.influence).seeds) if hfpo["frontier"] else set()
    candidates["hfpo"] = hfpo_seeds
    candidate_runtime["hfpo"] = hfpo_runtime
    no_pareto_selected = hfpo_no_pareto["selected"]
    candidates["hfpo_no_pareto"] = set(no_pareto_selected.seeds) if no_pareto_selected else hfpo_seeds
    candidate_runtime["hfpo_no_pareto"] = hfpo_runtime
    hfpo_candidates = list({c.seeds: c for c in hfpo_no_pareto["candidates"]}.values())
    rfeas_family_size = len(hfpo_candidates) + 2  # HFPO pool, fixed-sample ablation, feasibility-first.
    rfeas_delta = .05 / max(1, rfeas_family_size)
    rf_cache = {}; rfeas_pool_start = time.perf_counter()
    for i, candidate in enumerate(hfpo_candidates):
        rf_cache[candidate.seeds] = assess_candidate(graph, candidate.seeds, labels, tau,
            eta=eta, weights=weights, delta=rfeas_delta,
            initial_samples=min(rfeas_initial_samples, max(rfeas_initial_samples, rfeas_max_samples)),
            max_samples=max(rfeas_initial_samples, rfeas_max_samples), seed=seed+5000+i)
    ranking_rr = sample_global_rr(graph, rr_samples, seed=seed+8001)
    certified_candidates = [c for c in hfpo_candidates
        if rf_cache[c.seeds]["decision"] == "CERTIFIED_FEASIBLE"]
    selected_rfeas = max(certified_candidates,
        key=lambda c: estimate_influence(c.seeds, ranking_rr, graph.number_of_nodes()), default=None)
    rfeas_pool_runtime = time.perf_counter()-rfeas_pool_start
    candidates["hfpo_r_feas"] = set(selected_rfeas.seeds) if selected_rfeas else set()
    candidate_runtime["hfpo_r_feas"] = hfpo_runtime
    candidates["hfpo_r_feas_fixed"] = hfpo_seeds
    candidate_runtime["hfpo_r_feas_fixed"] = hfpo_runtime
    records = []
    for index, (name, chosen) in enumerate(candidates.items()):
        validation_start = time.perf_counter()
        validation = monte_carlo(graph, chosen, trials, seed=seed+9001, communities=labels)
        validation_runtime = time.perf_counter()-validation_start
        rfeas_runtime = rfeas_pool_runtime if name == "hfpo_r_feas" else 0.0
        validation_coverage = validation["coverage"]
        values = list(validation_coverage.values())
        mean_coverage = sum(values)/len(values) if values else 0.0
        record = {"algorithm": name, "seeds": sorted(chosen, key=repr), "seed_count": len(chosen),
                  "influence_estimate_rr": inf(chosen), "influence_validation_mc": validation["influence"],
                  "influence_validation_mc_standard_error": validation["influence_standard_error"],
                  "community_coverage_rr": cov(chosen), "community_coverage_validation_mc": validation["coverage"],
                  "community_coverage_validation_mc_standard_error": validation["coverage_standard_error"],
                  "welfare_estimate_rr": wel(chosen), "welfare_validation_mc_plugin": welfare(validation["coverage"], weights, eta),
                  "point_feasible_rr": wel(chosen) >= tau, "seed": seed, "k": k, "tau": tau,
                  "min_community_coverage_validation": min(values, default=0.0),
                  "max_community_coverage_validation": max(values, default=0.0),
                  "coverage_std_validation": (sum((x-mean_coverage)**2 for x in values)/len(values))**.5 if values else 0.0,
                  "coverage_imbalance_validation": max(values, default=0.0)-min(values, default=0.0),
                  "communities_coverage_ge_0_5_validation": sum(x >= .5 for x in values),
                  "point_false_feasibility_validation": bool(wel(chosen) >= tau and welfare(validation_coverage, weights, eta) < tau),
                  "eta": eta, "weights": weights, "rr_samples": rr_samples, "validation_trials": trials,
                  "monte_carlo_greedy_candidate_pool": len(mc_nodes),
                  "welfare_candidate_pool": len(welfare_nodes),
                  "monte_carlo_greedy_trials": max(1, min(trials, monte_carlo_greedy_trials)),
                  "probability_model": graph.graph.get("probability_model"),
                  "dataset": dataset_name or graph.graph.get("dataset", "synthetic"),
                  "dataset_source_metadata": graph.graph.get("source_metadata"),
                  "community_method": graph.graph.get("community_method", "node_attribute_or_supplied_partition"),
                  "rr_convergence": [{"samples": count,
                    "influence": estimate_influence(chosen, global_rr[:count], graph.number_of_nodes()),
                    "welfare": welfare({c: estimate_coverage(chosen, comm_rr[c][:count]) for c in communities}, weights, eta)}
                    for count in convergence_counts],
                  "network_nodes": graph.number_of_nodes(), "network_edges": graph.number_of_edges(),
                  }
        if name == "hfpo_r_feas":
            record["r_feas_candidates"] = [{"seeds": sorted(c.seeds, key=repr), **rf_cache[c.seeds],
                "influence_ranking_estimate_rr": estimate_influence(c.seeds, ranking_rr, graph.number_of_nodes())}
                for c in hfpo_candidates]
            record["r_feas_selection_status"] = "CERTIFIED_FEASIBLE_CANDIDATE_SELECTED" if selected_rfeas else "NO_CERTIFIED_FEASIBLE_CANDIDATE"
            record["r_feas_decision"] = record["r_feas_selection_status"]
            if selected_rfeas is not None:
                record["r_feas"] = rf_cache[selected_rfeas.seeds]
                record["r_feas_samples_per_community"] = rf_cache[selected_rfeas.seeds]["samples_per_community"]
                record["r_feas_confidence_lower"] = rf_cache[selected_rfeas.seeds]["welfare_lower"]
                record["r_feas_confidence_upper"] = rf_cache[selected_rfeas.seeds]["welfare_upper"]
        elif name in {"hfpo_r_feas_fixed", "feasibility_first"}:
            rfeas_start = time.perf_counter()
            max_samples = max(rfeas_initial_samples, rfeas_max_samples)
            rf = assess_candidate(graph, chosen, labels, tau, eta=eta, weights=weights,
                                  delta=rfeas_delta,
                                  initial_samples=(max_samples if name == "hfpo_r_feas_fixed" else min(rfeas_initial_samples, max_samples)),
                                  max_samples=max_samples, seed=seed+5000+index)
            record["r_feas"] = rf
            record["r_feas_decision"] = rf["decision"]
            record["r_feas_samples_per_community"] = rf["samples_per_community"]
            record["r_feas_confidence_lower"] = rf["welfare_lower"]
            record["r_feas_confidence_upper"] = rf["welfare_upper"]
            rfeas_runtime = time.perf_counter()-rfeas_start
        record["candidate_generation_runtime_seconds"] = candidate_runtime.get(name, 0.0)
        record["validation_runtime_seconds"] = validation_runtime
        record["r_feas_runtime_seconds"] = rfeas_runtime
        record["algorithm_runtime_seconds"] = candidate_runtime.get(name, 0.0)+validation_runtime+rfeas_runtime
        record["shared_sampling_runtime_seconds"] = sampling_runtime
        records.append(record)
    experiment_runtime = time.perf_counter()-start
    for record in records:
        record["experiment_runtime_seconds"] = experiment_runtime
        record["runtime_seconds_total"] = experiment_runtime
    if not write_outputs:
        return records
    out = Path(outdir); out.mkdir(parents=True, exist_ok=True)
    json_path = out / "experiment.json"
    json_path.write_text(json.dumps(records, indent=2, default=str), encoding="utf-8")
    # CSV uses stable scalar columns; nested diagnostics remain in JSON.
    import csv
    csv_path = out / "experiment.csv"
    columns = ["algorithm", "seed_count", "influence_estimate_rr", "influence_validation_mc",
               "welfare_estimate_rr", "welfare_validation_mc_plugin", "point_feasible_rr",
               "min_community_coverage_validation", "max_community_coverage_validation",
               "coverage_std_validation", "coverage_imbalance_validation",
               "communities_coverage_ge_0_5_validation", "point_false_feasibility_validation",
               "influence_validation_mc_standard_error", "r_feas_decision",
               "r_feas_samples_per_community", "r_feas_confidence_lower", "r_feas_confidence_upper",
               "seed", "k", "tau", "eta", "rr_samples", "validation_trials",
               "candidate_generation_runtime_seconds", "validation_runtime_seconds",
               "r_feas_runtime_seconds", "algorithm_runtime_seconds",
               "shared_sampling_runtime_seconds", "experiment_runtime_seconds",
               "runtime_seconds", "runtime_seconds_total"]
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns); writer.writeheader()
        writer.writerows({key: row.get(key, "") for key in columns} for row in records)
    return records
