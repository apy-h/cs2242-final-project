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
- Also: wall-clock `seconds` per run (see Caveats before comparing them).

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
- Like AAMAS, PrefLib is bids only. Its reviewers bid only yes, maybe or conflict, so it has no "no" bids:
  0.25 is "no response" (a paper the reviewer did not bid on), and it makes up 65–94% of pairs.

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

Run on the canonical suite: 10 adversarial instances, 9 benchmark instances (3 seeds × text / bids /
mixed) and the six empirical datasets. The seven methods are in `results/all7`; FIRM ran separately into
`results/firm`, and `report.py all7 firm` merges the two into `results/all7/report.md` (full tables).
Coverage is 1 and conflict mass is ~0 (≤ 2 × 10⁻⁶) for every method everywhere.

| True quality lost vs. the best assignment | adversarial | benchmark text | benchmark bids | benchmark mixed | PrefLib 1 | PrefLib 2 | PrefLib 3 | AAMAS 2016 | AAMAS 2015 | ICLR 2018 |
|---|---|---|---|---|---|---|---|---|---|---|
| MILP | 0.04 | 0.04 | 0.10 | 0.09 | 0.01 | 0.01 | 0.01 | 0.02 | 0.03 | 0.07 |
| HotCRP | 0.04 | 0.04 | 0.10 | 0.08 | 0.01 | 0.01 | 0.04 | 0.05 | 0.05 | **0.39** |
| PLRA, Q = 0.9 | 0.02 | 0.02 | 0.10 | 0.07 | 0.03 | 0.02 | 0.02 | 0.03 | 0.03 | 0.01 |
| PM-Q, Q = 0.9 | 0.10 | 0.12 | 0.11 | 0.10 | 0.10 | 0.10 | 0.09 | 0.14 | 0.13 | 0.13 |
| PM-E, Q = 0.9 | 0.08 | 0.10 | 0.10 | 0.09 | 0.04 | 0.04 | 0.04 | 0.06 | 0.07 | 0.10 |
| RAMP, Q = 0.9 | 0.03 | 0.05 | 0.11 | 0.09 | 0.05 | 0.06 | 0.03 | 0.09 | 0.08 | 0.05 |
| FIRM (PLRA Step 1), Q₀ = 0.9 | 0.10 | 0.05 | 0.15 | 0.11 | 0.06 | 0.08 | 0.08 | 0.10 | 0.09 | 0.08 |
| PLRA, Q = 0.5 | 0.06 | 0.05 | 0.12 | 0.10 | 0.17 | 0.16 | 0.15 | 0.19 | 0.17 | 0.09 |
| PM-Q, Q = 0.5 | 0.10 | 0.12 | 0.13 | 0.10 | 0.17 | 0.17 | 0.16 | 0.19 | 0.18 | 0.14 |
| PM-E, Q = 0.5 | 0.09 | 0.10 | 0.12 | 0.10 | 0.17 | 0.17 | 0.16 | 0.19 | 0.17 | 0.13 |
| RAMP, Q = 0.5 | 0.06 | 0.06 | 0.13 | 0.10 | 0.18 | 0.18 | 0.16 | 0.22 | 0.19 | 0.11 |
| FIRM (PLRA Step 1), Q₀ = 0.5 | 0.16 | 0.10 | 0.22 | 0.14 | 0.23 | 0.25 | 0.23 | 0.25 | 0.23 | 0.15 |

Default loses quality only on synthetic data (0.01–0.09), where it optimizes the observed similarity but
is scored on the latent one. FIRM with PM or RAMP as Step 1 is within about 0.01 of FIRM with PLRA.

1. **At the same cap Q, quality mostly tracks how random each method chooses to be.**
   - The cap is only an upper limit. At Q = 0.9:
     - PLRA uses all of it (AvgMaxProb 0.9) and is close to deterministic, so it keeps the most quality
       (1–3% loss on empirical data).
     - PM-Q spreads probability the most (AvgMaxProb 0.41–0.60 on empirical data) and loses the most
       (9–14%).
     - PM-E (AvgMaxProb 0.51–0.75) and RAMP (0.76–0.83) fall in between.
   - At Q = 0.5 the cap binds for nearly everyone, so all four lose about the same on bid data (within 3
     points). On ICLR they spread wider (9–14%).
   - **Quality at equal Q is therefore not a fair comparison of randomized methods.** RQ1 and RQ3(a)
     compare them at matched quality instead.
