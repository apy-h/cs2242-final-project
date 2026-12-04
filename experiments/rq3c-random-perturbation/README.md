# RQ3(c): does randomizing PM's perturbation function help, like a random hash function?

## Question

Randomized reviewer assignment first computes a **marginal matrix** x, where x[p, r] is the probability
that reviewer r reviews paper p. It then samples one concrete assignment with those probabilities, using
**BvN sampling** (Birkhoff–von Neumann rounding: it draws an integral assignment whose pair probabilities
equal x).

**PM-Q** (Perturbed Maximization with a quadratic perturbation; Xu et al., NeurIPS 2023) computes x by
maximizing Σ s[p, r] · (x[p, r] − β · x[p, r]²) over the feasible matrices, where s is the similarity.
- The **perturbation function** is f(x) = x − βx². It is concave, so it rewards spreading probability.
- **β** sets its strength. A larger β spreads each paper's probability over more reviewers, at some cost
  in total similarity.

Does randomizing f bring runtime or robustness benefits, the way choosing a random hash function does
for a hash table?

### The analogy, and where it breaks

- **Hashing.** With a fixed, public hash function, an adversary picks keys that all collide. If the hash is
  drawn at random *after* the keys are fixed, every input gets good expected cost.
- **PM.** f is public, so a manipulator can compute PM's output offline and choose the most profitable
  score inflation. If f is drawn at random *after* bids, they must commit without knowing f.

**Prediction 1 (runtime): no benefit.** Every arm is still one PM solve per assignment.

**Prediction 2 (expected gain).** A manipulator's chance of getting a paper is *linear* in the
randomness. So with a random global β, their expected gain equals that of one deterministic algorithm,
**A_mix**: the average of the fixed-β probability matrices. Randomizing β alone can only beat every fixed β
if averaging helps, i.e. if different β's have different weak spots.

**Where it can differ: joint events.** BvN-rounding each drawn matrix gives different *joint* behavior
than rounding the averaged matrix once. Joint events include a coordinated group hitting its target, or a
collusion ring landing a reviewer. A_mix is included to isolate exactly this.

## Method

### Arms (`randomPerturbation.py`)

An **arm** is one way of producing x. All arms run on the reported similarity with conflicted pairs set
to 0; the PM-Q arms use the cap Q = 1.

