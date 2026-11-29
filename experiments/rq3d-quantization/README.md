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
- **Data:**
  - `adversarial`: RQ1's instances with collusion rings, 5 seeds. Gives quality plus RQ1's robustness
    desiderata.
  - `synthetic-text`: RQ2's continuous text model, 5 seeds. Quality is measured on the latent similarity.
  - `iclr2018`: `PM/datasets/iclr2018.in`.
- **Methods:** Default (PLRA, Q = 1) and PM-Q (β = 0.5) at Q ∈ {0.5, 1}, from `PM/python/algorithms.py`
  unmodified. Including Default separates the quality cost any method pays for coarser scores from
  effects specific to PM.
- **Manipulation trials** quantize the manipulated input too: quantizing is the first step of the
  pipeline.

## Results (main run)

The full tables are in `results/main/report.md`. PM-Q at Q = 0.5 and Q = 1 behave almost identically,
except on ICLR with uniform bins, so this summary uses Q = 1.

1. **How you bin matters enormously on real, skewed scores.**
   - ICLR's text scores are concentrated near 0, with a thin top tail. Equal-mass (quantile) bins merge
     all the good candidates into one level and destroy quality:
     - Default keeps only 36% of its quality even with 32 levels;
     - PM keeps 34%.
   - Equal-width bins work:

     | ICLR, true quality | k = 4 | k = 8 | k = 16 | k = 32 | continuous |
     |---|---|---|---|---|---|
     | Default | 0.79 | 0.91 | 0.97 | 0.99 | 1 |
     | PM-Q | 0.75 | 0.83 | 0.85 | 0.86 | 0.865 |

   On the synthetic text data (less skewed), both schemes are within about 1 point of continuous from
   k = 8–16 on.
2. **PM tolerates quantization down to about 8 levels.** At k = 8 (uniform), PM loses about 3 points on
   ICLR and under 1 point on synthetic text.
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
   - At k = 8 that costs 1.3 points of quality. That's in the same range as the best options in RQ3's
     frontier at similar quality (explicit AvgMaxProb, PLRA), though RQ3 used a different set of
     seeds.

**Takeaway:** coarse similarity levels, as PM's Theorem 3 assumes, are a usable lever.
- With equal-width bins, about 8–16 levels keep most of PM's quality on continuous data.
- On adversarial data, 4–8 levels make score inflation noticeably less effective.
- Equal-mass bins are unsafe on skewed real scores like ICLR's.
- The extra support size and entropy that ties create should not be read as extra protection.

## Running

```bash
.venv/bin/python experiments/rq3d-quantization/quantization.py --quick                 # ~2 s
.venv/bin/python experiments/rq3d-quantization/quantization.py --out experiments/rq3d-quantization/results/main
.venv/bin/python experiments/rq3d-quantization/qualityFigure.py                         # quality vs k -> results/figures/rq3dQuality.png
cd experiments/rq3d-quantization && ../../.venv/bin/python -m pytest -q
```

The script writes `quantization.csv` and `report.md` to the output directory.
