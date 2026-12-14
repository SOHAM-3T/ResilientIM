# Experimental Protocol

Start with synthetic graphs and deterministic unit tests. Freeze graph, direction, community partition, activation-probability model, seed budget, threshold, weights, and eta before comparing algorithms. Use construction samples for search and disjoint validation random streams for reported influence and R-FEAS decisions. Store all configuration values with JSON results and a scalar CSV.

For real networks, preserve source files and record source URL, retrieval date, source version, parsing rules, removed loops, duplicate policy, node/edge counts, and community method. Never treat raw weights as activation probabilities without a named model. Louvain currently uses an undirected projection solely to detect a fixed partition.

Report influence validation estimates, per-community normalized coverage, welfare, minimum/maximum coverage as diagnostics, certification counts, uncertainty widths, runtime, and RR/simulation counts. Repeat independent seeds for uncertainty summaries. Do not present synthetic results as real network results or empirical interval coverage as proof of theoretical validity.
