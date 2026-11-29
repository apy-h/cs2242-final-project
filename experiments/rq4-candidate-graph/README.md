# RQ4: can a randomized assignment obey every rule and still bound joint probabilities?

## Question

Randomized reviewer assignment first computes a **marginal matrix** x, where x[p, r] is the probability
that reviewer r reviews paper p. PLRA, PM and RAMP all produce such an x and then sample one concrete
assignment from it with **BvN sampling** (Birkhoff–von Neumann: write x as a lottery over integral
assignments and draw one). BvN keeps each pair's probability exactly, but:
- it correlates pairs on different papers, so it gives no worst-case bound on the joint probability of a
  set of assignments;
- it cannot enforce "who may review together" rules, except softly.

This experiment tests **FIRM (Feasible Independent Randomized Matching)**, the randomized assignment
algorithm this repository introduces, as a replacement for BvN. FIRM:
1. draws, for every paper independently, a short random **candidate list** from c·x;
2. chooses the final assignment **only from the lists**, with an exact MILP in which every rule is a hard
   constraint.

Two guarantees follow:
- **G1 (rules always hold):** the MILP enforces the rules exactly.
- **G2 (joint bound):** a pair can only be assigned if it was listed, and lists are independent across
  papers, so joint probabilities multiply.

Does FIRM deliver both guarantees in practice, at what cost in quality, and are its measured quantities
(list acceptance, redraws, constraint counts) as favorable as the theory predicts?

## Method

### Terms

- **MILP:** mixed-integer linear program; here, an exact optimization over 0/1 assignment variables.
- **Pivotal sampling** (Deville–Tillé): a way to pick a fixed number of items so that each item i is
  included with probability exactly πᵢ. It walks the items in random order and moves probability between
  pairs of them until every item is in or out.
- **The rules** (`lib/rules.py`). Besides the feasibility constraints (demand, capacity, conflicts), FIRM
  enforces four admissibility rules:
  - **region:** at most one reviewer per region on each paper;
  - **seniority:** at least one senior reviewer on each paper;
  - **coauthor:** no two coauthors review the same paper;
  - **2-cycle:** no two authors review each other's papers.
