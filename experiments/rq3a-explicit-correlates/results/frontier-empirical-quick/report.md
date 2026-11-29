# RQ3(a) frontier report on real data: frontier-empirical-quick

trueQuality = quality on the real scores, relative to Default.

## preflib2

1 instances. Every value is interpolated at the given true quality; mean ± 95% CI over instances. Directions: avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), manipulationGain (lower = better), groupMass (lower = better), groupHitProb (lower = better), groupMajorityProb (lower = better), reviewerSetCollision (lower = better).

### At true quality 0.85

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | groupMass | groupHitProb | groupMajorityProb | reviewerSetCollision |
|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.516 | 305 | 104 | 8.95 | 0.516 | 1.55 | 1 | 0.633 | 0.123 |
| PMQ | 0.536 | 716 | 173 | 7.86 | 0.486 | 1.59 | 1 | 0.494 | 0.0425 |
| PME | 0.553 | 788 | 181 | 7.79 | 0.477 | 1.56 | 1 | 0.664 | 0.037 |
| explicit-avgMaxProb | 0.459 | 451 | 141 | 8.45 | 0.594 | 1.78 | 0.996 | 0.685 | 0.0826 |
| explicit-l2 | 0.557 | 862 | 189 | 7.72 | 0.504 | 1.66 | 1 | 0.625 | 0.0387 |
| explicit-entropy | 0.629 | 715 | 184 | 7.95 | 0.5 | 1.83 | 1 | 0.825 | 0.0478 |
| explicit-support | – | – | – | – | – | – | – | – | – |

### At true quality 0.9

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | groupMass | groupHitProb | groupMajorityProb | reviewerSetCollision |
|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.609 | 271 | 83.1 | 9.62 | 0.609 | 1.78 | 1 | 0.782 | 0.115 |
| PMQ | 0.616 | 580 | 143 | 8.57 | 0.513 | 1.75 | 1 | 0.546 | 0.0659 |
| PME | 0.639 | 642 | 148 | 8.56 | 0.499 | 1.73 | 1 | 0.753 | 0.0761 |
| explicit-avgMaxProb | 0.542 | 378 | 113 | 9.16 | 0.6 | 1.8 | 1 | 0.734 | 0.141 |
| explicit-l2 | 0.646 | 698 | 157 | 8.49 | 0.508 | 1.8 | 1 | 0.773 | 0.0664 |
| explicit-entropy | 0.718 | 619 | 156 | 8.71 | 0.5 | 1.88 | 1 | 0.88 | 0.0855 |
| explicit-support | – | – | – | – | – | – | – | – | – |

### At true quality 0.95

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | groupMass | groupHitProb | groupMajorityProb | reviewerSetCollision |
|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.748 | 247 | 61.2 | 10.4 | 0.748 | 1.78 | 1 | 0.728 | 0.226 |
| PMQ | 0.736 | 439 | 106 | 9.55 | 0.497 | 1.92 | 1 | 0.789 | 0.182 |
| PME | 0.746 | 489 | 112 | 9.46 | 0.483 | 1.92 | 1 | 0.894 | 0.154 |
| explicit-avgMaxProb | 0.649 | 303 | 82.6 | 10 | 0.6 | 1.8 | 1 | 0.699 | 0.264 |
| explicit-l2 | 0.748 | 538 | 120 | 9.38 | 0.496 | 1.95 | 1 | 0.85 | 0.14 |
| explicit-entropy | 0.805 | 511 | 124 | 9.54 | 0.404 | 2.09 | 1 | 0.804 | 0.149 |
| explicit-support | 0.979 | 516 | 104 | 10.4 | 0.659 | 2.41 | 1 | 1 | 0.291 |

### Summary: best family per desideratum at matched quality

"explicit beats PM" compares the best explicit program with the better of PM-Q and PM-E.

| true quality | desideratum | best family | best explicit | explicit beats PM |
|---|---|---|---|---|
| 0.85 | manipulationGain | PME | explicit-entropy | no |
| 0.85 | groupMass | PLRA | explicit-l2 | no |
| 0.85 | groupHitProb | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | groupMajorityProb | PMQ | explicit-l2 | no |
| 0.85 | reviewerSetCollision | PME | explicit-l2 | no |
| 0.9 | manipulationGain | PME | explicit-entropy | no |
| 0.9 | groupMass | PME | explicit-avgMaxProb | no |
| 0.9 | groupHitProb | PLRA | explicit-avgMaxProb | no |
| 0.9 | groupMajorityProb | PMQ | explicit-avgMaxProb | no |
| 0.9 | reviewerSetCollision | PMQ | explicit-l2 | no |
| 0.95 | manipulationGain | explicit-entropy | explicit-entropy | yes |
| 0.95 | groupMass | PLRA | explicit-avgMaxProb | yes |
| 0.95 | groupHitProb | PLRA | explicit-avgMaxProb | no |
| 0.95 | groupMajorityProb | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.95 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |

