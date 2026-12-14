# Algorithm Design

## HFPO

The implementation builds a greedy welfare cover candidate, then greedily completes it for influence, optionally starting from supplied diverse initial sets. Candidate pairs (influence, welfare) are maintained under Pareto dominance. A caller may supply a feasibility callback to attach certified/unresolved decisions. Search is heuristic; failure to find a feasible set is not an infeasibility proof.

The standard cardinality greedy (1-1/e) guarantee applies to an exact monotone submodular objective maximized under a cardinality bound. It does not establish a guarantee for the original welfare-constrained maximization. Influence completion from a fixed feasible base has a conditional (1-1/e) guarantee for additional influence gain with exact marginal evaluations.

## R-FEAS

Each community-rooted RR indicator is Bernoulli. Hoeffding intervals for community coverage are clipped to [0,1] and pushed through the increasing welfare formula. Each sequential stage receives delta_t = 6 delta /(pi^2 t^2); each community receives delta_t/m. The sum across all looks and communities is bounded by delta. At max samples, crossing intervals return unresolved. For several candidates selected from construction data, validation streams are independent and the total delta is split across the predeclared candidate family. This handles candidate selection conditional on the construction data; it does not establish influence ranking accuracy.

The included sample count bound is sufficient but conservative under equal per-community error allocation. It is not an optimal allocation.
