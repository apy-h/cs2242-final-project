# RQ2: comparative benchmarking of MILP, HotCRP, PM and RAMP

**Question.** How do MILP, HotCRP, PM and RAMP compare across different similarity generation models
(reviewer bidding vs text overlap)? We use synthetic stress tests and empirical data: AAMAS 2015 (bids)
and ICLR 2018 (text). We have no HotCRP conference *data*, but we do run HotCRP's assignment *algorithm*
(our port in `HOTCRP/`).

## Methods (original authors' code, unmodified, except HotCRP, which is our port)

| Method | Code | Kind | Sampling |
|---|---|---|---|
| Default | `PM/python/algorithms.py` PLRA at Q = 1 | deterministic | — |
| MILP | `MILP/iter_solve.py` (Leyton-Brown et al. 2022) via `milpGurobi.py` | deterministic | — |
| HotCRP | `HOTCRP/hotcrp` `autoassign` (our port of HotCRP's default min-cost max-flow autoassigner) | deterministic | — |
| PM | `PM/python/algorithms.py` PMQ, β = 0.5 (Xu et al. 2023) | randomized, cap Q | BVN, plain dependent rounding |
| RAMP | `RAMP/ramp/algorithm.py` (Cui et al. 2026), sample-config settings | randomized, cap Q | BVN `--optimize-sampling` (RAMP's own mode) |

All but HotCRP use Gurobi. HotCRP needs only scipy (HiGHS). PM and RAMP run at Q ∈ {0.5, 0.9} by default.

## Data

| Group | Source | Similarity model | Size |
|---|---|---|---|
| AAMAS 2015 | `PM/datasets/aamas2015.in` | bids {0, .25, .5, 1} | 613 papers × 201 reviewers, ℓp = 3, ℓr = 12 |
| ICLR 2018 | `PM/datasets/iclr2018.in` | text, continuous | 911 × 2435, ℓp = 3, ℓr = 6 |
| synthetic text / bids / mixed | `similarityModels.py` | see below | 200 × 120 × 3 seeds, ℓp = 3, ℓr = 6 |

**PrefLib 1–3** (`PM/datasets/preflib{1,2,3}.in`, bids from PrefLib MD-00002) also load, but they
aren't in the default run: pass `--datasets aamas2015 iclr2018 preflib1 preflib2 preflib3`. They are
54 × 31, 52 × 24 and 176 × 146, with ℓp = 3 and ℓr = 6 (7 for PrefLib 2, as in PM's
`classes.py`; otherwise it's infeasible). Like AAMAS they are bids only, so they replicate the bid
results and don't add text data. "No" bids are 0.25 there too, and they make up 80–90% of pairs.

**Synthetic similarity models.** One latent topic model (paper and reviewer Dirichlet topic mixtures)
is observed three ways. Quality is always judged on the latent similarity.
- **text:** cosine of sampled bag-of-words counts. Dense and continuous, like ICLR.
- **bids:** each reviewer bids on ~20 papers they rank highest by noisy latent similarity: eager 1,
  willing 0.5, in a pinch 0.25. Sparse and discrete, like AAMAS.
- **mixed:** the average of the two.

**Synthetic metadata** (`benchInstance.attachMetadata`), attached to every instance, real ones included:
- regions follow reviewer clusters (top singular vectors of the similarity matrix);
- seniority is uniform over 0–3, with ≥ 2 counting as "senior";
- half the papers are written by 1–3 of their 15 most similar reviewers (conflicts of interest);
- coauthors are those co-writers, plus a few random same-region pairs.

## Conversion decisions (read before interpreting results)

- **Same feasible set for everyone** (`methods.feasibleSimilarity`). Every non-conflicted pair gets a
  similarity floor of 10⁻⁴; conflicted pairs get 0. Without the floor, RAMP is infeasible on sparse bid
  data: it only creates variables for positive scores. PM's dense model, by contrast, uses every pair.
  The floor also makes PM, which has no conflict constraint, prefer any allowed pair over a conflicted
  one. `conflictMass` reports any leftover.
- **MILP** treats every reviewer as a PC member (no SPC/AC roles), with `score_threshold: 0` (the toy
  config's 0.15 would drop most of ICLR's small text scores). Its other hyperparameters come from
  `MILP/toy_config.yml`. It gets the floored similarity as its text scores (ntpms = nacl = nk) and, where
  the data has bids, the bids on AAAI's scale (0.25 → 2 "in a pinch", 0.5 → 4 "willing",
  1 → 6 "eager"). It then combines them its own way: score = text^(1/exponent(bid)). Row generation
  runs up to 10 rounds.
- **RAMP's** coauthor and 2-cycle penalties only cover bid pairs (upstream design), so they are
  inactive on text-only data.
- **MILP runs on Gurobi, not CPLEX.** It needs its own Python 3.11 / pandas 1.5 environment
  (see below).
- **HotCRP** (`methods.runHotcrp`) gets these settings:
  - the floored similarity as every reviewer's preference;
  - the conflicts as HotCRP conflicts;
  - `count` = ℓp and `max_load` = ℓr.

  It only uses each reviewer's **rank order** of papers. It minimizes rank cost plus a cost that grows
  with each reviewer's load, so it spreads load and doesn't maximize total similarity. Like HotCRP's
  default, it ignores regions, seniority and coauthors. Its `--disjoint` option (`avoidPairs`) isn't
  used. Ties are broken with the run's `--seed`, like HotCRP's shuffle, so it gives one reproducible
  0/1 matching. Many pairs tie on bid data, so a different seed can give a different matching.

## Metrics (`benchMetrics.py`)

- From the marginals:
  - `trueQuality` (vs. the best possible on the latent or true similarity);
  - `reportedQuality` (vs. Default on what the methods see);
  - `coverage`;
  - `conflictMass`;
  - PM's correlates: `avgMaxProb`, `supportSize`, `entropy`, `l2Norm`.
- Averaged over draws (100 per randomized synthetic run, 30 on real data):
  - `regionDiversity`;
  - `seniorCoverage`;
  - `coauthorCoReviews`;
  - `twoCycles`.
- Also: wall-clock `seconds`.

## Results

The full tables are in `results/preflib-hotcrp/report.md`. That run covers:
- all five methods;
- AAMAS 2015, ICLR 2018 and PrefLib 1–3;
- the three synthetic models.

The command is under Running. It reproduces the earlier `results/main` numbers exactly; that run had no
HotCRP and no PrefLib. Coverage is 1 and conflicts are ~0 for every method everywhere.

| True quality lost vs. the best assignment | AAMAS 2015 (bids) | ICLR 2018 (text) | PrefLib 1 | PrefLib 2 | PrefLib 3 | synth bids | synth mixed | synth text |
|---|---|---|---|---|---|---|---|---|
| MILP | 0.03 | 0.05 | 0.01 | 0.01 | 0.01 | 0.10 | 0.09 | 0.05 |
| HotCRP | 0.05 | **0.63** | 0.01 | 0.01 | 0.04 | 0.10 | 0.08 | 0.04 |
| PM, Q = 0.9 | 0.13 | 0.14 | 0.10 | 0.10 | 0.09 | 0.11 | 0.10 | 0.12 |
| RAMP, Q = 0.9 | 0.09 | 0.06 | 0.05 | 0.07 | 0.03 | 0.10 | 0.09 | 0.05 |
| PM, Q = 0.5 | 0.18 | 0.30 | 0.17 | 0.17 | 0.16 | 0.13 | 0.10 | 0.12 |
| RAMP, Q = 0.5 | 0.20 | 0.29 | 0.18 | 0.18 | 0.16 | 0.13 | 0.10 | 0.06 |

1. **Similarity model matters most for RAMP vs PM.**
   - On text data (ICLR, synthetic text), RAMP at Q = 0.9 keeps far more quality than PM: 0.94 vs 0.86 on
     ICLR. PM is more random there (lower AvgMaxProb).
   - On bid data, the randomized methods lose about the same amount.
   - At Q = 0.5 the cap dominates and PM ≈ RAMP.
   - PrefLib 1–3 are bids and follow the AAMAS pattern, except that RAMP at Q = 0.9 keeps 3–6 points more
     quality than PM there.
2. **RAMP's penalties only bite where there are bids.**
   - On bid data, RAMP cuts coauthors co-reviewing a paper and 2-cycles:
     - AAMAS: coauthors about 4–6 vs PM's 51–55, and 2-cycles 3–4 vs PM's 56–57;
     - PrefLib: 2-cycles 0.1–4.6 vs PM's 3.4–12.3.
   - On text-only ICLR, 2-cycles are unchanged (about 33 for both). RAMP's penalties are defined over bid
     pairs only.
   - RAMP also raises region diversity everywhere (0.76–0.91 vs PM’s 0.72–0.82).
3. **MILP is the best deterministic method.**
   - It has the highest quality after Default and the best region diversity and senior coverage, with the
     fewest coauthor co-reviews (0 on all three PrefLib datasets).
   - But it's deterministic (AvgMaxProb 1), so it has no randomness protection against manipulation.
   - It's also the slowest: 2 min on AAMAS, 50 s on ICLR, vs 13–33 s for RAMP and PM.
4. **HotCRP matches MILP's quality on bids but collapses on ICLR (0.37).** This is by design:
   - HotCRP works from each reviewer's rank order of papers and adds a cost that grows with each
     reviewer's load, so it spreads work evenly.
   - ICLR has 2,435 reviewers for 2,733 review slots. HotCRP gives every reviewer at least one paper
     (max load 2), while Default uses only the 1,587 best-matched reviewers (load up to 6).
   - Most ICLR reviewers have only weak matches, even to their own top-ranked paper. So the mean
     similarity of an assigned pair falls from 0.28 to 0.10.
   - Like HotCRP's default, it ignores regions, seniority and coauthors, so on those it matches Default.
5. **On synthetic text, PM-Q with β = 0.5 never reaches the cap,** so Q = 0.5 and Q = 0.9 give the same
   solution. Its own perturbation term caps the probabilities first.

## Running

From the repo root. Needs Gurobi, `make -C RAMP/common` (sampler), and the MILP environment:

```bash
uv venv --python 3.11 .venv-milp
uv pip install --python .venv-milp/bin/python -r experiments/rq2/requirements-milp.txt

.venv/bin/python experiments/rq2/benchmark.py --quick                                # ~10 s
.venv/bin/python experiments/rq2/benchmark.py --datasets aamas2015 iclr2018 preflib1 preflib2 preflib3 --methods Default PM RAMP MILP HotCRP --out experiments/rq2/results/preflib-hotcrp   # full run (~17 min)
.venv/bin/python experiments/rq2/report.py experiments/rq2/results/main              # writes report.md
cd experiments/rq2 && ../../.venv/bin/python -m pytest -q                            # tests
```

`benchmark.py --help` lists the knobs (datasets, similarity models, seeds, size, methods, Q grid, PM β,
draws, MILP rounds).

### MILP without CPLEX

`MILP/` only touches CPLEX in `lp_solver.solve()`, which reads the `.lp` file MILP wrote, solves it and
writes a CPLEX XML `.sol`. `milpGurobi.py` installs a Gurobi version of that one function, then runs
MILP's own command line (`iter_solve.py` by default, or e.g. `milpGurobi.py data_generator.py`).
Run it from the directory holding the MILP config, because config paths are relative. MILP was written
for Python 3.7 / pandas 1.3 and breaks under pandas 2+, hence `.venv-milp`. On MILP's toy instance it
solves to optimality and stops with upstream's expected message.

PM's dense model on full ICLR 2018 takes about 35 s and 2.5 GB per PM-Q solve.
