# Sampled-assignment quality: what each method actually hands the conference

**Question.** MILP gives the conference one concrete assignment. RAMP, PM and PLRA give a
**probability matrix** x, and the conference then *samples* one concrete assignment from it. So
which concrete assignments come out of the randomized methods, and how good are they compared with
MILP's?

## How each method gets from scores to an assignment

| Method | Step 1: optimize | Output of step 1 | Step 2: get a concrete assignment |
|---|---|---|---|
| **Default** | LP: maximize total similarity | 0/1 matrix (the LP is naturally integral) | none needed |
| **MILP** (AAAI) | integer program: similarity + diversity rewards − coauthor/cycle penalties, with row generation | 0/1 matrix | none needed |
| **PLRA** | LP: maximize total similarity with every probability ≤ Q | probability matrix x | BVN sampling |
| **PM** | maximize Σ s·(x − βx²) with x ≤ Q | probability matrix x | BVN sampling |
| **RAMP** | PM-style objective (piecewise-linear) + region/coauthor/2-cycle terms, x ≤ Q | probability matrix x | BVN sampling, RAMP's own mode |

**BVN sampling** (Birkhoff–von Neumann, a.k.a. dependent rounding) turns x into one concrete
assignment:
- It repeatedly finds a cycle or path of fractional entries, then randomly pushes probability around
  it until one entry hits 0 or 1.
- Every paper's and reviewer's total load stays fixed throughout, so the result:
  - gives every paper exactly ℓp reviewers;
  - respects every reviewer's limit ℓr;
  - only uses pairs with x > 0 (the sample is an **exact subset** of x's support);
  - includes each pair with probability exactly x on average.
- RAMP's mode (`--optimize-sampling`) makes the same choices, but steers away from putting same-region
  or coauthor reviewers on one paper.

So **expected quality** (Σ s·x) is only the average. A conference gets *one draw*, and its quality can be
lower. This experiment measures that distribution.

## Setup (`sampleQuality.py`)

- **Data:** the RQ2 instances, i.e. synthetic text / bids / mixed (200 × 120, 3 seeds each), AAMAS 2015
  and ICLR 2018. RQ2's synthetic metadata (regions, seniority, authorship, coauthors) is attached so
  RAMP and MILP run as designed.
- **Methods:** Default and MILP (one assignment each); PLRA, PM-Q (β = 0.5) and RAMP at Q ∈ {0.5, 0.9}.
  All come from the original authors' code, through `experiments/rq2/methods.py`.
- **Draws:** 1,000 per randomized run on synthetic data, 300 on real data.
- **Per-draw checks:**
  - exactly ℓp reviewers per paper;
  - ≤ ℓr papers per reviewer;
  - no conflicted pair;
  - every chosen pair has x > 0.

  Any violation is counted in `invalidDraws`. `maxMarginalError` is the largest difference between how
  often a pair was drawn and its probability in x.

| Column | Meaning |
|---|---|
| `expectedQuality` | Σ s·x relative to Default, the quality the method "promises" |
| `meanQuality`, `stdQuality`, `p05Quality`, `minQuality` | the distribution over actual draws (`p05` = the worst 5% of draws) |
| `meanTrueQuality`, `minTrueQuality` | the same on the latent similarity (synthetic), relative to the best possible |
| `probBelowMilp` | share of draws worse than MILP's single assignment |

## Running

```bash
.venv/bin/python experiments/sampling/sampleQuality.py --quick                              # ~15 s
.venv/bin/python experiments/sampling/sampleQuality.py --out experiments/sampling/results/main
cd experiments/sampling && ../../.venv/bin/python -m pytest -q
```

Outputs: `summary.csv` (one row per method run), `draws.csv` (every draw's quality, for plotting) and
`report.md`.