2. **Similarity model matters most for RAMP vs PM.**
   - On text data (ICLR, benchmark text), RAMP at Q = 0.9 keeps far more quality than PM: 0.95 vs 0.87 on
     ICLR. PM is more random there (lower AvgMaxProb).
   - On bid data, the randomized methods lose about the same amount.
   - At Q = 0.5 the cap dominates and PM and RAMP are close (0.86 vs 0.89 on ICLR).
   - PrefLib 1–3 and AAMAS 2016 are bids and follow the AAMAS 2015 pattern, except that RAMP at Q = 0.9
     keeps 3–6 points more quality than PM-Q on PrefLib.
3. **RAMP's penalties only bite where there are bids.**
   - On bid data, RAMP cuts coauthors co-reviewing a paper and 2-cycles:
     - AAMAS 2015 and 2016: coauthor co-reviews 1.4–6.4 vs PM-Q's 47–52, and 2-cycles 2.2–5.2 vs 42–56;
     - PrefLib 3: 2-cycles 0–0.4 vs PM-Q's 3.
   - On text-only ICLR it does not: RAMP at Q = 0.9 has 239 coauthor co-reviews and 218 2-cycles against
     PM-Q's 220 and 160. RAMP's penalties are defined over bid pairs only.
   - RAMP also raises region diversity everywhere (0.88–0.95 vs PM-Q's 0.77–0.84 on empirical data).
   - **On bid data, PLRA, PM-Q and PM-E are indistinguishable on these rules.** None of them sees regions,
     seniority or coauthors, so on these measures they stay close to Default.
   - **On ICLR, randomizing alone halves coauthor co-reviews:** Default 461, PLRA (Q = 0.9) 427, PM-E 248,
     PM-Q 220. ICLR's coauthors (taken from ICLR's real conflicts) have similar expertise, so a
     concentrated assignment tends to put them on the same paper, and spreading probability breaks that
     up. 2-cycles fall the same way (293 to 160).
4. **MILP is the best deterministic method on the rules.**
   - It has the best region diversity (0.80–1.0) and senior coverage (0.97–1.0) and the fewest coauthor
     co-reviews (0–1 on ICLR and PrefLib 3), with quality close to HotCRP's everywhere except ICLR.
   - Its 2-cycles are low on bid data but not on ICLR (173, against PM-Q's 160).
   - It is deterministic (AvgMaxProb 1), so it has no randomness protection against manipulation (see
     Result 7).
   - It is also much slower: in the timing run, about 7–300× slower than Default, PLRA, PM-Q and RAMP
     (ICLR 2018: 197 s against 8–29 s). Only PM-E comes close, on ICLR (142 s).
5. **HotCRP matches MILP's quality on bids but collapses on ICLR (true quality 0.61).** This is by design:
   - HotCRP works from each reviewer's rank order of papers and adds a cost that grows with each
     reviewer's load, so it spreads work evenly.
   - ICLR has 2,435 reviewers for 2,733 review slots. HotCRP gives every reviewer at least one paper
     (max load 2), while Default uses only the 1,111 best-matched reviewers (load up to 6).
   - Most ICLR reviewers have only weak matches, even to their own top-ranked paper. So the mean
     similarity of an assigned pair falls from 0.12 to 0.07.
   - It ignores regions, seniority and coauthors, but spreading the load still breaks up coauthor
     clusters: on ICLR it has 126 coauthor co-reviews and 67 2-cycles against Default's 461 and 293 (on
     AAMAS 2015, 37 vs 55 coauthor co-reviews).
6. **On benchmark text, PM-Q with β = 0.5 never reaches the cap,** so Q = 0.5 and Q = 0.9 give the same
   solution. Its own perturbation term caps the probabilities first.
7. **Against planted collusion rings (adversarial instances), randomness helps and FIRM helps most.**

   | Method | P(ring paper gets ≥ 1 colluder) | Colluders per ring paper |
   |---|---|---|
   | Default, MILP, HotCRP | 0.96–1.0 | 1.6–2.0 |
   | PLRA, Q = 0.5 / 0.9 | 0.81 / 1.0 | 1.0 / 1.8 |
   | PM-Q, Q = 0.5 / 0.9 | 0.75 / 0.77 | 0.93 / 0.97 |
   | PM-E, Q = 0.5 / 0.9 | 0.78 / 0.85 | 0.98 / 1.16 |
   | RAMP, Q = 0.5 / 0.9 | 0.80 / 0.98 | 1.0 / 1.7 |
   | FIRM, Q₀ = 0.5 / 0.9 | **0.60** / 0.77 | **0.66–0.67** / 0.92 |
