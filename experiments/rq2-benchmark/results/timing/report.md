# RQ2 timing (median of 3 repeats, seconds)

Machine: macOS-14.6-arm64-arm-64bit-Mach-O, 8 logical cores; every solver at its default thread count.

## Solve (marginals, matching, or FIRM's Step 1)

| method | Adversarial | Benchmark text | Benchmark bids | Benchmark mixed | AAMAS 2015 (bids) | ICLR 2018 (text) |
|---|---|---|---|---|---|---|
| Default | 0.258 | 0.0707 | 0.0658 | 0.0681 | 0.365 | 8.04 |
| MILP | 2.57 | 13.8 | 7.22 | 5.68 | 117 | 197 |
| HotCRP | 0.0796 | 0.375 | 0.354 | 0.365 | 3.63 | 93.1 |
| PLRA | 0.0167 | 0.0677 | 0.0698 | 0.0647 | 0.364 | 7.69 |
| PM-Q | 0.067 | 0.263 | 0.26 | 0.264 | 1.5 | 28.8 |
| PM-E | 0.325 | 0.975 | 1.32 | 1.32 | 7.31 | 142 |
| RAMP | 0.0435 | 0.152 | 0.158 | 0.163 | 14.8 | 12.8 |
| FIRM-PLRA | 0.0198 | 0.075 | 0.0846 | 0.0681 | 0.427 | 6.44 |
| FIRM-PM-Q | 0.0529 | 0.211 | 0.238 | 0.212 | 1.35 | 32.9 |
| FIRM-RAMP | 0.0678 | 0.233 | 0.3 | 0.245 | 29.1 | 19.5 |

## One assignment after the solve (BvN draw or FIRM run)

| method | Adversarial | Benchmark text | Benchmark bids | Benchmark mixed | AAMAS 2015 (bids) | ICLR 2018 (text) |
|---|---|---|---|---|---|---|
| PLRA | 0.00911 | 0.0117 | 0.0116 | 0.0114 | 0.0179 | 0.0354 |
| PM-Q | 0.0119 | 0.0213 | 0.0149 | 0.016 | 0.172 | 0.116 |
| PM-E | 0.012 | 0.0218 | 0.0129 | 0.0142 | 0.128 | 0.105 |
| RAMP | 0.00914 | 0.0149 | 0.0136 | 0.013 | 0.042 | 0.0453 |
| FIRM-PLRA | 0.0636 | 0.0608 | 0.0401 | 0.0485 | 0.144 | 0.341 |
| FIRM-PM-Q | 0.0704 | 0.0603 | 0.0502 | 0.0486 | 0.221 | 0.321 |
| FIRM-RAMP | 0.0662 | 0.0651 | 0.0404 | 0.0451 | 0.137 | 0.286 |
