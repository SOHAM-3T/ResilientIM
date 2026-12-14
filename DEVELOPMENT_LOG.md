# Development Log

## 2026-12-14 — Milestone implementation and validation

### Milestones 1–5 — Core framework

- Added reproducible unequal-size synthetic graphs; graph loading/preprocessing; explicit duplicate, header, self-loop, and direction handling; community validation/Louvain detection; and explicit IC probability assignment.
- Added IC and live-edge diffusion, Monte Carlo estimates with standard errors, on-demand RR generation, global/community estimators, logarithmic welfare, greedy baselines, HFPO with and without Pareto maintenance, and R-FEAS.
- R-FEAS uses summable stage error allocation, a union bound across communities, independent validation streams, candidate-family delta splitting, and unresolved results at the configured sampling cap. HFPO/R-FEAS selects the highest independently RR-ranked candidate among certified feasible candidates; welfare certification does not certify influence ranking.

### Milestone 6 — Experimental evaluation

- Added repeatable one-factor matrix sweeps for K, τ, RR budget, η, activation probability, community weights/count, network size, and repetitions. Results include JSON/CSV raw rows and mean/SD summaries.
- Added random, degree, Monte Carlo greedy, global-RR greedy, welfare greedy, feasibility-first, HFPO without Pareto, HFPO with Pareto, fixed-sample R-FEAS, and adaptive R-FEAS variants. Large-network welfare and Monte Carlo greedy use recorded degree-screened candidate pools to bound runtime; these baselines are labeled with their pool sizes and Monte Carlo trial counts.
- Added runtime and peak traced Python allocation measurements, empirical point false-feasibility indicators, per-community diagnostic metrics, RR convergence traces, and independent Monte Carlo validation standard errors.
- Downloaded and preserved source files/provenance for Wiki-Vote, Epinions, and NetHEPT. Preprocessed graphs: Wiki-Vote (7,115 nodes / 103,689 directed edges); Epinions (75,879 / 508,837 directed edges); NetHEPT (15,233 nodes / 62,752 directed arcs after header skip, pair deduplication, loop removal, and explicit bidirection).
- Completed small real-network smoke runs for all three networks. A larger Wiki-Vote pilot used 20 RR samples per community and 10 validation trials. Epinions and NetHEPT smoke configs used one RR sample and one validation trial with explicitly low constant activation probability 0.001; their R-FEAS candidates correctly remain unresolved at those budgets.
- The full configured multi-factor study is available but has not been run; pilot outputs are not publication-grade findings.

### Milestone 7 — Visualization and reporting

- Added all 12 requested plot generators. Each plot reads observed results and clearly marks unavailable sweep data instead of creating illustrative values.
- Added report generation with scenario-aware means/standard deviations, R-FEAS counts, and empirical false-feasibility proxy limitations.
- Generated a 40-row synthetic matrix smoke, a 12-figure output set, a synthetic smoke report, and a combined real-network pilot report.

### Validation

- `python -m compileall -q src tests` passed.
- `python -m pytest -q`: **19 passed**. Pytest was installed into a temporary dependency directory; the user Python installation was not modified.
- CLI preprocessing → experiment → evaluation → visualization end-to-end smoke passed.
- Matrix, all-plot generation, report generation, and three real-network smoke runs completed.

### Remaining research work

- Run the full `configs/experiments.yaml` matrix with publication-appropriate repetitions and sample budgets; this is computationally expensive and was not run as part of this implementation pass.
- Increase RR and Monte Carlo validation budgets for Epinions and NetHEPT before drawing comparative conclusions. Record and discuss sensitivity to community resolution and edge-probability assumptions.
- Review generated figures and report for the target paper’s framing and add literature citations/proof references before publication.
