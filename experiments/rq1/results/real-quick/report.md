# RQ1 report: real-quick

2 real datasets (preflib1, preflib2), Q in [0.5, 1.0], 30 BVN samples, 2 single and 2 coordinated manipulation trials (groups of 3) per assignment.

Directions: correlates avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better); desiderata trueQuality (higher = better), manipulationGain (lower = better), reviewerSetCollision (lower = better), groupMass (lower = better), groupHitProb (lower = better), groupMajorityProb (lower = better).

## 1. Means per method and Q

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

Within each instance over the PM-paper assignments; mean (sd) over instances. Positive = a better correlate goes with a better desideratum.

| desideratum \ correlate | avgMaxProb | supportSize | entropy | l2Norm |
|---|---|---|---|---|
| trueQuality | -0.997 (0.0035) | -0.956 (0) | -0.976 (0.0175) | -0.993 (0) |
| manipulationGain | 0.976 (0.0105) | 0.942 (0.014) | 0.955 (0.0035) | 0.972 (0.014) |
| reviewerSetCollision | 0.983 (0.0105) | 0.984 (0.00701) | 0.997 (0.0035) | 0.997 (0.0035) |
| groupMass | 0.853 (0.133) | 0.753 (0.196) | 0.811 (0.14) | 0.829 (0.157) |
| groupHitProb | 0.583 (0.357) | 0.487 (0.437) | 0.55 (0.384) | 0.55 (0.384) |
| groupMajorityProb | 0.818 (0.163) | 0.742 (0.17) | 0.772 (0.142) | 0.8 (0.17) |

## 3. Partial Spearman correlation, controlling for Q and reported quality

– = undefined: the controls explain that metric's ranking completely (e.g. trueQuality when it ranks exactly like reported quality, as on real data where they are the same).

| desideratum \ correlate | avgMaxProb | supportSize | entropy | l2Norm |
|---|---|---|---|---|
| trueQuality | – | – | – | – |
| manipulationGain | -0.225 (0) | -0.0375 (0.0266) | -0.175 (0.1) | -0.15 (0.075) |
| reviewerSetCollision | -0.262 (0) | 0.827 (0.0753) | 0.963 (0.0372) | 0.917 (0.0832) |
| groupMass | 0.00956 (0) | -0.269 (0.278) | -0.214 (0.22) | -0.212 (0.222) |
| groupHitProb | 0.354 (0) | -0.0619 (0.418) | 0.00903 (0.421) | -0.124 (0.288) |
| groupMajorityProb | 0.0145 (0) | -0.512 (0.315) | -0.489 (0.311) | -0.397 (0.219) |

## 4. PM vs PLRA at the same Q

Mean oriented difference (positive = PM better) and [share of (instance, Q) pairs where PM is better].

| method | avgMaxProb | supportSize | entropy | l2Norm | trueQuality | manipulationGain | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|
| PME(alpha=1) | 0.124 [100%] | 511 [100%] | 111 [100%] | 2.25 [100%] | -0.0161 [0%] | 0.173 [100%] | 0.468 [100%] | -0.0146 [25%] | -0.121 [25%] | 0.0375 [50%] |
| PME(alpha=3) | 0.301 [100%] | 923 [100%] | 194 [100%] | 4.15 [100%] | -0.133 [0%] | 0.334 [100%] | 0.547 [100%] | 0.378 [75%] | -0.117 [50%] | 0.267 [75%] |
| PMQ(beta=0.25) | 0.101 [100%] | 453 [100%] | 98.9 [100%] | 1.97 [100%] | -0.00523 [0%] | 0.156 [100%] | 0.425 [100%] | -0.0217 [25%] | -0.142 [25%] | 0.025 [50%] |
| PMQ(beta=0.5) | 0.207 [100%] | 620 [100%] | 133 [100%] | 2.87 [100%] | -0.0508 [0%] | 0.232 [100%] | 0.517 [100%] | 0.0832 [50%] | -0.125 [25%] | 0.112 [50%] |
| PMQ(beta=1) | 0.386 [100%] | 954 [100%] | 214 [100%] | 4.73 [100%] | -0.189 [0%] | 0.428 [100%] | 0.552 [100%] | 0.585 [100%] | 2.78e-17 [75%] | 0.367 [75%] |

## 5. Goodhart: correlate-targeted programs vs PMQ(beta=0.5) at matched quality

Positive = the correlate-targeted program is better.

| method | avgMaxProb | supportSize | entropy | l2Norm | trueQuality | manipulationGain | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|
| maxEntropy | -0.0806 [0%] | 303 [100%] | 19.1 [100%] | -0.149 [0%] | -8.67e-08 [0%] | -0.0445 [25%] | 8.8e-05 [50%] | 0.0482 [75%] | -0.00833 [50%] | 0.025 [75%] |
| minAvgMaxProb | 0.0539 [100%] | -406 [0%] | -52 [0%] | -0.868 [0%] | -8.67e-08 [0%] | 0.144 [100%] | -0.0818 [0%] | -0.052 [50%] | -0.00417 [25%] | -0.0208 [50%] |
| minL2 | -0.0148 [0%] | 70.8 [100%] | 9.38 [100%] | 0.0684 [100%] | -8.67e-08 [0%] | -0.0107 [25%] | 0.00256 [75%] | 0.00327 [50%] | -0.0208 [25%] | -0.0458 [25%] |
