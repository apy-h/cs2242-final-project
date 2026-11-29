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
- **The real AAMAS 2015, ICLR 2018 and PrefLib 1–3 matrices,** following §7: "measure … on real
  similarity data".
- **All three carry RQ2's synthetic metadata:**
  - 8 regions;
  - seniority 0–3, with ≥ 2 counting as senior;
  - authorship and coauthors.

  The rules need this metadata and the real datasets don't have it. The exception is ICLR 2018, which
  uses its real conflicts as its authorship (see the RQ2 README): its conflict, 2-cycle and coauthor
  rules come from the real data.

- PrefLib 1–3 are 54 × 31, 52 × 24 and 176 × 146. Like AAMAS they are bid-only. Their results are in a
  separate table below.

ρ = ½ unless total demand needs more (AAMAS: ρ ≈ 0.84, see `stageA.autoRho`).

c = 4 unless some paper has too few eligible reviewers (see `stageA.autoC`). At cap q = Q₀/c, a paper
needs c·ℓ/Q₀ = 24 non-conflicted reviewers. PrefLib 2 has only 24 reviewers, so the author conflicts
leave some papers short. There c drops to 3: q = ⅙ and lists of k = 9. The final cap Q₀ = ½ still
holds. The lists are just shorter, and Theorem 2's bound on γ is weaker. This is a deviation from the
document's fixed c = 4. The `c` column of `summary.csv` records the value actually used.

## Results

Q₀ = ½, c = 4; 20 candidate-graph runs and 100 BvN draws per row. Full tables are in
`results/document/report.md`.

| Quality vs Default (mean) | synthetic (400 × 440) | AAMAS 2015 | ICLR 2018 |
|---|---|---|---|
| Candidate graph (PLRA / PM / RAMP Stage A) | 0.894 / 0.894 / 0.893 | 0.767 / 0.764 / 0.762 | 0.850 / 0.850 / 0.849 |
| BvN status quo (PLRA / PM / RAMP at cap Q₀) | 0.954 / 0.915 / 0.947 | 0.833 / 0.826 / 0.806 | 0.909 / 0.855 / 0.888 |
| Rule violations per assignment, candidate graph | 0 | 0 | 0 |
| Rule violations per assignment, BvN (PLRA / PM / RAMP) | 328 / 318 / 210 | 455 / 449 / 230 | 1,140 / 984 / 570 |

1. **G1 holds exactly.**
   - Every candidate-graph output obeyed every rule.
   - BvN outputs broke hundreds of rules per assignment:
     - mostly same-region reviewers on a paper;
     - plus 53–108 papers with no senior reviewer;
     - plus coauthor pairs and 2-cycles: 1–60 per assignment on synthetic data and AAMAS (fewer with
       RAMP, whose penalties act on bid data), and 111–297 on ICLR, whose real coauthors are many
       (6,450 pairs).
2. **The cost is up to 7 points of similarity**, from the smaller Stage-A cap q = Q₀/c = ⅛ and the hard
   rules. It is smallest against PM on ICLR (0.5 points), where PM's BvN already gives up quality.
   After the MILP, the Stage-A objective hardly matters: PLRA, PM and RAMP end within 0.005 of each
   other.
3. **The document's open quantities (§7) are favorable on every dataset:**
   - **γ = 1:** every list was accepted on the first draw (Theorem 2 bound: 0.922);
   - **δ = 0 except ICLR with RAMP (δ ≈ 0.05):** one run in 20 needed a second candidate graph; every
     other run's MILP was feasible on the first;
   - the MILP has 12 variables per paper and solves in under 0.4 s;
   - the 2-cycle and coauthor constraint counts match Lemma 4's expected values.

   **RAMP as Stage A cuts the 2-cycle constraints on AAMAS from about 750 to 32**, confirming the
   unmeasured prediction in §6. It has no such effect on ICLR, which has no bids.

### PrefLib 1–3

Same settings, run separately (`--datasets preflib1 preflib2 preflib3 --synthetic-models`, full tables in
`results/preflib/report.md`). ρ is raised by demand: about 0.96 on PrefLib 1, 1 on PrefLib 2 and 0.66 on
PrefLib 3. PrefLib 2 uses c = 3 (see above).

| Quality vs Default (PLRA / PM / RAMP Stage A) | PrefLib 1 | PrefLib 2 | PrefLib 3 |
|---|---|---|---|
| Candidate graph | 0.765 / 0.770 / 0.781 | 0.756 / 0.750 / 0.749 | 0.773 / 0.766 / 0.771 |
| BvN status quo | 0.831 / 0.830 / 0.815 | 0.836 / 0.834 / 0.825 | 0.847 / 0.844 / 0.839 |
| Rule violations per assignment, candidate graph | 0 | 0 | 0 |
| Rule violations per assignment, BvN | 40 / 43 / 22 | 44 / 47 / 24 | 103 / 105 / 67 |

The findings above carry over:
- **G1 holds exactly.** There are 0 violations in every run, against 22–105 per BvN assignment.
- **The cost is 3–8 points of quality,** slightly more than on the larger datasets.
- **γ = 1 everywhere.** On PrefLib 2, Theorem 2's bound is weaker (0.762) because c = 3.
- **δ = 0 except PrefLib 2 with PM (δ ≈ 0.05).** One run in 20 needed a second candidate graph, as on
  ICLR with RAMP.
- **RAMP as Stage A again cuts 2-cycle constraints:**
  - PrefLib 3: from 51–68 to about 2;
  - PrefLib 1 and 2: by about 35%.

## Running

```bash
.venv/bin/python experiments/rq4-candidate-graph/run.py --quick                                   # ~2 s
.venv/bin/python experiments/rq4-candidate-graph/run.py --out experiments/rq4-candidate-graph/results/main
cd experiments/rq4-candidate-graph && ../../.venv/bin/python -m pytest -q
```

Outputs: `summary.csv` (one row per dataset × objective × pipeline) and `report.md`.
