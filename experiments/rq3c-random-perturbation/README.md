# RQ3(c): randomized perturbation functions

**Question.** Does randomizing PM's concave perturbation function bring runtime or robustness benefits,
like choosing a random hash function for a hash table?

## The analogy, and where it breaks

- **Hashing.** With a fixed, public hash function, an adversary picks keys that all collide. If the hash is
  drawn at random *after* the keys are fixed, every input gets good expected cost.
- **PM.** f(x) = x − βx² is public, so a manipulator can compute PM's output offline and choose the most
  profitable score inflation. If f is drawn at random *after* bids, they must commit without knowing f.

**Prediction 1 (runtime): no benefit.** Every arm is still one PM solve per assignment.

**Prediction 2 (expected gain).** A manipulator's chance of getting a paper is *linear* in the
randomness. So with a random global β, their expected gain equals that of one deterministic algorithm,
**A_mix**: the average of the fixed-β probability matrices. Randomizing β alone can only beat every fixed β
if averaging helps, i.e. if different β's have different weak spots.

**Where it can differ: joint events.** BvN-rounding each drawn matrix gives different *joint* behavior
than rounding the averaged matrix once. Joint events include a coordinated group hitting its target, or a
collusion ring landing a reviewer. A_mix is included to isolate exactly this.

## Arms (`randomPerturbation.py`)

