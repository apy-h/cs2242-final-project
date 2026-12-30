"""
RQ5 figures (figureStyle conventions; each figure's caption says what its intervals are):

- rq5Frontier<Kind>.png (experiment 4): one column per dataset. Top row: true quality against the cap (FIRM's
  Q0, PLRA's Q), with LP*_rules(Q0), an upper bound and not an achievable optimum, ILP* and Default as
  references; skipped FIRM caps (below the c floor) are marked x on the axis. Rows 2-3: manipulation gain and
  colluders per ring paper (adversarial) / group members on the target paper (elsewhere) against true quality,
  for PLRA, PM-Q, PM-E (RQ3(a)'s sweeps), FIRM and the perturbed ILP*. Points are means over the column's
  instances at each parameter value.
- rq5CapInflation.png (experiment 3): FIRM's realized max pair probability against nominal Q0; the perturbed
  ILP*'s against sigma.
- rq5Decomposition.png (experiment 1): per dataset, Default, ILP*, LP*_rules(Q0) and FIRM (three Step-1
  objectives), as a share of Default's observed quality, at Q0 = 0.5 and 0.9.
- rq5Failures.png (experiment 5): measured list-failure and ILP-redraw rates over the stress sweep, with
  Lemma 2's bound.

Usage (repo root):
    .venv/bin/python experiments/rq5-fair-comparison/figures.py [--quick]
"""

import argparse
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import experimentPaths  # noqa: E402,F401
from figureStyle import dataColor, dataLabel, methodColor, orderData, savePng  # noqa: E402
from firmTheory import lemma2Terms  # noqa: E402
from instances import KINDS  # noqa: E402
from matched import TEXT_FIELDS, loadFrontiers  # noqa: E402
from reporting import loadRows, meanCi  # noqa: E402

HERE = Path(__file__).resolve().parent
FAMILIES = [("PLRA", "PLRA (cap $Q$)", methodColor("PLRA"), "-"), ("PM-Q", "PM-Q", methodColor("PM-Q"), "-"),
            ("PM-E", "PM-E", methodColor("PM-E"), "-"), ("FIRM", "FIRM (cap $Q_0$)", "#111111", "-"),
            ("perturbed-ILP-gaussian", "Perturbed ILP* (Gaussian)", "#8c564b", "--"),
            ("perturbed-ILP-gumbel", "Perturbed ILP* (Gumbel)", "#bcbd22", "--")]
OBJECTIVE_COLORS = {"FIRM-PLRA": methodColor("PLRA"), "FIRM-PM-Q": methodColor("PM-Q"),
                    "FIRM-RAMP": methodColor("RAMP")}


def curve(rows, family, xKey, yKey):
    """Mean (x, y) over instances at each parameter value of one family, in parameter order."""
    byParam = defaultdict(list)
    for r in rows:
        if r["family"] == family and np.isfinite(r.get(xKey, np.nan)) and np.isfinite(r.get(yKey, np.nan)):
            byParam[r["param"]].append((r[xKey], r[yKey]))
    params = sorted(byParam)
    return params, np.array([np.mean(byParam[p], axis=0) for p in params]).reshape(-1, 2)


