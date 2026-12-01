# RQ3(d): does quantizing similarities to a few levels help or hurt PM?

## Question

PM (Perturbed Maximization; Xu et al., NeurIPS 2023) computes a randomized reviewer assignment from a
similarity matrix. PM's **Theorem 3** is one of its theoretical results, and it assumes **few distinct
similarity levels**: the matrix takes only a handful of values, as bids do, rather than a separate
continuous value for every reviewer–paper pair. Continuous scores such as TPMS text similarities usually
violate this assumption.

The PM paper's experiments include both kinds of data:
- AAMAS uses 4 bid levels (1, ½, ¼, 0);
- ICLR uses continuous text scores.

They never quantize the continuous scores, though, so the number of levels is never tested as a lever.

**Quantizing to k levels** means replacing each continuous score by one of only k values. This experiment
quantizes continuous similarities to k levels, runs PM on the quantized input, and scores everything on
the **original** similarity. Does PM keep its quality? Does it become more robust to manipulation?

## Method

All of it is in `quantization.py`.

1. **Quantization:** k ∈ {2, 3, 4, 8, 16, 32}, plus the continuous original (`--levels`). Two binning
   schemes (`--schemes`):
   - `quantile` (**equal-mass** bins): each bin holds about the same number of scores;
   - `uniform` (**equal-width** bins): the score range from min to max is cut into k equally wide bins.

   Each score becomes its bin's mean. This preserves order (never swaps two scores) and the average.
   Equal-mass edges that coincide are merged, so a run records the actual number of distinct values in
   the CSV column `distinctLevels`.
