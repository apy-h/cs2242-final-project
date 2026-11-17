# RQ3(a) frontier report: frontier

10 instances. Every value is interpolated at the given true quality and averaged over instances. Directions: avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), colluderMass (lower = better), ringHitProb (lower = better), ringMajorityProb (lower = better), manipulationGain (lower = better), regionDiversity (higher = better), seniorCoverage (higher = better), reviewerSetCollision (lower = better).

## At true quality 0.85

| family | avgMaxProb | supportSize | entropy | l2Norm | colluderMass | ringHitProb | ringMajorityProb | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | – | – | – | – | – | – | – | – | – | – | – |
| PMQ | 0.303 | 1.92e+03 | 495 | 7.99 | 0.724 | 0.617 | 0.103 | 0.296 | 0.694 | 0.632 | 0.00616 |
| PME | 0.318 | 2.05e+03 | 504 | 7.98 | 0.804 | 0.671 | 0.136 | 0.315 | 0.693 | 0.632 | 0.00647 |
| explicit-avgMaxProb | 0.246 | 1.33e+03 | 434 | 8.56 | 0.638 | 0.56 | 0.0789 | 0.24 | 0.69 | 0.633 | 0.0104 |
| explicit-l2 | 0.335 | 2.24e+03 | 513 | 7.97 | 0.841 | 0.692 | 0.148 | 0.344 | 0.692 | 0.632 | 0.00616 |
| explicit-entropy | 0.437 | 1.89e+03 | 496 | 8.51 | 1.28 | 0.876 | 0.414 | 0.51 | 0.689 | 0.628 | 0.0125 |
| explicit-support | 0.776 | 1.99e+03 | 444 | 10.9 | 1.88 | 0.987 | 0.89 | 0.816 | 0.688 | 0.629 | 0.036 |

## At true quality 0.9

| family | avgMaxProb | supportSize | entropy | l2Norm | colluderMass | ringHitProb | ringMajorityProb | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.354 | 893 | 322 | 10.2 | 0.708 | 0.612 | 0.0979 | 0.354 | 0.663 | 0.633 | 0.0233 |
| PMQ | 0.412 | 1.43e+03 | 405 | 9.32 | 0.984 | 0.768 | 0.214 | 0.437 | 0.661 | 0.63 | 0.0156 |
| PME | 0.432 | 1.49e+03 | 408 | 9.38 | 1.07 | 0.801 | 0.265 | 0.471 | 0.661 | 0.63 | 0.0176 |
| explicit-avgMaxProb | 0.328 | 997 | 347 | 9.9 | 0.881 | 0.719 | 0.161 | 0.332 | 0.656 | 0.628 | 0.0255 |
| explicit-l2 | 0.441 | 1.59e+03 | 417 | 9.31 | 1.1 | 0.823 | 0.276 | 0.488 | 0.66 | 0.63 | 0.0156 |
| explicit-entropy | 0.59 | 1.53e+03 | 411 | 10 | 1.58 | 0.947 | 0.632 | 0.733 | 0.658 | 0.628 | 0.0311 |
| explicit-support | 0.907 | 1.64e+03 | 356 | 12.3 | 1.93 | 0.993 | 0.936 | 0.905 | 0.66 | 0.625 | 0.0718 |

## At true quality 0.95

| family | avgMaxProb | supportSize | entropy | l2Norm | colluderMass | ringHitProb | ringMajorityProb | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.555 | 545 | 178 | 12.9 | 1.11 | 0.86 | 0.252 | 0.544 | 0.625 | 0.63 | 0.119 |
| PMQ | 0.661 | 919 | 265 | 11.9 | 1.5 | 0.936 | 0.562 | 0.731 | 0.626 | 0.628 | 0.0889 |
| PME | 0.645 | 949 | 278 | 11.6 | 1.48 | 0.931 | 0.547 | 0.756 | 0.623 | 0.63 | 0.0625 |
| explicit-avgMaxProb | 0.529 | 634 | 209 | 12.5 | 1.48 | 0.932 | 0.549 | 0.604 | 0.622 | 0.63 | 0.136 |
| explicit-l2 | 0.673 | 994 | 278 | 11.7 | 1.59 | 0.959 | 0.631 | 0.795 | 0.625 | 0.627 | 0.0687 |
| explicit-entropy | 0.83 | 1.09e+03 | 284 | 12.4 | 1.84 | 0.985 | 0.853 | 0.892 | 0.626 | 0.626 | 0.0973 |
| explicit-support | 0.989 | 1.18e+03 | 241 | 14 | 1.95 | 0.996 | 0.952 | 0.932 | 0.627 | 0.622 | 0.168 |

## Summary: best family per desideratum at matched quality

"explicit beats PM" compares the best explicit program with the better of PM-Q and PM-E.

| true quality | desideratum | best family | best explicit | explicit beats PM |
|---|---|---|---|---|
| 0.85 | colluderMass | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | ringHitProb | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | ringMajorityProb | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | manipulationGain | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | regionDiversity | PMQ | explicit-l2 | no |
| 0.85 | seniorCoverage | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |
| 0.9 | colluderMass | PLRA | explicit-avgMaxProb | yes |
| 0.9 | ringHitProb | PLRA | explicit-avgMaxProb | yes |
| 0.9 | ringMajorityProb | PLRA | explicit-avgMaxProb | yes |
| 0.9 | manipulationGain | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.9 | regionDiversity | PLRA | explicit-l2 | no |
| 0.9 | seniorCoverage | PLRA | explicit-l2 | no |
| 0.9 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |
| 0.95 | colluderMass | PLRA | explicit-avgMaxProb | yes |
| 0.95 | ringHitProb | PLRA | explicit-avgMaxProb | no |
| 0.95 | ringMajorityProb | PLRA | explicit-avgMaxProb | no |
| 0.95 | manipulationGain | PLRA | explicit-avgMaxProb | yes |
| 0.95 | regionDiversity | explicit-support | explicit-support | yes |
| 0.95 | seniorCoverage | PLRA | explicit-avgMaxProb | no |
| 0.95 | reviewerSetCollision | PME | explicit-l2 | no |
