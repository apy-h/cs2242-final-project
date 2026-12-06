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
- **The rules** (`shared/rules.py`). Besides the feasibility constraints (demand, capacity, conflicts), FIRM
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
| 1 | The marginal LP: PLRA / PM / RAMP objective, cap q, region rows (≤ 1 expected reviewer per region per paper), senior rows (≥ 1 expected senior), derated capacity ρu | `shared/marginals.py` |
| 2 | Per paper, independently: pivotal sampling of k reviewers with probabilities c·x; redraw the list until it has ≥ 1 senior and ≥ ℓ regions | `firm.drawLists`, `firm.pivotalSample` |
| 3 | Exact MILP over the listed pairs. Demand, capacity, region, seniority, coauthor and 2-cycle are all hard. | `firm.solveInGraph` |
| 4 | If the MILP finds no valid assignment, redraw the whole candidate graph (all lists) | `firm.runFirm` |

1. **Step 1 (marginals).** How each objective is run:
   - **PLRA and PM:** `PM/python` builds and solves its model internally, so the extra rows can't be added
     to it. Their published objectives (Σ s·x and Σ s·(x − βx²)) are restated in `shared/marginals.py`, with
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

Run on the canonical suite: 10 adversarial instances, 9 benchmark instances (3 seeds × text / bids /
mixed) and the six empirical datasets. Q₀ = ½, c = 4 (3 on PrefLib 2); 20 FIRM runs and 100 BvN draws per
instance and Step-1 objective. Full tables are in `results/main/report.md`; figure:
`results/figures/rq4Firm.png`. Synthetic rows average their instances.

| Quality vs Default: FIRM / BvN status quo (PLRA · PM · RAMP Step 1) | PLRA | PM | RAMP |
|---|---|---|---|
| adversarial | 0.845 / 0.941 | 0.845 / 0.895 | 0.845 / 0.937 |
| benchmark text | 0.927 / 0.967 | **0.927 / 0.912** | 0.927 / 0.960 |
| benchmark bids | 0.690 / 0.848 | 0.689 / 0.844 | 0.692 / 0.843 |
| benchmark mixed | 0.795 / 0.898 | 0.794 / 0.871 | 0.792 / 0.880 |
| PrefLib 1 | 0.775 / 0.831 | 0.771 / 0.833 | 0.778 / 0.817 |
| PrefLib 2 | 0.759 / 0.838 | 0.759 / 0.831 | 0.741 / 0.817 |
| PrefLib 3 | 0.771 / 0.847 | 0.771 / 0.843 | 0.773 / 0.840 |
| AAMAS 2016 | 0.747 / 0.812 | 0.745 / 0.807 | 0.737 / 0.779 |
| AAMAS 2015 | 0.767 / 0.832 | 0.767 / 0.824 | 0.762 / 0.806 |
| ICLR 2018 | 0.851 / 0.909 | **0.850 / 0.856** | 0.851 / 0.888 |

| Rule violations per assignment | FIRM | BvN (PLRA / PM / RAMP) |
|---|---|---|
| synthetic | 0 | 108–224 |
| PrefLib 1–3 | 0 | 22–105 |
| AAMAS 2016 / 2015 | 0 | 154–454 |
| ICLR 2018 | 0 | 570–1,130 |

1. **G1 holds exactly.** Every FIRM output obeyed every rule, on all 10 datasets. BvN outputs broke tens to
   over a thousand rules per assignment: mostly same-region reviewers on a paper, plus papers with no
   senior reviewer, coauthor pairs and 2-cycles (fewer with RAMP, whose penalties act on bid data).
2. **The cost in quality depends on the similarity model.**
   - Empirical data: 4–8 points on PrefLib, 4–7 on AAMAS and 0.6–6 on ICLR. It is smallest against PM
     on ICLR (0.6 points; PM's BvN already gives up quality) and PrefLib 2, and against RAMP on the other
     bid datasets (PrefLib 1 and 3, AAMAS 2016 and 2015).
   - Synthetic text: small (about 4 points against PLRA and RAMP), and FIRM *beats* PM's BvN (0.927 vs
     0.912), as on ICLR.
   - Synthetic bids: large, about 15 points: with sparse bids, the small Step-1 cap q = Q₀/c = ⅛ and the hard
     rules leave few good candidates. Mixed: 8–10 points; adversarial: 5–10.
   - After the MILP, the Step-1 objective hardly matters: PLRA, PM and RAMP end within about 0.02.
3. **Against planted collusion rings, FIRM is far more robust** (adversarial instances):

   | | colluders per ring paper | P(ring paper gets ≥ 1 colluder) |
   |---|---|---|
   | FIRM (any Step 1) | **0.25** | **0.59–0.60** |
   | BvN status quo | 0.93–1.0 | 0.75–0.80 |

   The 0.25 is the Step-1 cap q = ⅛ binding for each of a ring paper's two colluders.
4. **FIRM's measured quantities are favorable on every dataset:**
   - **γ = 1:** every list was accepted on the first draw (theoretical lower bound 0.922; 0.762 on
     PrefLib 2, where c = 3);
   - **δ = 0 except ICLR with RAMP (0.05) and adversarial with PLRA (0.005):** about one run in 20, or one
     in 200, needed a second candidate graph; no MILP hit its time limit;
   - the 2-cycle and coauthor constraint counts match their expected values (c/γ)²X;
   - the MILPs are small: 12 variables per paper.
5. **RAMP as Step 1 cuts the 2-cycle constraints on empirical bids** (AAMAS 2016: 552 → 31, AAMAS 2015:
   736 → 32, PrefLib 3: 56 → 2, PrefLib 1–2: about −35%), because RAMP's 2-cycle penalty already steers x
   away from mutual-review pairs. It has no such effect on ICLR (no bids) or on the synthetic instances.

**Takeaway:** FIRM obeys every rule in every run, where BvN breaks tens to over a thousand per assignment,
and it is far more robust against planted rings. It costs 1–8 points of quality on empirical data and text,
more on sparse synthetic bids (about 15), and its measured quantities (γ, δ, constraint counts) are
favorable everywhere.

## Reproduce

From the repo root. Needs Gurobi and the sampler binary (`make -C RAMP/common`).

```bash
.venv/bin/python experiments/rq4-candidate-graph/run.py --quick        # smoke run (results/quick)
.venv/bin/python experiments/rq4-candidate-graph/run.py                # every kind of data, PrefLib included -> results/main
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
- `firmFigure.py` combines run folders (default `results/main`, plus the old `results/preflib` if present; missing ones are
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
