# ResilientIM Experiment Report

## Data and protocol

Recorded dataset labels: synthetic.
Observed algorithm-run rows: 36; algorithms: degree, feasibility_first, greedy_global_rr, greedy_monte_carlo, greedy_welfare, hfpo, hfpo_r_feas, hfpo_r_feas_fixed, random.
All influence validation values below are finite Monte Carlo estimates; welfare values are plug-in estimates computed from validation coverage.
No experimental claim is inferred beyond the records supplied to this report.

## Results summary

| Algorithm | Runs | Validation influence mean ± SD | Validation plug-in welfare mean ± SD | Coverage imbalance mean |
|---|---:|---:|---:|---:|
| degree | 4 | 1.7 ± 0.577 | 1.519 ± 0.47 | 0.2708 |
| feasibility_first | 4 | 1.7 ± 0.577 | 1.353 ± 0.33 | 0.4292 |
| greedy_global_rr | 4 | 1.6 ± 0.693 | 1.394 ± 0.558 | 0.275 |
| greedy_monte_carlo | 4 | 1.8 ± 0.693 | 1.451 ± 0.351 | 0.4333 |
| greedy_welfare | 4 | 1.7 ± 0.577 | 1.51 ± 0.401 | 0.3042 |
| hfpo | 4 | 1.7 ± 0.577 | 1.353 ± 0.33 | 0.4292 |
| hfpo_r_feas | 4 | 1.7 ± 0.577 | 1.353 ± 0.33 | 0.4292 |
| hfpo_r_feas_fixed | 4 | 1.7 ± 0.577 | 1.353 ± 0.33 | 0.4292 |
| random | 4 | 1.8 ± 0.712 | 1.633 ± 0.549 | 0.2042 |

## Feasibility assessment

R-FEAS outcomes recorded: 12; certified feasible: 12; certified infeasible: 0; unresolved: 0.
Point-estimate false-feasibility flags compare optimization welfare estimates with validation plug-in estimates. Validation remains sampled and these flags are empirical diagnostics, not ground-truth error rates.

## Reproducibility and limitations

Detailed settings, seeds, coverage vectors, RR convergence traces, and R-FEAS histories are in the input JSON. Results are conditional on the recorded graph, community partition, and edge-probability model. HFPO is a heuristic; feasibility certification does not certify influence ranking.

The report does not add citations or infer causal explanations. Include source citations and dataset retrieval metadata when reporting real-world datasets.
