# Quantizing similarities for PM

**Why.** PM's Theorem 3 assumes there are few distinct similarity levels. Continuous scores such as TPMS
usually violate this. The PM paper's experiments include both kinds of data:
- AAMAS uses 4 bid levels (1, ½, ¼, 0);
- ICLR uses continuous text scores.

They never quantize the continuous scores, though, so the number of levels is never tested as a lever.
This experiment does that: quantize continuous similarities to k levels, run PM on the quantized input,
and score everything on the **original** similarity.

## Setup (`quantization.py`)

- **Quantization:** k ∈ {2, 3, 4, 8, 16, 32}, plus the continuous original.
  - `quantile`: equal-mass bins.
  - `uniform`: equal-width bins over the score range.

  Each score becomes its bin's mean. This preserves order (never swaps two scores) and the average.
- **Data:** the canonical instances of `experiments/shared/instances.suite`, restricted to those with
  continuous scores. Quantizing only means something there: bids (AAMAS, PrefLib, the benchmark bids
  model) already have 4 levels, and the benchmark mixed model inherits most of that discreteness.
  `--data` picks the kinds (default: all three):
  - `adversarial`: seeds 0–9, 100 papers × 60 reviewers, planted collusion rings and continuous noisy
    scores. Quality is measured on the latent similarity.
  - `benchmark`: the text observation model only (`benchmark text`), seeds 0–2, 200 × 120. Quality is
    measured on the latent similarity.
  - `empirical`: ICLR 2018 only (911 papers × 2435 reviewers), the one empirical dataset with continuous
    text scores. Quality is measured on its scores.

  Every instance carries the suite's synthetic metadata (regions, seniority, authorship; ICLR keeps its
  real conflicts as authorship). The CSV's `dataset` column holds the shared dataset key (`adversarial`,
  `benchmark text`, `iclr2018`) and `kind` the instance kind.
- **Desiderata:** quality (true, and observed relative to Default on the unquantized input), conflict
  mass, PM's structural correlates, and the robustness desiderata of `shared/evaluation.py` (BvN draws):
  single-reviewer manipulation gain, coordinated group attacks (three honest reviewers raise their scores
  on one paper: `groupMass`, `groupHitProb`, `groupMajorityProb`), region diversity, senior coverage and
  reviewer-set collision on every instance, plus colluder mass, ring hit and ring majority probability on
  adversarial instances, the only ones with rings. ICLR 2018 runs 3 trials of each kind instead of 5.
  A deterministic assignment (Default at Q = 1) has no sampling noise, so its standard errors are 0.
