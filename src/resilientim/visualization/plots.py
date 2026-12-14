"""Generate figures only from recorded experiment outputs."""
from __future__ import annotations
import json
import statistics
from pathlib import Path
import matplotlib.pyplot as plt

def _load(path):
    rows = json.loads(Path(path).read_text(encoding="utf-8"))
    if not rows: raise ValueError("results file is empty")
    return rows

def plot_results(results: str | Path, output: str | Path) -> Path:
    rows = _load(results); output = Path(output); output.parent.mkdir(parents=True, exist_ok=True)
    names = sorted({r["algorithm"] for r in rows})
    fig, ax = plt.subplots(figsize=(9, 5))
    means = [statistics.mean(float(r["influence_validation_mc"]) for r in rows if r["algorithm"] == a) for a in names]
    ax.bar(names, means, color="#4472C4"); ax.set_ylabel("Validation Monte Carlo spread")
    ax.set_title("Influence comparison"); ax.tick_params(axis="x", rotation=30)
    fig.tight_layout(); fig.savefig(output, dpi=240); plt.close(fig); return output

def generate_all_plots(results: str | Path, output_dir: str | Path) -> list[Path]:
    """Write the 12 requested figures; unsupported sweeps are visibly marked."""
    rows = _load(results); out = Path(output_dir); out.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 10, "figure.dpi": 120, "savefig.dpi": 240})
    reference = rows[0]
    fixed_keys = ("dataset", "k", "tau", "eta", "rr_samples", "network_nodes",
                  "network_size_requested", "edge_probability_sweep", "community_count")
    fixed = [r for r in rows if all(r.get(k) == reference.get(k) for k in fixed_keys)] or [reference]
    algorithms = sorted({r["algorithm"] for r in fixed})
    outputs = []
    def make(name, title, ylabel, draw):
        fig, ax = plt.subplots(figsize=(9, 5))
        if not draw(ax): ax.text(.5,.5,"Insufficient sweep data for this plot",ha="center",va="center",transform=ax.transAxes)
        ax.set_title(title); ax.set_ylabel(ylabel); ax.grid(axis="y", alpha=.25)
        fig.tight_layout(); path=out/f"{name}.png"; fig.savefig(path); plt.close(fig); outputs.append(path)
    def metric_bars(metric, ax, names=None):
        names = names or algorithms
        names = [a for a in names if any(r["algorithm"]==a and r.get(metric) is not None for r in fixed)]
        if not names: return False
        means=[]; errors=[]
        for a in names:
            vals=[float(r[metric]) for r in fixed if r["algorithm"]==a and r.get(metric) is not None]
            means.append(statistics.mean(vals)); errors.append(statistics.stdev(vals) if len(vals)>1 else 0)
            if len(vals)==1 and metric=="influence_validation_mc":
                errors[-1]=float(next(r for r in fixed if r["algorithm"]==a).get("influence_validation_mc_standard_error",0))
        ax.bar(names,means,yerr=errors,capsize=3,color="#4472C4"); ax.tick_params(axis="x",rotation=35); return True

    make("influence_comparison","Influence spread by algorithm","Validation Monte Carlo spread",
         lambda ax: metric_bars("influence_validation_mc",ax))

    def community(ax):
        row=next((r for r in fixed if r.get("community_coverage_validation_mc")),None)
        if row is None:return False
        groups=list(row["community_coverage_validation_mc"]); width=.8/max(1,len(algorithms))
        for i,alg in enumerate(algorithms):
            rs=[r for r in fixed if r["algorithm"]==alg and r.get("community_coverage_validation_mc")]
            if rs:
                means=[statistics.mean(float(r["community_coverage_validation_mc"][c]) for r in rs) for c in groups]
                errors=[]
                for c in groups:
                    ses=[float(r.get("community_coverage_validation_mc_standard_error",{}).get(c,
                         r.get("community_coverage_validation_mc_standard_error",{}).get(str(c),0))) for r in rs]
                    errors.append((sum(x*x for x in ses)**.5/len(ses)) if len(rs)>1 else ses[0])
                ax.bar([j+i*width for j in range(len(groups))],means,width,yerr=errors,capsize=2,label=alg)
        ax.set_xticks([j+width*len(algorithms)/2 for j in range(len(groups))],[str(c) for c in groups]); ax.set_ylim(0,1); ax.legend(fontsize=7); return True
    make("community_coverage","Community coverage by algorithm","Normalized coverage",community)

    def budget_curve(metric, ax):
        # Use rows from a one-factor K group when present, keeping nuisance settings fixed.
        pool=[r for r in rows if r.get("sweep_group")=="seed_budget"] or rows
        xs=sorted({r.get("k") for r in pool if r.get("k") is not None})
        if len(xs)<2:return False
        for alg in sorted({r["algorithm"] for r in pool}):
            vals=[(x,[float(r[metric]) for r in pool if r["algorithm"]==alg and r.get("k")==x]) for x in xs]
            vals=[(x,v) for x,v in vals if v]
            if vals:ax.errorbar([x for x,_ in vals],[statistics.mean(v) for _,v in vals],
                yerr=[statistics.stdev(v) if len(v)>1 else 0 for _,v in vals],marker="o",label=alg)
        ax.set_xlabel("Seed budget K"); ax.legend(fontsize=7); return True
    make("influence_vs_seed_budget","Influence versus seed budget","Validation Monte Carlo spread",
         lambda ax:budget_curve("influence_validation_mc",ax))
    make("welfare_vs_seed_budget","Welfare versus seed budget","Validation plug-in welfare",
         lambda ax:budget_curve("welfare_validation_mc_plugin",ax))

    def pareto(ax):
        for alg in algorithms:
            rs=[r for r in fixed if r["algorithm"]==alg]
            if rs:ax.scatter([r["welfare_validation_mc_plugin"] for r in rs],[r["influence_validation_mc"] for r in rs],label=alg,alpha=.7)
        ax.set_xlabel("Validation plug-in welfare"); ax.legend(fontsize=7); return bool(fixed)
    make("pareto_frontier","Observed influence–welfare outcomes","Validation Monte Carlo spread",pareto)

    def rr_curve(ax):
        any_data=False
        for alg in algorithms:
            buckets={}
            for row in fixed:
                if row["algorithm"]==alg:
                    for point in row.get("rr_convergence",[]):buckets.setdefault(point["samples"],[]).append(point["influence"])
            if buckets:
                xs=sorted(buckets); ax.plot(xs,[statistics.mean(buckets[x]) for x in xs],marker=".",label=alg); any_data=True
        if any_data:ax.set_xlabel("RR sample count"); ax.legend(fontsize=7)
        return any_data
    make("rr_sampling_convergence","RR influence estimate convergence","Estimated influence",rr_curve)

    def confidence(ax):
        buckets={}
        for row in fixed:
            for h in (row.get("r_feas") or {}).get("history",[]):
                buckets.setdefault(h["samples_per_community"],[]).append(h["welfare_upper"]-h["welfare_lower"])
        if not buckets:return False
        xs=sorted(buckets); ax.plot(xs,[statistics.mean(buckets[x]) for x in xs],marker="o"); ax.set_xlabel("RR samples per community"); return True
    make("confidence_interval_convergence","Welfare confidence interval convergence","Upper minus lower welfare bound",confidence)

    def adaptive(ax):
        count=0
        for row in fixed:
            hist=(row.get("r_feas") or {}).get("history",[])
            if hist:
                ax.plot([h["samples_per_community"] for h in hist],
                        [h["welfare_upper"]-h["welfare_lower"] for h in hist],marker="o",label=row["algorithm"]); count+=1
        if count:ax.set_xlabel("RR samples per community"); ax.legend(fontsize=7)
        return count>0
    make("adaptive_sampling","Adaptive R-FEAS sampling","Welfare confidence interval width",adaptive)

    def runtime_curve(group_name, xkey, xlabel, ax):
        pool=[r for r in rows if r.get("sweep_group")==group_name] or rows
        any_data=False
        for alg in sorted({r["algorithm"] for r in pool}):
            buckets={}
            for r in pool:
                if r["algorithm"]==alg and r.get(xkey) is not None:buckets.setdefault(r[xkey],[]).append(r.get("algorithm_runtime_seconds",r["runtime_seconds_total"]))
            if len(buckets)>1:
                xs=sorted(buckets); ax.plot(xs,[statistics.mean(buckets[x]) for x in xs],marker="o",label=alg); any_data=True
        if any_data:ax.set_xlabel(xlabel); ax.legend(fontsize=7)
        return any_data
    make("runtime_vs_network_size","Algorithm runtime versus network size","Algorithm runtime (seconds)",
         lambda ax:runtime_curve("network_size","network_nodes","Network nodes",ax))
    make("runtime_vs_rr_samples","Algorithm runtime versus RR sample count","Algorithm runtime (seconds)",
         lambda ax:runtime_curve("rr_sample_budget","rr_samples","RR samples per community",ax))
    make("coverage_imbalance","Community coverage imbalance","Max minus min validation coverage",
         lambda ax:metric_bars("coverage_imbalance_validation",ax))

    def ablation(ax):
        names=["greedy_global_rr","feasibility_first","hfpo_no_pareto","hfpo","hfpo_r_feas_fixed","hfpo_r_feas"]
        return metric_bars("influence_validation_mc",ax,names)
    make("ablation","Ablation of optimization and feasibility components","Validation Monte Carlo spread",ablation)
    (out/"manifest.json").write_text(json.dumps([str(p) for p in outputs],indent=2),encoding="utf-8")
    return outputs