| Arm | What | The attacker knows |
|---|---|---|
| fixed β | PM-Q at β ∈ {0.1, 0.25, 0.5, 0.75, 1} (today's PM) | β |
| PLRA | PLRA at Q ∈ {0.3, 0.4, 0.5, 0.7, 1} (reference frontier) | Q |
| **random β** | β drawn uniformly from the fixed grid after bids (the "random hash function") | the family, not the draw |
| A_mix | the deterministic average of the fixed-β matrices | everything |
| **per-pair β** | every pair gets its own β ~ U[0.1, 1]: a random concave function per pair (5 draws) | the family, not the draw |

All solves use `perturbation.solvePmq`: PM-Q in gurobipy's matrix API with a scalar or per-pair β. With a
scalar β it matches `PM/python/algorithms.py` PMQ exactly (tested).

**Attacks**, each a target paper plus the reviewers who raise their score on it to 1:
- 8 single-reviewer inflations of mid-ranked pairs (as in RQ1);
- 4 coordinated 3-reviewer inflations.

ICLR uses 4 and 2. Attacks come from `shared/attackTrials.drawTrials` on every kind of data and never use
conflicted pairs or, on instances with planted rings, ring members.

**Metrics:**

| Metric | Meaning |
|---|---|
| `worstGain` | max over attacks of the *expected* extra attackers on the target. The attacker best-responds to the family without seeing the draw. |
| `awareWorstGain` | the same, but the attacker sees the draw first. `valueOfHidingF` = the difference: **the hashing benefit**. |
| `groupHitProb` | max over coordinated attacks of P(≥ 1 attacker on the target), from 100 BvN draws |
| `ringHitProb` | P(a planted ring lands a colluder) (adversarial only, RQ1's rings, 200 BvN draws) |
| `colluderMass` | expected colluders on a ring paper (adversarial only) |

Each random arm is compared with the fixed-β and PLRA frontiers, interpolated at **its own quality**.

**Data:** the canonical instances of every kind (`shared/instances.suite`), chosen with `--data`
(default: all three, in one run):
- adversarial: synthetic with planted collusion rings, seeds 0–9 at 100 papers × 60 reviewers;
- benchmark: synthetic, observed through the text, bids and mixed similarity models, seeds 0–2 of each
  at 200 × 120;
- empirical: the six datasets, PrefLib 1–3, AAMAS 2016, AAMAS 2015, and ICLR 2018 with its real conflicts.

`--quick` uses the quick suite (one 40 × 24 seed per synthetic setting, PrefLib 1–2) with few draws and
attacks. The CSV's `dataset` column holds the shared dataset key (`adversarial`, `benchmark text|bids|mixed`,
or the empirical name) and `kind` the instance kind. Reports and the figure list datasets in
`figureStyle.DATA_ORDER`; adversarial and benchmark rows average over seeds.

## Running

```bash
.venv/bin/python experiments/rq3c-random-perturbation/randomPerturbation.py --quick                            # quick suite, all kinds
.venv/bin/python experiments/rq3c-random-perturbation/randomPerturbation.py --data adversarial benchmark empirical --out experiments/rq3c-random-perturbation/results/main
.venv/bin/python experiments/rq3c-random-perturbation/randomPerturbation.py --report experiments/rq3c-random-perturbation/results/main   # rebuild report.md from rq3c.csv
.venv/bin/python experiments/rq3c-random-perturbation/hidingFigure.py                                         # value of hiding f -> results/figures/rq3cHiding.png
cd experiments/rq3c-random-perturbation && ../../.venv/bin/python -m pytest -q
```

## Results

**These results predate the shared instance suite.** `results/main` was produced by the earlier script:
5 adversarial seeds (100 × 60, called `synthetic` in its CSV) plus all 6 empirical datasets, with
single-reviewer attacks on adversarial instances drawn by a since-removed honest-reviewer generator and group attacks
that could include ring members. It has no benchmark rows. Its report and figure have been regenerated with
the current labels and dataset order only; the numbers are unchanged.

Full tables are in `results/main/report.md`. Gains count expected attackers on the target paper; lower is
more robust. "Same quality" means the fixed-β or PLRA frontier interpolated at the random arm's own quality.

ICLR's per-pair-β row was recomputed separately with the same seed, after a dropped connection to Gurobi's
license server cut off the end of the full run.

| | adversarial | PrefLib 1 | PrefLib 2 | PrefLib 3 | AAMAS 2016 | AAMAS 2015 | ICLR 2018 |
|---|---|---|---|---|---|---|---|
| quality of random β | 0.90 | 0.88 | 0.89 | 0.90 | 0.86 | 0.87 | 0.88 |
| worstGain: random β (= A_mix) | 1.47 | 1.62 | 1.56 | 2.11 | 2.11 | 2.13 | 2.39 |
| worstGain: fixed β, same quality | 1.27 | 1.86 | 1.70 | 2.05 | 2.00 | 2.19 | 2.75 |
| worstGain: PLRA, same quality | **1.11** | 1.88 | **1.28** | **1.83** | **1.80** | **1.74** | **1.20** |
| groupHitProb: random β | 0.85 | 0.96 | 0.94 | 0.94 | 0.96 | 0.95 | 0.98 |
| groupHitProb: A_mix | 0.93 | 0.98 | 0.99 | 1.00 | 1.00 | 0.98 | 1.00 |
| groupHitProb: fixed β, same quality | 0.88 | 0.99 | 0.99 | 0.99 | 1.00 | 0.99 | 1.00 |
| valueOfHidingF: random β / per-pair β | 0.02 / 0.15 | 0.03 / 0.17 | 0.02 / 0.07 | 0.01 / 0 | 0.01 / 0.04 | 0.01 / 0.14 | 0 / 0.003 |

1. **Runtime: no benefit, as predicted.** Every random arm costs one PM-Q solve per assignment, the same
   as fixed β (ICLR: ~27 s; PLRA's LP takes ~9 s).
2. **Expected manipulation gain: random β is exactly A_mix.** Against fixed β at the same quality it wins
   on 4 datasets and loses on 3. It wins only where the fixed-β frontier is bent (e.g. PrefLib 1, where β
   from 0.1 to 0.5 all allow gain ≈ 2), so averaging two ends beats the middle. That is a convexification
   effect, not a hashing effect.
3. **Joint events: the one real benefit.** Random β lowers the chance that a coordinated 3-reviewer group
   lands its target on all 7 datasets:
   - relative to A_mix (0.85 vs 0.93 on adversarial instances);
   - relative to fixed β at the same quality.

   Rounding each drawn matrix separately sometimes makes a draw that excludes the whole group. Rounding
   the average never does. The effect is small on empirical data (0.01–0.05), and planted collusion rings do
   not benefit (0.78 vs fixed β 0.78).
4. **Hiding f is worth almost nothing.** An attacker who sees the drawn β gains only 0.00–0.03 more than one
   who doesn't, because the most profitable attack is the same under every β. Per-pair β hides more
   (up to 0.17) but is no more robust than fixed β at the same quality.
5. **PLRA still dominates on worst-case gain.** At the same quality, PLRA has a lower worstGain than every PM
   variant on 6 of 7 datasets. It also has a lower ring-hit probability on adversarial instances (0.64 vs 0.78). The
   only exception is PrefLib 1. Its cap bounds every pair directly, which is what an attacker exploits.

**Answer to RQ3(c):** randomizing the perturbation function gives no runtime benefit. Its only robustness
benefit is a small reduction in coordinated-group success. The hashing analogy breaks down because an
attacker's best move does not depend on which concave function is drawn.