- **Fixed β:** PM-Q with one known β (today's PM).
- **PLRA:** caps every pair's probability at Q; a reference frontier.
- **Random global β:** one β drawn uniformly from the fixed grid after bids (the "random hash function").
- **A_mix:** the deterministic average of the fixed-β matrices, rounded once.
- **Per-pair β:** every pair gets its own β, i.e. its own random concave function.

| Arm | What | The attacker knows |
|---|---|---|
| fixed β | PM-Q at β ∈ {0.1, 0.25, 0.5, 0.75, 1} (today's PM) | β |
| PLRA | PLRA at Q ∈ {0.3, 0.4, 0.5, 0.7, 1} (reference frontier) | Q |
| **random β** | β drawn uniformly from the fixed grid after bids (the "random hash function") | the family, not the draw |
| A_mix | the deterministic average of the fixed-β matrices | everything |
| **per-pair β** | every pair gets its own β ~ U[0.1, 1]: a random concave function per pair (5 draws) | the family, not the draw |

- Random β is evaluated exactly: its expectations average the five fixed-β solves, with no sampling of β.
- Per-pair β draws its β matrices from the instance's own random stream (`instances.instanceRng`), so an
  instance gets the same draws whatever else is in the run.
- All PM-Q solves use `perturbation.solvePmq`: PM-Q in gurobipy's matrix API with a scalar or per-pair β.
  With a scalar β it matches `PM/python/algorithms.py` PMQ exactly (tested).

### Attacks

A **best-responding attacker** knows the algorithm (for a random arm, the family it draws from) and picks,
among the attacks below, the one that gains it the most. Each attack is a target paper plus the
reviewers who raise their score on it to 1:
- 8 single-reviewer inflations of mid-ranked pairs (25th–75th percentile in the reviewer's row, as in RQ1);
- 4 coordinated 3-reviewer inflations (scores mid-ranked in the paper's column).

ICLR uses 4 and 2. Attacks come from `shared/attackTrials.drawTrials` on every kind of data and never use
conflicted pairs or, on instances with planted rings, ring members. Like the per-pair β draws, each
instance draws its own attacks (`instances.instanceRng`).

### Metrics

A gain is the expected number of attackers on the target after re-solving, minus before.

| Metric | Meaning |
|---|---|
| `worstGain` | max over attacks of the *expected* extra attackers on the target. The attacker best-responds to the family without seeing the draw. |
| `awareWorstGain` | the same, but the attacker sees the draw first (an upper bound). `valueOfHidingF` = the difference: **the hashing benefit**. |
| `groupHitProb` | max over coordinated attacks of P(≥ 1 attacker on the target), from 100 BvN draws |
| `ringHitProb` | P(a planted ring lands a colluder) (adversarial only, RQ1's rings, 200 BvN draws) |
| `colluderMass` | expected colluders on a ring paper (adversarial only) |

- The **value of hiding f** (`valueOfHidingF`) is how much more an attacker gains by seeing the drawn
  function before choosing an attack. It is the benefit that the hashing analogy promises.
- **Quality** is the total reported similarity of x, relative to Default (PLRA at Q = 1).
- The CSV also records `meanGain` (the mean over attacks) and PM's structural correlates of x.

### Comparison at equal quality

A deterministic arm's **frontier** is the curve of (quality, metric) it traces as its parameter (β or Q)
varies. Each random arm is compared with the fixed-β and PLRA frontiers, linearly interpolated at **its
own quality**.

## Data

The canonical instances of every kind (`shared/instances.suite`), chosen with `--data` (default: all
three, in one run):
- **Adversarial:** synthetic with planted collusion rings, seeds 0–9 at 100 papers × 60 reviewers.
- **Benchmark:** synthetic, observed through the text, bids and mixed similarity models, seeds 0–2 of each
  at 200 × 120.
- **Empirical:** the six datasets, PrefLib 1–3, AAMAS 2016, AAMAS 2015, and ICLR 2018 with ICLR's real
  conflicts.

`--quick` uses the quick suite (one 40 × 24 seed per synthetic setting, PrefLib 1–2) with few draws and
attacks.

The CSV's `dataset` column holds the shared dataset key (`adversarial`, `benchmark text|bids|mixed`, or the
empirical name) and `kind` the instance kind. Reports and the figure list datasets in
`figureStyle.DATA_ORDER`; adversarial and benchmark rows average over seeds.

## Results

Run on the canonical suite: 10 adversarial instances, 9 benchmark instances (3 seeds × text / bids /
mixed) and the six empirical datasets. Full tables are in `results/main/report.md`; figure:
`results/figures/rq3cHiding.png`. Gains count expected attackers on the target paper; lower is more
robust. "Same quality" means the fixed-β or PLRA frontier interpolated at the random arm's own quality;
synthetic rows average over seeds.

| Dataset | quality of random β | worstGain: random β (= A_mix) / fixed β / PLRA, same quality | groupHitProb: random β / A_mix / fixed β | valueOfHidingF: random β / per-pair β |
|---|---|---|---|---|
| Adversarial | 0.90 | 1.56 / 1.38 / **1.12** | **0.87** / 0.95 / 0.93 | 0.02 / 0.14 |
| Benchmark text | 0.92 | 1.65 / **1.46** / – | **0.86** / 0.97 / 0.91 | 0.02 / 0.29 |
| Benchmark bids | 0.90 | **1.40** / 1.48 / 1.68 | **0.91** / 0.92 / 0.94 | 0.02 / 0.22 |
| Benchmark mixed | 0.88 | 1.83 / 1.67 / **1.42** | **0.92** / 0.98 / 0.96 | 0.01 / 0.22 |
| PrefLib 1 | 0.88 | 1.91 / 1.85 / **1.44** | **0.96** / 1.00 / 0.99 | 0 / 0.06 |
| PrefLib 2 | 0.88 | **1.54** / 1.68 / 1.75 | **0.96** / 1.00 / 0.99 | 0.07 / 0.06 |
| PrefLib 3 | 0.89 | 1.77 / **1.76** / 1.84 | **0.96** / 0.99 / 0.99 | 0.00 / 0.04 |
| AAMAS 2016 | 0.86 | 2.12 / 2.08 / **1.81** | **0.94** / 1.00 / 1.00 | 0.00 / 0.22 |
| AAMAS 2015 | 0.87 | 1.84 / **1.68** / 1.75 | **0.91** / 0.97 / 0.98 | 0.02 / 0.32 |
| ICLR 2018 | 0.88 | 2.39 / 2.75 / **1.20** | **0.98** / 1.00 / 1.00 | 0 / 0.08 |

'–': PLRA never reaches the random arm's quality on the benchmark text instances.

1. **Runtime: no benefit, as predicted.** Every random arm costs one PM-Q solve per assignment, the same
   as fixed β.
2. **Expected manipulation gain: random β is exactly A_mix, and rarely better than fixed β.** At the same
   quality it beats fixed β on 3 of 10 datasets (benchmark bids, PrefLib 2, ICLR) and loses on the rest.
   - It wins only where the fixed-β frontier is bent, so averaging two ends beats the middle.
   - That is a convexification effect, not a hashing effect.
3. **Joint events: the one real benefit.** Random β lowers the chance that a coordinated 3-reviewer group
   lands its target on all 10 datasets, relative to both A_mix and fixed β at the same quality:
   - by about 0.05–0.06 on synthetic data (e.g. 0.87 vs 0.95 on adversarial instances), except benchmark
     bids, where it only ties A_mix (0.91 vs 0.92, within Monte Carlo error);
   - by 0.02–0.06 on empirical data.

   Rounding each drawn matrix separately sometimes makes a draw that excludes the whole group; rounding
   the average never does. Planted collusion rings do not benefit (ring hits 0.78 vs fixed β's 0.79).
4. **Hiding f is worth almost nothing.** An attacker who sees the drawn β gains only 0–0.07 more than one
   who doesn't, because the most profitable attack is the same under every β. Per-pair β hides more (up
   to 0.32) but is no more robust than fixed β at the same quality.
5. **PLRA is often the best on worst-case gain, but no longer dominates.**
   - At the same quality, PLRA has the lowest worstGain on 5 of the 9 datasets it reaches (adversarial,
     benchmark mixed, PrefLib 1, AAMAS 2016, ICLR), by a wide margin on ICLR (1.20 vs 2.39–2.75).
   - A PM variant is lower on benchmark bids, PrefLib 2 and 3, and AAMAS 2015.
   - PLRA also has a lower ring-hit probability on adversarial instances (0.64 vs 0.78). Its cap bounds
     every pair directly, which is what an attacker exploits.

**Answer to RQ3(c):** randomizing the perturbation function gives no runtime benefit. Its only robustness
benefit is a small reduction in coordinated-group success, clear on 9 of the 10 datasets. The hashing analogy breaks down
because an attacker's best move does not depend on which concave function is drawn.

## Reproduce

From the repo root. Needs Gurobi and the sampler binary (`make -C RAMP/common`).

```bash
.venv/bin/python experiments/rq3c-random-perturbation/randomPerturbation.py --quick          # quick suite, all kinds (results/quick)
.venv/bin/python experiments/rq3c-random-perturbation/randomPerturbation.py --data adversarial benchmark empirical --out experiments/rq3c-random-perturbation/results/main
.venv/bin/python experiments/rq3c-random-perturbation/randomPerturbation.py --report experiments/rq3c-random-perturbation/results/main   # rebuild report.md from rq3c.csv
.venv/bin/python experiments/rq3c-random-perturbation/hidingFigure.py                       # value of hiding f -> results/figures/rq3cHiding.png
cd experiments/rq3c-random-perturbation && ../../.venv/bin/python -m pytest -q             # tests
```

`randomPerturbation.py --help` lists the knobs:
- the grids (`--betas`, `--qs`) and the per-pair range (`--beta-low`, `--beta-high`);
- `--per-pair-draws` (5), `--single-attacks` (8), `--group-attacks` (4), `--group-draws` (100) and
  `--ring-draws` (200);
- the reduced settings for heavy datasets (`--heavy-datasets`, default ICLR 2018, with `--heavy-single` 4
  and `--heavy-group` 2);
- `--seed` (0), the seed of the attacks and the per-pair β draws.

`--quick` sets 2 per-pair draws, 3 single and 2 group attacks, 30 group draws and 50 ring draws, and writes
to `results/quick` unless `--out` is given.

Outputs:
- `randomPerturbation.py` writes `rq3c.csv` (one row per instance, arm and parameter), `config.json` and
  `report.md` to the run directory. The report has per-dataset tables and the comparison of each random arm
  with the frontiers at the same quality.
- `hidingFigure.py` (`--run`, default `results/main`; `--out`, default `results/figures`) draws, for random β
  and per-pair β, each dataset's worstGain (hollow) and awareWorstGain (filled). The gap is the value of
  hiding f. It follows `experiments/shared/figureStyle.py`.

## Caveats

- **worstGain is a maximum over a fixed set of drawn attacks,** so it moves with which attacks are drawn;
  each instance draws the same attacks in every run (`instances.instanceRng`), so arms are compared on
  the same attacks.
- **PM has no conflict-of-interest constraint.** Conflicted pairs get similarity 0, and allowed pairs are
  floored at 10⁻⁴ so a missing score never ties with a conflict (`methods.pmInput`). Every run records
  `conflictMass`; it is at most 1.0 × 10⁻⁴.
- **Sampled metrics carry Monte Carlo error:** `groupHitProb` uses 100 BvN draws and `ringHitProb` 200.
- **The threat model is narrow:** each attack raises scores to 1 on one target paper, chosen from a fixed
  set of mid-ranked single and 3-reviewer attacks.