def frontierFigure(kind, rows, decomposition, outPath):
    datasets = orderData({r["dataset"] for r in rows})
    attack = ("colluderMass", "Colluders per ring paper") if kind == "adversarial" else \
        ("groupMass", "Group members on target paper")
    fig, axes = plt.subplots(3, len(datasets), figsize=(2.6 * len(datasets) + 0.6, 7.2), squeeze=False,
                             layout="constrained")
    for col, dataset in enumerate(datasets):
        subset = [r for r in rows if r["dataset"] == dataset]
        top = axes[0, col]
        params, xy = curve(subset, "FIRM", "param", "trueQuality")
        if len(params):
            top.plot(params, xy[:, 1], "-o", color="#111111", markersize=2.5, linewidth=1.6, label="FIRM (cap $Q_0$)")
        params, xy = curve(subset, "PLRA", "param", "trueQuality")
        if len(params):
            top.plot(params, xy[:, 1], "-o", color=methodColor("PLRA"), markersize=2.5, linewidth=1.0,
                     label="PLRA (cap $Q$)")
        skipped = sorted({r["param"] for r in subset if r["family"] == "FIRM" and r.get("skippedRow")})
        ref = defaultdict(list)
        for r in decomposition:
            if r["dataset"] == dataset and np.isfinite(r["trueQuality"]):
                ref[r["method"], r["Q0"]].append(r["trueQuality"])
        lp = sorted((q, np.mean(v)) for (m, q), v in ref.items() if m == "LP*rules")
        if lp:
            top.plot(*zip(*lp), ":", color="0.2", linewidth=1.4, label="LP*$_{rules}$($Q_0$) (upper bound)")
        for method, style in (("ILP*", (0, (4, 2))), ("Default", (0, (1, 3)))):
            values = [np.mean(v) for (m, _), v in ref.items() if m == method]
            if values:
                top.axhline(values[0], color="0.45", linestyle=style, linewidth=1, label=method)
        top.set_xlabel("cap ($Q_0$ / $Q$)", fontsize=7)
        for q in skipped:
            top.plot(q, top.get_ylim()[0], "x", color="0.5", clip_on=False)
        top.set_title(dataLabel(dataset), fontsize=8)
        for row, (key, label) in enumerate((("manipulationGain", "Manipulation gain"), attack), start=1):
            ax = axes[row, col]
            for family, name, color, style in FAMILIES:
                _, xy = curve(subset, family, "trueQuality", key)
                if len(xy):
                    ax.plot(xy[:, 0], xy[:, 1], style, marker="o", markersize=2.5, color=color, label=name,
                            linewidth=1.6 if family == "FIRM" else 1.0)
            ax.set_xlabel("True quality", fontsize=7)
            if col == 0:
                ax.set_ylabel(f"{label}\n(lower = more robust)", fontsize=7)
        for ax in axes[:, col]:
            ax.tick_params(labelsize=6)
            ax.grid(linewidth=0.3, alpha=0.5)
    axes[0, 0].set_ylabel("True quality", fontsize=7)
    handles = {}
    for ax in axes.ravel():
        for h, label in zip(*ax.get_legend_handles_labels()):
            handles.setdefault(label, h)
    fig.legend(handles.values(), handles.keys(), loc="outside upper center", ncols=5, fontsize=6.5, frameon=False)
    savePng(fig, outPath, caption="No error bars: points are means over the column's instances at each parameter "
                                  "value. x on the cap axis: FIRM cap below its c floor (not run).")


def capInflationFigure(rows, outPath):
    fig, (left, right) = plt.subplots(1, 2, figsize=(8, 3.2), layout="constrained")
    for dataset in orderData({r["dataset"] for r in rows}):
        firm = [r for r in rows if r["dataset"] == dataset and r["family"] == "FIRM"]
        byQ = defaultdict(list)
        for r in firm:
            byQ[r["param"]].append(r)
        qs = sorted(byQ)
        if qs:
            means = [np.mean([r["maxPairProb"] for r in byQ[q]]) for q in qs]
            low = [np.min([r["maxPairProbLow"] for r in byQ[q]]) for q in qs]
            high = [np.max([r["maxPairProbHigh"] for r in byQ[q]]) for q in qs]
            left.errorbar(qs, means, yerr=[np.subtract(means, low), np.subtract(high, means)], fmt="-o",
                          markersize=3, capsize=2, linewidth=1, color=dataColor(dataset), label=dataLabel(dataset))
        for family, style in (("perturbed-ILP-gaussian", "-o"), ("perturbed-ILP-gumbel", "--s")):
            pert = defaultdict(list)
            for r in rows:
                if r["dataset"] == dataset and r["family"] == family:
                    pert[r["param"]].append(r["maxPairProb"])
            if pert:
                sigmas = sorted(pert)
                right.plot(sigmas, [np.mean(pert[s]) for s in sigmas], style, markersize=3, linewidth=1,
                           color=dataColor(dataset), label=f"{dataLabel(dataset)}" + (" (Gumbel)" if "gumbel" in family else ""))
    left.plot([0, 1], [0, 1], color="0.5", linewidth=0.8, linestyle=":", label="realized = nominal")
    left.set_xlabel("Nominal cap $Q_0$", fontsize=8)
    left.set_ylabel("Realized max pair probability", fontsize=8)
    left.set_title("FIRM", fontsize=9)
    right.set_xscale("log")
    right.set_xlabel("$\\sigma$ (× mean similarity of Default's pairs)", fontsize=8)
    right.set_title("Perturbed ILP* (no cap)", fontsize=9)
    for ax in (left, right):
        ax.set_ylim(0, 1.05)
        ax.grid(linewidth=0.3, alpha=0.5)
        ax.tick_params(labelsize=7)
        ax.legend(fontsize=5.5, frameon=False)
    savePng(fig, outPath, caption="FIRM: split-sample estimate (top pair chosen on half the draws, estimated on the "
                                  "other half), mean over instances; bars span the instances' 95% Clopper-Pearson "
                                  "intervals. Perturbed ILP*: same estimate, no bars.")


