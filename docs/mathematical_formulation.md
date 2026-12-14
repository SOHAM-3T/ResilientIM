# Mathematical Formulation

Let (G=(V,E)) be directed. Each edge has an explicit IC probability (p_{uv}\in[0,1]). A partition (C_1,\ldots,C_m) covers every node exactly once. For seed set (S), the IC terminal active set is (A_\infty(S,\omega)).

\[\sigma(S)=\mathbb E[|A_\infty(S,\omega)|],\qquad
r_c(S)=\mathbb E[|A_\infty(S,\omega)\cap C_c|]/|C_c|.\]

For nonnegative fixed (w_c) and (eta>0), aggregate welfare is

\[g(S)=\sum_c w_c\log(1+r_c(S)/\eta).\]

The intended constrained problem is maximize (σ(S)) subject to (|S|\le K) and (g(S)\ge\tau). This does not impose (r_c(S)\ge\tau) separately for every community. Under IC, expected spread and each community coverage are monotone submodular. A nondecreasing concave transform of a nonnegative monotone submodular function remains submodular, so the stated aggregate welfare is monotone submodular. The lower-bound welfare constraint does not confer the cardinality greedy approximation guarantee on the original problem.
