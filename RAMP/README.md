# RAMP re-implementation

Re-implementation of **RAMP** (Cui, Dai, Xu, Fang 2026, arXiv:2601.14402), plus the Default / PLRA / PM
baselines expressed as special cases of the same program.

## Layout

| File | Paper section |
|---|---|
| `ramp/instance.py` | Problem data, coauthor neighbourhoods N(r), 2-cycle enumeration |
| `ramp/sparsify.py` | §3.4 top-K support (K_paper = K_rev = 1000) |
| `ramp/pwl.py` | §3.2 piecewise-linear surrogate (Δ = 0.1), f(x) = x − 0.1x² |
| `ramp/solver.py` | §3.1 unified LP: Eq. (1)–(11), solved with Gurobi |
| `ramp/sampling.py` | §3.3 / App. F attribute-aware dependent rounding (Alg. 1–2) |
| `ramp/metrics.py` | §4.1 metrics + AvgMaxProb, L2 norm |
| `ramp/algorithms.py` | Pipeline and presets: `defaultConfig`, `plraConfig`, `pmConfig`, `rampConfig` |
| `ramp/toy.py` | Tiny random instance for tests (not the App. A generator) |

## Setup

```bash
python3 -m venv .venv && .venv/bin/pip install -r RAMP/requirements.txt
cd RAMP && ../.venv/bin/python -m pytest -q
../.venv/bin/python scripts/compare.py --seed 2
```

`pip install gurobipy` ships a restricted license (≤ 2000 vars/constraints): enough for the tests,
not for real datasets. Get an academic license:

1. Register at <https://portal.gurobi.com> with your `@*.harvard.edu` email, choosing **Academic**.
2. **Licenses → Request → "Academic WLS License"**. This option is recommended because it works with plain `pip install gurobipy` on any machine. Then open the
   [Web License Manager](https://license.gurobi.com), create an API key, and download `gurobi.lic`.
3. Move it to your home directory: `mv ~/Downloads/gurobi.lic ~/gurobi.lic`.
4. Verify: `../.venv/bin/python -c "import gurobipy as gp; gp.Model()"`. The "Restricted license" banner
   should be gone.

The alternative is a **Named-User Academic** license. It requires the full Gurobi installer (for
`grbgetkey`) and activation while on the Harvard network or VPN, and it is tied to one machine.
Each teammate needs their own license.

## Usage

```python
from ramp import Instance, rampConfig, run

inst = Instance(similarity=S, paperDemand=3, reviewerCap=6, regions=regions,
                coauthorPairs=coauthors, positiveBids=bids, authorship=authors, senior=senior)
res = run(inst, rampConfig(q=0.9, lambdaDiv=0.15, lambdaCo=0.15, lambdaCyc=0.2), seed=0)
res.metrics  # runtime, quality, support, entropy, avgMaxProb, l2Norm, diversity, coauthorPairs, twoCycles, ...
res.x        # marginals per support edge (res.support.edgePaper / edgeRev)
res.assign   # sampled 0/1 assignment
```

Ablations: `rampConfig(usePwl=False)` (exact QP, Table 5), `rampConfig(attributeAware=False)` (Table 6).

## Interpretation choices (where the paper is underspecified)

- **2-cycle term:** aux variable z = x_a + x_b with a PWL epigraph of −z² on [0, 2Q], same Δ.
  Only cycles whose two edges are both in the support are added (others cannot be violated).
- **Coauthor term:** applied only to positive-bid (p, r) pairs, as the paper does. Rows whose neighbourhood
  has ≤ 1 support edge are dropped, since their s^co is constantly 1.
- **Sampling:** starts from a degree-1 node when one exists, so path endpoints never exceed reviewer
  capacity. The "arbitrary" choices are made uniformly at random.
- **Diversity metric:** distinct regions per paper / min(ℓ_p, #regions), averaged over papers.
- **Quality:** Σ S·X of the sampled assignment; `normalizeQuality` divides by Default's value.
- Negative similarities and author–paper pairs are treated as conflicts of interest.
- Not implemented: MILP baseline, two-stage seniority (App. C), Appendix A data generator.
