# RQ1 report: empirical-quick

2 real datasets (preflib1, preflib2), Q in [0.5, 1.0], 30 BvN samples, 2 single and 2 coordinated manipulation trials (groups of 3) per assignment.

Directions: correlates avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better); desiderata trueQuality (higher = better), manipulationGain (lower = better), reviewerSetCollision (lower = better), groupMass (lower = better), groupHitProb (lower = better), groupMajorityProb (lower = better).

## 1. Means per method and Q

Mean ± 95% CI over instances; on a real dataset (one run), BvN-sampled metrics show their Monte Carlo 95% interval over draws.

### preflib1

| method | Q | reportedQuality | avgMaxProb | supportSize | entropy | l2Norm | trueQuality | manipulationGain | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.5 | 0.83 | 0.5 | 324 | 112 | 9 | 0.83 | 0.5 | 0.119 | 1.5 | 1 | 0.55 |
| PME(alpha=1) | 0.5 | 0.83 | 0.462 | 1.1e+03 | 234 | 7.18 | 0.83 | 0.486 | 0.0289 | 1.5 | 0.933 | 0.55 |
| PME(alpha=3) | 0.5 | 0.775 | 0.426 | 1.38e+03 | 283 | 6.21 | 0.775 | 0.432 | 0.00949 | 1.26 | 0.917 | 0.233 |
| PMQ(beta=0.25) | 0.5 | 0.83 | 0.462 | 1.08e+03 | 233 | 7.19 | 0.83 | 0.487 | 0.0296 | 1.5 | 0.983 | 0.6 |
| PMQ(beta=0.5) | 0.5 | 0.829 | 0.461 | 1.14e+03 | 236 | 7.14 | 0.829 | 0.486 | 0.0251 | 1.48 | 0.933 | 0.433 |
| PMQ(beta=1) | 0.5 | 0.728 | 0.352 | 1.39e+03 | 299 | 5.72 | 0.728 | 0.332 | 0.00579 | 1.05 | 0.85 | 0.117 |
| maxEntropy | 0.5 | 0.829 | 0.472 | 1.19e+03 | 239 | 7.17 | 0.829 | 0.481 | 0.0257 | 1.5 | 0.917 | 0.417 |
| minAvgMaxProb | 0.5 | 0.829 | 0.447 | 455 | 144 | 8.45 | 0.829 | 0.452 | 0.0608 | 1.5 | 1 | 0.483 |
| minL2 | 0.5 | 0.829 | 0.464 | 1.14e+03 | 237 | 7.14 | 0.829 | 0.484 | 0.0274 | 1.5 | 0.967 | 0.45 |
| PLRA | 1 | 1 | 1 | 162 | 0 | 12.7 | 1 | 1 | 1 | 2.5 | 1 | 1 |
| PME(alpha=1) | 1 | 0.968 | 0.767 | 794 | 164 | 9.15 | 0.968 | 0.66 | 0.11 | 2.19 | 1 | 0.783 |
| PME(alpha=3) | 1 | 0.78 | 0.439 | 1.38e+03 | 281 | 6.27 | 0.78 | 0.432 | 0.0106 | 1.27 | 0.967 | 0.35 |
| PMQ(beta=0.25) | 1 | 0.989 | 0.808 | 736 | 143 | 9.68 | 0.989 | 0.713 | 0.194 | 2.26 | 1 | 0.817 |
| PMQ(beta=0.5) | 1 | 0.9 | 0.605 | 1.01e+03 | 202 | 8.01 | 0.9 | 0.57 | 0.0441 | 1.86 | 1 | 0.617 |
| PMQ(beta=1) | 1 | 0.728 | 0.352 | 1.39e+03 | 299 | 5.72 | 0.728 | 0.332 | 0.00715 | 1.05 | 0.8 | 0.2 |
| maxEntropy | 1 | 0.9 | 0.764 | 1.49e+03 | 237 | 8.29 | 0.9 | 0.675 | 0.0434 | 1.83 | 0.95 | 0.55 |
| minAvgMaxProb | 1 | 0.9 | 0.502 | 607 | 159 | 8.96 | 0.9 | 0.356 | 0.235 | 2.25 | 1 | 0.75 |
| minL2 | 1 | 0.9 | 0.634 | 1.15e+03 | 221 | 7.89 | 0.9 | 0.595 | 0.0363 | 1.9 | 1 | 0.75 |

### preflib2

