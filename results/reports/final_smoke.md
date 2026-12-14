# ResilientIM Experiment Report

## Data and protocol

Recorded dataset labels: synthetic.
Observed algorithm-run rows: 40 across 4 parameter scenarios.
All influence validation values below are finite Monte Carlo estimates; welfare values are plug-in estimates computed from validation coverage.
No experimental claim is inferred beyond the records supplied to this report.

## Results summary

| Dataset / group | K | τ | η | RR/community | Algorithm | Runs | Influence mean ± SD | Welfare mean ± SD | Coverage imbalance mean |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|
| synthetic / smoke / n=10, m=2 | 1 | 0.2 | 0.05 | 10 | degree | 1 | 1.2 ± 0 | 0.8789 ± 0 | 0.24 |
| synthetic / smoke / n=10, m=2 | 1 | 0.2 | 0.05 | 10 | feasibility_first | 1 | 1.4 ± 0 | 1.173 ± 0 | 0.2 |
| synthetic / smoke / n=10, m=2 | 1 | 0.2 | 0.05 | 10 | greedy_global_rr | 1 | 1.3 ± 0 | 0.9123 ± 0 | 0.26 |
| synthetic / smoke / n=10, m=2 | 1 | 0.2 | 0.05 | 10 | greedy_monte_carlo | 1 | 1.4 ± 0 | 1.173 ± 0 | 0.2 |
| synthetic / smoke / n=10, m=2 | 1 | 0.2 | 0.05 | 10 | greedy_welfare | 1 | 1.4 ± 0 | 1.173 ± 0 | 0.2 |
| synthetic / smoke / n=10, m=2 | 1 | 0.2 | 0.05 | 10 | hfpo | 1 | 1.2 ± 0 | 0.8789 ± 0 | 0.24 |
| synthetic / smoke / n=10, m=2 | 1 | 0.2 | 0.05 | 10 | hfpo_no_pareto | 1 | 1.2 ± 0 | 0.8789 ± 0 | 0.24 |
| synthetic / smoke / n=10, m=2 | 1 | 0.2 | 0.05 | 10 | hfpo_r_feas | 1 | 0 ± 0 | 0 ± 0 | 0 |
| synthetic / smoke / n=10, m=2 | 1 | 0.2 | 0.05 | 10 | hfpo_r_feas_fixed | 1 | 1.2 ± 0 | 0.8789 ± 0 | 0.24 |
| synthetic / smoke / n=10, m=2 | 1 | 0.2 | 0.05 | 10 | random | 1 | 1.2 ± 0 | 0.8789 ± 0 | 0.24 |
| synthetic / smoke / n=12, m=2 | 1 | 0.2 | 0.05 | 10 | degree | 1 | 1.5 ± 0 | 1.011 ± 0 | 0.2167 |
| synthetic / smoke / n=12, m=2 | 1 | 0.2 | 0.05 | 10 | feasibility_first | 1 | 1.5 ± 0 | 1.011 ± 0 | 0.2167 |
| synthetic / smoke / n=12, m=2 | 1 | 0.2 | 0.05 | 10 | greedy_global_rr | 1 | 1.5 ± 0 | 1.011 ± 0 | 0.2167 |
| synthetic / smoke / n=12, m=2 | 1 | 0.2 | 0.05 | 10 | greedy_monte_carlo | 1 | 1.5 ± 0 | 1.011 ± 0 | 0.2167 |
| synthetic / smoke / n=12, m=2 | 1 | 0.2 | 0.05 | 10 | greedy_welfare | 1 | 1.5 ± 0 | 1.011 ± 0 | 0.2167 |
| synthetic / smoke / n=12, m=2 | 1 | 0.2 | 0.05 | 10 | hfpo | 1 | 1.5 ± 0 | 1.011 ± 0 | 0.2167 |
| synthetic / smoke / n=12, m=2 | 1 | 0.2 | 0.05 | 10 | hfpo_no_pareto | 1 | 1.5 ± 0 | 1.011 ± 0 | 0.2167 |
| synthetic / smoke / n=12, m=2 | 1 | 0.2 | 0.05 | 10 | hfpo_r_feas | 1 | 0 ± 0 | 0 ± 0 | 0 |
| synthetic / smoke / n=12, m=2 | 1 | 0.2 | 0.05 | 10 | hfpo_r_feas_fixed | 1 | 1.5 ± 0 | 1.011 ± 0 | 0.2167 |
| synthetic / smoke / n=12, m=2 | 1 | 0.2 | 0.05 | 10 | random | 1 | 1.2 ± 0 | 0.8047 ± 0 | 0.2 |
| synthetic / smoke / n=10, m=2 | 2 | 0.2 | 0.05 | 10 | degree | 1 | 2.4 ± 0 | 1.435 ± 0 | 0.4 |
| synthetic / smoke / n=10, m=2 | 2 | 0.2 | 0.05 | 10 | feasibility_first | 1 | 2.9 ± 0 | 1.677 ± 0 | 0.42 |
| synthetic / smoke / n=10, m=2 | 2 | 0.2 | 0.05 | 10 | greedy_global_rr | 1 | 2.4 ± 0 | 1.748 ± 0 | 0.08 |
| synthetic / smoke / n=10, m=2 | 2 | 0.2 | 0.05 | 10 | greedy_monte_carlo | 1 | 2.9 ± 0 | 1.677 ± 0 | 0.42 |
| synthetic / smoke / n=10, m=2 | 2 | 0.2 | 0.05 | 10 | greedy_welfare | 1 | 2.5 ± 0 | 1.791 ± 0 | 0.02 |
| synthetic / smoke / n=10, m=2 | 2 | 0.2 | 0.05 | 10 | hfpo | 1 | 2.4 ± 0 | 1.755 ± 0 | 0.04 |
| synthetic / smoke / n=10, m=2 | 2 | 0.2 | 0.05 | 10 | hfpo_no_pareto | 1 | 2.3 ± 0 | 1.161 ± 0 | 0.46 |
| synthetic / smoke / n=10, m=2 | 2 | 0.2 | 0.05 | 10 | hfpo_r_feas | 1 | 0 ± 0 | 0 ± 0 | 0 |
| synthetic / smoke / n=10, m=2 | 2 | 0.2 | 0.05 | 10 | hfpo_r_feas_fixed | 1 | 2.4 ± 0 | 1.755 ± 0 | 0.04 |
| synthetic / smoke / n=10, m=2 | 2 | 0.2 | 0.05 | 10 | random | 1 | 2.3 ± 0 | 1.722 ± 0 | 0.02 |
| synthetic / smoke / n=12, m=2 | 2 | 0.2 | 0.05 | 10 | degree | 1 | 2.9 ± 0 | 1.589 ± 0 | 0.3167 |
| synthetic / smoke / n=12, m=2 | 2 | 0.2 | 0.05 | 10 | feasibility_first | 1 | 2.9 ± 0 | 1.312 ± 0 | 0.45 |
| synthetic / smoke / n=12, m=2 | 2 | 0.2 | 0.05 | 10 | greedy_global_rr | 1 | 2.9 ± 0 | 1.312 ± 0 | 0.45 |
| synthetic / smoke / n=12, m=2 | 2 | 0.2 | 0.05 | 10 | greedy_monte_carlo | 1 | 2.9 ± 0 | 1.589 ± 0 | 0.3167 |
| synthetic / smoke / n=12, m=2 | 2 | 0.2 | 0.05 | 10 | greedy_welfare | 1 | 2.9 ± 0 | 1.589 ± 0 | 0.3167 |
| synthetic / smoke / n=12, m=2 | 2 | 0.2 | 0.05 | 10 | hfpo | 1 | 2.9 ± 0 | 1.312 ± 0 | 0.45 |
| synthetic / smoke / n=12, m=2 | 2 | 0.2 | 0.05 | 10 | hfpo_no_pareto | 1 | 2.9 ± 0 | 1.312 ± 0 | 0.45 |
| synthetic / smoke / n=12, m=2 | 2 | 0.2 | 0.05 | 10 | hfpo_r_feas | 1 | 0 ± 0 | 0 ± 0 | 0 |
| synthetic / smoke / n=12, m=2 | 2 | 0.2 | 0.05 | 10 | hfpo_r_feas_fixed | 1 | 2.9 ± 0 | 1.312 ± 0 | 0.45 |
| synthetic / smoke / n=12, m=2 | 2 | 0.2 | 0.05 | 10 | random | 1 | 2.4 ± 0 | 1.099 ± 0 | 0.4 |

## Feasibility assessment

R-FEAS outcomes recorded: 18; certified feasible: 0; certified infeasible: 0; unresolved: 18.
Point-estimate false-feasibility flags compare optimization welfare estimates with validation plug-in estimates. Validation remains sampled and these flags are empirical diagnostics, not ground-truth error rates.

## Reproducibility and limitations

Detailed settings, seeds, coverage vectors, RR convergence traces, and R-FEAS histories are in the input JSON. Results are conditional on the recorded graph, community partition, and edge-probability model. HFPO is a heuristic; feasibility certification does not certify influence ranking.

The report does not add citations or infer causal explanations. Include source citations and dataset retrieval metadata when reporting real-world datasets.
