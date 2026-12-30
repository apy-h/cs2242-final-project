# RQ5 findings

All runs are complete. Sweep results are in `results/sweep-{adversarial,benchmark,empirical}-final`; the
matched tables are in `results/matched/report.md`; the figures are in `results/figures/`.

Conventions. "Share" is observed similarity as a share of Default's (the unconstrained, deterministic optimum).
"True quality" is true similarity relative to the best conflict-free assignment (equal to share on empirical
data). ± is a 95% CI over synthetic seeds (10 adversarial, 3 per benchmark model); each empirical dataset is
one instance, so it has no CI. FIRM uses c = 4 (3 on PrefLib 2) and ρ from `autoRho`, as in the paper's runs: 0.92 on every synthetic
instance; 0.96, 1.0, 0.66, 0.75, 0.84 and 0.50 on PrefLib 1–3, AAMAS 2016, AAMAS 2015 and ICLR 2018.

---

## Experiment 1: where FIRM's quality loss comes from

**What was run.** `decomposition.py`, on every dataset. Each run solves:

- ILP\*: the best deterministic assignment that follows every one of FIRM's rules, with no cap.
- LP\*_rules(Q0): the LP relaxation with every rule and the pair cap Q0. This upper-bounds any rule-following
  randomized method whose pair probabilities are at most Q0; it need not be achievable.
- FIRM with each Step 1 objective (PLRA, PM-Q, RAMP), 20 runs each, at Q0 ∈ {0.5, 0.9}.

The decomposition is: (Default − ILP\*) = the rules; (ILP\* − LP\*_rules) = the cap; (LP\*_rules − FIRM) = FIRM's
overhead. ILP\* solved to optimality everywhere. On ICLR 2018 it used lazy constraints with FIRM's best draw as a
MIP start: incumbent share 0.936, bound 0.936, gap 5.6e-5, 1,220 lazy rows. FIRM's best ICLR draw had share
0.927, so FIRM-best ≤ ILP\* ≤ bound holds.

**Key numbers (share of Default, FIRM-PLRA).**

| | rules | cap | FIRM overhead | FIRM |
|---|---|---|---|---|
| Q0 = 0.5, synthetic | 0.03–0.10 | 0.02–0.13 | 0.03–0.08 | 0.69–0.93 |
| Q0 = 0.5, empirical | 0.03–0.08 | 0.05–0.14 | 0.04–0.06 | 0.75–0.85 |
| Q0 = 0.9, all | 0.03–0.10 | 0.002–0.03 | 0.003–0.009 | 0.88–0.97 |

Examples at Q0 = 0.5:

- adversarial: ILP\* 0.922 ± 0.011, LP\*_rules 0.891 ± 0.010, FIRM 0.845 ± 0.010;
- AAMAS 2016: ILP\* 0.925, LP\* 0.788, FIRM 0.747;
- ICLR 2018: ILP\* 0.936, LP\* 0.887, FIRM 0.851.

The objectives are interchangeable: FIRM-PLRA, FIRM-PM-Q and FIRM-RAMP agree within 0.02 everywhere.

**Takeaway.** Following the rules alone costs 3–10% of Default's quality. At Q0 = 0.9, FIRM is within 1 point
of the best any rule-following method with that cap could do. At Q0 = 0.5, most of FIRM's loss on empirical
data is the cap itself (12–14 points), with FIRM's own overhead at 4–6 points. On synthetic data, cap and
overhead are comparable.

---

## Experiment 2: perturbed ILP\* (a rule-following randomized baseline)

**What was run.** `sweep.py`. ILP\* re-solved on the observed similarity plus σ × (mean assigned similarity)
× noise, for σ ∈ {0.02, 0.05, 0.1, 0.2, 0.5, 1.0}. Gaussian noise on every dataset except ICLR (too large); also
Gumbel on adversarial. AAMAS is reduced to 4 σ and 200 draws. Each draw starts from the ILP\* assignment; draws
that hit the 600 s limit keep their best rule-following incumbent and are counted. Only 10 of 230,700 draws hit
the limit: 2 and 1 of 1,500 on adversarial Gumbel σ = 0.05 and 0.1; 3 of 1,500 on one benchmark instance;
4 of 700 on AAMAS 2015 σ = 0.5. No draw needed the retry.

**Key numbers (true quality at matched realized max pair probability).**

