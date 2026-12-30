# Suggested paper changes from RQ5

> All runs are complete. The paper source is not in this repository, so each item names the section and what to
> change; find the current sentence in Overleaf. Numbers are from [FINDINGS.md](FINDINGS.md).

Priority: **[must]** fixes a claim the new results contradict; **[should]** adds a result a reviewer would ask
for; **[could]** is optional polish.

---

## §6.4 (theory: Lemma 2, Lemma 3, Proposition 3, Table 3)

- [ ] **[must] Say where Lemma 3 applies.** Its bound is vacuous unless ρ < θ(1 − ε_UB), which is 0.36 at c = 4
  (0.20 at c = 3). Every experiment runs at ρ ≥ 0.5 (0.92 on synthetic data). Suggested sentence after Table 3:
  > "Lemma 3 is informative only for strongly derated capacity (ρ < θ(1 − ε), about 0.36 at c = 4); Table 3
  > therefore uses ρ ∈ {0.2, 0.3}. Our experiments run at ρ between 0.5 and 1.0, where the lemma gives no
  > guarantee; Appendix B reports the measured rates instead."
- [ ] **[should] Put measured rates next to the bounds.** Add two columns to Table 3, or a short companion table:
  "measured ε̂" and "measured δ̂" at the paper's operating point. Suggested values:

  | quantity | bound at the paper's settings | measured (FIRM as run) |
  |---|---|---|
  | raw-list failure ε | ε_UB = 0.40 (c = 4) | ε̂ ≤ 0.001 (pivotal); 0.02–0.07 (independent coins) |
  | infeasible Step 3 ILP δ | vacuous (Lemma 3) | δ̂ ≤ 0.05; 73 of 75 configurations never redraw |
  | runs that gave up | — | 0 of 1,500 (75 configurations × 20 runs) |

  Suggested sentence:
  > "The bounds are conservative: Lemma 2 allows a 40% list-failure rate at c = 4, while FIRM's pivotal
  > sampler fails on fewer than 0.1% of lists."
- [ ] **[should] Note that Lemma 2 assumes independent coins.** FIRM runs pivotal sampling, which always draws
  exactly cℓ reviewers, so the "too short" failure mode cannot occur. Suggested sentence:
  > "Lemma 2 is stated for independent coins; the pivotal sampler FIRM uses draws exactly cℓ reviewers, so its
  > failure rate is at most the lemma's (we measure 0.1% vs 2–7% for independent coins)."

## §7.1 (quality, Figure 2, Table 1)

- [ ] **[should] Add the decomposition of FIRM's quality loss.** This is the strongest new point for FIRM. New
  figure `rq5Decomposition.png`. Draft caption:
  > "Where FIRM's quality goes. Per dataset, observed quality as a share of Default's: ILP\* (the best
  > deterministic assignment satisfying every rule), LP\*_rules(Q0) (an upper bound on any rule-following
  > distribution with pair probabilities ≤ Q0; it need not be achievable), and FIRM with each Step 1 objective.
  > Gray bar: ILP\* to FIRM-PLRA."

  Suggested sentence:
  > "The rules alone cost 3–10% of Default's quality (ILP\*). At Q0 = 0.9 FIRM is within one point of
  > LP\*_rules, the best any rule-following method with that cap could do; at Q0 = 0.5 the cap itself accounts
  > for most of the remaining loss on empirical data (12–14 points, against 4–6 for FIRM's own overhead)."
- [ ] **[could] Table 1:** add an ILP\* column (share of Default: 0.90–0.97) as the deterministic rule-following
  reference.

## §7.2 (robustness, Figures 3–4)

- [ ] **[must] Reword the PM-Q comparison.** At matched *realized* robustness, FIRM keeps more quality than
  PM-Q in only 8 of 44 (dataset, level) cells: ICLR, benchmark text (within the CIs) and AAMAS 2015 at low levels. "8 of 10 datasets" holds
  only at equal nominal cap. Suggested replacement:
  > "At equal realized maximum pair probability, FIRM keeps slightly less quality than PM-Q on most datasets
  > (e.g. 0.841 vs 0.872 on adversarial data and 0.773 vs 0.860 on benchmark bids, at 0.5) and more on
> ICLR 2018 (0.854 vs 0.790). The difference
  > is what FIRM pays for satisfying every rule, which PM-Q does not."
- [ ] **[should] State that the cap is honest in practice.** Suggested sentence:
  > "Measured from draws, FIRM's maximum pair probability stays within sampling error of Q0 in 157 of 159
  > configurations (largest excess: 14%)."
- [ ] **[should] Add FIRM's frontier over Q0 and the rule-following baseline.** New figures
  `rq5FrontierAdversarial.png`, `rq5FrontierBenchmark.png` and `rq5FrontierEmpirical.png`. Draft caption:
  > "Quality and robustness as the cap varies. Top: true quality vs cap, with LP\*_rules(Q0) as a dotted upper
  > bound. Bottom: manipulation gain and colluder mass vs true quality for FIRM, PLRA, PM-Q, PM-E (RQ3(a)) and
  > the perturbed ILP\*. Lower is more robust; × marks caps below FIRM's c floor (not run)."
- [ ] **[should] Report the colluding-ring result.** It favors FIRM. Suggested sentence:
  > "Against colluding rings, FIRM beats both PM variants when strong protection is wanted (0.864 vs 0.853
  > and 0.832 at colluder mass 0.75), behind only PLRA, which ignores the rules."
- [ ] **[should] Mention the naive rule-following baseline.** Suggested sentence:
  > "A natural alternative, re-solving ILP\* under random perturbations of the scores, keeps 10–20 points less
  > quality than FIRM at the same maximum pair probability."

## §7.3 (redraws and runtime, Figure 5)

- [ ] **[should] Back "almost every run accepted its first shortlists" with the numbers.** Suggested sentence:
  > "Across 75 dataset–objective configurations, 73 never redrew; the infeasible-ILP rate was at most 5%."
- [ ] **[could] Add a stress result.** Suggested sentence:
  > "Under stress (c = 2, ρ ≥ 0.9), up to 90% of Step 3 ILPs are infeasible and FIRM needs up to 27 attempts,
  > but it never gives up; at c ≥ 4 the rate stays below 10%."

  Figure `rq5Failures.png` could go in Appendix B.

## Appendix B

- [ ] **[should] Add the failure-rate table** (FINDINGS Experiment 5, from `results/failures-log/report.md`)
  and the stress figure `rq5Failures.png`. Draft caption:
  > "Measured redraw rates under stress: fraction of Step 3 ILPs that are infeasible, by c and ρ, for pivotal
  > vs independent coins. Configurations infeasible at Step 1 are omitted."
- [ ] **[could] Add the ILP\* solve details:** ICLR 2018 via lazy constraints with FIRM's best draw as the MIP
  start (incumbent = bound = 0.936 of Default, gap 5.6e-5).

## Discussion / Limitations

- [ ] **[must] Frame PLRA's advantage honestly.** Suggested sentence:
  > "At matched robustness PLRA keeps more quality than FIRM everywhere, but PLRA does not enforce
  > region, seniority or coauthor rules; ILP\* shows those rules alone cost 3–10%."
- [ ] **[should] Note the theory–practice gap** (Lemma 3 vacuous at our operating point; measured rates far
  below the bounds). Present it as future work on tighter analysis for dependent (pivotal) sampling.
- [ ] **[could] Note that RQ3(a)'s PM runs were uncapped**, and that the matched comparisons use each method's
  *realized* robustness, not its nominal parameter.
