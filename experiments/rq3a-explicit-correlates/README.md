# RQ3(a): does optimizing PM's correlates explicitly beat PM?

## Question

Randomized reviewer assignment computes a **marginal matrix** x, where x[p, r] is the probability that
reviewer r reviews paper p. PM (Perturbed Maximization; Xu et al., NeurIPS 2023) makes x "more random" and
evaluates it by four **structural correlates** of x (`PM/python/metrics.py`):
- average max probability (AvgMaxProb; lower = more random);
- entropy (higher = more random);
- support size, the number of pairs with nonzero probability (higher = more random);
- L2 norm (lower = more random).

PM improves these correlates only **implicitly**: it maximizes similarity passed through a perturbation
f(x) = x − βx², and the correlates improve as a side effect. Optimizing a correlate **explicitly** means
putting it in the objective directly. Two questions follow:
1. Does optimizing each correlate directly do better than PM? (the frontier study)
2. Can it be done fast, using RAMP's piecewise linearization or PM's network-flow approximation?
   (the approximation study)

## Method

### The new algorithms (`lib/explicitCorrelates.py`)

```
maximize  Σ s·x  +  λ·G(x)
s.t.      Σ_r x[p,r] = ℓp,   Σ_p x[p,r] ≤ ℓr,   0 ≤ x ≤ Q,   x = 0 on conflicts
```

- s is the similarity, ℓp the reviewers per paper, ℓr the papers per reviewer, Q the probability cap.
- G is one correlate, oriented so that bigger is better. Its definitions follow `PM/python/metrics.py`.
- **λ** is the weight on G: λ = 0 is the deterministic best-quality assignment, and a larger λ trades
  quality for a better correlate.

| Correlate | G(x) | Exact | RAMP linearization | PM network flow |
|---|---|---|---|---|
| AvgMaxProb | −Σ_p max_r x | LP (tₚ ≥ x[p,r]) | — not separable | — not separable |
| L2 | −Σ x² | concave QP | ✓ | ✓ |
| Entropy | Σ −x log x | fine piecewise grid (step 0.01) as reference | ✓ | ✓ |
| Support size | Σ min(x, 0.1)/0.1 | MIP (count of pairs with x ≥ 0.1) | ✓ | ✓ |

"Not separable" means G is not a sum of one term per pair, which both approximations need. AvgMaxProb
therefore has only its exact LP.

Three ways to solve each program (`method`):
- **Exact** (`method="exact"`): an LP, a QP or a MIP, as in the table. Entropy has no exact LP/QP form, so
  its reference is a piecewise-linear objective on a fine grid (step 0.01).
- **RAMP linearization** (`method="pwl"`). A **piecewise-linear (PWL) approximation** replaces a curved
  function by straight segments between grid points, which an LP solver can handle. Each variable's
  objective term goes into Gurobi `setPWLObj` on RAMP's own grid (`RAMP/common/model.py _pwl_grid`,
  step 0.1), as `RAMP/ramp/algorithm.py` does.
- **PM network flow** (`method="flow"`, `cpp/correlateFlow.cpp`). A **network flow** formulation routes
  probability in small units from papers to reviewers along edges, and picks the routing of maximum total
  gain. It is PM's successive-longest-path max-cost flow (`PM/cpp/lib/PerturbedMaximization.hpp`, MIT),
  with x in units of 1/w (w = 10). PM's solver only handles Σ s·f(x), with gain = factor × similarity.
  G here is unweighted, as PM's metrics are, so the copy makes two changes:
  1. each unit's gain is additive: s/w + λ·ΔG;
  2. each edge gets its own capacity in units of 1/w: 0 on conflicts, ⌊Q·w⌋ otherwise.

  A similarity-weighted L2 would just be PM-Q again.
- **Support size uses a surrogate.** Counting nonzeros would reward arbitrarily tiny probabilities. The
  surrogate counts a pair once it reaches 0.1, which is one grid step (and fractionally below). The exact
  MIP version of it is solved too.

### 1. The frontier study (`frontier.py --data <kind>` → `analyzeFrontier.py`, `frontierFigure.py`): does it beat PM?

