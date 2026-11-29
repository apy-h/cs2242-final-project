# RQ2: how do seven assignment algorithms compare across similarity models?

## Question

A conference must assign each submitted paper to a few reviewers. Every method here starts from a
**similarity matrix**: one score per (paper, reviewer) pair saying how well the reviewer fits the paper.
That score can come from **reviewer bids** (reviewers say which papers they want) or from **text overlap**
(the paper's text compared with the reviewer's own papers). The two look very different: bids are sparse
and take a few discrete values; text scores are dense and continuous.

How do seven assignment methods compare across these similarity models (reviewer bidding vs text overlap)?
- **Default:** the assignment with the highest total similarity, without any randomness.
- **MILP:** the mixed-integer program used at AAAI (Leyton-Brown et al. 2022). It is deterministic and
  adds rewards and penalties for regions, seniority, coauthors co-reviewing a paper and 2-cycles (two reviewers who each review a paper written
  by the other).
- **HotCRP:** the default autoassigner of the HotCRP conference system, run through the Python port in
  `HOTCRP/`. It is deterministic.
- **PLRA** (Jecmen et al. 2020): a randomized assignment that caps every pair's probability at Q.
- **PM-Q** (Perturbed Maximization, Xu et al. 2023): PLRA plus a quadratic perturbation of strength β
  that spreads probability further.
- **PM-E** (Xu et al. 2023): the same with an exponential perturbation of strength α.
- **RAMP** (Cui et al. 2026): a randomized assignment with a cap Q that also rewards region diversity and
  penalizes coauthors co-reviewing a paper and 2-cycles.

