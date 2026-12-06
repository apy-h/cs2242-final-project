# RQ1: do PM's structural correlates track robustness and diversity?

## Question

Randomized reviewer assignment first computes a **marginal matrix** x, where x[p, r] is the probability
that reviewer r reviews paper p. It then samples one concrete assignment with those probabilities. PM
(Perturbed Maximization; Xu et al., NeurIPS 2023) makes x "more random" and evaluates it by four
**structural correlates** of x:
- average max probability (AvgMaxProb; lower = more random);
- entropy (higher = more random);
- support size, the number of pairs with nonzero probability (higher = more random);
- L2 norm (lower = more random).

Do better correlates give better outcomes: robustness to manipulation and collusion, and reviewer
diversity? Or are they proxies that miss those outcomes?

The answer isn't obvious. The correlates depend only on x, but several outcomes also depend on how the
sampler draws assignments (e.g. whether two colluders land on the same paper), or on how x changes when
a reviewer games their input.

## Method

1. **Assignments** come from the PM paper's own code (`PM/python/algorithms.py`, unmodified, wrapped by
   `experiments/shared/pmBridge.py`):
   - PLRA (caps every pair's probability at Q), for each cap Q;
   - PM-Q (PM with a quadratic perturbation of strength β), over Q × β;
   - PM-E (PM with an exponential perturbation of strength α), over Q × α.
2. **Structural correlates** come from PM's own `PM/python/metrics.py`.
3. **Desiderata** (`shared/evaluation.py`) are the same on every kind of data, except the ring rows
   (adversarial only). Integral assignments are drawn with the RAMP authors' BvN sampler
   (`RAMP/common/cpp/bvn.cpp`, baseline mode: marginal-preserving dependent rounding):

   | Desideratum | Better | How |
   |---|---|---|
   | `trueQuality` | higher | Σ true similarity · x ÷ the best achievable true quality |
   | `colluderMass` | lower | expected colluders on a ring paper (exact; adversarial only) |
   | `ringHitProb` | lower | P(a ring paper gets ≥ 1 colluder) (sampled; adversarial only) |
   | `ringMajorityProb` | lower | P(a ring paper gets a majority of colluders) (sampled; adversarial only) |
   | `manipulationGain` | lower | an honest reviewer raises their score on a mid-ranked paper to 1; the increase in their probability on it after re-solving |
   | `groupMass` | lower | **coordinated attack**: three honest reviewers all raise their score on one target paper to 1; the expected number of them on it after re-solving (exact) |
   | `groupHitProb`, `groupMajorityProb` | lower | the same attack: P(≥ 1 / a majority of the paper's reviewers come from the group) (sampled) |
   | `regionDiversity` | higher | distinct regions per paper ÷ min(ℓp, #regions) (sampled) |
   | `seniorCoverage` | higher | P(a paper gets ≥ 1 senior reviewer) (sampled) |
   | `reviewerSetCollision` | lower | P(two draws give a paper the same reviewer set) (sampled) |

   Manipulation trials never use conflicted pairs or ring members, and each instance gets the same
   trials in every run (`instances.instanceRng`). PM cannot forbid pairs, so conflicted pairs get
   similarity 0 there; any probability left on them is reported as `conflictMass`.
4. **Analysis** (`analyze.py` → `report.md`):
   - **Spearman correlations** between each correlate and each desideratum, within each instance, over
     the PM-paper assignments.
   - **Partial correlations**, controlling for Q and reported quality. Q drives both the correlates and
     robustness, so raw correlations mostly rediscover Q.
   - **PM vs PLRA at the same Q:** the same max probability but better correlates. Do the outcomes
     improve too?
   - **Goodhart test** (`lib/goodhart.py`): programs that optimize one correlate directly (min L2, min
     AvgMaxProb, max entropy) at the same quality as PM-Q (β = 0.5). If the correlates were the right
     target, these should do at least as well as PM on the outcomes. These programs forbid conflicted
     pairs.

   Every correlation and difference is oriented so that **positive = the better correlate (or the
   candidate method) goes with the better outcome**.

## Data

The canonical instances every experiment uses (`shared/instances.suite`), one kind per run (`--data`):

- **Adversarial** (seeds 0–9, 100 papers × 60 reviewers):
  - topic-model similarity, regions tied to topics, and senior reviewers;
  - 5 planted **collusion rings** of 3. Each ring member authors a paper, and the others inflate their
    reported similarity on it to 1.
  - Algorithms see the reported similarity (true + noise + inflation); outcomes are judged on the true
    similarity.
- **Benchmark** (text, bids and mixed observation models × seeds 0–2, 200 × 120): a latent similarity
  observed through text scores, bids or both. Outcomes are judged on the latent similarity.
- **Empirical:** the six datasets, built by `shared/instances.empiricalInstance` as in every experiment.
  Their observed scores are the only scores, so `trueQuality` equals `reportedQuality` (both relative to
  Default, i.e. PLRA at Q = 1).

  | Attribute | AAMAS 2015/2016, PrefLib 1–3 | ICLR 2018 |
  |---|---|---|
  | Similarity | bids (0, ¼, ½, 1) | continuous text scores |
  | Conflicts | synthetic authors' own papers (fixed seed) | real: PLRA's `mask_matrix` (3,135 pairs), read as authorship (see the RQ2 README, "Why ICLR's conflicts are read as authorship") |
  | Regions, seniority | synthetic (fixed seed) | synthetic (fixed seed) |

  The ICLR file's two other fields, `author_idx` and `paper_idx`, are not authorship: they map reviewer
  names and OpenReview paper IDs to matrix rows and columns. ICLR (911 × 2,435) runs without PM-E and the
  max-entropy program, with 3 trials of each kind and 100 draws (`--heavy-datasets`), to keep its run
  tractable.

Every instance carries the same synthetic metadata: 8 regions, seniority 0–3 with ≥ 2 counting as
senior, authors and coauthors.

## Results

Run on the canonical suite: 10 adversarial instances, 9 benchmark instances (3 seeds × text / bids /
mixed) and the six empirical datasets, Q ∈ {0.3, 0.5, 0.7, 1}. Full tables are in
`results/<kind>/report.md`; figures in `results/figures/`. Correlations are mean ± 95% CI over instances,
oriented so that positive = the better correlate goes with the better outcome.

1. **Raw correlations are strong but misleading, on every kind of data.** Every correlate correlates
   0.6–0.98 with lower collusion and manipulation risk, 0.53–0.98 with better region diversity (lowest on
   empirical data), and −0.85 to −1.0 with true quality. Most of this comes from Q and the quality trade-off: a looser assignment is
   both "more random" and lower quality.
2. **With Q and reported quality held fixed (partial correlations), the picture depends on the data.**
   - **Adversarial:** only AvgMaxProb tracks robustness: manipulation gain +0.48 ± 0.24, colluder mass
     +0.36 ± 0.17, coordinated-group mass +0.52 ± 0.22, ring hits +0.30 ± 0.23, ring majority +0.30 ±
     0.15. **Support size and entropy go the wrong way:** more of either goes with *more* collusion
     exposure (−0.23 to −0.45). L2 norm sits in between (−0.12 to −0.25). Support size and L2 weakly track
     region diversity (+0.18 to +0.19); nothing tracks senior coverage.
   - **Benchmark:** AvgMaxProb tracks manipulation gain (+0.52 ± 0.27), coordinated-group mass (+0.38 ±
     0.33), coordinated-group majorities (+0.36 ± 0.30) and region diversity (+0.26 ± 0.21). Support,
     entropy and L2 track none of the attack measures; they track only how predictable each paper's
     reviewer set is (+0.50 to +0.57).
   - **Empirical:** **no correlate tracks robustness.** AvgMaxProb's partial correlations are all
     indistinguishable from 0 (e.g. manipulation gain +0.07 ± 0.29). Support, entropy and L2 go the wrong
     way on single-reviewer manipulation (−0.35 to −0.39) and coordinated-group majorities (−0.45 to
     −0.51), and track only reviewer-set predictability (+0.82 to +0.86).
3. **PM vs PLRA at the same Q:** PM always improves all four correlates and almost always costs true
   quality (better in 0% of pairs on adversarial and empirical data, 3–11% on benchmark data). Its
   robustness gains are clear on adversarial data (colluder mass and manipulation gain better in 62–100%
   of pairs, more so at larger β or α) and weaker elsewhere: manipulation gain better in 58–92% of pairs
   on benchmark data and 62–88% on empirical data, coordinated-group mass in 50–92% and 25–80%.
4. **Goodhart test (same quality as PM-Q, β = 0.5), wins / losses against PM-Q:**

   | Program | Adversarial (40 pairs): manipulation, ring mass | Benchmark (36): manipulation, group mass | Empirical (24; max entropy 20, without ICLR): manipulation, group mass |
   |---|---|---|---|
   | Max entropy | 6/33, 0/30 | 5/27, 5/23 | 2/18, 2/12 |
   | Min L2 | 4/32, 0/30 | 2/28, 3/25 | 4/17, 0/14 |
   | Min AvgMaxProb | **36/4, 32/2** | **27/6**, 6/23 | 10/11, 0/14 |

   - Maximizing entropy or minimizing L2 directly is *worse* than PM on every kind of data.
   - Minimizing AvgMaxProb directly beats PM against rings and single-reviewer manipulation on synthetic
     data, but loses to PM on coordinated groups (benchmark) and does not beat it on empirical data.
   - Each program wins on its own correlate in every pair, except max entropy (3 of 36 benchmark and 6 of
     20 empirical pairs lost), whose objective is a piecewise-linear approximation (see Caveats), and min
     AvgMaxProb on 1 of 24 empirical pairs.

**Takeaway:** none of PM's correlates is a reliable stand-in for robustness. AvgMaxProb tracks robustness
(planted rings, single-reviewer and coordinated manipulation) on synthetic data, but not on the empirical
datasets; and optimizing it directly beats PM only against rings and single-reviewer manipulation. Entropy, support size and L2 norm are
worse: at a fixed quality, they spread probability in ways that can help colluders, and on the empirical
datasets they go the wrong way even against single-reviewer manipulation.

## Reproduce

From the repo root. Needs Gurobi and the sampler binary (`make -C RAMP/common`). One run per kind of
data, into `results/<kind>`; results are committed so everyone has the same numbers.

```bash
.venv/bin/python experiments/rq1-correlates/sweep.py --data adversarial --quick   # smoke run (results/adversarial-quick)
.venv/bin/python experiments/rq1-correlates/sweep.py --data adversarial           # 10 instances
.venv/bin/python experiments/rq1-correlates/sweep.py --data benchmark             # 9 instances
.venv/bin/python experiments/rq1-correlates/sweep.py --data empirical             # six datasets, ICLR last
.venv/bin/python experiments/rq1-correlates/analyze.py experiments/rq1-correlates/results/adversarial   # report.md
.venv/bin/python experiments/rq1-correlates/correlationFigures.py                  # figures for every kind run
.venv/bin/python experiments/rq1-correlates/goodhartTable.py
cd experiments/rq1-correlates && ../../.venv/bin/python -m pytest -q              # tests
```

`sweep.py --help` lists the knobs: the Q/β/α grids, samples, single and coordinated manipulation trials,
and the reduced settings for heavy datasets.

Outputs (in `results/figures/`, all following `experiments/shared/figureStyle.py`: metric order, dataset
order, colors):
- `correlationFigures.py` draws the Spearman correlations of the four correlates and the desiderata, one
  panel per kind of data, as plain and as partial correlations:
  - raw versions: `rq1CorrelationRaw.png`, `rq1PartialCorrelationRaw.png`;
  - oriented versions, where blue means "both better together": `rq1CorrelationOriented.png`,
    `rq1PartialCorrelationOriented.png`;
  - the oriented correlates × desiderata summary: `rq1PartialCorrelation.png`.
- `goodhartTable.py` writes the Goodhart test as a LaTeX table and a chart of wins and losses against
  PM-Q (β = 0.5): `rq1Goodhart.tex`, `rq1Goodhart.png`. It scores the rings on adversarial data and the
  coordinated attacks otherwise.

## Caveats

- **PM has no conflict-of-interest constraint.** An author's own pair gets similarity 0, so nothing pulls
  probability onto it, and any leftover is reported as `conflictMass`. On sparse bids most allowed pairs
  also have similarity 0, so without care a conflicted pair would look like any other (earlier runs left
  up to 0.88 expected reviewers on conflicts on benchmark bids). Every allowed pair is therefore floored
  at 10⁻⁴ before PM solves (`methods.pmInput`, as in RQ2); `conflictMass` is at most 10⁻⁴ on every kind
  of data.
- **The sampler seeds from the clock**, so sampled metrics are not bit-reproducible. They carry Monte
  Carlo error only (200 draws by default; each run records the standard errors).
- **`maxEntropy` is approximate:** it uses a 41-point piecewise-linear objective, so it is near-optimal
  rather than exact. Support size has no Goodhart program, because maximizing it is combinatorial.
- **The threat model is narrow:** same-topic rings, and manipulation by raising one score (or one
  group's scores on one paper). The generator's knobs are there to check whether the conclusions hold
  up under other settings.
