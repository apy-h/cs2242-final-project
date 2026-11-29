# RQ3(a) frontier report: quick

2 instances. Every value is interpolated at the given true quality and averaged over instances. Directions: avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), colluderMass (lower = better), ringHitProb (lower = better), ringMajorityProb (lower = better), manipulationGain (lower = better), regionDiversity (higher = better), seniorCoverage (higher = better), reviewerSetCollision (lower = better).

## At true quality 0.85

| family | avgMaxProb | supportSize | entropy | l2Norm | colluderMass | ringHitProb | ringMajorityProb | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.488 | 250 | 87.2 | 7.63 | 0.977 | 0.777 | 0.201 | 0.371 | 0.734 | 0.549 | 0.11 |
| PMQ | 0.546 | 424 | 125 | 6.91 | 1.24 | 0.878 | 0.355 | 0.568 | 0.735 | 0.55 | 0.0423 |
| PME | 0.571 | 468 | 131 | 6.88 | 1.35 | 0.917 | 0.437 | 0.62 | 0.73 | 0.56 | 0.0493 |
| explicit-avgMaxProb | 0.463 | 299 | 102 | 7.41 | 1.16 | 0.823 | 0.315 | 0.484 | 0.736 | 0.55 | 0.101 |
| explicit-l2 | 0.605 | 540 | 136 | 6.9 | 1.44 | 0.94 | 0.503 | 0.658 | 0.728 | 0.564 | 0.0498 |
| explicit-entropy | 0.742 | 542 | 136 | 7.4 | 1.83 | 0.994 | 0.832 | 0.932 | 0.716 | 0.567 | 0.0739 |
| explicit-support | 0.975 | 576 | 121 | 8.37 | 1.97 | 0.999 | 0.971 | 0.959 | 0.709 | 0.552 | 0.0971 |

## At true quality 0.9

| family | avgMaxProb | supportSize | entropy | l2Norm | colluderMass | ringHitProb | ringMajorityProb | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.611 | 200 | 60.5 | 8.53 | 1.22 | 0.905 | 0.312 | 0.611 | 0.709 | 0.551 | 0.12 |
| PMQ | 0.683 | 344 | 96.7 | 7.8 | 1.54 | 0.944 | 0.584 | 0.747 | 0.708 | 0.548 | 0.122 |
| PME | 0.696 | 371 | 102 | 7.75 | 1.62 | 0.966 | 0.659 | 0.814 | 0.708 | 0.553 | 0.114 |
| explicit-avgMaxProb | 0.577 | 245 | 76.3 | 8.25 | 1.48 | 0.927 | 0.54 | 0.674 | 0.72 | 0.565 | 0.201 |
| explicit-l2 | 0.718 | 423 | 107 | 7.74 | 1.69 | 0.983 | 0.708 | 0.821 | 0.704 | 0.556 | 0.104 |
| explicit-entropy | 0.85 | 448 | 108 | 8.2 | 1.98 | 1 | 0.974 | 0.976 | 0.699 | 0.565 | 0.125 |
| explicit-support | 0.992 | 483 | 98.1 | 8.88 | 2 | 1 | 1 | 0.975 | 0.692 | 0.549 | 0.165 |

## At true quality 0.95

| family | avgMaxProb | supportSize | entropy | l2Norm | colluderMass | ringHitProb | ringMajorityProb | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.809 | 175 | 38 | 9.49 | 1.62 | 0.991 | 0.623 | 0.809 | 0.667 | 0.577 | 0.303 |
| PMQ | 0.843 | 263 | 66.3 | 8.82 | 1.87 | 0.998 | 0.866 | 0.956 | 0.673 | 0.548 | 0.238 |
| PME | 0.858 | 271 | 66.3 | 8.88 | 1.89 | 0.996 | 0.896 | 0.959 | 0.673 | 0.547 | 0.264 |
| explicit-avgMaxProb | 0.743 | 188 | 44.6 | 9.35 | 1.84 | 0.998 | 0.844 | 0.854 | 0.673 | 0.561 | 0.425 |
| explicit-l2 | 0.872 | 296 | 69.4 | 8.86 | 1.95 | 1 | 0.955 | 0.984 | 0.669 | 0.548 | 0.242 |
| explicit-entropy | 0.948 | 324 | 71.9 | 9.1 | 2 | 1 | 1 | 1 | 0.666 | 0.553 | 0.271 |
| explicit-support | 1 | 350 | 65.2 | 9.54 | 2 | 1 | 1 | 0.996 | 0.661 | 0.541 | 0.323 |

## Summary: best family per desideratum at matched quality

"explicit beats PM" compares the best explicit program with the better of PM-Q and PM-E.

| true quality | desideratum | best family | best explicit | explicit beats PM |
|---|---|---|---|---|
| 0.85 | colluderMass | PLRA | explicit-avgMaxProb | yes |
| 0.85 | ringHitProb | PLRA | explicit-avgMaxProb | yes |
| 0.85 | ringMajorityProb | PLRA | explicit-avgMaxProb | yes |
| 0.85 | manipulationGain | PLRA | explicit-avgMaxProb | yes |
| 0.85 | regionDiversity | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | seniorCoverage | explicit-entropy | explicit-entropy | yes |
| 0.85 | reviewerSetCollision | PMQ | explicit-l2 | no |
| 0.9 | colluderMass | PLRA | explicit-avgMaxProb | yes |
| 0.9 | ringHitProb | PLRA | explicit-avgMaxProb | yes |
| 0.9 | ringMajorityProb | PLRA | explicit-avgMaxProb | yes |
| 0.9 | manipulationGain | PLRA | explicit-avgMaxProb | yes |
| 0.9 | regionDiversity | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.9 | seniorCoverage | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.9 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |
| 0.95 | colluderMass | PLRA | explicit-avgMaxProb | yes |
| 0.95 | ringHitProb | PLRA | explicit-avgMaxProb | no |
| 0.95 | ringMajorityProb | PLRA | explicit-avgMaxProb | yes |
| 0.95 | manipulationGain | PLRA | explicit-avgMaxProb | yes |
| 0.95 | regionDiversity | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.95 | seniorCoverage | PLRA | explicit-avgMaxProb | yes |
| 0.95 | reviewerSetCollision | PMQ | explicit-l2 | no |