FIRM, the algorithm RQ4 introduces, runs on the same instances and metrics as an eighth method (with
PLRA's, PM-Q's or RAMP's objective as its Step 1), in its own run (`results/firm`) merged into the report.

A randomized method first computes **marginals**: a matrix x where x[p, r] is the probability that
reviewer r reviews paper p. It then draws one concrete assignment with those probabilities by **BvN
sampling** (Birkhoff–von Neumann decomposition: dependent rounding that keeps every pair's probability
exactly at x[p, r]).

The benchmark runs on all three kinds of data in the shared instance suite:
- synthetic adversarial instances (planted collusion rings);
- synthetic benchmark instances (text, bids and mixed similarity);
- the six empirical datasets (AAMAS 2015/2016 and PrefLib 1–3 = bids, ICLR 2018 = text).

## Method

### Methods and code

Every method runs from its original authors' code, unmodified, except HotCRP, which is a Python port in
`HOTCRP/`. The runners are in `experiments/shared/methods.py`.

| Method | Code | Kind | Sampling |
|---|---|---|---|
| Default | `PM/python/algorithms.py` PLRA at Q = 1 | deterministic | — |
| MILP | `MILP/iter_solve.py` (Leyton-Brown et al. 2022) via `milpGurobi.py` | deterministic | — |
| HotCRP | `HOTCRP/hotcrp` `autoassign` (a port of HotCRP's default min-cost max-flow autoassigner) | deterministic | — |
| PLRA | `PM/python/algorithms.py` PLRA at cap Q (Jecmen et al. 2020) | randomized, cap Q | BVN, plain dependent rounding |
| PM-Q | `PM/python/algorithms.py` PMQ, β = 0.5 (Xu et al. 2023) | randomized, cap Q | BVN, plain dependent rounding |
| PM-E | `PM/python/algorithms.py` PME, α = 1 (Xu et al. 2023) | randomized, cap Q | BVN, plain dependent rounding |
| RAMP | `RAMP/ramp/algorithm.py` (Cui et al. 2026), sample-config settings | randomized, cap Q | BVN `--optimize-sampling` (RAMP's own mode) |
| FIRM-PLRA / FIRM-PM-Q / FIRM-RAMP | `shared/marginals.py` Step 1 with that objective at q = Q/c, then `shared/firm.py` (RQ4) | randomized, final cap Q | FIRM's own candidate lists + MILP, not BvN |

- All but HotCRP use Gurobi. HotCRP needs only scipy (HiGHS).
- The four randomized methods run at Q ∈ {0.5, 0.9} by default.
- PLRA uses PM's copy of the PLRA LP (as in RQ1), not `PLRA/`'s CLI scripts. It is the same LP.
- PM-E's α = 1 gives about the same quality as PM-Q's β = 0.5 on the empirical data (RQ1).
- RAMP's sample-config settings (`RAMP/ramp/config.yaml`) are β = 0.1, region reward 0.05, coauthor
  penalty 0.2 and 2-cycle penalty 0.1.
- `--methods` takes the names in this table (`PM-Q`, `PM-E`, ...). The default is the seven methods
  above FIRM; the FIRM methods run only when named, so a default run is unchanged by them.
- FIRM uses RQ4's settings: c = 4, ρ = ½ (`--firm-c`, `--firm-rho`, adapted per instance as in RQ4) and
  PM-Q's β for its PM objective. Q is its final pair cap Q₀, so it runs at the same Q grid.
  - Its sampled metrics come from as many independent FIRM runs as the other methods get BvN draws (100
    synthetic, 30 empirical). Its runs are keyed per instance (`instances.instanceRng`, `--seed`).
  - Its exact metrics (trueQuality, reportedQuality, coverage, conflictMass, colluderMass) use the mean
    of those runs, an unbiased estimate of its marginals.
  - PM's four correlates are left blank for FIRM: its marginals have no closed form, and an empirical
    mean over 30–100 runs understates support size and entropy and overstates avgMaxProb.

### Conversion decisions (read before interpreting results)

- **Same feasible set for everyone** (`methods.feasibleSimilarity`).
  - Every non-conflicted pair gets a similarity floor of 10⁻⁴; conflicted pairs get 0.
  - Without the floor, RAMP is infeasible on sparse bid data: it only creates variables for positive
    scores. PM's dense model, by contrast, uses every pair.
  - The floor also makes PM, which has no conflict constraint, prefer any allowed pair over a conflicted
    one. `conflictMass` reports any leftover.
- **MILP** settings:
  - It treats every reviewer as a PC member, with no SPC or AC roles. Large conferences such as AAAI have
    three reviewing tiers: **PC members** (program committee; ordinary reviewers who write reviews),
    **SPC members** (senior PC; each oversees a few papers, leads discussion and writes a meta-review) and
    **ACs** (area chairs; each oversees many papers in an area and recommends decisions). The AAAI MILP
    assigns all three at once, with separate rules for each. None of the datasets here records roles, so
    only its PC part is used: like every other method, it assigns ordinary reviewers to papers.
  - It uses `score_threshold: 0`. The toy config's 0.15 would drop most of ICLR's small text scores. Its
    other hyperparameters come from `MILP/toy_config.yml`.
  - It gets the floored similarity as its text scores (ntpms = nacl = nk). Where the data has bids, it
    also gets the bids on AAAI's scale: 0.25 → 2 "in a pinch", 0.5 → 4 "willing", 1 → 6 "eager". It
    then combines them its own way: score = text^(1/exponent(bid)).
  - Row generation (re-solving with the co-review constraints that the last solution violated) runs up
    to 10 rounds (`--milp-max-iter`).
  - **MILP runs on Gurobi, not CPLEX.** It needs its own Python 3.11 / pandas 1.5 environment (see
    Reproduce, "MILP environment").
- **RAMP's** coauthor and 2-cycle penalties only cover bid pairs (upstream design), so they are inactive
  on text-only data.
- **HotCRP** (`methods.runHotcrp`) gets these settings:
  - the floored similarity as every reviewer's preference;
  - the conflicts as HotCRP conflicts;
  - `count` = ℓp and `max_load` = ℓr.

  It only uses each reviewer's **rank order** of papers. It minimizes rank cost plus a cost that grows
  with each reviewer's load, so it spreads load and doesn't maximize total similarity. Like HotCRP's
  default, it ignores regions, seniority and coauthors. Its `--disjoint` option (`avoidPairs`) isn't
  used. Ties are broken with the run's `--seed`, like HotCRP's shuffle, so it gives one reproducible
  0/1 matching. Many pairs tie on bid data, so a different seed can give a different matching.

### Metrics (`shared/evaluation.py`)

- From the marginals:
  - `trueQuality` (vs. the best possible on the latent or true similarity);
  - `reportedQuality` (vs. Default on what the methods see);
  - `coverage`;
  - `conflictMass` (expected number of authors assigned to their own paper);
  - PM's structural correlates: `avgMaxProb` (average max probability), `supportSize` (number of pairs
    with nonzero probability), `entropy`, `l2Norm`.
- Averaged over BvN draws, each with its Monte Carlo standard error (`<metric>Se`). Randomized runs use
  `--samples` draws (100) on synthetic instances and `--empirical-samples` draws (30) on empirical data:
  - `regionDiversity` (distinct reviewer regions per paper);
  - `seniorCoverage` (share of papers with at least one senior reviewer);
  - `coauthorCoReviews` (pairs of coauthors reviewing the same paper);
  - `twoCycles` (pairs of reviewers who each review a paper written by the other).
- On adversarial instances only:
  - `colluderMass` (expected colluders on a ring paper, from the marginals);
  - `ringHitProb` (share of ring papers with at least one colluder, per draw), with `ringHitProbSe`.

  `report.py` shows these columns only for datasets that recorded them.
- Also: wall-clock `seconds`.

## Data

All instances come from the shared suite (`shared/instances.suite`), one kind per `--data` value. By
default `benchmark.py` runs all three, in this order:

| Kind | Generator | Instances (canonical suite) | Scored on rings |
|---|---|---|---|
| adversarial | `instances.generateAdversarial` | seeds 0–9, 100 papers × 60 reviewers, 5 rings of 3 | yes |
| benchmark | `instances.generateBenchmark` | text / bids / mixed × seeds 0–2, 200 × 120 | no |
| empirical | `instances.empiricalInstance` | the six datasets below (`--datasets` narrows them) | no |

- ℓp (reviewers per paper) = 3 and ℓr (maximum papers per reviewer) = 6 on both synthetic kinds.
- `--quick` uses the quick suite: one 40 × 24 seed per synthetic setting, and PrefLib 1–2.
- Report sections are keyed `adversarial`, `benchmark <model>` (averaged over seeds) and the empirical
  dataset's name, in the shared order (`figureStyle.DATA_ORDER`).

### Adversarial instances

The threat model of Jecmen et al. 2020 and Xu et al. 2023:
- observed similarity is the latent similarity plus noise;
- each ring's members author one paper each and inflate their observed similarity on the other members'
  papers to 1.

Rows on these instances also record `colluderMass`, `ringHitProb` and `ringHitProbSe`.

### Benchmark similarity models

One latent topic model (paper and reviewer Dirichlet topic mixtures) is observed three ways. Quality is
always judged on the latent similarity.
- **text:** cosine of sampled bag-of-words counts. Dense and continuous, like ICLR.
- **bids:** each reviewer bids on ~20 papers they rank highest by noisy latent similarity: eager 1,
  willing 0.5, in a pinch 0.25. Sparse and discrete, like AAMAS.
- **mixed:** the average of the two.

### Empirical datasets

| Dataset | Source | Similarity model | Size |
|---|---|---|---|
| PrefLib 1–3 | `PM/datasets/preflib{1,2,3}.in` (PrefLib MD-00002) | bids {0, .25, .5, 1} | 54 × 31, 52 × 24, 176 × 146; ℓp = 3, ℓr = 6 (7 for PrefLib 2) |
| AAMAS 2016 | `PM/datasets/aamas2016.in` | bids {0, .25, .5, 1} | 442 × 161, ℓp = 3, ℓr = 12 |
| AAMAS 2015 | `PM/datasets/aamas2015.in` | bids {0, .25, .5, 1} | 613 papers × 201 reviewers, ℓp = 3, ℓr = 12 |
| ICLR 2018 | `PM/datasets/iclr2018.in` | text, continuous | 911 × 2435, ℓp = 3, ℓr = 6 |

- All six empirical datasets are in the default run.
- The loads follow PM's `classes.py`. PrefLib 2 needs ℓr = 7, or it is infeasible.
- Like AAMAS, PrefLib is bids only. Its "no" bids are 0.25 too, and they make up 80–90% of pairs.

### Synthetic metadata

`instances.attachMetadata` attaches metadata to benchmark and empirical instances:
- regions follow reviewer clusters (top singular vectors of the similarity matrix);
- seniority is uniform over 0–3, with ≥ 2 counting as "senior";
- half the papers are written by 1–3 of their 15 most similar reviewers (conflicts of interest);
- coauthors are those co-writers, plus a few random same-region pairs.

Adversarial instances draw theirs inside `generateAdversarial`: regions follow each reviewer's main topic,
and the ring papers' authors are fixed by the rings.

### Exception: ICLR 2018 keeps ICLR's real conflicts

- PLRA's `mask_matrix` (3,135 pairs on 886 of 911 papers, the same conflicts every experiment uses)
  replaces the synthetic authorship.
- So ICLR's conflicts, 2-cycles and authorship-based coauthor pairs (6,450) all come from the empirical
  data. Only regions, seniority and the few random coauthor pairs are synthetic.
- ICLR's real conflicts are much harsher than the synthetic ones: they hit 97% of papers, and for 696
  papers they remove the single best-matching reviewer.
- True quality is measured against the best conflict-free assignment, so this lowers the bar every method
  is compared to.

### Why ICLR's conflicts are read as authorship

Neither PLRA's paper nor its repository says how `mask_matrix` was built (the repository only says
1 = conflict). The ICLR 2018 similarities come from Xu, Zhao, Shi, Zhang & Shah, "On Strategyproof
Conference Peer Review" (IJCAI 2019, [arXiv:1806.06266](https://arxiv.org/abs/1806.06266)). That paper
builds the reviewer pool from the papers' authors and studies authorship conflicts only (§5):

> "we set the collection of all authors as the reviewer pool since the actual identities of the
> collection of reviewers are not available. We then compute a similarity between every reviewer-paper
> pair based on the text of the paper and the contents of the reviewer's published papers." (§5.2)
>
> "The most prominent type of conflicts is authorships, and throughout this section we restrict
> attention to the authorship conflict graph." (§5)

The data matches that construction:
- a median of 3 conflicts per paper (an author list);
- 2,428 of the 2,435 reviewers have a conflict, 1,985 of them exactly one (each author's own paper);
- conflicted pairs are the most similar pairs by far (mean 0.25 vs 0.03 overall), because each reviewer's
  profile is built from their own papers.

The 7 reviewers and 25 papers without any conflict are consistent with imperfect author-name matching.
Reading conflicts as authorship is therefore an inference from the source and the data, not a label in
the file.

## Results

> **These results predate the shared instance suite** and will be updated after the rerun.
> `results/all7` was made with the earlier `benchmark.py` (benchmark instances at 200 × 120, seeds 0–2,
> plus five empirical datasets; no adversarial instances, no AAMAS 2016). Its CSV tags rows with
> `source` ("synthetic" = benchmark, "real" = empirical) instead of `kind`; `report.py` reads both.

> FIRM has no RQ2 results yet: `results/firm` comes from the rerun (`TODO.md`, lane 4).

The full tables are in `results/all7/report.md`. That run covers:
- all seven methods;
- AAMAS 2015, ICLR 2018 and PrefLib 1–3;
- the three benchmark similarity models.

Rerunning the benchmark and empirical kinds reproduces these numbers, except that a few benchmark-bids
rows can move by about 1% of true quality: coarse bids leave ties between assignments of equal reported
quality, and Gurobi can break them differently. Coverage is 1 and conflicts are ~0 for every method
everywhere.

| True quality lost vs. the best assignment | AAMAS 2015 (bids) | ICLR 2018 (text) | PrefLib 1 | PrefLib 2 | PrefLib 3 | benchmark bids | benchmark mixed | benchmark text |
|---|---|---|---|---|---|---|---|---|
| MILP | 0.03 | 0.07 | 0.01 | 0.01 | 0.01 | 0.11 | 0.09 | 0.05 |
| HotCRP | 0.05 | **0.39** | 0.01 | 0.01 | 0.04 | 0.10 | 0.08 | 0.04 |
| PLRA, Q = 0.9 | 0.03 | 0.01 | 0.03 | 0.02 | 0.02 | 0.10 | 0.07 | 0.02 |
| PM-Q, Q = 0.9 | 0.13 | 0.13 | 0.10 | 0.10 | 0.09 | 0.11 | 0.10 | 0.12 |
| PM-E, Q = 0.9 | 0.07 | 0.10 | 0.04 | 0.04 | 0.04 | 0.10 | 0.09 | 0.10 |
| RAMP, Q = 0.9 | 0.09 | 0.06 | 0.05 | 0.07 | 0.03 | 0.11 | 0.09 | 0.05 |
| PLRA, Q = 0.5 | 0.17 | 0.09 | 0.17 | 0.16 | 0.15 | 0.13 | 0.09 | 0.05 |
| PM-Q, Q = 0.5 | 0.18 | 0.14 | 0.17 | 0.17 | 0.16 | 0.12 | 0.10 | 0.12 |
| PM-E, Q = 0.5 | 0.17 | 0.13 | 0.17 | 0.17 | 0.16 | 0.12 | 0.10 | 0.10 |
| RAMP, Q = 0.5 | 0.19 | 0.12 | 0.18 | 0.18 | 0.16 | 0.13 | 0.10 | 0.06 |

1. **At the same cap Q, quality mostly tracks how random each method chooses to be.**
   - The cap is only an upper limit. At Q = 0.9:
     - PLRA uses all of it (AvgMaxProb 0.9) and is close to deterministic, so it keeps the most quality
       (1–3% loss on empirical data).
     - PM-Q spreads probability the most (AvgMaxProb 0.41–0.63 on empirical data) and loses the most
       (9–13%).
     - PM-E (0.51–0.76) and RAMP (0.77–0.85) fall in between.
   - At Q = 0.5 the cap binds for nearly everyone, so all four lose about the same on bid data (within 3
     points). On ICLR they spread wider (9–14%).
   - **Quality at equal Q is therefore not a fair comparison of randomized methods.** RQ1 and RQ3(a)
     compare them at matched quality instead.
2. **Similarity model matters most for RAMP vs PM.**
   - On text data (ICLR, synthetic text), RAMP at Q = 0.9 keeps far more quality than PM: 0.94 vs 0.87 on
     ICLR. PM is more random there (lower AvgMaxProb).
   - On bid data, the randomized methods lose about the same amount.
   - At Q = 0.5 the cap dominates and PM and RAMP are close (0.86 vs 0.88 on ICLR).
   - PrefLib 1–3 are bids and follow the AAMAS pattern, except that RAMP at Q = 0.9 keeps 3–6 points more
     quality than PM there.
3. **RAMP's penalties only bite where there are bids.**
   - On bid data, RAMP cuts coauthors co-reviewing a paper and 2-cycles:
     - AAMAS: coauthors about 4–6 vs PM's 51–55, and 2-cycles 3–4 vs PM's 56–57;
     - PrefLib: 2-cycles 0–4.4 vs PM's 3.5–12.2.
   - On text-only ICLR it does not: RAMP has 235 coauthor co-reviews and 211 2-cycles against PM-Q's 217
     and 157. RAMP's penalties are defined over bid pairs only.
   - RAMP also raises region diversity everywhere (0.76–0.94 vs PM's 0.72–0.82).
   - **On bid data, PLRA, PM-Q and PM-E are indistinguishable on these rules.** None of them sees regions,
     seniority or coauthors, so on these measures they match Default.
   - **On ICLR, randomizing alone halves coauthor co-reviews:** Default 463, PLRA 429, PM-E 249, PM-Q 217.
     ICLR's coauthors (taken from ICLR's real conflicts) have similar expertise, so a concentrated
     assignment tends to put them on the same paper, and spreading probability breaks that up. 2-cycles
     fall the same way (293 to 157).
4. **MILP is the best deterministic method.**
   - It has the highest quality after Default and the best region diversity and senior coverage, with the
     fewest coauthor co-reviews (0 on ICLR and all three PrefLib datasets).
   - Its 2-cycles are low on bid data but not on ICLR (169, against PM-Q's 157).
   - But it's deterministic (AvgMaxProb 1), so it has no randomness protection against manipulation.
   - It's slow: 4 min on AAMAS and 7 min on ICLR, against 10 s for PLRA, 16 s for RAMP and about 1 min
     for PM-Q on ICLR. PM-E is the slowest randomized method (4–5 min on ICLR) because of its exponential
     objective. (These timings are from a run that shared the machine with two other jobs, so they are
     inflated; the ordering is what matters.)
5. **HotCRP matches MILP's quality on bids but collapses on ICLR (0.61).** This is by design:
   - HotCRP works from each reviewer's rank order of papers and adds a cost that grows with each
     reviewer's load, so it spreads work evenly.
   - ICLR has 2,435 reviewers for 2,733 review slots. HotCRP gives every reviewer at least one paper
     (max load 2), while Default uses only the 1,111 best-matched reviewers (load up to 6).
   - Most ICLR reviewers have only weak matches, even to their own top-ranked paper. So the mean
     similarity of an assigned pair falls from 0.12 to 0.07.
   - Like HotCRP's default, it ignores regions, seniority and coauthors, so on those it matches Default.
6. **On synthetic text, PM-Q with β = 0.5 never reaches the cap,** so Q = 0.5 and Q = 0.9 give the same
   solution. Its own perturbation term caps the probabilities first.

## Reproduce

From the repo root. Needs Gurobi, the sampler binary (`make -C RAMP/common`) and the MILP environment
(below).

```bash
.venv/bin/python experiments/rq2-benchmark/benchmark.py --quick              # quick suite of every kind -> results/quick
.venv/bin/python experiments/rq2-benchmark/benchmark.py                      # full run: all 7 methods, every kind -> results/all7
.venv/bin/python experiments/rq2-benchmark/benchmark.py --data empirical --datasets preflib1 iclr2018 --out <dir>   # one kind, some datasets
.venv/bin/python experiments/rq2-benchmark/benchmark.py --methods FIRM-PLRA FIRM-PM-Q FIRM-RAMP --out experiments/rq2-benchmark/results/firm   # FIRM
.venv/bin/python experiments/rq2-benchmark/report.py experiments/rq2-benchmark/results/all7 experiments/rq2-benchmark/results/firm   # one merged report.md (in all7)
.venv/bin/python experiments/rq2-benchmark/drawIntervalsEmpirical.py --draws 10000           # randomized methods, empirical data, 95% CIs (~45 min)
.venv/bin/python experiments/rq2-benchmark/barFigureEmpirical.py                             # paper figure: results/figures/rq2Bars.png
cd experiments/rq2-benchmark && ../../.venv/bin/python -m pytest -q                 # tests
```

`benchmark.py --help` lists the knobs:
- `--data` (kinds, default `adversarial benchmark empirical`) and `--datasets` (empirical datasets);
- `--methods`, `--maxprobs` (Q grid), `--beta` (PM-Q), `--alpha` (PM-E);
- `--samples` / `--empirical-samples` (BvN draws), `--milp-max-iter` (MILP rounds);
- `--firm-c`, `--firm-rho`, `--firm-max-graphs` (FIRM);
- `--seed` (HotCRP's tie-breaking shuffle and FIRM's draws), `--out` (default `results/all7`) and `--quick`.

`--quick` also cuts the BvN draws to 20 (synthetic) and 10 (empirical) and MILP to 3 rounds, and writes to
`results/quick` unless `--out` is given.

Instance sizes, seeds and similarity models are fixed by the suite, so every experiment runs on the same
instances.

Outputs:
- `benchmark.py` writes one row per (instance, method, Q) to `<out>/benchmark.csv`, plus the run's
  `config.json`.
- `report.py` writes `<run>/report.md`: the quality loss of each method by dataset, then one table per
  dataset with every metric. Given several run directories, it merges their rows and writes to the first
  (or `--out`).
- `drawIntervalsEmpirical.py` solves each randomized method once at one cap Q (`--maxprob`, default 0.9)
  and records every draw's desiderata. It writes `results/draws-empirical/draws.npz` (per-draw values) and
  `intervals.csv` (mean, standard deviation and the 95% confidence interval of the mean). `--jobs`
  (default 4) sets the number of parallel processes.
- `barFigureEmpirical.py` draws one bar chart per desideratum on the empirical datasets: the randomized
  methods at `--maxprob` (default 0.9) from `intervals.csv`, with 95% intervals, and the deterministic
  ones from `results/all7/benchmark.csv`. Rule violations are per 100 papers.
- `drawIntervalsEmpirical.py` and `barFigureEmpirical.py` are empirical-only by design.

### MILP environment

MILP runs in its own virtualenv, `.venv-milp` (Python 3.11, pandas 1.5; gitignored):

```bash
uv venv --python 3.11 .venv-milp
uv pip install --python .venv-milp/bin/python -r experiments/rq2-benchmark/requirements-milp.txt
```

### MILP without CPLEX

- `MILP/` only touches CPLEX in `lp_solver.solve()`. That function reads the `.lp` file MILP wrote, solves
  it and writes a CPLEX XML `.sol`.
- `milpGurobi.py` installs a Gurobi version of that one function, then runs MILP's own command line
  (`iter_solve.py` by default, or e.g. `milpGurobi.py data_generator.py`).
- Run it from the directory holding the MILP config, because config paths are relative.
- MILP was written for Python 3.7 / pandas 1.3 and breaks under pandas 2+, hence `.venv-milp`.
- On MILP's toy instance it solves to optimality and stops with upstream's expected message.

## Caveats

- **Quality at equal Q is not a fair comparison of randomized methods** (Result 1): the cap is only an
  upper limit, and each method chooses how much of it to use.
- **Ties on bid data:** a few benchmark-bids rows can move by about 1% of true quality between reruns,
  and HotCRP's matching depends on `--seed`.
- **The timings are inflated:** the run shared the machine with two other jobs. Only the ordering is
  meaningful.
- **Memory on ICLR:** PM's dense model on full ICLR 2018 takes about 35 s and 2.5 GB per PM-Q solve.
- **ICLR's conflicts are read as authorship by inference**, not from a label in the file (see "Why ICLR's
  conflicts are read as authorship").
- **MILP is solved with Gurobi, not CPLEX,** through `milpGurobi.py`, with every reviewer a PC member.