- **Parameters** (`run.py` flags):
  - **Q₀** = ½ (`--Q0`): the cap on any pair's final probability;
  - **c** = 4 (`--c`): the oversampling factor; each list has k = c·ℓ = 12 reviewers (ℓ = reviewers per
    paper);
  - **q** = Q₀/c: the cap on x in Step 1, so that c·x ≤ Q₀;
  - **ρ** = ½ (`--rho`): capacity derating; Step 1 lets reviewer r take at most ρ·u_r expected papers
    (u_r = r's capacity), leaving room for the MILP.

### FIRM, step by step

| Step | What it does | Code |
|---|---|---|
| 1 | The marginal LP: PLRA / PM / RAMP objective, cap q, region rows (≤ 1 expected reviewer per region per paper), senior rows (≥ 1 expected senior), derated capacity ρu | `lib/marginals.py` |
| 2 | Per paper, independently: pivotal sampling of k reviewers with probabilities c·x; redraw the list until it has ≥ 1 senior and ≥ ℓ regions | `firm.drawLists`, `firm.pivotalSample` |
| 3 | Exact MILP over the listed pairs. Demand, capacity, region, seniority, coauthor and 2-cycle are all hard. | `firm.solveInGraph` |
| 4 | If the MILP finds no valid assignment, redraw the whole candidate graph (all lists) | `firm.runFirm` |

1. **Step 1 (marginals).** How each objective is run:
   - **PLRA and PM:** `PM/python` builds and solves its model internally, so the extra rows can't be added
     to it. Their published objectives (Σ s·x and Σ s·(x − βx²)) are restated in `lib/marginals.py`, with
     the rows added.
   - **RAMP:** runs unmodified (`RAMP/ramp/algorithm.py`) at cap q. The rows are added by wrapping the
     helper it calls just before solving, so RAMP's own objective is untouched.
2. **Step 2 (candidate lists).** Each list is accepted only if it has a senior and ℓ distinct regions;
   otherwise that paper's list is redrawn. The lists form the **candidate graph**.
3. **Step 3 (MILP).** It maximizes similarity over the listed pairs only, with every rule as a hard
   constraint, under a 120 s time limit.
4. **Step 4 (redraw).** If the MILP is infeasible, all lists are discarded and Step 2 runs again, up to
   `--max-graphs` (50) candidate graphs. A MILP stopped by its time limit before finding any solution is
   also redrawn, but counted separately as a **timeout** (`meanTimeouts`).

FIRM's random draws are keyed per instance (`instances.instanceRng`, from `--seed`) and restarted for each
Step-1 objective, so an instance gets the same draws whatever else is in the run, and the three
objectives face the same luck.

### What is measured (`run.py`)

For each instance and each Step-1 objective:
- **FIRM**, 20 independent runs (`--runs`):
  - quality of the final assignment (total similarity relative to Default);
  - **rule violations** (should all be 0);
  - FIRM's measured quantities:
    - **γ:** list acceptance rate (accepted lists ÷ raw lists drawn), against its theoretical lower bound;
    - **δ:** share of candidate graphs with no valid assignment. Timeouts are excluded, so δ counts
      infeasible candidate graphs only;
    - **X₂, X_co:** the expected 2-cycle and coauthor masses of x, and the actual number of 2-cycle /
      coauthor rows in the MILP against their bound (c/γ)²X;
  - MILP size and time, and MILP timeouts per run.
- **BvN status quo:** the unmodified method at cap Q₀ (PM with the same β = 0.5), then 100 BvN draws
  (`--bvn-draws`; RAMP uses its own sampling mode). Quality, and the same rule-violation counts.
- **Adversarial instances only:** both are also scored on `colluderMass` (expected colluders on a ring
  paper, from the marginals) and `ringHitProb` (share of ring papers that get ≥ 1 colluder).

## Data

The canonical instances every experiment uses (`shared/instances.suite`; choose kinds with `--data`,
empirical datasets with `--datasets`):
- **Adversarial:** seeds 0–9, 100 papers × 60 reviewers, with planted collusion rings.
- **Benchmark:** text, bids and mixed observation models × seeds 0–2, 200 papers × 120 reviewers.
- **Empirical:** the six datasets (PrefLib 1–3, AAMAS 2016, AAMAS 2015, ICLR 2018).
- **All carry synthetic metadata:**
  - 8 regions;
  - seniority 0–3, with ≥ 2 counting as senior;
  - authorship and coauthors.

  The rules need this metadata and the empirical datasets don't have it. The exception is ICLR 2018,
  which uses its real conflicts as its authorship (see the RQ2 README): its conflict, 2-cycle and coauthor
  rules come from the empirical data.

Two parameters adapt per instance:
- **ρ** = ½ unless total demand needs more (`marginals.autoRho` raises it to 1.1 × demand / capacity:
  about 0.92 on the 100 × 60 and 200 × 120 synthetic instances, about 0.84 on AAMAS).
- **c** = 4 unless some paper has too few eligible reviewers (`marginals.autoC`).
  - At cap q = Q₀/c, a paper needs c·ℓ/Q₀ = 24 non-conflicted reviewers.
  - PrefLib 2 has only 24 reviewers, so the author conflicts leave some papers short. There c drops to 3:
    q = ⅙ and lists of k = 9.
  - The final cap Q₀ = ½ still holds; the lists are just shorter, and the lower bound on γ is weaker.
  - The `c` column of `summary.csv` records the value actually used.

## Results

> **These results predate the canonical suite.** They predate the consistency changes in `TODO.md` (the
> canonical instance suite, six datasets, the same conflicts in every experiment) and will be updated
> after the rerun. The earlier synthetic instance was 400 papers × 440 reviewers (mixed model), where
> capacity allowed ρ = ½.

Q₀ = ½, c = 4; 20 FIRM runs and 100 BvN draws per row. Full tables are in `results/document/report.md`.

| Quality vs Default (mean) | synthetic (400 × 440) | AAMAS 2015 | ICLR 2018 |
|---|---|---|---|
| FIRM (PLRA / PM / RAMP Step 1) | 0.894 / 0.894 / 0.893 | 0.767 / 0.764 / 0.762 | 0.850 / 0.850 / 0.849 |
| BvN status quo (PLRA / PM / RAMP at cap Q₀) | 0.954 / 0.915 / 0.947 | 0.833 / 0.826 / 0.806 | 0.909 / 0.855 / 0.888 |
| Rule violations per assignment, FIRM | 0 | 0 | 0 |
| Rule violations per assignment, BvN (PLRA / PM / RAMP) | 328 / 318 / 210 | 455 / 449 / 230 | 1,140 / 984 / 570 |

1. **G1 holds exactly.**
   - Every FIRM output obeyed every rule.
   - BvN outputs broke hundreds of rules per assignment:
     - mostly same-region reviewers on a paper;
     - plus 53–108 papers with no senior reviewer;
     - plus coauthor pairs and 2-cycles: 1–60 per assignment on synthetic data and AAMAS (fewer with
       RAMP, whose penalties act on bid data), and 111–297 on ICLR, whose real coauthors are many
       (6,450 pairs).
2. **The cost is up to 7 points of similarity**, from the smaller Step-1 cap q = Q₀/c = ⅛ and the hard
   rules.
   - It is smallest against PM on ICLR (0.5 points), where PM's BvN already gives up quality.
   - After the MILP, the Step-1 objective hardly matters: PLRA, PM and RAMP end within 0.005 of each
     other.
3. **FIRM's measured quantities are favorable on every dataset:**
   - **γ = 1:** every list was accepted on the first draw (theoretical lower bound: 0.922);
   - **δ = 0 except ICLR with RAMP (δ ≈ 0.05):** one run in 20 needed a second candidate graph; every
     other run's MILP was feasible on the first;
   - the MILP has 12 variables per paper and solves in under 0.4 s;
   - the 2-cycle and coauthor constraint counts match their expected values.
4. **RAMP as Step 1 cuts the 2-cycle constraints on AAMAS from about 750 to 32**, because RAMP's 2-cycle
   penalty already steers x away from mutual-review pairs. It has no such effect on ICLR, which has no
   bids.

### PrefLib 1–3

Same settings, run separately (full tables in `results/preflib/report.md`). ρ is raised by demand: about
0.96 on PrefLib 1, 1 on PrefLib 2 and 0.66 on PrefLib 3. PrefLib 2 uses c = 3 (see Data).

| Quality vs Default (PLRA / PM / RAMP Step 1) | PrefLib 1 | PrefLib 2 | PrefLib 3 |
|---|---|---|---|
| FIRM | 0.765 / 0.770 / 0.781 | 0.756 / 0.750 / 0.749 | 0.773 / 0.766 / 0.771 |
| BvN status quo | 0.831 / 0.830 / 0.815 | 0.836 / 0.834 / 0.825 | 0.847 / 0.844 / 0.839 |
| Rule violations per assignment, FIRM | 0 | 0 | 0 |
| Rule violations per assignment, BvN | 40 / 43 / 22 | 44 / 47 / 24 | 103 / 105 / 67 |

The findings above carry over:
- **G1 holds exactly.** There are 0 violations in every run, against 22–105 per BvN assignment.
- **The cost is 3–8 points of quality,** slightly more than on the larger datasets.
- **γ = 1 everywhere.** On PrefLib 2, the lower bound on γ is weaker (0.762) because c = 3.
- **δ = 0 except PrefLib 2 with PM (δ ≈ 0.05).** One run in 20 needed a second candidate graph, as on
  ICLR with RAMP.
- **RAMP as Step 1 again cuts 2-cycle constraints:**
  - PrefLib 3: from 51–68 to about 2;
  - PrefLib 1 and 2: by about 35%.

**Takeaway:** FIRM obeys every rule in every run, where BvN breaks tens to hundreds per assignment. It
costs up to 7 points of quality (3–8 on PrefLib), and its measured quantities (γ, δ, constraint counts)
are favorable everywhere.

## Reproduce

From the repo root. Needs Gurobi and the sampler binary (`make -C RAMP/common`).

```bash
.venv/bin/python experiments/rq4-candidate-graph/run.py --quick        # smoke run (results/quick)
.venv/bin/python experiments/rq4-candidate-graph/run.py                # every kind of data -> results/main
.venv/bin/python experiments/rq4-candidate-graph/run.py --data empirical \
    --datasets preflib1 preflib2 preflib3 --out experiments/rq4-candidate-graph/results/preflib   # PrefLib 1-3
.venv/bin/python experiments/rq4-candidate-graph/firmFigure.py [--runs <run dir> ...]   # rq4Firm.png
cd experiments/rq4-candidate-graph && ../../.venv/bin/python -m pytest -q                # tests
```

- `--quick` runs one small (40 × 24) seed per synthetic setting and PrefLib 1–2 only, with 3 FIRM runs
  and 20 BvN draws.
- `run.py --help` lists the other knobs: `--data`, `--datasets`, `--objectives`, `--Q0`, `--c`, `--rho`,
  `--beta`, `--runs`, `--bvn-draws`, `--max-graphs`, `--seed`.

Outputs:
- `run.py` writes `summary.csv` (one row per instance × objective × method), `report.md` and the run's
  config to its `--out` folder. `report.md` has four sections: quality and rule violations; violations by
  rule; FIRM's measured quantities; collusion rings (adversarial instances only).
- `firmFigure.py` combines run folders (default `results/main` and `results/preflib`; missing ones are
  skipped) into `rq4Firm.png`, following `experiments/shared/figureStyle.py`:
  - left: rule violations per assignment under BvN (log scale); the script checks that FIRM has none;
  - right: quality (share of Default's), BvN (hollow) against FIRM (filled);
  - one row per dataset, one color per Step-1 objective; rows with several instances are averaged.

## Caveats

- **Quality is lower by design.** The Step-1 cap q = Q₀/c is c times tighter than the status quo's, and
  the rules are hard; both cost similarity.
- **The rules rest on synthetic metadata** (regions, seniority, authorship, coauthors) everywhere except
  ICLR's real conflicts, which serve as its authorship.
- **ρ and c adapt per instance** (`autoRho`, `autoC`), so the derating and the list length are not the
  same on every dataset; `summary.csv` records the values used.
- **BvN draws are not bit-reproducible:** the sampler seeds from the clock, so BvN quality and violation
  counts carry Monte Carlo error. FIRM's draws are seeded (`--seed`, per instance).
- **A MILP timeout is not an infeasibility.** Graphs abandoned at the 120 s time limit are redrawn but
  reported apart (`meanTimeouts`), so δ does not count them.