2. **Methods**, from the PM paper's own code (`PM/python/algorithms.py`, unmodified, wrapped by
   `experiments/shared/pmBridge.py`), all run on the quantized input:
   - **Default**: PLRA (which caps every pair's probability at Q) with Q = 1, i.e. no cap. It returns the
     deterministic, highest-quality assignment.
   - **PM-Q**: PM with a quadratic perturbation of strength β = 0.5 (`--beta`), at Q ∈ {0.5, 1}
     (`--maxprobs`).

   Including Default separates the quality cost any method pays for coarser scores from effects
   specific to PM.
3. **Conflicts:** PM cannot forbid pairs, so conflicted pairs (authors' own papers) get similarity 0
   after quantizing. Quantizing would otherwise give them a bin mean. Any probability left on them is
   reported as `conflictMass`.
4. **Desiderata** (`shared/evaluation.py`). Integral assignments are drawn with the RAMP authors' **BvN
   sampler** (`RAMP/common/cpp/bvn.cpp`, baseline mode: dependent rounding that turns the probability
   matrix into concrete assignments while preserving every pair's probability), 200 draws per
   assignment (`--samples`):
   - **quality:** `trueQuality` (on the true similarity, relative to the best achievable) and
     `observedQuality` (on the observed similarity, relative to Default on the unquantized input);
   - `conflictMass`;
   - PM's four structural correlates (AvgMaxProb, support size, entropy, L2 norm);
   - on every instance: single-reviewer `manipulationGain`, coordinated group attacks (three honest
     reviewers raise their scores on one paper to 1: `groupMass`, `groupHitProb`, `groupMajorityProb`),
     `regionDiversity`, `seniorCoverage` and `reviewerSetCollision`;
   - on adversarial instances only, the only ones with rings: `colluderMass`, `ringHitProb` and
     `ringMajorityProb`.

   A deterministic assignment (Default at Q = 1) has no sampling noise, so its Monte Carlo standard
   errors are 0.
5. **Manipulation trials** (`shared/attackTrials.drawTrials`):
   - single: an honest reviewer, never a ring member, raises a mid-ranked, non-conflicted score to 1;
   - group: three honest reviewers (`--group-size`) raise mid-ranked scores on one target paper to 1,
     with 100 draws per trial (`--group-samples`).

   Each instance gets 5 trials of each kind (`--trials`, `--group-trials`). ICLR 2018 gets 3
   (`--heavy-datasets`, `--heavy-trials`). The trials quantize the manipulated input too: quantizing is
   the first step of the pipeline.

## Data

The canonical instances of `experiments/shared/instances.suite`, restricted to those with **continuous
scores**. Quantizing only means something there:
- bids (AAMAS, PrefLib, the benchmark bids model) already have 4 levels;
- the benchmark mixed model inherits most of that discreteness.

`--data` picks the kinds (default: all three):

| Kind | Instances | Quality measured on |
|---|---|---|
| `adversarial` | seeds 0–9, 100 papers × 60 reviewers, planted collusion rings, continuous noisy scores | the latent similarity |
| `benchmark` | the text observation model only (`benchmark text`), seeds 0–2, 200 × 120 | the latent similarity |
| `empirical` | ICLR 2018 only (911 papers × 2435 reviewers), the one empirical dataset with continuous text scores (in the design, not run: see Caveats) | its scores |

- Every instance carries the suite's synthetic metadata (regions, seniority, authorship). ICLR keeps its
  real conflicts as authorship.
- The CSV's `dataset` column holds the shared dataset key (`adversarial`, `benchmark text`, `iclr2018`),
  and `kind` the instance kind.

## Results

Run on the canonical suite's continuous-score synthetic instances: 10 adversarial instances and 3 benchmark
text instances. ICLR 2018 was not run: one of its 13 quantization settings took about 4.5 h (see Caveats).
The full tables are in `results/main/report.md`; the figure is `results/figures/rq3dQuality.png`. Values
are means over a dataset's instances; PM-Q at Q = 0.5 and Q = 1 behave almost identically, so this summary
uses Q = 1.

1. **PM tolerates quantization down to about 8 levels.**

   | PM-Q, true quality | k = 2 | k = 4 | k = 8 | k = 16 | continuous |
   |---|---|---|---|---|---|
   | adversarial, uniform / quantile bins | 0.81 / 0.65 | 0.88 / 0.83 | 0.89 / 0.88 | 0.90 / 0.89 | 0.90 |
   | benchmark text, uniform / quantile bins | 0.77 / 0.59 | 0.84 / 0.76 | 0.88 / 0.85 | 0.88 / 0.88 | 0.89 |

   - With equal-width (uniform) bins, k = 8 is within about 1 point of continuous on both datasets.
   - Equal-mass (quantile) bins need about twice as many levels for the same quality: they spend levels
     on the crowded low scores and merge the good candidates.
2. **Quantization blunts manipulation and collusion**, on the adversarial instances:

   | PM-Q (Q = 1) | true quality | colluders per ring paper | P(ring hits its paper) | manipulation gain | group members on target |
   |---|---|---|---|---|---|
   | continuous | 0.898 | 0.97 | 0.77 | 0.41 | 1.13 |
   | quantile k = 8 | 0.884 | 0.79 | 0.67 | 0.31 | 0.82 |
   | quantile k = 4 | 0.827 | 0.66 | 0.57 | 0.20 | 0.57 |

   - The mechanism: an inflated score lands in the same top level as honest strong candidates, so the
     inflation no longer wins a unique advantage.
   - At k = 8 this costs 1.4 points of quality. Coordinated groups are blunted the same way (benchmark text:
     group members on the target paper 0.55 at quantile k = 8 vs 1.21 continuous).
3. **Quantization helps the deterministic Default even more.** Default with quantile k = 8 has *higher*
   quality than continuous PM-Q with about the same robustness:
   - adversarial: true quality 0.933 vs 0.898, ring hits 0.79 vs 0.77, manipulation gain 0.42 vs 0.41
     (colluders per ring paper 1.15 vs 0.97);
   - benchmark text: true quality 0.865 vs 0.885, but manipulation gain 0.33 vs 0.44 and group members on
     the target paper 0.67 vs 1.21.

   Coarse scores alone, without any randomization, provide much of PM's protection.
4. **Very coarse levels inflate support size and entropy.** Ties let PM spread probability over every tied
   reviewer: on benchmark text at quantile k = 2, support is 12k pairs vs 4.1k continuous and entropy 1.76k
   vs 1.01k, and AvgMaxProb falls (0.06 vs 0.31). From k = 8 with uniform bins the correlates are within
   about 10% of continuous. RQ1 found support and entropy are not protective, so this extra "randomness"
   is mostly cosmetic.

**Takeaway:** coarse similarity levels, as PM's Theorem 3 assumes, are a usable lever on continuous scores.
- About 8 equal-width levels keep nearly all of PM's quality.
- On adversarial data, 4–8 levels make score inflation and collusion noticeably less effective.
- Quantizing helps even a deterministic assignment, which can match continuous PM's robustness at
  higher quality.
- The extra support size and entropy that ties create should not be read as extra protection.

## Reproduce

From the repo root. Needs Gurobi with a full license (PM-Q on the quick suite already exceeds the
pip-bundled size-limited one) and the BvN sampler binary (`make -C RAMP/common`).

```bash
.venv/bin/python experiments/rq3d-quantization/quantization.py --quick                 # smoke run (results/quick)
.venv/bin/python experiments/rq3d-quantization/quantization.py --out experiments/rq3d-quantization/results/main
.venv/bin/python experiments/rq3d-quantization/quantization.py --data adversarial benchmark   # a subset of the kinds
.venv/bin/python experiments/rq3d-quantization/quantization.py --report experiments/rq3d-quantization/results/main   # report only
.venv/bin/python experiments/rq3d-quantization/qualityFigure.py                         # quality vs k -> results/figures/rq3dQuality.png
cd experiments/rq3d-quantization && ../../.venv/bin/python -m pytest -q               # tests
```

- `--quick` runs the quick suite: one 40 × 24 seed per synthetic setting, i.e. adversarial and benchmark
  text. It has no empirical instance, since ICLR is the only continuous one and a quick run never loads
  it. It also uses k ∈ {2, 4, 16}, 30 draws, 2 trials of each kind and 20 draws per group trial.
- `quantization.py --help` lists the knobs: levels, schemes, Q and β, draws, single and coordinated
  trials, and the reduced settings for heavy datasets.

Outputs:
- `quantization.py` writes `quantization.csv`, `config.json` and `report.md` to the output directory
  (default `results/main`).
  - `--report <run dir>` only rebuilds `report.md` from an existing `quantization.csv` (older CSVs
    included).
  - The report has one section per dataset in the shared order (`figureStyle.DATA_ORDER`) and shows only
    the desiderata the run recorded for it. Each value is the mean ± 95% CI over seeds.
- `qualityFigure.py` plots PM-Q's true quality (Q = 1) against k for every dataset in the run, with
  uniform bins solid and quantile bins dashed. `--run` picks the run directory (default `results/main`)
  and `--out` the figure directory (default `results/figures`).

## Caveats

- **PM has no conflict-of-interest constraint.** Conflicted pairs get similarity 0 after quantizing; any
  leftover probability is reported as `conflictMass`.
- **The sampler seeds from the clock**, so sampled metrics are not bit-reproducible. They carry Monte
  Carlo error only, and each run records the standard errors.
- **No empirical results.** ICLR 2018, the one continuous-score empirical dataset, is in the design
  (`--data empirical`) but was not run: one of its 13 quantization settings took about 4.5 h. The findings
  are about synthetic continuous scores, whose distribution is less skewed than ICLR's text scores.
- **The threat model is narrow:** manipulation by raising one score, or one group's scores on one paper,
  and same-topic rings on adversarial data.
