# RQ1 report: quick

2 instances, 40 papers x 24 reviewers, 5 rings of 3, Q in [0.5, 1.0], 50 BvN samples and 2 manipulation trials per assignment.

Directions: correlates avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better); desiderata trueQuality (higher = better), colluderMass (lower = better), ringHitProb (lower = better), ringMajorityProb (lower = better), manipulationGain (lower = better), regionDiversity (higher = better), seniorCoverage (higher = better), reviewerSetCollision (lower = better).

## 1. Means per method and Q

| method | Q | reportedQuality | avgMaxProb | supportSize | entropy | l2Norm | trueQuality | colluderMass | ringHitProb | ringMajorityProb | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.5 | 0.844 | 0.5 | 240 | 83.2 | 7.75 | 0.856 | 1 | 0.785 | 0.199 | 0.375 | 0.734 | 0.552 | 0.128 |
| PME(alpha=1) | 0.5 | 0.831 | 0.495 | 385 | 118 | 6.96 | 0.843 | 1 | 0.785 | 0.203 | 0.436 | 0.73 | 0.534 | 0.0367 |
| PME(alpha=3) | 0.5 | 0.765 | 0.427 | 589 | 164 | 5.9 | 0.775 | 0.954 | 0.756 | 0.181 | 0.407 | 0.748 | 0.554 | 0.0142 |
| PMQ(beta=0.25) | 0.5 | 0.839 | 0.499 | 333 | 107 | 7.22 | 0.851 | 1 | 0.793 | 0.201 | 0.421 | 0.729 | 0.544 | 0.0462 |
| PMQ(beta=0.5) | 0.5 | 0.822 | 0.485 | 410 | 126 | 6.75 | 0.833 | 1 | 0.791 | 0.206 | 0.435 | 0.734 | 0.543 | 0.0309 |
| PMQ(beta=1) | 0.5 | 0.731 | 0.365 | 586 | 171 | 5.61 | 0.743 | 0.799 | 0.67 | 0.133 | 0.305 | 0.762 | 0.552 | 0.0104 |
| maxEntropy | 0.5 | 0.822 | 0.499 | 716 | 139 | 6.83 | 0.833 | 1 | 0.783 | 0.197 | 0.45 | 0.732 | 0.554 | 0.0324 |
| minAvgMaxProb | 0.5 | 0.822 | 0.439 | 291 | 102 | 7.22 | 0.834 | 0.985 | 0.777 | 0.212 | 0.322 | 0.733 | 0.544 | 0.052 |
| minL2 | 0.5 | 0.822 | 0.494 | 475 | 132 | 6.71 | 0.833 | 1 | 0.78 | 0.205 | 0.442 | 0.737 | 0.549 | 0.0284 |
| PLRA | 1 | 1 | 1 | 120 | 0 | 11 | 0.988 | 2 | 1 | 1 | 1 | 0.629 | 0.575 | 1 |
| PME(alpha=1) | 1 | 0.927 | 0.748 | 331 | 89.9 | 8.11 | 0.921 | 1.74 | 0.989 | 0.737 | 0.895 | 0.701 | 0.553 | 0.133 |
| PME(alpha=3) | 1 | 0.778 | 0.451 | 586 | 161 | 6.02 | 0.785 | 1.06 | 0.823 | 0.231 | 0.423 | 0.746 | 0.565 | 0.0186 |
| PMQ(beta=0.25) | 1 | 0.961 | 0.847 | 262 | 65.6 | 8.85 | 0.951 | 1.88 | 0.999 | 0.884 | 0.96 | 0.674 | 0.551 | 0.228 |
| PMQ(beta=0.5) | 1 | 0.865 | 0.583 | 394 | 116 | 7.16 | 0.869 | 1.33 | 0.909 | 0.415 | 0.619 | 0.73 | 0.549 | 0.0502 |
| PMQ(beta=1) | 1 | 0.731 | 0.365 | 589 | 171 | 5.61 | 0.743 | 0.799 | 0.669 | 0.126 | 0.305 | 0.759 | 0.567 | 0.011 |
| maxEntropy | 1 | 0.865 | 0.784 | 886 | 147 | 7.56 | 0.85 | 1.89 | 0.997 | 0.897 | 0.95 | 0.714 | 0.559 | 0.0631 |
| minAvgMaxProb | 1 | 0.865 | 0.502 | 274 | 91.3 | 7.72 | 0.871 | 1.28 | 0.897 | 0.402 | 0.621 | 0.729 | 0.544 | 0.115 |
| minL2 | 1 | 0.865 | 0.625 | 510 | 130 | 7.07 | 0.863 | 1.49 | 0.959 | 0.545 | 0.684 | 0.719 | 0.564 | 0.0505 |

## 2. Spearman correlation, correlate vs desideratum

Within each instance over the PM-paper assignments; mean (sd) over instances. Positive = a better correlate goes with a better desideratum.

