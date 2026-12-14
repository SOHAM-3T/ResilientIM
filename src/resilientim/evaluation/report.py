"""Generate a reproducibility report from observed experiment records."""
from __future__ import annotations
import json
import statistics
from pathlib import Path

def generate_report(results: str | Path, output: str | Path) -> Path:
    rows = json.loads(Path(results).read_text(encoding="utf-8"))
    if not rows: raise ValueError("results file is empty")
    scenario_keys = ["dataset", "sweep_group", "k", "tau", "eta", "rr_samples",
                     "edge_probability_sweep", "network_nodes", "community_count"]
    scenarios: dict[tuple, list[dict]] = {}
    for row in rows:
        scenarios.setdefault(tuple(row.get(k) for k in scenario_keys), []).append(row)
    datasets = sorted({str(r.get("dataset", "synthetic")) for r in rows})
    lines = ["# ResilientIM Experiment Report", "", "## Data and protocol", "",
        f"Recorded dataset labels: {', '.join(datasets)}.",
        f"Observed algorithm-run rows: {len(rows)} across {len(scenarios)} parameter scenarios.",
        "All influence validation values below are finite Monte Carlo estimates; welfare values are plug-in estimates computed from validation coverage.",
        "No experimental claim is inferred beyond the records supplied to this report.", "",
        "## Results summary", "",
        "| Dataset / group | K | τ | η | RR/community | Algorithm | Runs | Influence mean ± SD | Welfare mean ± SD | Coverage imbalance mean |",
        "|---|---:|---:|---:|---:|---|---:|---:|---:|---:|"]
    for scenario, scenario_rows in sorted(scenarios.items(), key=lambda item: str(item[0])):
      for alg in sorted({r["algorithm"] for r in scenario_rows}):
        group = [r for r in scenario_rows if r["algorithm"] == alg]
        def mean_sd(key):
            xs = [float(r[key]) for r in group if r.get(key) is not None]
            return f"{statistics.mean(xs):.4g} ± {(statistics.stdev(xs) if len(xs)>1 else 0):.3g}" if xs else "n/a"
        imbalance = [float(r["coverage_imbalance_validation"]) for r in group if r.get("coverage_imbalance_validation") is not None]
        ds, sweep, k, tau, eta, rr, probability, n, communities = scenario
        scenario_label = f"{ds} / {sweep} / n={n}, m={communities}"
        lines.append(f"| {scenario_label} | {k} | {tau} | {eta} | {rr} | {alg} | {len(group)} | {mean_sd('influence_validation_mc')} | {mean_sd('welfare_validation_mc_plugin')} | {statistics.mean(imbalance):.4g} |" if imbalance else
                     f"| {scenario_label} | {k} | {tau} | {eta} | {rr} | {alg} | {len(group)} | {mean_sd('influence_validation_mc')} | {mean_sd('welfare_validation_mc_plugin')} | n/a |")
    certs = []
    for row in rows:
        if row.get("r_feas_candidates"):
            certs.extend(c.get("decision") for c in row["r_feas_candidates"])
        elif row.get("r_feas"):
            certs.append(row["r_feas"].get("decision"))
    claims = [r for r in rows if r.get("point_feasible_rr")]
    false_claims = [r for r in claims if r.get("point_false_feasibility_validation")]
    lines += ["", "## Feasibility assessment", "",
        f"R-FEAS outcomes recorded: {len(certs)}; certified feasible: {certs.count('CERTIFIED_FEASIBLE')}; certified infeasible: {certs.count('CERTIFIED_INFEASIBLE')}; unresolved: {sum(str(x).startswith('UNCERTAIN') for x in certs)}.",
        f"Point-feasible estimates: {len(claims)}; below-threshold validation plug-in estimates: {len(false_claims)}; empirical false-feasibility proxy: {(len(false_claims)/len(claims)) if claims else 'n/a'}.",
        "Validation remains sampled; this proxy is not a ground-truth false-feasibility rate.", "",
        "## Reproducibility and limitations", "",
        "Detailed settings, seeds, coverage vectors, RR convergence traces, and R-FEAS histories are in the input JSON. Results are conditional on the recorded graph, community partition, and edge-probability model. HFPO is a heuristic; feasibility certification does not certify influence ranking.",
        "", "The report does not add citations or infer causal explanations. Include source citations and dataset retrieval metadata when reporting real-world datasets.", ""]
    path = Path(output); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