- **Sweeps** (`lib/families.py`). Each method family is swept over its knob:
  - PLRA over the cap Q;
  - PM-Q over β and PM-E over α (PM's code, unmodified);
  - each explicit correlate over λ = λ̃ × (mean reported similarity of Default's assigned pairs). λ̃ is
    the scale-free weight; Default is PLRA at Q = 1.

  Each family traces a quality-vs-randomness frontier. The explicit programs use the exact solver for
  AvgMaxProb and L2, and RAMP's linearization for entropy and support (the network flow reaches the same
  optimum; see the approximation study).
- **Desiderata**: the same on every kind, computed as in RQ1's `sweep.py` (`shared/evaluation.py`):
  - true quality;
  - an honest reviewer's manipulation gain;
  - coordinated attacks by a 3-reviewer group on one target paper (groupMass, groupHitProb,
    groupMajorityProb);
  - reviewer-set collision, region diversity and senior coverage;
  - on adversarial instances only, the ring desiderata (colluderMass, ringHitProb, ringMajorityProb).

  Manipulation trials never use conflicted pairs or ring members. Sampled desiderata draw integral
  assignments with **BvN sampling**: the RAMP authors' Birkhoff–von Neumann sampler, which rounds x to one
  concrete assignment while keeping every pair's probability equal to x[p, r].
- **Comparison**: families are compared **at matched true quality** (0.85, 0.90, 0.95). Each family
  reaches a given quality at a different knob value, so each metric is linearly interpolated along each
  frontier at those quality levels, and the families are compared there. `analyzeFrontier.py` reports
  each dataset separately (adversarial, each benchmark observation model, each empirical dataset), in the
  shared data order, with only the desiderata the run recorded.
- **Figure**: `frontierFigure.py` draws one row of panels per kind whose run exists into
  `results/figures/rq3Frontier.png`; `--data` restricts the kinds. The two panels are:
  - manipulation gain;
  - colluders per ring paper on adversarial instances, or group members on the target paper elsewhere.

### 2. The approximation study (`approximation.py`): is it fast and accurate?

- **Comparison**: for each correlate and λ̃ ∈ {0.1, 0.5}, exact vs RAMP linearization vs network flow
  (AvgMaxProb: its exact LP only, for its runtime), on:
  - runtime;
  - objective gap to the best solution found;
  - the largest entrywise difference from the exact solution.
- Conflicts are forbidden in every solve.

## Data

Both studies take their instances from the canonical suite every experiment uses
(`shared/instances.suite`):
- **adversarial**: seeds 0–9, 100 papers × 60 reviewers, with planted collusion rings;
- **benchmark**: text, bids and mixed observation models × seeds 0–2, 200 × 120;
- **empirical**: the six datasets (PrefLib 1–3, AAMAS 2016, AAMAS 2015, ICLR 2018).

Every instance carries the same synthetic metadata (regions, seniority, authors); ICLR keeps its real
conflicts as authorship.

### 1. The frontier study

- One kind per run, into `results/frontier-<kind>`: adversarial, benchmark or empirical (`--datasets`
  narrows the empirical ones).
- ICLR 2018 (`--heavy-datasets`) runs 3 single and 3 group manipulation trials instead of 5.

### 2. The approximation study

- Every kind by default, into `results/approximation`.
- `--data` picks kinds, `--seeds N` keeps the first N seeds of each synthetic kind, and `--datasets`
  narrows the empirical ones.

## Results

> These results predate the canonical suite. The frontier ran on the adversarial instances (single-reviewer
> trials only, no coordinated attacks) and on PrefLib 1–3 (without region and seniority measures); the
> approximation study ran on one adversarial instance (`dataset` = `synthetic` in its CSV), AAMAS 2015,
> ICLR 2018 and PrefLib 1–3, in three folders (`results/approx-small`, `approx-iclr`, `approx-preflib`).
> They will be updated after the rerun in `TODO.md`. The committed reports were regenerated with the
> current analyzer; only their order and labels changed.

### 1. The frontier study

#### Frontier on adversarial instances (10 instances, 100 × 60, compared at equal true quality)

Full tables: `results/frontier-adversarial/report.md`.

| At true quality 0.90 | AvgMaxProb | colluders per ring paper | P(ring hits its paper) | manipulation gain |
|---|---|---|---|---|
| PLRA (cap Q) | 0.35 | **0.71** | **0.61** | 0.35 |
| PM-Q | 0.41 | 0.98 | 0.77 | 0.44 |
| PM-E | 0.43 | 1.07 | 0.80 | 0.47 |
| **explicit AvgMaxProb** | **0.33** | 0.88 | 0.72 | **0.33** |
| explicit L2 | 0.44 | 1.10 | 0.82 | 0.49 |
| explicit entropy | 0.59 | 1.58 | 0.95 | 0.73 |
| explicit support | 0.91 | 1.93 | 0.99 | 0.91 |

1. **Explicit AvgMaxProb beats PM** on every collusion and manipulation measure at quality 0.85 and
   0.90. At 0.85 it is the best of all families: PLRA can't get that low in quality with Q ≥ 0.3.
   At 0.95 it still clearly beats PM on manipulation (0.60 vs 0.73), and ties PM on the collusion
   measures.
2. **Explicit entropy and explicit support are much worse than PM.**
   - Explicit support lets a ring reach its paper about 99% of the time.
   - Rewarding "many pairs with some probability" also hands probability to the colluders' inflated
     pairs. This confirms RQ1's sign flip.
3. **Explicit L2 ≈ PM, slightly worse.** As expected, because PM-Q is itself a similarity-weighted L2
   penalty.
4. **Plain PLRA (just tighten the cap) is best against collusion at quality 0.90–0.95.** At the same
   quality, a uniform cap beats every perturbation, implicit or explicit, on the ring measures.
   Explicit AvgMaxProb is the closest, and the best on manipulation at 0.90.
5. Region diversity and senior coverage barely move (±0.01) across families in this threat model.
   Reviewer-set unpredictability (`reviewerSetCollision`) is best for PM and explicit L2.

**Answer to RQ3(a):** explicit optimization beats PM's implicit formulation only for AvgMaxProb.
For entropy and support size it backfires, and for L2 it adds nothing. At high quality, a simple
cap remains hard to beat on collusion.

#### Frontier on empirical data: PrefLib 1–3 (`results/frontier-empirical`)

The three PrefLib bid datasets have no planted rings, so every assignment was scored on:
- single-reviewer manipulation gain;
- a 3-reviewer group raising its bids on one paper: P(≥ 1 of them lands on it), from 100 BvN draws;
- reviewer-set predictability.

Each dataset is reported separately.

| At quality 0.90 | manipulation gain (P1 / P2 / P3) | P(group lands) (P1 / P2 / P3) | reviewer-set collision (P1 / P2 / P3) |
|---|---|---|---|
| PLRA (cap Q) | 0.66 / 0.47 / **0.49** | 0.99 / 0.97 / 0.89 | 0.15 / 0.12 / 0.12 |
| PM-Q | 0.59 / 0.50 / 0.53 | 0.95 / 0.94 / 0.82 | **0.05** / **0.07** / **0.05** |
| PM-E | 0.61 / 0.50 / 0.52 | **0.95** / 0.93 / 0.82 | 0.06 / 0.08 / 0.06 |
| explicit AvgMaxProb | **0.59** / **0.41** / 0.59 | 0.99 / 0.96 / 0.84 | 0.26 / 0.15 / 0.17 |
| explicit L2 | 0.62 / 0.51 / 0.55 | 0.95 / 0.95 / 0.84 | 0.05 / 0.07 / 0.06 |
| explicit entropy | – / 0.53 / 0.54 | – / **0.91** / **0.80** | – / 0.09 / 0.08 |
| explicit support | – / – / – | – / – / – | – / – / – |

'–' means the family's sweep never reaches quality 0.90 on that dataset.

1. **On empirical bids no family dominates, and the gaps are small.** At matched quality, the chance that
   a 3-reviewer group lands its paper varies by 0.04–0.10 across families.
2. **Explicit AvgMaxProb is the best against single-reviewer manipulation on PrefLib 1–2** (P2: 0.41 vs
   PM-Q's 0.50), as on the adversarial instances. It pays for it by being the most predictable: the same
   reviewer set repeats 2–5× more often than under PM. It does not help on PrefLib 3, where plain PLRA is
   best.
3. **Explicit entropy and support mostly cannot even reach 90% quality.** Where they can, they are no
   better than PM, except at the edges (e.g. explicit support at 0.95 on PrefLib 3). Their adversarial
   backfire is about collusion rings, which the empirical data does not have.
4. **Explicit L2 ≈ PM-Q,** as on the adversarial instances.

**On empirical data, then, RQ3(a) still holds:** optimizing a correlate directly does not reliably beat PM.
The one consistent gain, explicit AvgMaxProb against single manipulators, comes with more predictable
reviewer sets.

### 2. The approximation study

#### Approximation: speed and accuracy (`results/approx-small`, `results/approx-iclr`, `results/approx-preflib`)

- **RAMP's linearization and PM's network flow reach exactly the same objective in every case.**
  Both solve the same problem discretized at 0.1 (RAMP's grid step = PM's w = 10), so only their
  speed differs.
- **That 0.1 discretization is accurate for L2 (≤ 2% objective gap) and support (0%; the exact MIP
  matches). It is not accurate for entropy:** up to 33% on AAMAS at λ = 0.5, because the entropy
  optimum uses many probabilities below 0.1.
- **Speed.** PM's network flow is slowest because its Dijkstra is dense: O((P+R)²) per flow unit.

  | Seconds per solve | AAMAS 2015 (613 × 201) | ICLR 2018 (911 × 2435), λ̃ = 0.1 |
  |---|---|---|
  | AvgMaxProb, exact LP | 2.2–2.4 | 16 |
  | L2: exact QP / RAMP linearization / PM flow | 0.5–0.9 / 1.0–1.2 / ~10.6 | 18 / 23 / 324 |
  | Entropy: RAMP linearization / PM flow | 1.2–1.4 / ~10.6 | 34 / 627 |
  | Support: exact MIP / RAMP linearization / PM flow | 2.8 / 1.2–1.6 / ~9.9 | 72 / 28 / 362 |

  On ICLR all three methods again reach the same objective (L2 gap to exact: 0.03%). RAMP's
  linearization is 10–20× faster than PM's network flow, and every correlate solves in under 75 s.
  Peak memory was 5.4 GB.
- **PrefLib 1–3** (`results/approx-preflib`): the conclusions match AAMAS and ICLR. The linearization and
  the flow reach the same objective in every case; the 0.1 grid is exact for support, within 1.3% for L2
  and off by up to 29% for entropy (PrefLib 3, λ̃ = 0.5). Every solve takes under 1 s, and the
  linearization is 2–3× faster than the flow.

## Reproduce

From the repo root. Needs Gurobi, the sampler binary (`make -C RAMP/common`) and the flow solver
(`make -C experiments/rq3a-explicit-correlates`, which builds `build/correlateFlow`).

```bash
make -C experiments/rq3a-explicit-correlates
cd experiments/rq3a-explicit-correlates && ../../.venv/bin/python -m pytest -q   # tests
```

### 1. The frontier study

One kind per run, into `results/frontier-<kind>`.

```bash
.venv/bin/python experiments/rq3a-explicit-correlates/frontier.py --data adversarial --quick   # -> results/frontier-adversarial-quick
.venv/bin/python experiments/rq3a-explicit-correlates/frontier.py --data adversarial
.venv/bin/python experiments/rq3a-explicit-correlates/frontier.py --data benchmark
.venv/bin/python experiments/rq3a-explicit-correlates/frontier.py --data empirical             # --datasets to narrow
.venv/bin/python experiments/rq3a-explicit-correlates/analyzeFrontier.py experiments/rq3a-explicit-correlates/results/frontier-adversarial
.venv/bin/python experiments/rq3a-explicit-correlates/frontierFigure.py                          # results/figures/rq3Frontier.png
```

- `frontier.py --help` lists the knobs: the Q/β/α grids, `--maxprob`, `--correlates`, samples, single
  and coordinated manipulation trials, and the reduced settings for heavy datasets.
- `analyzeFrontier.py` writes `report.md` into the run directory. It also reads runs made before
  `frontier.py` had `--data`.

### 2. The approximation study

Every kind by default, into `results/approximation`.

```bash
.venv/bin/python experiments/rq3a-explicit-correlates/approximation.py --skip iclr2018:entropy:exact
.venv/bin/python experiments/rq3a-explicit-correlates/approximation.py --data adversarial --seeds 1   # one instance
```

- `--skip` takes `instance:correlate:method` triples.
- `--lambda-scales` sets λ̃ (default 0.1 and 0.5), and `--time-limit` the Gurobi limit per solve
  (default 600 s; the support MIP may hit it).

## Caveats

- **Support size is a surrogate**, not the true count of nonzeros: a pair counts fully once it reaches
  0.1. The true count would reward arbitrarily tiny probabilities.
- **Entropy's "exact" solve is a fine piecewise grid** (step 0.01), a reference rather than a true exact
  optimum.
- **AvgMaxProb has no fast approximation**: it is not separable, so only its exact LP runs.
- **The results predate the canonical suite** (see the note at the top of Results): the adversarial
  frontier has no coordinated attacks, and the PrefLib frontier no region or seniority measures.