| desideratum \ correlate | avgMaxProb | supportSize | entropy | l2Norm |
|---|---|---|---|---|
| trueQuality | -0.997 (0.0035) | -0.892 (0.0455) | -0.965 (0) | -0.986 (0.00699) |
| colluderMass | 0.916 (0.00699) | 0.706 (0.0699) | 0.839 (0) | 0.878 (0.0175) |
| ringHitProb | 0.901 (0.02) | 0.683 (0.102) | 0.821 (0.0305) | 0.866 (0.034) |
| ringMajorityProb | 0.867 (0.0839) | 0.654 (0.0734) | 0.776 (0.133) | 0.825 (0.0979) |
| manipulationGain | 0.86 (0.126) | 0.636 (0.259) | 0.752 (0.171) | 0.804 (0.161) |
| regionDiversity | 0.942 (0.028) | 0.858 (0.0315) | 0.928 (0.0525) | 0.946 (0.0455) |
| seniorCoverage | 0.0204 (0.175) | 0.0768 (0.112) | -0.011 (0.137) | 0.01 (0.144) |
| reviewerSetCollision | 0.979 (0) | 0.93 (0.028) | 0.986 (0.00699) | 0.99 (0.0035) |

## 3. Partial Spearman correlation, controlling for Q and reported quality

– = undefined: the controls explain that metric's ranking completely (e.g. trueQuality when it ranks exactly like reported quality, as on real data where they are the same).

| desideratum \ correlate | avgMaxProb | supportSize | entropy | l2Norm |
|---|---|---|---|---|
| trueQuality | – | – | – | – |
| colluderMass | 0.496 (0) | -0.326 (0.125) | -0.0395 (0) | 0.0129 (0.115) |
| ringHitProb | 0.388 (0) | -0.282 (0.257) | -0.0381 (0.228) | 0.0823 (0.161) |
| ringMajorityProb | 0.279 (0) | -0.375 (0.0972) | -0.0756 (0.373) | -0.0794 (0.277) |
| manipulationGain | 0.772 (0) | -0.307 (0.295) | -0.387 (0.269) | -0.161 (0.283) |
| regionDiversity | 0.135 (0) | 0.1 (0.423) | 0.32 (0.419) | 0.341 (0.534) |
| seniorCoverage | 0.303 (0) | -0.249 (0.129) | -0.503 (0.058) | -0.327 (0.0757) |
| reviewerSetCollision | -0.00585 (0) | 0.707 (0.119) | 0.823 (0.0505) | 0.681 (0.113) |

## 4. PM vs PLRA at the same Q

Mean oriented difference (positive = PM better) and [share of (instance, Q) pairs where PM is better].

| method | avgMaxProb | supportSize | entropy | l2Norm | trueQuality | colluderMass | ringHitProb | ringMajorityProb | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PME(alpha=1) | 0.128 [75%] | 178 [100%] | 62.6 [100%] | 1.81 [100%] | -0.0402 [0%] | 0.131 [50%] | 0.00567 [75%] | 0.129 [75%] | 0.0221 [25%] | 0.0335 [75%] | -0.0201 [0%] | 0.479 [100%] |
| PME(alpha=3) | 0.311 [100%] | 408 [100%] | 121 [100%] | 3.39 [100%] | -0.142 [0%] | 0.492 [100%] | 0.103 [100%] | 0.394 [75%] | 0.272 [75%] | 0.0653 [100%] | -0.00437 [50%] | 0.548 [100%] |
| PMQ(beta=0.25) | 0.0769 [75%] | 117 [100%] | 44.6 [100%] | 1.31 [100%] | -0.0206 [0%] | 0.0588 [50%] | -0.00367 [50%] | 0.057 [75%] | -0.00305 [25%] | 0.0198 [50%] | -0.0161 [25%] | 0.427 [100%] |
| PMQ(beta=0.5) | 0.216 [100%] | 222 [100%] | 79.3 [100%] | 2.39 [100%] | -0.071 [0%] | 0.337 [50%] | 0.0427 [75%] | 0.289 [75%] | 0.161 [50%] | 0.0507 [75%] | -0.0179 [25%] | 0.523 [100%] |
| PMQ(beta=1) | 0.385 [100%] | 408 [100%] | 129 [100%] | 3.74 [100%] | -0.179 [0%] | 0.701 [100%] | 0.223 [100%] | 0.47 [100%] | 0.382 [75%] | 0.079 [100%] | -0.00438 [25%] | 0.553 [100%] |

## 5. Goodhart: correlate-targeted programs vs PMQ(beta=0.5) at matched quality

Positive = the correlate-targeted program is better.

| method | avgMaxProb | supportSize | entropy | l2Norm | trueQuality | colluderMass | ringHitProb | ringMajorityProb | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| maxEntropy | -0.108 [0%] | 398 [100%] | 22.1 [100%] | -0.236 [0%] | -0.00907 [25%] | -0.281 [0%] | -0.0403 [50%] | -0.237 [25%] | -0.173 [25%] | -0.00933 [25%] | 0.011 [75%] | -0.0072 [25%] |
| minAvgMaxProb | 0.063 [100%] | -120 [0%] | -24 [0%] | -0.515 [0%] | 0.0017 [75%] | 0.031 [75%] | 0.013 [50%] | 0.00333 [50%] | 0.0552 [50%] | -0.00167 [50%] | -0.00175 [25%] | -0.0429 [0%] |
| minL2 | -0.026 [0%] | 90.2 [100%] | 9.8 [100%] | 0.0699 [100%] | -0.00297 [0%] | -0.0832 [0%] | -0.0197 [25%] | -0.0647 [25%] | -0.036 [25%] | -0.00458 [50%] | 0.0106 [100%] | 0.00109 [75%] |
