# R-FEAS

For each community, the RR hit indicators are Bernoulli. Hoeffding bounds produce a coverage interval; clipping to [0,1] and applying the increasing log welfare transform gives welfare lower and upper bounds. The decisions are certified feasible if the lower bound reaches τ, certified infeasible if the upper bound is below τ, and uncertain otherwise.

`assess_candidate` extends cumulative samples geometrically until a decision or maximum per-community sample count. It divides δ over communities and uses δ_t=6δ/(π²t²) over looks, so its fixed-candidate repeated-look guarantee uses a union bound. When validating a predeclared family selected on independent construction data, divide the total validation δ across that family. At the cap, an interval crossing τ returns `UNCERTAIN_INSUFFICIENT_EVIDENCE`. Feasibility bounds do not establish reliable influence ranking.
