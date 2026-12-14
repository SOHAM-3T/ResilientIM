import json
import yaml
from resilientim.evaluation.matrix import run_matrix
from resilientim.evaluation.report import generate_report
from resilientim.visualization.plots import generate_all_plots

def test_matrix_exports_replicate_rows_and_summary(tmp_path):
    config = {
        "base": {"seed": 4, "seed_budget": 1,
                 "graph": {"num_communities": 2, "nodes_per_community": 2,
                           "within_community_probability": .3, "cross_community_probability": .1},
                 "probabilities": {"model": "constant", "value": .2},
                 "welfare": {"threshold": .1, "eta": .05},
                 "sampling": {"rr_samples": 5},
                 "validation": {"monte_carlo_simulations": 3}},
        "sweeps": {"seed_budgets": [1], "rr_samples": [5], "network_sizes": [4]},
        "repetitions": 1,
    }
    config_path = tmp_path / "matrix.yaml"
    config_path.write_text(yaml.safe_dump(config), encoding="utf-8")
    result = run_matrix(config_path, tmp_path / "matrix")
    rows = json.loads((tmp_path / "matrix" / "matrix.json").read_text(encoding="utf-8"))
    assert result["rows"] >= 8
    assert all("peak_traced_memory_bytes" in row for row in rows)
    assert (tmp_path / "matrix" / "summary.json").exists()

def test_report_and_full_plot_suite_use_recorded_results(tmp_path):
    rows = [{"algorithm": "example", "dataset": "synthetic", "seed_count": 1, "k": 1,
             "tau": .1, "eta": .05, "rr_samples": 5, "network_nodes": 4,
             "network_edges": 3, "influence_validation_mc": 2.0,
             "welfare_validation_mc_plugin": .8, "coverage_imbalance_validation": .2,
             "community_coverage_validation_mc": {"a": .5}, "rr_convergence": [],
             "runtime_seconds_total": .1, "point_false_feasibility_validation": False}]
    source = tmp_path / "rows.json"; source.write_text(json.dumps(rows), encoding="utf-8")
    assert generate_report(source, tmp_path / "report.md").exists()
    figures = generate_all_plots(source, tmp_path / "figures")
    assert len(figures) == 12