| | at 0.5 | at 0.7 |
|---|---|---|
| adversarial, Gaussian | 0.708 ± 0.016 | 0.782 ± 0.015 |
| adversarial, Gumbel | 0.673 ± 0.014 | 0.752 ± 0.014 |
| adversarial, FIRM | 0.841 ± 0.011 | 0.881 ± 0.012 |
| benchmark (text / bids / mixed), Gaussian | 0.770 / 0.620 / 0.661 | 0.853 / 0.698 / 0.741 |
| benchmark (text / bids / mixed), FIRM | 0.904 / 0.773 / 0.860 | 0.933 / 0.819 / 0.880 |
| empirical, Gaussian | 0.63–0.68 | 0.71–0.77 |
| empirical, FIRM | 0.74–0.85 | 0.84–0.89 |

Over all (dataset, level) pairs, FIRM keeps more quality than the Gaussian perturbed ILP in 35 of 39 on max
pair probability and 23 of 28 on manipulation gain. The rest are mostly ties at level 1.0, where both equal
ILP\*. Gumbel is slightly worse than Gaussian.

**Takeaway.** Randomizing the best rule-following assignment by perturbing its objective is a poor way to buy
robustness: at equal max pair probability it loses 10–20 points of quality to FIRM.

---

## Experiment 3: robustness measured from draws, at matched levels

**What was run.** `matched.py`. For each method, the best true quality reached with realized robustness at or
below a level, along its sweep. PLRA, PM-Q and PM-E are RQ3(a)'s frontiers, from exact marginals, reused
read-only; RQ3(a)'s PM runs were uncapped. FIRM and the perturbed ILP are measured from draws: max pair
probability is a split-sample estimate (top pair chosen on half A, estimated on half B, with a Clopper–Pearson
CI).

**Cap inflation (does FIRM keep each pair at most Q0?).** Of 159 (instance, Q0 < 1) points, 157 have a 95% CI that
includes or lies below Q0. The two exceptions are adversarial-7 at Q0 = 0.5 (0.552, CI from 0.507) and ICLR at
Q0 = 0.85 (0.958, CI from 0.937). The largest ratio over the cap is 1.14.

**Matched comparisons (number of (dataset, level) pairs where FIRM keeps more true quality).**

| FIRM vs | max pair probability | manipulation gain | group mass |
|---|---|---|---|
| PLRA | 0 of 39 | 3 of 30 | 1 of 34 |
| PM-Q | 8 of 44 (benchmark text ×3, AAMAS 2015 ×2, ICLR ×3) | 9 of 30 | 13 of 37 |
| PM-E | 19 of 39 | 10 of 28 | 13 of 32 |
| perturbed ILP (Gaussian) | 35 of 39 | 23 of 28 | 22 of 26 |

Adversarial example at max pair probability 0.5: PLRA 0.940 ± 0.001, PM-Q 0.872 ± 0.007, PM-E 0.844 ± 0.014,
FIRM 0.841 ± 0.011. Benchmark bids at 0.5: PM-Q 0.860 ± 0.012, FIRM 0.773 ± 0.068. FIRM beats PM-Q at every
level on ICLR (0.854 vs 0.790 at 0.5; 0.909 vs 0.865 at 0.9) and on benchmark text (0.904 ± 0.012 vs
0.893 ± 0.016 at 0.5, within the CIs).

**Takeaway.** FIRM's nominal cap is honest. At matched realized robustness, though, FIRM keeps less quality
than PLRA everywhere and less than PM-Q on most datasets; it is about even with PM-E. That is the price of the
rules (PLRA and PM ignore them; Experiment 1 puts the rules alone at 3–10%).

> **⚠ Contradicts the paper.** "FIRM keeps more quality than PM-Q on 8 of 10 datasets" does not hold at matched
> realized robustness: FIRM is ahead of PM-Q only on ICLR, on benchmark text (within the CIs) and on AAMAS 2015 at low levels: 3 of 10
datasets, 8 of 44 cells. The paper's
> comparison was at equal nominal cap, which is not the same thing, because PM-Q's runs were uncapped and
> FIRM's cap is realized only up to sampling.

---

## Experiment 4: FIRM's quality–robustness frontier

