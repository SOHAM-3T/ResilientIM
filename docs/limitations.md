# Limitations and Future Work

- HFPO and greedy cover are heuristics; no global constrained-optimization approximation guarantee is implemented.
- The experiment runner currently covers a small synthetic comparison. Sensitivity, ablation, memory profiling, and full publication plotting are not yet orchestrated.
- Automatic dataset download and dataset-specific preprocessing adapters remain to be added; labels must come from documented sources or explicit community detection.
- Monte Carlo and RR estimates are random and finite-sample. The plug-in log welfare estimator is generally biased downward; confidence bounds are separate from that estimate.
- R-FEAS certifies feasibility only for its confidence procedure and validation scope; it does not rank influence values or fix misspecified probabilities/partitions.
- Runtime/memory and benchmark claims must be measured on the target environment before publication.
