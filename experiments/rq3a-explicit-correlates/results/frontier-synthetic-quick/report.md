# RQ3(a) frontier report: frontier-synthetic-quick

2 instances. Every value is interpolated at the given true quality; mean ± 95% CI over instances. Directions: avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), colluderMass (lower = better), ringHitProb (lower = better), ringMajorityProb (lower = better), manipulationGain (lower = better), regionDiversity (higher = better), seniorCoverage (higher = better), reviewerSetCollision (lower = better).

## At true quality 0.85

| family | avgMaxProb | supportSize | entropy | l2Norm | colluderMass | ringHitProb | ringMajorityProb | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.488 ± 0.226 | 250 ± 165 | 87.2 ± 68.8 | 7.63 ± 2.03 | 0.977 ± 0.451 | 0.777 ± 0.822 | 0.201 ± 0.283 | 0.371 ± 1.72 | 0.734 ± 0.179 | 0.549 ± 0.45 | 0.11 ± 0.202 |
| PMQ | 0.546 ± 0.273 | 424 ± 385 | 125 ± 95.3 | 6.91 ± 2.38 | 1.24 ± 0.387 | 0.878 ± 0.428 | 0.355 ± 0.0293 | 0.568 ± 1.25 | 0.735 ± 0.23 | 0.55 ± 0.43 | 0.0423 ± 0.0566 |
| PME | 0.571 ± 0.314 | 468 ± 519 | 131 ± 112 | 6.88 ± 2.55 | 1.35 ± 0.42 | 0.917 ± 0.252 | 0.437 ± 0.39 | 0.62 ± 1.43 | 0.73 ± 0.175 | 0.56 ± 0.45 | 0.0493 ± 0.127 |
| explicit-avgMaxProb | 0.463 ± 0.334 | 299 ± 270 | 102 ± 101 | 7.41 ± 2.56 | 1.16 ± 0.564 | 0.823 ± 0.574 | 0.315 ± 0.0173 | 0.484 ± 2.55 | 0.736 ± 0.146 | 0.55 ± 0.462 | 0.101 ± 0.00465 |
| explicit-l2 | 0.605 ± 0.314 | 540 ± 282 | 136 ± 87.5 | 6.9 ± 2.39 | 1.44 ± 0.662 | 0.94 ± 0.253 | 0.503 ± 0.497 | 0.658 ± 1.02 | 0.728 ± 0.219 | 0.564 ± 0.539 | 0.0498 ± 0.11 |
| explicit-entropy | 0.742 ± 0.208 | 542 ± 322 | 136 ± 92 | 7.4 ± 2.58 | 1.83 ± 0.952 | 0.994 ± 0.0425 | 0.832 ± 0.945 | 0.932 ± 0.108 | 0.716 ± 0.229 | 0.567 ± 0.681 | 0.0739 ± 0.126 |
| explicit-support | 0.975 ± 0.0964 | 576 ± 315 | 121 ± 79.6 | 8.37 ± 1.79 | 1.97 ± 0.091 | 0.999 ± 0.00773 | 0.971 ± 0.107 | 0.959 ± 0.109 | 0.709 ± 0.138 | 0.552 ± 0.759 | 0.0971 ± 0.224 |

## At true quality 0.9