def decompositionFigure(rows, outPath):
    q0s = sorted({r["Q0"] for r in rows if r["method"].startswith("FIRM")})
    datasets = orderData({r["dataset"] for r in rows})
    fig, axes = plt.subplots(1, len(q0s), figsize=(3.6 * len(q0s), 0.32 * len(datasets) + 1.4), sharey=True,
                             squeeze=False, layout="constrained")
    y = np.arange(len(datasets))[::-1]

    def value(dataset, method, q0=None):
        values = [r["share"] for r in rows if r["dataset"] == dataset and r["method"] == method
                  and (q0 is None or r["Q0"] == q0) and np.isfinite(r["share"])]
        return np.mean(values) if values else np.nan

    for ax, q0 in zip(axes[0], q0s):
        star = [value(d, "ILP*") for d in datasets]
        lp = [value(d, "LP*rules", q0) for d in datasets]
        ax.hlines(y, [value(d, "FIRM-PLRA", q0) for d in datasets], star, color="0.8", linewidth=3, zorder=1)
        ax.scatter(star, y, marker="D", s=22, color="0.25", label="ILP* (rules, deterministic)", zorder=3)
        ax.scatter(lp, y, marker="^", s=26, facecolors="white", edgecolors="0.25",
                   label=f"LP*$_{{rules}}$($Q_0$) (upper bound)", zorder=3)
        for offset, (method, color) in zip((-0.18, 0, 0.18), OBJECTIVE_COLORS.items()):
            ax.scatter([value(d, method, q0) for d in datasets], y + offset, s=16, color=color,
                       label=method, zorder=4)
        ax.axvline(1.0, color="0.6", linestyle=":", linewidth=0.8)
        ax.set_title(f"$Q_0$ = {q0:g}", fontsize=9)
        ax.set_xlabel("Quality (share of Default's, observed)", fontsize=8)
        ax.grid(axis="x", linewidth=0.3, alpha=0.5)
        ax.tick_params(labelsize=7)
    axes[0, 0].set_yticks(y, [dataLabel(d) for d in datasets], fontsize=7)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside upper center", ncols=3, fontsize=6.5, frameon=False)
    savePng(fig, outPath, caption="No error bars: means over instances (synthetic) and over FIRM's runs. Gray bar: "
                                  "ILP* to FIRM-PLRA. LP*_rules bounds any rule-following distribution with pair "
                                  "probabilities <= Q0; it need not be achievable.")