| method | Q | reportedQuality | avgMaxProb | supportSize | entropy | l2Norm | trueQuality | manipulationGain | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.5 | 0.841 | 0.5 | 312 | 108 | 8.83 | 0.841 | 0.5 | 0.123 | 1.25 | 0.8 | 0.367 |
| PME(alpha=1) | 0.5 | 0.839 | 0.487 | 673 | 168 | 7.89 | 0.839 | 0.438 | 0.0428 | 1.32 | 0.883 | 0.35 |
| PME(alpha=3) | 0.5 | 0.789 | 0.458 | 945 | 216 | 6.96 | 0.789 | 0.384 | 0.0156 | 1.34 | 0.917 | 0.433 |
| PMQ(beta=0.25) | 0.5 | 0.84 | 0.489 | 624 | 164 | 7.94 | 0.84 | 0.438 | 0.0437 | 1.29 | 0.9 | 0.217 |
| PMQ(beta=0.5) | 0.5 | 0.836 | 0.485 | 715 | 172 | 7.81 | 0.836 | 0.438 | 0.039 | 1.35 | 0.883 | 0.367 |
| PMQ(beta=1) | 0.5 | 0.73 | 0.377 | 996 | 240 | 6.34 | 0.73 | 0.312 | 0.00924 | 1.15 | 0.767 | 0.367 |
| maxEntropy | 0.5 | 0.836 | 0.497 | 882 | 179 | 7.83 | 0.836 | 0.444 | 0.0409 | 1.29 | 0.983 | 0.383 |
| minAvgMaxProb | 0.5 | 0.836 | 0.463 | 376 | 127 | 8.45 | 0.836 | 0.422 | 0.0643 | 1.25 | 0.9 | 0.283 |
| minL2 | 0.5 | 0.836 | 0.488 | 744 | 176 | 7.77 | 0.836 | 0.439 | 0.0379 | 1.31 | 0.95 | 0.35 |
| PLRA | 1 | 1 | 1 | 156 | 0 | 12.5 | 1 | 1 | 1 | 1.5 | 0.5 | 0.5 |
| PME(alpha=1) | 1 | 0.97 | 0.788 | 428 | 98.3 | 9.82 | 0.97 | 0.724 | 0.187 | 1.79 | 0.967 | 0.583 |
| PME(alpha=3) | 1 | 0.795 | 0.473 | 944 | 214 | 7.03 | 0.795 | 0.417 | 0.0197 | 1.37 | 0.967 | 0.333 |
| PMQ(beta=0.25) | 1 | 0.991 | 0.838 | 322 | 75.3 | 10.4 | 0.991 | 0.738 | 0.275 | 1.78 | 0.983 | 0.683 |
| PMQ(beta=0.5) | 1 | 0.904 | 0.622 | 570 | 141 | 8.63 | 0.904 | 0.579 | 0.0655 | 1.73 | 0.983 | 0.55 |
| PMQ(beta=1) | 1 | 0.73 | 0.377 | 996 | 240 | 6.34 | 0.73 | 0.312 | 0.01 | 1.15 | 0.883 | 0.267 |
| maxEntropy | 1 | 0.904 | 0.762 | 1.08e+03 | 172 | 8.9 | 0.904 | 0.65 | 0.0633 | 1.61 | 0.983 | 0.517 |
| minAvgMaxProb | 1 | 0.904 | 0.545 | 371 | 112 | 9.19 | 0.904 | 0.267 | 0.14 | 1.62 | 0.917 | 0.533 |
| minL2 | 1 | 0.904 | 0.645 | 677 | 154 | 8.52 | 0.904 | 0.596 | 0.0618 | 1.7 | 0.967 | 0.6 |

## 2. Spearman correlation, correlate vs desideratum

Within each instance over the PM-paper assignments; mean ± 95% CI over instances. Positive = a better correlate goes with a better desideratum.

| desideratum \ correlate | avgMaxProb | supportSize | entropy | l2Norm |
|---|---|---|---|---|
| trueQuality | -0.997 ± 0.0444 | -0.956 ± 0 | -0.976 ± 0.222 | -0.993 ± 0 |
| manipulationGain | 0.976 ± 0.133 | 0.942 ± 0.178 | 0.955 ± 0.0444 | 0.972 ± 0.178 |
| reviewerSetCollision | 0.983 ± 0.133 | 0.984 ± 0.089 | 0.997 ± 0.0444 | 0.997 ± 0.0444 |
| groupMass | 0.853 ± 1.69 | 0.753 ± 2.49 | 0.811 ± 1.78 | 0.829 ± 2 |
| groupHitProb | 0.583 ± 4.54 | 0.487 ± 5.56 | 0.55 ± 4.88 | 0.55 ± 4.88 |
| groupMajorityProb | 0.818 ± 2.07 | 0.742 ± 2.16 | 0.772 ± 1.8 | 0.8 ± 2.16 |

## 3. Partial Spearman correlation, controlling for Q and reported quality

– = undefined: the controls explain that metric's ranking completely (e.g. trueQuality when it ranks exactly like reported quality, as on real data where they are the same).

