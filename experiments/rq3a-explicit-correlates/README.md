# RQ3(a): optimizing PM's correlates explicitly

**Question.** PM improves its structural correlates (AvgMaxProb, entropy, support size, L2 norm;
`PM/python/metrics.py`) only implicitly, through its perturbation f(x) = x − βx². Does optimizing each
correlate *directly* do better? Can it be done fast, using RAMP's piecewise linearization or PM's
network-flow approximation?

## The new algorithms (`explicitCorrelates.py`)

```
maximize  Σ s·x  +  λ·G(x)
s.t.      Σ_r x[p,r] = ℓp,   Σ_p x[p,r] ≤ ℓr,   0 ≤ x ≤ Q,   x = 0 on conflicts
```

G is one correlate, oriented so that bigger is better. Its definitions follow `PM/python/metrics.py`.

| Correlate | G(x) | Exact | RAMP linearization | PM network flow |
|---|---|---|---|---|
| AvgMaxProb | −Σ_p max_r x | LP (tₚ ≥ x[p,r]) | — not separable | — not separable |
| L2 | −Σ x² | concave QP | ✓ | ✓ |
| Entropy | Σ −x log x | fine piecewise grid (step 0.01) as reference | ✓ | ✓ |
| Support size | Σ min(x, 0.1)/0.1 | MIP (count of pairs with x ≥ 0.1) | ✓ | ✓ |

- **RAMP linearization** (`method="pwl"`): each variable's objective term goes into Gurobi `setPWLObj`
  on RAMP's own grid (`RAMP/common/model.py _pwl_grid`, step 0.1), as `RAMP/ramp/algorithm.py` does.
- **PM network flow** (`method="flow"`, `cpp/correlateFlow.cpp`): PM's successive-longest-path max-cost
  flow (`PM/cpp/lib/PerturbedMaximization.hpp`, MIT), with x in units of 1/w (w = 10). PM's solver
  only handles Σ s·f(x), with gain = factor × similarity. Our G is unweighted, as PM's metrics are, so
  the copy makes two changes:
  1. each unit's gain is additive: s/w + λ·ΔG;
  2. each edge gets a unit capacity, for conflicts and the cap Q.

  A similarity-weighted L2 would just be PM-Q again.
- **Support size uses a surrogate.** Counting nonzeros would reward arbitrarily tiny probabilities. The
  surrogate counts a pair once it reaches 0.1, which is one grid step. The exact MIP version of it is
  solved too.

## Experiments

1. **Frontier (`frontierSynthetic.py` → `analyzeFrontier.py`)**: does it beat PM?
   - Data: adversarial instances (collusion rings, manipulation trials).
   - Sweeps:
     - PLRA over the cap Q;
     - PM-Q over β and PM-E over α (PM's code, unmodified);
     - each explicit correlate over λ = λ̃ × (mean similarity of Default's assigned pairs).
   - Each family traces a quality-vs-randomness frontier.
   - Families are compared **at matched true quality** (0.85, 0.90, 0.95), by interpolating along each
     frontier, on RQ1's ground-truth desiderata.
2. **Approximation (`approximation.py`)**: is it fast and accurate? On synthetic, AAMAS 2015 and ICLR
   2018, compare exact vs RAMP linearization vs network flow on runtime and objective gap.

## Results

### Frontier (10 RQ1 instances, 100 × 60, compared at equal true quality)

Full tables: `results/frontier-synthetic/report.md`.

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

### Approximation: speed and accuracy (`results/approx-small`, `results/approx-iclr`)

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

### Frontier on empirical data: PrefLib 1–3 (`frontierEmpirical.py`, `results/frontier-empirical`)

The same sweep runs on the three PrefLib bid datasets. They have no planted rings, so every assignment is
scored on RQ1's empirical-data desiderata:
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

1. **On real bids no family dominates, and the gaps are small.** At matched quality, the chance that a
   3-reviewer group lands its paper varies by 0.04–0.10 across families.
2. **Explicit AvgMaxProb is the best against single-reviewer manipulation on PrefLib 1–2** (P2: 0.41 vs
   PM-Q's 0.50), as on synthetic data. It pays for it by being the most predictable: the same reviewer
   set repeats 2–5× more often than under PM. It does not help on PrefLib 3, where plain PLRA is best.
3. **Explicit entropy and support mostly cannot even reach 90% quality.** Where they can, they are no
   better than PM, except at the edges (e.g. explicit support at 0.95 on PrefLib 3). Their synthetic
   backfire is about collusion rings, which the empirical data does not have.
4. **Explicit L2 ≈ PM-Q,** as on synthetic data.

**On empirical data, then, RQ3(a) still holds:** optimizing a correlate directly does not reliably beat PM.
The one consistent gain, explicit AvgMaxProb against single manipulators, comes with more predictable
reviewer sets.

**Approximation on PrefLib (`results/approx-preflib`).** The conclusions match AAMAS and ICLR:
- RAMP's linearization and PM's flow reach the same objective in every case.
- The 0.1 grid is exact for support and within 1.3% for L2. It is off by up to 29% for entropy (PrefLib 3,
  λ̃ = 0.5).
- Every solve takes under 1 s. The linearization is 2–3× faster than the flow.

## Running

From the repo root. Needs Gurobi, `make -C RAMP/common` (sampler) and `make -C experiments/rq3a-explicit-correlates` (flow solver).

```bash
make -C experiments/rq3a-explicit-correlates
.venv/bin/python experiments/rq3a-explicit-correlates/frontierSynthetic.py --quick                               # ~10 s
.venv/bin/python experiments/rq3a-explicit-correlates/frontierSynthetic.py --out experiments/rq3a-explicit-correlates/results/frontier-synthetic
.venv/bin/python experiments/rq3a-explicit-correlates/analyzeFrontier.py experiments/rq3a-explicit-correlates/results/frontier-synthetic
.venv/bin/python experiments/rq3a-explicit-correlates/frontierFigureSynthetic.py                                 # paper figure: results/figures/rq3Frontier.png
.venv/bin/python experiments/rq3a-explicit-correlates/approximation.py --datasets synthetic aamas2015
.venv/bin/python experiments/rq3a-explicit-correlates/frontierEmpirical.py --out experiments/rq3a-explicit-correlates/results/frontier-empirical   # PrefLib 1-3
.venv/bin/python experiments/rq3a-explicit-correlates/analyzeFrontier.py experiments/rq3a-explicit-correlates/results/frontier-empirical
.venv/bin/python experiments/rq3a-explicit-correlates/approximation.py --datasets preflib1 preflib2 preflib3 --out experiments/rq3a-explicit-correlates/results/approx-preflib
cd experiments/rq3a-explicit-correlates && ../../.venv/bin/python -m pytest -q
```
