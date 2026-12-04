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
- **Figures**: `frontierFigure.py` draws `results/figures/rq3aFrontierSynthetic.png` (one column per
  synthetic dataset: adversarial, benchmark text, bids, mixed), `rq3aFrontierEmpirical.png` (the six
  empirical datasets averaged) and `rq3aFrontierEmpiricalByDataset.png` (the six datasets unaveraged:
  PrefLib 1–3 on top, AAMAS 2016, AAMAS 2015 and ICLR 2018 below); `--data` restricts the kinds. Each column has two panels:
  - manipulation gain;
  - colluders per ring paper on adversarial instances, or group members on the target paper elsewhere.

  Bands are the 95% CI of the mean over the column's instances (synthetic) or datasets (empirical
  averaged); the by-dataset figure has none (one exact instance per dataset).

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

Run on the canonical suite. The frontier ran on every kind of data (10 adversarial instances, 9 benchmark
instances, the six empirical datasets); the approximation study on 14 instances (the first 2 seeds of each
synthetic setting, `--seeds 2`, and the six empirical datasets). Full tables: `results/frontier-<kind>/
report.md`; figures: `results/figures/rq3aFrontierSynthetic.png`,
`rq3aFrontierEmpirical.png`, `rq3aFrontierEmpiricalByDataset.png`.

### 1. The frontier study

All values are interpolated at true quality 0.90 and averaged over a kind's instances (lower = more
robust for every measure below).

#### Adversarial instances (10 instances, 100 × 60)

| At true quality 0.90 | AvgMaxProb | colluders per ring paper | P(ring hits its paper) | manipulation gain | group members on target |
|---|---|---|---|---|---|
| PLRA (cap Q) | 0.36 | **0.73** | **0.63** | **0.36** | **1.09** |
| PM-Q | 0.42 | 0.99 | 0.78 | 0.42 | 1.15 |
| PM-E | 0.44 | 1.07 | 0.81 | 0.45 | 1.18 |
| explicit AvgMaxProb | **0.34** | 0.90 | 0.73 | 0.37 | 1.10 |
| explicit L2 | 0.45 | 1.11 | 0.83 | 0.47 | 1.26 |
| explicit entropy | 0.60 | 1.58 | 0.94 | 0.65 | 1.49 |
| explicit support | 0.91 | 1.92 | 0.99 | 0.83 | 1.83 |

1. **Explicit AvgMaxProb beats PM** on every collusion and manipulation measure, including coordinated
   groups.
2. **Explicit entropy and explicit support are much worse than PM.** Explicit support lets a ring reach
   its paper 99% of the time: rewarding "many pairs with some probability" also hands probability to the
   colluders' inflated pairs. This confirms RQ1's sign flip.
3. **Explicit L2 ≈ PM, slightly worse,** as expected: PM-Q is itself a similarity-weighted L2 penalty.
4. **Plain PLRA (just tighten the cap) is best on every robustness measure at quality 0.90,** with
   explicit AvgMaxProb close behind.
5. Region diversity barely moves (±0.01) across families. Reviewer-set unpredictability is best for PM
   and explicit L2.

#### Benchmark instances (3 seeds each of text, bids, mixed; 200 × 120)

| At true quality 0.90 | manipulation gain (text / bids / mixed) | group members on target (text / bids / mixed) |
|---|---|---|
| PLRA (cap Q) | – / **0.60** / **0.46** | – / **1.24** / **1.38** |
| PM-Q | 0.56 / 0.72 / 0.53 | **1.48** / 1.28 / 1.47 |
| PM-E | 0.59 / 0.69 / 0.56 | 1.54 / 1.29 / 1.50 |
| explicit AvgMaxProb | **0.37** / 0.81 / 0.50 | 1.92 / 1.27 / 1.60 |
| explicit L2 | 0.70 / 0.74 / 0.63 | 1.78 / 1.28 / 1.68 |
| explicit entropy | 0.99 / 0.74 / 0.84 | 2.52 / 1.30 / 1.90 |
| explicit support | 1.00 / 0.76 / 1.00 | 2.74 / 1.28 / 2.21 |

'–': PLRA never reaches quality 0.90 on the text instances.

1. **The similarity model decides who wins.** On text, explicit AvgMaxProb is by far the best against a
   single manipulator (0.37 vs PM-Q's 0.56) but among the worst against coordinated groups (1.92 vs
   1.48). On bids it is the *worst* against single manipulators (0.81). On bids and mixed, plain PLRA is
   best on both measures.
2. **Explicit entropy and support backfire on text and mixed,** as on the adversarial instances. On bids
   every family lands within about 0.05 on group attacks.

#### Empirical datasets (six, each one instance)

