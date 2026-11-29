# RQ1: do PM's structural correlates track real robustness and diversity?

**Question.** PM (Xu et al., NeurIPS 2023) makes randomized assignments "more random" by optimizing
four structural correlates of the marginal matrix x: average max probability, entropy, support size
and L2 norm. Do better correlates actually give better outcomes, i.e. robustness to manipulation and
reviewer diversity? Or are they proxies that don't track what we care about?

**Why it isn't obvious.** The correlates depend only on the marginals x. Several outcomes also depend
on the joint distribution the sampler produces (e.g. whether two colluders land on the same paper),
or on how x *responds* when someone games their input.

## Method

1. **Synthetic adversarial instances** (`shared/instances.py`, `generateAdversarial`): topic-model similarity, regions
   tied to topics, senior reviewers, and planted **collusion rings**. Each ring member authors a
   paper; the others inflate their reported similarity on it to 1. Algorithms see the reported
   similarity (true + noise + inflation); outcomes are judged on the true similarity.
2. **Assignments** from the PM paper's own code, `PM/python/algorithms.py` (unmodified, wrapped
   by `experiments/shared/pmBridge.py`):
   - PLRA for each cap Q;
   - PM-Q over Q × β;
   - PM-E over Q × α.
3. **Structural correlates** from PM's own `PM/python/metrics.py`.
4. **Ground-truth desiderata** (`shared/evaluation.py`). Integral assignments are drawn with the RAMP
   authors' BVN sampler (`RAMP/common/cpp/bvn.cpp`, baseline mode = marginal-preserving dependent
   rounding):

   | Desideratum | Better | How |
   |---|---|---|
   | `trueQuality` | higher | Σ trueS·x ÷ the best true quality |
   | `colluderMass` | lower | expected colluders on a ring paper (exact) |
   | `ringHitProb` | lower | P(ring paper gets ≥ 1 colluder) (sampled) |
   | `ringMajorityProb` | lower | P(ring paper gets a majority of colluders) (sampled) |
   | `manipulationGain` | lower | an honest reviewer raises their score on a mid-ranked paper to 1; increase in their probability after re-solving |
   | `regionDiversity` | higher | distinct regions per paper ÷ min(ℓp, #regions) (sampled) |
   | `seniorCoverage` | higher | P(paper gets ≥ 1 senior reviewer) (sampled) |
   | `reviewerSetCollision` | lower | P(two draws give a paper the same reviewer set) (sampled) |

5. **Analysis** (`analyze.py` → `report.md`):
   - Spearman correlations between each correlate and each desideratum, within each instance.
   - **Partial** correlations controlling for Q and reported quality: Q drives both the
     correlates and robustness, so raw correlations mostly rediscover Q.
   - **PM vs PLRA at the same Q**: the same max probability but better correlates. Do the outcomes
     improve too?
   - **Goodhart test** (`goodhart.py`, our own programs): optimize one correlate directly
     (min L2, min AvgMaxProb, max entropy) at the same quality as PM-Q(β = 0.5). If the
     correlates were the right target, these should do at least as well as PM on the outcomes.

   All correlations and differences are oriented so that **positive = the better correlate (or the
   candidate method) goes with the better outcome**.

## Results (main run: 10 instances, 100 × 60, 5 rings of 3, Q ∈ {0.3, 0.5, 0.7, 1})

Full tables are in `results/synthetic/report.md` (regenerate with the commands below). In summary:

1. **Raw correlations are strong but misleading.** Every correlate correlates 0.6–0.98 with lower
   collusion and manipulation risk and better diversity, and about −0.95 with true quality. Most of
   this comes from Q and the quality trade-off: a looser assignment is both "more random" and
   lower quality.
2. **With Q and reported quality held fixed (partial correlations), only AvgMaxProb still tracks
   robustness:**
   - manipulation gain +0.61;
   - colluder mass +0.43;
   - ring hits +0.38.

   **Support size and entropy flip sign:** more support or entropy goes with *more* collusion exposure
   (−0.28 to −0.47). L2 norm sits in between (≈ −0.1 to −0.25). None of the correlates tracks region
   diversity or senior coverage once Q and quality are controlled.
3. **PM vs PLRA at the same Q:** PM always improves all four correlates and always costs true quality
   (0% wins). It reduces collusion and manipulation risk in roughly 60–100% of cases, more so at
   larger β/α.
4. **Goodhart test (same quality as PM-Q β = 0.5):**
   - **Maximizing entropy** directly raises entropy and support but makes collusion and manipulation
     *worse* than PM in 85–100% of cases.
   - **Minimizing L2** is slightly worse than PM.
   - **Minimizing AvgMaxProb** directly is *better* than PM on collusion and manipulation in 80–95% of
     cases.

**Takeaway:** in this threat model, AvgMaxProb is a valid stand-in for robustness. Entropy and support
size are not: optimized at a fixed quality, they spread probability in ways that can help colluders.
Caveats: synthetic data, same-topic rings, single-pair manipulation.

## Empirical data (`sweepEmpirical.py`)

The same sweep, run on the six empirical datasets, each built by `shared/instances.empiricalInstance` exactly
as in every other experiment:

| Attribute | AAMAS 2015/2016, PrefLib 1–3 | ICLR 2018 |
|---|---|---|
| Similarity | bids (0, ¼, ½, 1) | continuous text scores |
| Conflicts | synthetic authors' own papers (fixed seed) | real: PLRA's `mask_matrix` (3,135 pairs), read as authorship (why: see the RQ2 README, "Why ICLR's conflicts are read as authorship") |
| Regions, seniority | synthetic (not used by RQ1's measures) | synthetic (not used by RQ1's measures) |

The ICLR file's two other fields, `author_idx` and `paper_idx`, are not authorship: they map reviewer
names and OpenReview paper IDs to matrix rows and columns.

So the synthetic desiderata that need planted rings, regions or seniority are dropped. The empirical-data
run uses `ATTACK_DESIDERATA`: measures that need only the similarity matrix.
- `trueQuality`: quality on the real scores, relative to Default.
- `manipulationGain`: one reviewer raises a mid-ranked score to 1; the increase in their probability
  after re-solving.
- `groupMass`, `groupHitProb`, `groupMajorityProb`: **coordinated manipulation**, which stands in for
  collusion without authorship. Three reviewers all raise their score on one target paper to 1. We
  measure the expected number of them on the paper, and P(≥ 1) and P(majority) over BVN draws.
- `reviewerSetCollision`: how predictable each paper's reviewer set is.
- `conflictMass` (ICLR only): PM cannot forbid pairs, so conflicted pairs get similarity 0, and any
  leftover mass is reported.

ICLR (911 × 2435) runs without PM-E and the max-entropy Goodhart program, with 3 trials of each kind
and 100 draws, to keep its runtime to about 1.5 h.

```bash
.venv/bin/python experiments/rq1-correlates/sweepEmpirical.py --quick                              # ~20 s, PrefLib 1–2
.venv/bin/python experiments/rq1-correlates/sweepEmpirical.py --out experiments/rq1-correlates/results/empirical   # all six, ~2 h
.venv/bin/python experiments/rq1-correlates/analyze.py experiments/rq1-correlates/results/empirical
```

## Running

From the repo root. Needs Gurobi and the sampler binary (`make -C RAMP/common`).

```bash
.venv/bin/python experiments/rq1-correlates/sweepSynthetic.py --quick                        # smoke run, ~10 s
.venv/bin/python experiments/rq1-correlates/sweepSynthetic.py --out experiments/rq1-correlates/results/synthetic   # 10 instances, ~15 min
.venv/bin/python experiments/rq1-correlates/analyze.py experiments/rq1-correlates/results/synthetic       # writes report.md
cd experiments/rq1-correlates && ../../.venv/bin/python -m pytest -q                # tests
```

`sweepSynthetic.py --help` lists the knobs: instance size, rings, noise, the Q/β/α grids, samples and
manipulation trials. Results go under `results/` and are committed, so the whole team has the same numbers.

`correlationFigures.py` draws the Spearman correlations of the four correlates and the desiderata,
synthetic and empirical side by side, as plain and as partial correlations (controlling for Q and quality),
each in a raw version (`rq1CorrelationRaw.png`, `rq1PartialCorrelationRaw.png`) and an oriented one where
blue means "both better together" (`rq1CorrelationOriented.png`, `rq1PartialCorrelationOriented.png`), plus
the oriented correlates × desiderata summary (`rq1PartialCorrelation.png`). `goodhartTable.py` writes the
Goodhart test as a LaTeX table and a chart of wins/losses against PM-Q(β = 0.5) (`rq1Goodhart.tex`,
`rq1Goodhart.png`). Every figure follows `experiments/shared/figureStyle.py` (metric order, colors).

## Caveats

- **No conflict-of-interest constraint in `PM/`.** An author's own pair gets similarity 0, so there's no
  incentive to assign it; any leftover mass is reported as `conflictMass` (it has been 0 so far).
- **The sampler seeds from the clock**, so sampled metrics are not bit-reproducible; they carry Monte
  Carlo error only (200 draws by default).
- `maxEntropy` uses a 41-point piecewise-linear objective, so it is near-optimal rather than exact.
  Support size has no Goodhart program, because maximizing it is combinatorial.
- Synthetic data: conclusions are about this threat model (same-topic rings, single-pair bid
  manipulation). The generator's knobs are there to check whether they hold up.