- **Conflicts:** PM cannot forbid pairs, so conflicted pairs (authors' own papers) get similarity 0 after
  quantizing (quantizing would otherwise give them a bin mean). Any mass left on them is reported as
  `conflictMass`.
- **Methods:** Default (PLRA, Q = 1) and PM-Q (β = 0.5) at Q ∈ {0.5, 1}, from `PM/python/algorithms.py`
  unmodified. Including Default separates the quality cost any method pays for coarser scores from
  effects specific to PM.
- **Manipulation trials** (`shared/attackTrials.drawTrials`: an honest reviewer, never a ring member,
  raises a mid-ranked, non-conflicted score to 1) quantize the manipulated input too: quantizing is the
  first step of the pipeline.

## Results (main run)

**Note:** the main run predates the shared instance suite. It used 5 adversarial seeds (0–4, the same
100 × 60 instances as the suite's first five, with RQ1's manipulation trials, and robustness desiderata
on adversarial instances only) and 5 seeds of the text model at 100 × 60 (the CSV calls it
`synthetic-text`; the report and figure show it as benchmark text). Its report and figure were rebuilt
from the old CSV with the shared dataset order and labels; the numbers are unchanged. A rerun on the
suite will replace them.

The full tables are in `results/main/report.md`. PM-Q at Q = 0.5 and Q = 1 behave almost identically,
except on ICLR with uniform bins, so this summary uses Q = 1.

1. **The binning scheme matters enormously on empirical, skewed scores.**
   - ICLR's text scores are concentrated near 0, with a thin top tail. Equal-mass (quantile) bins merge
     all the good candidates into one level and destroy quality:
     - Default keeps only 36% of its quality even with 32 levels;
     - PM keeps 34%.
   - Equal-width bins work:

     | ICLR, true quality | k = 4 | k = 8 | k = 16 | k = 32 | continuous |
     |---|---|---|---|---|---|
     | Default | 0.79 | 0.91 | 0.97 | 0.99 | 1 |
     | PM-Q | 0.75 | 0.83 | 0.85 | 0.86 | 0.865 |

   On the benchmark text data (less skewed), both schemes are within about 1 point of continuous from
   k = 8–16 on.
2. **PM tolerates quantization down to about 8 levels.** At k = 8 (uniform), PM loses about 3 points on
   ICLR and under 1 point on benchmark text.
3. **Coarse levels inflate support size and entropy, but not AvgMaxProb.**
   - Ties let PM spread probability over every tied reviewer. On ICLR at k = 8, support is 1.37M pairs
     vs 14.5k for continuous, and entropy is 7.5k vs 3.1k.
   - AvgMaxProb barely moves (0.70 vs 0.67).
   - RQ1 found support and entropy are not protective, so most of this extra "randomness" is cosmetic.
4. **Quantization does blunt manipulation**, on the adversarial instances (5 seeds):

   | PM-Q (Q = 1) | true quality | colluders per ring paper | P(ring hits its paper) | manipulation gain |
   |---|---|---|---|---|
   | continuous | 0.899 | 0.98 | 0.76 | 0.43 |
   | quantile k = 8 | 0.886 | 0.81 | 0.67 | 0.32 |
   | quantile k = 4 | 0.832 | 0.69 | 0.60 | 0.20 |

   - The mechanism: a cheater's inflated score lands in the same top level as honest strong
     candidates, so the inflation no longer wins a unique advantage.
   - At k = 8 that costs 1.3 points of quality. This is in the same range as the best options in RQ3's
     frontier at similar quality (explicit AvgMaxProb, PLRA), though RQ3 used a different set of
     seeds.

**Takeaway:** coarse similarity levels, as PM's Theorem 3 assumes, are a usable lever.
- With equal-width bins, about 8–16 levels keep most of PM's quality on continuous data.
- On adversarial data, 4–8 levels make score inflation noticeably less effective.
- Equal-mass bins are unsafe on skewed empirical scores like ICLR's.
- The extra support size and entropy that ties create should not be read as extra protection.

## Running

```bash
.venv/bin/python experiments/rq3d-quantization/quantization.py --quick                 # quick suite (40 x 24), adversarial + benchmark text
.venv/bin/python experiments/rq3d-quantization/quantization.py --out experiments/rq3d-quantization/results/main
.venv/bin/python experiments/rq3d-quantization/quantization.py --data adversarial benchmark   # a subset of the kinds
.venv/bin/python experiments/rq3d-quantization/quantization.py --report experiments/rq3d-quantization/results/main   # report only
.venv/bin/python experiments/rq3d-quantization/qualityFigure.py                         # quality vs k -> results/figures/rq3dQuality.png
cd experiments/rq3d-quantization && ../../.venv/bin/python -m pytest -q
```

The script writes `quantization.csv`, `config.json` and `report.md` to the output directory; `--report`
rebuilds `report.md` from an existing CSV (older CSVs included). It needs Gurobi with a full license
(PM-Q on the quick suite already exceeds the pip-bundled size-limited one) and the BvN sampler
(`make -C RAMP/common`). The report has one section per dataset in the shared order
(`figureStyle.DATA_ORDER`) and shows only the desiderata the run recorded for it.