8. **FIRM obeys every rule in every draw, at a quality cost.**
   - Region diversity and senior coverage are 1, and coauthor co-reviews and 2-cycles are 0, on every
     dataset, where every other method breaks some rules (e.g. on ICLR, 1–461 coauthor co-reviews).
   - It gives up more quality than the other randomized methods at the same cap: 0.05–0.15 at Q₀ = 0.9
     and 0.10–0.25 at Q₀ = 0.5, most on benchmark bids.
   - The Step-1 objective (PLRA, PM or RAMP) hardly matters: the three FIRM variants are within about
     0.01 of each other on quality, as in RQ4.

## Reproduce

From the repo root. Needs Gurobi, the sampler binary (`make -C RAMP/common`) and the MILP environment
(below).

```bash
.venv/bin/python experiments/rq2-benchmark/benchmark.py --quick              # quick suite of every kind -> results/quick
.venv/bin/python experiments/rq2-benchmark/benchmark.py                      # full run: all 7 methods, every kind -> results/all7
.venv/bin/python experiments/rq2-benchmark/benchmark.py --data empirical --datasets preflib1 iclr2018 --out <dir>   # one kind, some datasets
.venv/bin/python experiments/rq2-benchmark/benchmark.py --methods FIRM-PLRA FIRM-PM-Q FIRM-RAMP --out experiments/rq2-benchmark/results/firm   # FIRM
.venv/bin/python experiments/rq2-benchmark/report.py experiments/rq2-benchmark/results/all7 experiments/rq2-benchmark/results/firm   # one merged report.md (in all7)
.venv/bin/python experiments/rq2-benchmark/drawIntervalsEmpirical.py --draws 10000           # randomized methods, empirical data, 95% CIs
.venv/bin/python experiments/rq2-benchmark/timing.py --repeats 3                              # timing run (alone on the machine) -> results/timing
.venv/bin/python experiments/rq2-benchmark/barFigure.py --timing experiments/rq2-benchmark/results/timing/timing.csv   # figures: results/figures/rq2Bars<Kind>.png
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
- `barFigure.py` draws one figure per kind of data (`rq2BarsAdversarial.png`, `rq2BarsBenchmark.png`,
  `rq2BarsEmpirical.png`; `--data` picks kinds): one bar chart per desideratum, the seven methods and FIRM
  (with PLRA as Step 1) on the x-axis, one bar color per dataset, randomized methods and FIRM at
  `--maxprob` (default 0.9). Adversarial figures add the two collusion-ring panels. Rule violations are
  per 100 papers. Error bars: 95% CI over instances on synthetic data; on empirical data the randomized
  methods' 95% CI over `intervals.csv`'s draws, FIRM's ±1.96 SE over its draws, and none for the
  deterministic methods. `--timing <timing.csv>` adds a runtime panel to every figure: seconds to produce
  one assignment (the solve plus one BvN draw or one FIRM run; the solve alone for deterministic methods),
  the median over `timing.py`'s repeats, on a log scale, without error bars. It covers only the instances
  `timing.py` times. The committed figures include it.
- `drawIntervalsEmpirical.py` is empirical-only by design: synthetic kinds get their intervals from the
  seeds.
- `timing.py` times every method and FIRM on adversarial seed 0, benchmark text / bids / mixed seed 0,
  AAMAS 2015 and ICLR 2018 (`--repeats`, default 3; Q = `--maxprob`, default 0.9). It records the solve
  (marginals, matching, or FIRM's Step 1) and the mean time of one assignment after it (one BvN draw, or
  one FIRM run of Steps 2–4), in `results/timing/timing.csv`, with the medians in `report.md`. Run it
  alone on an idle machine without `gurobi.env`: `benchmark.py`'s `seconds` column comes from parallel
  runs and is only order-of-magnitude valid.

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
- **`benchmark.py`'s `seconds` column is only good to an order of magnitude.** Those runs shared the
  machine with other experiments under a per-process Gurobi thread cap that MILP's subprocess and HotCRP's
  HiGHS solver did not get; methods time different things (MILP end to end, the others their solve; FIRM
  includes all its draws); and FIRM ran at a different time from the other seven. Runtime comparisons
  should use the dedicated timing run (`results/timing`, the figures' runtime panel): one idle 8-core
  Apple Silicon Mac, every solver at its default thread count, medians of 3 repeats, on six instances.
- **Memory on ICLR:** PM's dense model on full ICLR 2018 needs a few GB per PM-Q solve.
- **ICLR's conflicts are read as authorship by inference**, not from a label in the file (see "Why ICLR's
  conflicts are read as authorship").
- **MILP is solved with Gurobi, not CPLEX,** through `milpGurobi.py`, with every reviewer a PC member.
