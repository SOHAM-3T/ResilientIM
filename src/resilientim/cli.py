"""CLI for data acquisition, preprocessing, experiments, and evaluation."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import networkx as nx
import yaml
from resilientim.graph import (assign_communities, assign_probabilities, download_dataset,
                               extract_zip_member, load_edge_list, make_synthetic_graph, preprocess_graph,
                               validate_partition, graph_to_node_link_data, graph_from_node_link_data)
from resilientim.evaluation.runner import run_experiment
from resilientim.evaluation.matrix import run_matrix
from resilientim.evaluation.report import generate_report
from resilientim.visualization.plots import generate_all_plots, plot_results

def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="resilientim")
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run", help="run all configured baselines on a synthetic network")
    run.add_argument("--config", default="configs/default.yaml"); run.add_argument("--out", default="results/tables")
    experiment = sub.add_parser("experiment", help="alias for run")
    experiment.add_argument("--config", default="configs/default.yaml"); experiment.add_argument("--out", default="results/tables")
    matrix = sub.add_parser("matrix", help="run configured sweeps and repeated experiments")
    matrix.add_argument("--config", required=True); matrix.add_argument("--out", default="results/matrix")
    download = sub.add_parser("download", help="download a dataset URL and record provenance")
    download.add_argument("--url", required=True); download.add_argument("--out", required=True); download.add_argument("--sha256")
    extract = sub.add_parser("extract", help="extract a named file from a ZIP archive with provenance")
    extract.add_argument("--archive", required=True); extract.add_argument("--member", required=True); extract.add_argument("--out", required=True)
    prep = sub.add_parser("preprocess", help="load and normalize an explicit edge-list dataset")
    prep.add_argument("--input", required=True); prep.add_argument("--out", required=True)
    direction = prep.add_mutually_exclusive_group(required=True)
    direction.add_argument("--directed", dest="directed", action="store_true")
    direction.add_argument("--undirected", dest="directed", action="store_false")
    prep.add_argument("--delimiter"); prep.add_argument("--weight-column", type=int)
    prep.add_argument("--skip-lines", type=int, default=0, help="explicit physical header lines to skip")
    prep.add_argument("--duplicate-policy", choices=["first", "last", "max", "mean"], default="last")
    prep.add_argument("--community-method", choices=["louvain", "weak_components"], default="louvain")
    prep.add_argument("--seed", type=int, default=7)
    prep.add_argument("--community-resolution", type=float, default=1.0,
                      help="Louvain resolution; lower values produce coarser partitions")
    prep.add_argument("--probability-model", choices=["constant", "weight", "degree", "uniform"])
    prep.add_argument("--probability-value", type=float)
    prep.add_argument("--weight-attribute", default="raw_weight")
    prep.add_argument("--bidirect-undirected", action="store_true",
                      help="explicitly make both directed arcs from every undirected edge")
    evaluate = sub.add_parser("evaluate", help="summarize recorded experiment results")
    evaluate.add_argument("--results", default="results/tables/experiment.json"); evaluate.add_argument("--out")
    plot = sub.add_parser("visualize", help="plot an experiment JSON file")
    plot.add_argument("--results", default="results/tables/experiment.json"); plot.add_argument("--out", default="results/figures/influence.png")
    plots = sub.add_parser("visualize-all", help="generate the complete plot suite from matrix JSON")
    plots.add_argument("--results", default="results/matrix/matrix.json"); plots.add_argument("--out", default="results/figures")
    report = sub.add_parser("report", help="write a research summary from recorded results")
    report.add_argument("--results", default="results/matrix/matrix.json"); report.add_argument("--out", default="results/reports/experiment_report.md")
    return parser

def main(argv=None) -> int:
    args = _parser().parse_args(argv)
    if args.command == "download":
        print(json.dumps(download_dataset(args.url, args.out, sha256=args.sha256), indent=2)); return 0
    if args.command == "extract":
        print(json.dumps(extract_zip_member(args.archive, args.member, args.out), indent=2)); return 0
    if args.command == "matrix":
        print(json.dumps(run_matrix(args.config, args.out), indent=2)); return 0
    if args.command == "preprocess":
        loaded = load_edge_list(args.input, directed=args.directed, delimiter=args.delimiter,
                                weight_column=args.weight_column, duplicate_policy=args.duplicate_policy,
                                skip_lines=args.skip_lines)
        graph = preprocess_graph(loaded, directed=args.directed, duplicate_policy=args.duplicate_policy)
        if args.bidirect_undirected:
            if args.directed: raise ValueError("--bidirect-undirected requires --undirected input")
            reciprocal = nx.DiGraph(); reciprocal.add_nodes_from(graph.nodes(data=True))
            for u, v, attrs in graph.edges(data=True):
                reciprocal.add_edge(u, v, **dict(attrs)); reciprocal.add_edge(v, u, **dict(attrs))
            reciprocal.graph.update(graph.graph, input_directed=False, conversion="bidirected")
            graph = reciprocal
        labels = assign_communities(graph, args.community_method, seed=args.seed,
                                    resolution=args.community_resolution) if args.community_method else {}
        for node, community in labels.items(): graph.nodes[node]["community"] = community
        if args.probability_model:
            assign_probabilities(graph, args.probability_model, value=args.probability_value,
                                 weight_attribute=args.weight_attribute, seed=args.seed)
        graph.graph.update(community_method=args.community_method, community_resolution=args.community_resolution,
                           preprocessing_seed=args.seed, skipped_header_lines=args.skip_lines,
                           source_path=str(Path(args.input)))
        metadata_path = Path(args.input).with_suffix(Path(args.input).suffix + ".metadata.json")
        if metadata_path.exists():
            graph.graph["source_metadata"] = json.loads(metadata_path.read_text(encoding="utf-8"))
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(json.dumps(graph_to_node_link_data(graph), indent=2, default=str), encoding="utf-8")
        print(json.dumps({"nodes": graph.number_of_nodes(), "edges": graph.number_of_edges(),
                          "directed": graph.is_directed(), "output": args.out}, indent=2)); return 0
    if args.command == "evaluate":
        rows = json.loads(Path(args.results).read_text(encoding="utf-8"))
        claims = [r for r in rows if r.get("point_feasible_rr")]
        false_claims = [r for r in claims if r.get("point_false_feasibility_validation")]
        decisions = []
        for row in rows:
            if row.get("r_feas_candidates"):
                decisions.extend(c.get("decision") for c in row["r_feas_candidates"])
            elif row.get("r_feas"):
                decisions.append(row["r_feas"].get("decision"))
        summary = {"candidate_count": len(rows),
                   "ranking_by_validated_influence": sorted(
                       [{"algorithm": r["algorithm"], "influence_validation_mc": r["influence_validation_mc"],
                         "welfare_validation_mc_plugin": r["welfare_validation_mc_plugin"],
                         "point_false_feasibility_validation": r.get("point_false_feasibility_validation", False)}
                        for r in rows], key=lambda r: r["influence_validation_mc"], reverse=True),
                   "false_feasibility_flags": sum(bool(r.get("point_false_feasibility_validation")) for r in rows),
                   "point_feasibility_claims": len(claims),
                   "empirical_false_feasibility_rate": len(false_claims)/len(claims) if claims else None,
                   "r_feas_assessments": len(decisions),
                   "r_feas_certification_rate": decisions.count("CERTIFIED_FEASIBLE")/len(decisions) if decisions else None,
                   "r_feas_unresolved_count": sum(str(d).startswith("UNCERTAIN") for d in decisions),
                   "validation_is_monte_carlo_estimate": True,
                   "note": "False-feasibility flags compare sampled validation welfare with the optimization point estimate; they are diagnostics, not true-label error rates."}
        output = json.dumps(summary, indent=2)
        if args.out: Path(args.out).write_text(output, encoding="utf-8")
        print(output); return 0
    if args.command == "visualize":
        print(plot_results(args.results, args.out)); return 0
    if args.command == "visualize-all":
        print(json.dumps([str(p) for p in generate_all_plots(args.results, args.out)], indent=2)); return 0
    if args.command == "report":
        print(generate_report(args.results, args.out)); return 0
    config = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    if config.get("graph_json"):
        serialized = json.loads(Path(config["graph_json"]).read_text(encoding="utf-8"))
        graph = graph_from_node_link_data(serialized)
    else:
        gconf = config.get("graph", {})
        graph = make_synthetic_graph(gconf.get("num_communities", 3), gconf.get("nodes_per_community", 20),
            gconf.get("within_community_probability", .12), gconf.get("cross_community_probability", .02),
            gconf.get("seed", config.get("seed", 7)), community_sizes=gconf.get("community_sizes"))
    prob = config.get("probabilities")
    if prob:
        assign_probabilities(graph, prob.get("model", "constant"), value=prob.get("value"),
                             weight_attribute=prob.get("weight_attribute", "raw_weight"), seed=config.get("seed", 7))
    labels = validate_partition(graph)
    rows = run_experiment(graph, labels, k=config.get("seed_budget", 5),
        tau=config.get("welfare", {}).get("threshold", .5), eta=config.get("welfare", {}).get("eta", .05),
        weights=config.get("welfare", {}).get("weights"), rr_samples=config.get("sampling", {}).get("rr_samples", 500),
        trials=config.get("validation", {}).get("monte_carlo_simulations", 500),
        seed=config.get("seed", 7), outdir=args.out,
        monte_carlo_candidate_pool=config.get("monte_carlo_candidate_pool", 200),
        welfare_candidate_pool=config.get("welfare_candidate_pool", 200),
        monte_carlo_greedy_trials=config.get("monte_carlo_greedy_trials", 30),
        dataset_name=config.get("dataset"),
        rfeas_initial_samples=config.get("sampling", {}).get("initial_rr_samples_per_community", 64),
        rfeas_max_samples=config.get("sampling", {}).get("max_rr_samples_per_community", 4096))
    print(json.dumps({"algorithms": len(rows), "output": str(Path(args.out).resolve())}, indent=2)); return 0

if __name__ == "__main__":
    raise SystemExit(main())