def failuresFigure(rows, outPath):
    ok = [r for r in rows if r["status"] == "ok"]
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.0), layout="constrained")
    for sampler, style in (("pivotal", "-o"), ("independent", "--s")):
        byC = defaultdict(list)
        for r in ok:
            if r["sampler"] == sampler and r["keep"] == 1.0 and r["rho"] == 1.0:
                byC[r["c"]].append(r["epsHat"])
        cs = sorted(byC)
        axes[0].plot(cs, [np.mean(byC[c]) for c in cs], style, markersize=3, label=f"measured, {sampler}")
    cs = sorted({r["c"] for r in rows})
    if cs:
        ell = int(rows[0]["ellp"])
        axes[0].plot(cs, [lemma2Terms(c, ell, int(rows[0]["numRegions"]))["epsUB"] for c in cs], ":k",
                     label="Lemma 2 bound $\\varepsilon_{UB}$")
    axes[0].set_xlabel("oversampling $c$", fontsize=8)
    axes[0].set_ylabel("list failure rate $\\hat\\varepsilon$", fontsize=8)
    axes[0].set_yscale("symlog", linthresh=1e-3)
    for panel, (key, xLabel, filterKey, filterValue) in enumerate(
            ((("rho", "derating $\\rho$ (keep = 1)", "keep", 1.0)), (("keep", "share of reviewers kept ($\\rho$ = 1)", "rho", 1.0))),
            start=1):
        ax = axes[panel]
        for c in cs:
            byX = defaultdict(list)
            for r in rows:
                if r["c"] == c and r["sampler"] == "pivotal" and r[filterKey] == filterValue:
                    byX[r[key]].append(np.nan if r["status"] != "ok" else r["deltaHat"])
            xs = sorted(byX)
            ax.plot(xs, [np.nanmean(byX[x]) if not np.all(np.isnan(byX[x])) else np.nan for x in xs], "-o",
                    markersize=3, label=f"c = {c:g}")
        ax.set_xlabel(xLabel, fontsize=8)
        ax.set_ylabel("ILP redraw rate $\\hat\\delta$ (pivotal)", fontsize=8)
    for ax in axes:
        ax.grid(linewidth=0.3, alpha=0.5)
        ax.tick_params(labelsize=7)
        ax.legend(fontsize=6, frameon=False)
    savePng(fig, outPath, caption="No error bars: means over the stress instances (adversarial seeds 0-2, one benchmark "
                                  "seed per observation). Gaps: Step 1 infeasible (derated capacity below demand).")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--sweep-suffix", dest="sweepSuffix", default="",
                        help="read results/sweep-<kind><suffix>, e.g. -resumed (sweep.py --resume-from)")
    args = parser.parse_args(argv)
    suffix = "-quick" if args.quick else ""
    results = HERE / "results"
    args.out = args.out or results / f"figures{suffix}"
    args.out.mkdir(parents=True, exist_ok=True)
    decompositionPath = results / f"decomposition{suffix}" / "decomposition.csv"
    decomposition = loadRows(decompositionPath, TEXT_FIELDS + ("method", "status")) if decompositionPath.exists() else []
    for r in decomposition:
        r["Q0"] = r["Q0"] if np.isfinite(r["Q0"]) else None
    allRows = []
    for kind in KINDS:
        sweepDir = results / f"sweep-{kind}{suffix or args.sweepSuffix}"
        if not (sweepDir / "frontier.csv").exists():
            continue
        skipped = [r for r in loadRows(sweepDir / "frontier.csv", TEXT_FIELDS) if r.get("skipped")]
        rows = loadFrontiers(kind, sweepDir) + [{**r, "skippedRow": True} for r in skipped]
        allRows += rows
        frontierFigure(kind, rows, decomposition, args.out / f"rq5Frontier{kind.capitalize()}.png")
    if allRows:
        capInflationFigure([r for r in allRows if r.get("source") == "RQ5" and not r.get("skippedRow")],
                           args.out / "rq5CapInflation.png")
    if decomposition:
        decompositionFigure(decomposition, args.out / "rq5Decomposition.png")
    for mode in ("stress",):
        path = results / f"failures-{mode}{suffix}" / "failures.csv"
        if path.exists():
            failuresFigure(loadRows(path, TEXT_FIELDS + ("objective", "sampler", "status")), args.out / "rq5Failures.png")


if __name__ == "__main__":
    main()
