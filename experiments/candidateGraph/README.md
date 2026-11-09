# Random candidate graph (up to the MILP)

Implements the algorithm in **"Hard Constraints and Worst-Case Joint-Probability Guarantees for Randomized
Paper Assignment via a Random Candidate Graph"** (working draft, Nov 2 2026, on the team Drive). That
document is the source of truth for this folder: section and theorem numbers below refer to it.
Implemented: Steps 0–4 with **Way A (exact MILP)**. Not implemented: Way B (flow + local repair).

## The idea in one paragraph

PLRA, PM and RAMP produce a probability matrix x and then BvN-sample it. BvN keeps each pair's probability
but correlates pairs on different papers, so it gives no worst-case joint guarantee. It also cannot enforce
"who may review together" rules except softly. The random candidate graph replaces BvN:
1. For every paper, independently, draw a short random **candidate list** from c·x.
2. Choose the final assignment **only from the lists**, with an exact MILP in which every rule is a hard
   constraint.

Two guarantees follow:
- **G1 (rules always hold):** the MILP enforces the rules exactly.
- **G2 (joint bound):** a pair can only be assigned if it was listed, and lists are independent across
  papers, so joint probabilities multiply (Theorem 1).

## Pipeline (code ↔ document)

| Step | Document | Code |
|---|---|---|
| 0. Parameters: Q₀ = ½, c = 4, q = Q₀/c, k = cℓ = 12, ρ | §3.1 | `run.py` flags |
| 1. Stage-A LP: PLRA / PM / RAMP objective, cap q, region rows (≤ 1 per region per paper), senior rows (≥ 1), derated capacity ρu | §3.2 | `stageA.py` |
| 2. Per paper: pivotal sampling (Deville–Tillé) of k reviewers with probabilities c·x; redraw until ≥ 1 senior and ≥ ℓ regions | §3.3 | `candidateGraph.drawLists`, `pivotalSample` |
| 3. Way A: exact MILP over the listed pairs. Demand, capacity, region, seniority, coauthor and 2-cycle are all hard. | §3.4 | `candidateGraph.solveInGraph` |
| 4. If the MILP is infeasible, redraw the whole candidate graph | §3.5 | `candidateGraph.runPipeline` |

**How the Stage-A objectives are run:**
- **PLRA and PM:** `PM/python` builds and solves its model internally, so the extra rows can't be added to
  it. Their published objectives (Σ s·x and Σ s·(x − βx²)) are restated in `stageA.py`, with the rows added.
- **RAMP:** runs unmodified (`RAMP/ramp/algorithm.py`) at cap q. The rows are added by wrapping the helper
  it calls just before solving, so RAMP's own objective is untouched.

## What is measured (`run.py`)

For each dataset and each Stage-A objective:
- **Candidate graph**, 20 independent runs:
  - quality of the final assignment;
  - **rule violations** (should all be 0);
  - the document's open quantities (§7 "Next steps"):
    - **γ:** list acceptance rate, against the Theorem 2 bound;
    - **δ:** share of candidate graphs with no valid assignment;
    - **X₂, X_co:** Lemma 4, and the actual number of 2-cycle / coauthor rows in the MILP against (c/γ)²X;
  - MILP size and time.
- **BvN status quo:** the unmodified method at cap Q₀, then 100 BvN draws (RAMP uses its own sampling
  mode). Quality, and the same rule-violation counts.

**Data:**
- **One synthetic instance at the document's simulation size:** 400 papers × 440 reviewers, ℓ = 3, u = 6.
  Its similarity combines bids and text, as in the document's §1.1 (RQ2's "mixed" model).
- **The real AAMAS 2015 and ICLR 2018 matrices,** following §7: "measure … on real similarity data".
- **All three carry RQ2's synthetic metadata:**
  - 8 regions;
  - seniority 0–3, with ≥ 2 counting as senior;
  - authorship and coauthors.

  The rules need this metadata and the real datasets don't have it.

ρ = ½ unless total demand needs more (AAMAS: ρ ≈ 0.84, see `stageA.autoRho`).

## Running

```bash
.venv/bin/python experiments/candidateGraph/run.py --quick                                   # ~2 s
.venv/bin/python experiments/candidateGraph/run.py --out experiments/candidateGraph/results/main
cd experiments/candidateGraph && ../../.venv/bin/python -m pytest -q
```

Outputs: `summary.csv` (one row per dataset × objective × pipeline) and `report.md`.