| desideratum \ correlate | avgMaxProb | supportSize | entropy | l2Norm |
|---|---|---|---|---|
| trueQuality | – | – | – | – |
| manipulationGain | -0.225 | -0.0375 ± 0.338 | -0.175 ± 1.27 | -0.15 ± 0.953 |
| reviewerSetCollision | -0.262 | 0.827 ± 0.956 | 0.963 ± 0.473 | 0.917 ± 1.06 |
| groupMass | 0.00956 | -0.269 ± 3.53 | -0.214 ± 2.79 | -0.212 ± 2.81 |
| groupHitProb | 0.354 | -0.0619 ± 5.31 | 0.00903 ± 5.35 | -0.124 ± 3.66 |
| groupMajorityProb | 0.0145 | -0.512 ± 4 | -0.489 ± 3.95 | -0.397 ± 2.78 |

## 4. PM vs PLRA at the same Q

Mean oriented difference ± 95% CI (positive = PM better) and [share of (instance, Q) pairs where PM is better].

| method | avgMaxProb | supportSize | entropy | l2Norm | trueQuality | manipulationGain | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|
| PME(alpha=1) | 0.124 ± 0.182 [100%] | 511 ± 374 [100%] | 111 ± 69.3 [100%] | 2.25 ± 1.8 [100%] | -0.0161 ± 0.0272 [0%] | 0.173 ± 0.253 [100%] | 0.468 ± 0.706 [100%] | -0.0146 ± 0.396 [25%] | -0.121 ± 0.38 [25%] | 0.0375 ± 0.202 [50%] |
| PME(alpha=3) | 0.301 ± 0.447 [100%] | 923 ± 416 [100%] | 194 ± 116 [100%] | 4.15 ± 3.45 [100%] | -0.133 ± 0.146 [0%] | 0.334 ± 0.445 [100%] | 0.547 ± 0.805 [100%] | 0.378 ± 0.926 [75%] | -0.117 ± 0.395 [50%] | 0.267 ± 0.478 [75%] |
| PMQ(beta=0.25) | 0.101 ± 0.143 [100%] | 453 ± 423 [100%] | 98.9 ± 63.9 [100%] | 1.97 ± 1.42 [100%] | -0.00523 ± 0.00906 [0%] | 0.156 ± 0.22 [100%] | 0.425 ± 0.628 [100%] | -0.0217 ± 0.342 [25%] | -0.142 ± 0.372 [25%] | 0.025 ± 0.275 [50%] |
| PMQ(beta=0.5) | 0.207 ± 0.331 [100%] | 620 ± 388 [100%] | 133 ± 91 [100%] | 2.87 ± 2.73 [100%] | -0.0508 ± 0.0873 [0%] | 0.232 ± 0.357 [100%] | 0.517 ± 0.787 [100%] | 0.0832 ± 0.611 [50%] | -0.125 ± 0.392 [25%] | 0.112 ± 0.308 [50%] |
| PMQ(beta=1) | 0.386 ± 0.46 [100%] | 954 ± 382 [100%] | 214 ± 114 [100%] | 4.73 ± 3.48 [100%] | -0.189 ± 0.151 [0%] | 0.428 ± 0.46 [100%] | 0.552 ± 0.807 [100%] | 0.585 ± 0.941 [100%] | 2.78e-17 ± 0.422 [75%] | 0.367 ± 0.539 [75%] |

## 5. Goodhart: correlate-targeted programs vs PMQ(beta=0.5) at matched quality

Positive = the correlate-targeted program is better.

| method | avgMaxProb | supportSize | entropy | l2Norm | trueQuality | manipulationGain | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|
| maxEntropy | -0.0806 ± 0.127 [0%] | 303 ± 362 [100%] | 19.1 ± 25.2 [100%] | -0.149 ± 0.23 [0%] | -8.67e-08 ± 6.41e-09 [0%] | -0.0445 ± 0.0836 [25%] | 8.8e-05 ± 0.00281 [50%] | 0.0482 ± 0.0879 [75%] | -0.00833 ± 0.103 [50%] | 0.025 ± 0.0552 [75%] |
| minAvgMaxProb | 0.0539 ± 0.069 [100%] | -406 ± 324 [0%] | -52 ± 43.7 [0%] | -0.868 ± 0.536 [0%] | -8.67e-08 ± 6.41e-09 [0%] | 0.144 ± 0.228 [100%] | -0.0818 ± 0.121 [0%] | -0.052 ± 0.368 [50%] | -0.00417 ± 0.0876 [25%] | -0.0208 ± 0.147 [50%] |
| minL2 | -0.0148 ± 0.0216 [0%] | 70.8 ± 101 [100%] | 9.38 ± 12.6 [100%] | 0.0684 ± 0.0922 [100%] | -8.67e-08 ± 6.41e-09 [0%] | -0.0107 ± 0.0202 [25%] | 0.00256 ± 0.00676 [75%] | 0.00327 ± 0.0563 [50%] | -0.0208 ± 0.0588 [25%] | -0.0458 ± 0.102 [25%] |
