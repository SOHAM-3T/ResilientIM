# ResilientIM Experiment Report

## Data and protocol

Recorded dataset labels: epinions, nethept, wiki_vote.
Observed algorithm-run rows: 40 across 4 parameter scenarios.
All influence validation values below are finite Monte Carlo estimates; welfare values are plug-in estimates computed from validation coverage.
No experimental claim is inferred beyond the records supplied to this report.

## Results summary

| Dataset / group | K | τ | η | RR/community | Algorithm | Runs | Influence mean ± SD | Welfare mean ± SD | Coverage imbalance mean |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|
| epinions / None / n=75879, m=None | 1 | 0.05 | 0.05 | 1 | degree | 1 | 1 ± 0 | 1.941e-06 ± 0 | 1.349e-05 |
| epinions / None / n=75879, m=None | 1 | 0.05 | 0.05 | 1 | feasibility_first | 1 | 1 ± 0 | 1.941e-06 ± 0 | 1.349e-05 |
| epinions / None / n=75879, m=None | 1 | 0.05 | 0.05 | 1 | greedy_global_rr | 1 | 1 ± 0 | 1.941e-06 ± 0 | 1.349e-05 |
| epinions / None / n=75879, m=None | 1 | 0.05 | 0.05 | 1 | greedy_monte_carlo | 1 | 1 ± 0 | 1.941e-06 ± 0 | 1.349e-05 |
| epinions / None / n=75879, m=None | 1 | 0.05 | 0.05 | 1 | greedy_welfare | 1 | 1 ± 0 | 1.941e-06 ± 0 | 1.349e-05 |
| epinions / None / n=75879, m=None | 1 | 0.05 | 0.05 | 1 | hfpo | 1 | 1 ± 0 | 1.941e-06 ± 0 | 1.349e-05 |
| epinions / None / n=75879, m=None | 1 | 0.05 | 0.05 | 1 | hfpo_no_pareto | 1 | 1 ± 0 | 1.941e-06 ± 0 | 1.349e-05 |
| epinions / None / n=75879, m=None | 1 | 0.05 | 0.05 | 1 | hfpo_r_feas | 1 | 0 ± 0 | 0 ± 0 | 0 |
| epinions / None / n=75879, m=None | 1 | 0.05 | 0.05 | 1 | hfpo_r_feas_fixed | 1 | 1 ± 0 | 1.941e-06 ± 0 | 1.349e-05 |
| epinions / None / n=75879, m=None | 1 | 0.05 | 0.05 | 1 | random | 1 | 1 ± 0 | 1.941e-06 ± 0 | 1.349e-05 |
| nethept / None / n=15233, m=None | 1 | 0.05 | 0.05 | 1 | degree | 1 | 1 ± 0 | 9.211e-06 ± 0 | 0.0008439 |
| nethept / None / n=15233, m=None | 1 | 0.05 | 0.05 | 1 | feasibility_first | 1 | 1 ± 0 | 9.211e-06 ± 0 | 0.0008439 |
| nethept / None / n=15233, m=None | 1 | 0.05 | 0.05 | 1 | greedy_global_rr | 1 | 1 ± 0 | 0.001121 ± 0 | 0.3333 |
| nethept / None / n=15233, m=None | 1 | 0.05 | 0.05 | 1 | greedy_monte_carlo | 1 | 1 ± 0 | 9.211e-06 ± 0 | 0.0008439 |
| nethept / None / n=15233, m=None | 1 | 0.05 | 0.05 | 1 | greedy_welfare | 1 | 1 ± 0 | 9.211e-06 ± 0 | 0.0008439 |
| nethept / None / n=15233, m=None | 1 | 0.05 | 0.05 | 1 | hfpo | 1 | 1 ± 0 | 9.211e-06 ± 0 | 0.0008439 |
| nethept / None / n=15233, m=None | 1 | 0.05 | 0.05 | 1 | hfpo_no_pareto | 1 | 1 ± 0 | 9.211e-06 ± 0 | 0.0008439 |
| nethept / None / n=15233, m=None | 1 | 0.05 | 0.05 | 1 | hfpo_r_feas | 1 | 0 ± 0 | 0 ± 0 | 0 |
| nethept / None / n=15233, m=None | 1 | 0.05 | 0.05 | 1 | hfpo_r_feas_fixed | 1 | 1 ± 0 | 9.211e-06 ± 0 | 0.0008439 |
| nethept / None / n=15233, m=None | 1 | 0.05 | 0.05 | 1 | random | 1 | 1 ± 0 | 1.612e-05 ± 0 | 0.001486 |
| wiki_vote / None / n=7115, m=None | 1 | 0.05 | 0.05 | 1 | degree | 1 | 2 ± 0 | 0.0005717 ± 0 | 0.001011 |
| wiki_vote / None / n=7115, m=None | 1 | 0.05 | 0.05 | 1 | feasibility_first | 1 | 2 ± 0 | 0.0005717 ± 0 | 0.001011 |
| wiki_vote / None / n=7115, m=None | 1 | 0.05 | 0.05 | 1 | greedy_global_rr | 1 | 1 ± 0 | 0.0003621 ± 0 | 0.0006378 |
| wiki_vote / None / n=7115, m=None | 1 | 0.05 | 0.05 | 1 | greedy_monte_carlo | 1 | 2 ± 0 | 0.0005717 ± 0 | 0.001011 |
| wiki_vote / None / n=7115, m=None | 1 | 0.05 | 0.05 | 1 | greedy_welfare | 1 | 2 ± 0 | 0.0005717 ± 0 | 0.001011 |
| wiki_vote / None / n=7115, m=None | 1 | 0.05 | 0.05 | 1 | hfpo | 1 | 2 ± 0 | 0.0005717 ± 0 | 0.001011 |
| wiki_vote / None / n=7115, m=None | 1 | 0.05 | 0.05 | 1 | hfpo_no_pareto | 1 | 2 ± 0 | 0.0005717 ± 0 | 0.001011 |
| wiki_vote / None / n=7115, m=None | 1 | 0.05 | 0.05 | 1 | hfpo_r_feas | 1 | 0 ± 0 | 0 ± 0 | 0 |
| wiki_vote / None / n=7115, m=None | 1 | 0.05 | 0.05 | 1 | hfpo_r_feas_fixed | 1 | 2 ± 0 | 0.0005717 ± 0 | 0.001011 |
| wiki_vote / None / n=7115, m=None | 1 | 0.05 | 0.05 | 1 | random | 1 | 1 ± 0 | 0.0002217 ± 0 | 0.0003894 |
| wiki_vote / None / n=7115, m=None | 5 | 0.5 | 0.05 | 20 | degree | 1 | 182.2 ± 0 | 0.04758 ± 0 | 0.03642 |
| wiki_vote / None / n=7115, m=None | 5 | 0.5 | 0.05 | 20 | feasibility_first | 1 | 104.2 ± 0 | 0.03411 ± 0 | 0.02972 |
| wiki_vote / None / n=7115, m=None | 5 | 0.5 | 0.05 | 20 | greedy_global_rr | 1 | 40.8 ± 0 | 0.01567 ± 0 | 0.01598 |
| wiki_vote / None / n=7115, m=None | 5 | 0.5 | 0.05 | 20 | greedy_monte_carlo | 1 | 190.7 ± 0 | 0.05441 ± 0 | 0.03119 |
| wiki_vote / None / n=7115, m=None | 5 | 0.5 | 0.05 | 20 | greedy_welfare | 1 | 95.7 ± 0 | 0.03497 ± 0 | 0.02474 |
| wiki_vote / None / n=7115, m=None | 5 | 0.5 | 0.05 | 20 | hfpo | 1 | 104.2 ± 0 | 0.03411 ± 0 | 0.02972 |
| wiki_vote / None / n=7115, m=None | 5 | 0.5 | 0.05 | 20 | hfpo_no_pareto | 1 | 104.2 ± 0 | 0.03411 ± 0 | 0.02972 |
| wiki_vote / None / n=7115, m=None | 5 | 0.5 | 0.05 | 20 | hfpo_r_feas | 1 | 0 ± 0 | 0 ± 0 | 0 |
| wiki_vote / None / n=7115, m=None | 5 | 0.5 | 0.05 | 20 | hfpo_r_feas_fixed | 1 | 104.2 ± 0 | 0.03411 ± 0 | 0.02972 |
| wiki_vote / None / n=7115, m=None | 5 | 0.5 | 0.05 | 20 | random | 1 | 5 ± 0 | 0.001582 ± 0 | 0.001913 |

## Feasibility assessment

R-FEAS outcomes recorded: 17; certified feasible: 0; certified infeasible: 0; unresolved: 17.
Point-feasible estimates: 0; below-threshold validation plug-in estimates: 0; empirical false-feasibility proxy: n/a.
Validation remains sampled; this proxy is not a ground-truth false-feasibility rate.

## Reproducibility and limitations

Detailed settings, seeds, coverage vectors, RR convergence traces, and R-FEAS histories are in the input JSON. Results are conditional on the recorded graph, community partition, and edge-probability model. HFPO is a heuristic; feasibility certification does not certify influence ranking.

The report does not add citations or infer causal explanations. Include source citations and dataset retrieval metadata when reporting real-world datasets.