| At true quality 0.90: manipulation gain | PrefLib 1 | PrefLib 2 | PrefLib 3 | AAMAS 2016 | AAMAS 2015 | ICLR 2018 |
|---|---|---|---|---|---|---|
| PLRA (cap Q) | 0.58 | 0.62 | **0.50** | 0.68 | 0.66 | **0.47** |
| PM-Q | **0.52** | 0.54 | 0.55 | 0.77 | 0.63 | 0.96 |
| PM-E | 0.55 | 0.55 | 0.57 | 0.81 | 0.64 | 1.00 |
| explicit AvgMaxProb | 0.57 | **0.45** | 0.51 | **0.67** | **0.60** | 1.00 |
| explicit L2 | 0.55 | 0.58 | 0.58 | 0.88 | 0.69 | 1.00 |
| explicit entropy | – | 0.58 | 0.65 | 0.94 | 0.76 | 1.00 |
| explicit support | – | – | – | 0.98 | 0.65 | 1.00 |

'–': the family's sweep never reaches quality 0.90 on that dataset.

1. **No family dominates on the bid datasets.** Explicit AvgMaxProb is best against single
   manipulators on PrefLib 2 and both AAMAS datasets, and PLRA or PM-Q on PrefLib 1 and 3; the gaps are
   mostly a few hundredths. Explicit AvgMaxProb pays twice: its reviewer sets are the most predictable
   (the same set repeats 2–5× more often than under PM), and it often loses to PM on coordinated groups
   (e.g. AAMAS 2016: 2.61 vs 2.04 group members on the target paper).
2. **On ICLR only the cap protects.** At quality 0.90 every family but PLRA has manipulation gain ≈ 1
   and ≈ 3 of 3 group members on the target paper: the attackers always get it. ICLR's scores are tiny
   (mean ≈ 0.1), so a reported 1 dominates every objective, and the PM and explicit families run with
   the cap at 1. PLRA reaches quality 0.90 with a cap near 0.47, and that cap is exactly its manipulation
   gain.
3. **Explicit entropy and support often cannot reach quality 0.90,** and where they can they are no better
   than PM.

**Answer to RQ3(a):** optimizing a correlate explicitly beats PM's implicit formulation only for
AvgMaxProb, and only against planted rings and single-reviewer manipulation on adversarial and text-like
data; not on bids, not against coordinated groups, and not on ICLR. Explicit entropy and support backfire,
and explicit L2 adds nothing. Throughout, a plain cap on each pair's probability is hard to beat, and on
ICLR it is the only protection.

### 2. The approximation study

- **RAMP's linearization and PM's network flow reach the same objective in every case** (84 of 84; largest
  relative difference 4 × 10⁻¹⁰). Both solve the same problem discretized at 0.1 (RAMP's grid step = PM's
  w = 10), so only their speed differs.
- **That 0.1 discretization is accurate for L2 (≤ 1.9% objective gap) and support (0%: the exact MIP
  matches). It is not accurate for entropy:** up to 33% (median 4%), because the entropy optimum uses
  many probabilities below 0.1.
- **Every exact solve reached optimality.**
- **Speed** (the timing run: median of 3 repeats on an idle 8-core machine, `results/timing`): PM's
  network flow is slower than RAMP's linearization, and the gap grows with size: 2–4× on the synthetic
  instances, about 7× on AAMAS 2015 (10 s vs 1.3 s) and about 15× on ICLR (about 300 s vs 20 s), because
  its Dijkstra is dense (O((P + R)²) per flow unit). The exact L2 solve is as fast as the linearization or
  faster (ICLR: 13 s vs 20 s); the fine-grid entropy reference is 2–3× slower than its linearization (not
  run on ICLR), and the exact support MIP 2–2.5× slower (ICLR: 50 s vs 20 s).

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
.venv/bin/python experiments/rq3a-explicit-correlates/frontierFigure.py                          # rq3aFrontierSynthetic.png, rq3aFrontierEmpirical(ByDataset).png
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
- **The PM and explicit families run with the cap at 1** (`--maxprob`), while PLRA sweeps its cap. Where
  scores are small (ICLR), that cap is what limits manipulation, so the comparison there is between a cap
  and no cap rather than between perturbations.
- **Conflicts on sparse bids:** a missing bid (score 0) would look like a zeroed conflict to PM's
  families (earlier runs left up to 0.62 expected reviewers on conflicts on benchmark bids), so allowed
  pairs are floored at 10⁻⁴ before PM solves (`methods.pmInput`); `conflictMass` is at most 1.2 × 10⁻⁴ on
  every kind of data.
- **Speeds come from the dedicated timing run** (`results/timing`), not from the study's own `seconds`
  column, which was measured while other experiments shared the machine. The flow solver is
  single-threaded C++ while Gurobi uses all 8 cores, so part of the flow solver's gap is threads.
