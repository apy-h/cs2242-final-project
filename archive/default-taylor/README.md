# Default baseline (Taylor 2008)

Standalone implementation of C. J. Taylor, *On the Optimal Assignment of Conference Papers to Reviewers*
(UPenn tech report, 2008), the deterministic LP used for CVPR 2006 and the "Default" baseline in RAMP.
It is independent of `RAMP/`.

## Layout

| File | Paper section |
|---|---|
| `default/assign.py` | §2 LP (Eq. 1–4), §2.1 diagnostics, §2.2 noise, §2.3 vector caps / manual assignments |
| `tests/test_default.py` | Integrality, optimality against a 0/1 MILP, feature tests |
| `scripts/run.py` | Demo on a random "rank 5..1" affinity matrix (§2.1 / CVPR "3 of 5") |

## Usage

Run from `DEFAULT/`, using the repo's `.venv`:

```bash
../.venv/bin/python -m pytest -q
../.venv/bin/python scripts/run.py --papers 100 --reviewers 60
```

```python
from default import optimalAssignment

out = optimalAssignment(A, paperCap=3, reviewerCap=6)   # A: (papers x reviewers) affinities
out.B                  # 0/1 assignment matrix
out.totalAffinity      # vs out.maxAffinity (§2.1)
out.incompletePapers   # papers with < c_p reviewers
```

## Implementation notes

- **Solver:** the LP is solved with scipy's HiGHS dual simplex (`method="highs-ds"`), so Gurobi is not needed.
  K = (N_p; N_r; I; −I) is totally unimodular and the caps are integral. Simplex therefore returns a
  0/1 vertex, and the code raises an error if the result is fractional.
- **Paper demand:** Taylor allows N_p b ≤ c_p, so papers may end up incompletely assigned (§2.1).
  `exactDemand=True` requires N_p b = c_p instead (RAMP's Eq. 2), for comparisons on the same feasible set.
- **Edges:** only A_ij > 0 become edges. Zero removes the edge (§2.3), and negative values are treated
  the same way (conflicts).
- **§2.2 noise:** available as `rho` (with the ρ·c_p·n_p < 1 check) but off by default. Taylor needed it
  because an interior-point method can stop in the middle of a tied facet. Simplex cannot.
- **§2.1 max affinity:** every paper gets its c_p highest-affinity reviewers. The paper writes "n_p
  favorite", which we read as a typo for c_p.
