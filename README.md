# ResilientIM

Research framework for influence maximization under community-level welfare constraints and estimation uncertainty. The code separates exact graph and diffusion semantics from Monte Carlo/RR estimates, heuristic optimization, and confidence-based candidate checks.

## Current implementation

Implemented: reproducible graph acquisition/preprocessing, community validation/detection, explicit IC probability assignment, unequal-size synthetic SBM generation, IC/live-edge and Monte Carlo simulation, global/community RR estimation, welfare, greedy baselines, HFPO/Pareto variants, adaptive R-FEAS, experiment matrices, independent validation, all 12 figure generators, and a data-driven report generator.

The three named real networks have been acquired and preprocessed, and small pilot outputs are in `results/raw/`. A larger Wiki-Vote pilot and synthetic matrix smoke are also recorded. The full multi-factor study has not been run; the smoke outputs are execution validation, not publication-grade findings. HFPO is a heuristic without a global approximation guarantee.

## Formulation

For directed graph (G=(V,E)), IC activation probabilities (p_{uv}), seed budget (K), and fixed partition (C_1,ldots,C_m), let (r_c(S)) be expected normalized coverage of community (c). Welfare is

\[g(S)=\sum_c w_c\log(1+r_c(S)/\eta),\quad w_c\ge0,\eta>0.\]

The target is to maximize expected spread subject to (g(S)\ge\tau) and (|S|\le K). This is aggregate welfare, not a per-community minimum. Community coverage from rooted RR samples is unbiased for a fixed seed set; applying the concave log to estimated coverage is generally downward biased. Fixed candidate concentration bounds do not by themselves cover arbitrary adaptive candidate selection.

## Install and run

Python 3.10+ is supported. From the repository root:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m resilientim run --config configs/default.yaml --out results/tables
python -m resilientim download --url https://snap.stanford.edu/data/wiki-Vote.txt.gz --out data/raw/wiki-Vote.txt.gz
python -m resilientim preprocess --input data/raw/wiki-Vote.txt.gz --out data/processed/wiki-vote.json --directed --probability-model degree
python -m resilientim download --url https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/weic-graphdata.zip --out data/raw/weic-graphdata.zip
python -m resilientim extract --archive data/raw/weic-graphdata.zip --member hep.txt --out data/raw/nethept.txt
python -m resilientim preprocess --input data/raw/nethept.txt --skip-lines 1 --out data/processed/nethept.json --undirected --bidirect-undirected --probability-model degree
python -m resilientim visualize --results results/tables/experiment.json --out results/figures/influence.png
python -m resilientim evaluate --results results/tables/experiment.json
python -m resilientim matrix --config configs/experiments.yaml --out results/matrix/full
python -m resilientim visualize-all --results results/matrix/full/matrix.json --out results/figures/full
python -m resilientim report --results results/matrix/full/matrix.json --out results/reports/full.md
pytest -q
```

The small synthetic default uses constant IC probabilities explicitly. Edit YAML values to run a different seeded graph. The runner writes observed outputs to `experiment.json` and scalar summaries to `experiment.csv`.

## Data and probability policy

`load_edge_list` supports explicit columns, header-line skipping, and directedness, including gzip input. Dataset weights are stored as `raw_weight`, never treated as probabilities implicitly. `assign_probabilities` supports a constant, validated weight attribute, weighted-cascade degree rule (1/d_{in}(v)), or seeded uniform assignment. Undirected inputs are not silently made directed (or vice versa). Self-loops are removed by preprocessing by default; duplicate handling is explicit. `--bidirect-undirected` creates both arcs from an undirected input when the directed IC model is desired. See `configs/datasets.yaml` for source pages and preprocessing notes. Downloads write a SHA-256 and retrieval timestamp sidecar.

Community detection offers Louvain on an undirected projection or weakly connected components; the graph used for diffusion remains directed. No community labels are fabricated as ground truth. Record and hold a partition fixed across compared algorithms.

## Algorithms and statistical limits

- IC follows outgoing edges and one independent attempt per newly active node-edge pair. Live-edge graphs use the equivalent independent retention representation.
- Global RR targets are uniform over all nodes; community RR targets are uniform within the named community.
- Welfare-first greedy can fail to find a feasible seed set without proving infeasibility. Standard (1-1/e) greedy claims apply only to monotone submodular maximization under a cardinality constraint with an exact oracle; they do not automatically apply to the welfare-constrained problem.
- Influence completion has the conditional (1-1/e) guarantee for additional gain from a fixed feasible start under exact marginal influence values.
- R-FEAS uses a summable stage-wise error allocation for repeated looks at one fixed candidate. If the candidate was selected adaptively, use independent validation and divide the error budget across the predeclared candidate family. Unresolved candidates remain unresolved. Welfare certification does not certify influence rankings.
- Optimization and validation seeds are distinct. Validation estimates are empirical, not exact expected values.

## Package map

`graph/` loaders, preprocessing, communities, probability rules, and synthetic SBM; `diffusion/` IC and live-edge; `sampling/` RR generation and estimators; `objectives/` welfare; `optimization/` greedy/HFPO/Pareto; `resilience/` R-FEAS; `evaluation/` experiment runner; `visualization/` plot generation.

## Reproducibility and limitations

Record dataset source/version and retrieval date, graph size/directedness, partition method and resolution, probability model, weights, η, τ, K, all sample budgets and random seeds, validation trials, runtime, and algorithm version. `matrix` runs parameter sweeps and repetitions, stores raw rows plus mean/standard deviation summaries, and measures peak traced Python allocations. Welfare-based algorithms use a configurable degree-screened candidate pool on large graphs; its size is recorded for each run. Increase sample budgets and repetitions before making research conclusions. See `docs/` and `DEVELOPMENT_LOG.md` for details and current status.