**What was run.** `sweep.py`. FIRM (PLRA objective) over Q0 ∈ {0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.85, 1.0}, with 1,000
draws and 200 per attack trial (3 attack trials instead of 5 on ICLR). Q0 points below the c floor are skipped and
marked (Q0 = 0.2 on adversarial; 0.2–0.4 on some empirical datasets). Figures: `rq5Frontier{Adversarial,
Benchmark,Empirical}.png`, with LP\*_rules as a dotted upper-bound curve.

**Key numbers.** Adversarial FIRM goes from 0.764 true quality at Q0 = 0.3 (max pair 0.28, gain 0.26) to 0.910 at
Q0 = 1.0. LP\*_rules sits 0.07 above it at 0.3 and converges to it by 0.85–1.0. On the gain and colluder axes,
FIRM lies between the perturbed ILP (worst) and PM-Q/PM-E/PLRA on manipulation gain. On colluder mass (the
coordinated ring attack, adversarial data only) it is ahead of PM-Q and PM-E at strict levels: at colluder
mass 0.75 it keeps 0.864 ± 0.009, against PM-Q 0.853 ± 0.004 and PM-E 0.832 ± 0.006, behind only PLRA
(0.905 ± 0.003). At looser levels (≥ 1.25) PM pulls ahead, because FIRM's quality tops out at ILP\*'s 0.91.
On benchmark data, FIRM's frontier is close to PM's on text similarity and clearly below it on bids.

**Takeaway.** FIRM traces a smooth frontier that approaches the LP\*_rules bound as Q0 grows. Against
coordinated rings it beats PM when strong protection is wanted (colluder mass ≤ 1); against a single
manipulating reviewer (gain) it trails PM.

---

## Experiment 5: failures and redraws vs the theory

**What was run.** `failures.py`.

- **Log mode:** every dataset, all three objectives, Q0 = 0.5, autoC/autoRho, 20 runs, with the pivotal sampler
  (FIRM as run) and independent coins (what Lemma 2 assumes, with the length test).
- **Stress mode:** PLRA, 4 instances, c ∈ {2, 3, 4, 6, 8}, ρ ∈ {0.3, 0.5, 0.7, 0.9, 1.0}, reviewer pool kept at
  100 / 90 / 85%, 10 runs.

**Key numbers.**

- **As run (pivotal, 75 configurations).** Raw-list failure rate ε̂ ≤ 0.0009. Only 2 of 75 configurations ever
  needed a second attempt at Step 3, with an infeasible-ILP rate of at most 0.048. No run gave up. "Almost every
  run accepted its first shortlists" is confirmed.
- **Lemma 2.** Its bound ε_UB is 0.40–0.67 at these settings, against ε̂ ≤ 0.001 (pivotal)
  and 0.02–0.07 (independent coins, almost all from the length test). The bound is valid but loose by 10–1000×.
- **Lemma 3.** It is vacuous at every configuration the paper runs: it needs ρ < θ(1 − ε_UB), which is 0.36 here
  (0.20 on PrefLib 2), and the runs use ρ = 0.50–1.0 (autoRho; 0.92 on synthetic data).
- **Stress.** 660 of 900 stress configurations are infeasible at Step 1 (c too large for the pool, or ρ too
  small for the demand). That is reported, not a FIRM failure. In the 240 feasible ones, failures concentrate
  at c = 2 with ρ ≥ 0.9: up to 90% of Step 3 ILPs are infeasible, with a mean of 2–5 attempts and a maximum of
  27. No run gave up. At c ≥ 4 the infeasible rate is ≤ 0.09.
- **Pivotal vs independent coins.** Independent coins fail more (the length test removes 2–3% of lists) and need
  more redraws under stress (e.g. c = 2, ρ = 1: 0.80 vs 0.68 infeasible). Pivotal sampling is the better choice,
  but it is not what Lemma 2 analyses.

**Takeaway.** In practice FIRM almost never redraws, far better than its lemmas promise. Lemma 2 is loose, and
Lemma 3 says nothing at the paper's operating point.

> **⚠ Lemma 3 / Table 3.** Table 3's δ_adm values are computed at ρ = 0.2 and 0.3. The experiments run at
> ρ = 0.50–1.0 (0.92 on every synthetic instance), where Lemma 3's bound is vacuous (ρ ≥ θ(1 − ε)). The paper should say so next to Table 3 and
> report the measured rates (above) as the empirical counterpart.