| family | avgMaxProb | supportSize | entropy | l2Norm | colluderMass | ringHitProb | ringMajorityProb | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.611 ± 0.0436 | 200 ± 0.436 | 60.5 ± 2.86 | 8.53 ± 0.161 | 1.22 ± 0.0871 | 0.905 ± 0.0298 | 0.312 ± 0.000156 | 0.611 ± 0.0436 | 0.709 ± 0.182 | 0.551 ± 0.283 | 0.12 ± 0.0516 |
| PMQ | 0.683 ± 0.281 | 344 ± 276 | 96.7 ± 80.4 | 7.8 ± 2.12 | 1.54 ± 0.291 | 0.944 ± 0.236 | 0.584 ± 0.0206 | 0.747 ± 1 | 0.708 ± 0.261 | 0.548 ± 0.49 | 0.122 ± 0.127 |
| PME | 0.696 ± 0.34 | 371 ± 306 | 102 ± 90.1 | 7.75 ± 2.44 | 1.62 ± 0.566 | 0.966 ± 0.0969 | 0.659 ± 0.514 | 0.814 ± 1.37 | 0.708 ± 0.25 | 0.553 ± 0.471 | 0.114 ± 0.209 |
| explicit-avgMaxProb | 0.577 ± 0.329 | 245 ± 199 | 76.3 ± 85.2 | 8.25 ± 2.31 | 1.48 ± 0.391 | 0.927 ± 0.38 | 0.54 ± 0.000177 | 0.674 ± 1.52 | 0.72 ± 0.218 | 0.565 ± 0.44 | 0.201 ± 0.0759 |
| explicit-l2 | 0.718 ± 0.309 | 423 ± 252 | 107 ± 79.2 | 7.74 ± 2.24 | 1.69 ± 0.536 | 0.983 ± 0.0834 | 0.708 ± 0.445 | 0.821 ± 1.12 | 0.704 ± 0.239 | 0.556 ± 0.591 | 0.104 ± 0.168 |
| explicit-entropy | 0.85 ± 0.059 | 448 ± 268 | 108 ± 66.5 | 8.2 ± 1.26 | 1.98 ± 0.00714 | 1 ± 2.39e-05 | 0.974 ± 0.0298 | 0.976 ± 0.301 | 0.699 ± 0.256 | 0.565 ± 0.763 | 0.125 ± 0.0247 |
| explicit-support | 0.992 ± 0.0435 | 483 ± 310 | 98.1 ± 76.3 | 8.88 ± 1.53 | 2 ± 0 | 1 ± 0 | 1 ± 0 | 0.975 ± 0.318 | 0.692 ± 0.168 | 0.549 ± 1.02 | 0.165 ± 0.135 |

## At true quality 0.95

| family | avgMaxProb | supportSize | entropy | l2Norm | colluderMass | ringHitProb | ringMajorityProb | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.809 ± 0.0754 | 175 ± 22.5 | 38 ± 14.5 | 9.49 ± 0.536 | 1.62 ± 0.151 | 0.991 ± 0.0424 | 0.623 ± 0.15 | 0.809 ± 0.0754 | 0.667 ± 0.219 | 0.577 ± 0.488 | 0.303 ± 0.126 |
| PMQ | 0.843 ± 0.229 | 263 ± 159 | 66.3 ± 60.2 | 8.82 ± 1.52 | 1.87 ± 0.074 | 0.998 ± 0.0148 | 0.866 ± 0.00886 | 0.956 ± 0.479 | 0.673 ± 0.3 | 0.548 ± 0.612 | 0.238 ± 0.147 |
| PME | 0.858 ± 0.234 | 271 ± 154 | 66.3 ± 55.2 | 8.88 ± 1.42 | 1.89 ± 0.112 | 0.996 ± 0.00315 | 0.896 ± 0.118 | 0.959 ± 0.522 | 0.673 ± 0.26 | 0.547 ± 0.633 | 0.264 ± 0.167 |
| explicit-avgMaxProb | 0.743 ± 0.245 | 188 ± 90 | 44.6 ± 48.2 | 9.35 ± 1.39 | 1.84 ± 0.361 | 0.998 ± 0.0211 | 0.844 ± 0.359 | 0.854 ± 1.33 | 0.673 ± 0.359 | 0.561 ± 0.634 | 0.425 ± 0.298 |
| explicit-l2 | 0.872 ± 0.18 | 296 ± 96.1 | 69.4 ± 50.6 | 8.86 ± 1.34 | 1.95 ± 0.107 | 1 ± 0 | 0.955 ± 0.118 | 0.984 ± 0.197 | 0.669 ± 0.225 | 0.548 ± 0.652 | 0.242 ± 0.107 |
| explicit-entropy | 0.948 ± 0.229 | 324 ± 177 | 71.9 ± 59.9 | 9.1 ± 1.42 | 2 ± 0 | 1 ± 0 | 1 ± 0 | 1 ± 0 | 0.666 ± 0.182 | 0.553 ± 0.92 | 0.271 ± 0.109 |
| explicit-support | 1 ± 0 | 350 ± 214 | 65.2 ± 52 | 9.54 ± 1.03 | 2 ± 0 | 1 ± 0 | 1 ± 0 | 0.996 ± 0.0495 | 0.661 ± 0.224 | 0.541 ± 1.29 | 0.323 ± 0.0296 |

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
