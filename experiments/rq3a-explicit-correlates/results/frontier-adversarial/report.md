# RQ3(a) frontier report: frontier-adversarial

10 adversarial instances. trueQuality is relative to the best achievable true quality (on empirical data, the observed scores are the true ones).

## adversarial

10 instances. Every value is interpolated at the given true quality; mean ± 95% CI over instances. Directions: avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), colluderMass (lower = better), ringHitProb (lower = better), ringMajorityProb (lower = better), manipulationGain (lower = better), regionDiversity (higher = better), seniorCoverage (higher = better), reviewerSetCollision (lower = better).

### At true quality 0.85

| family | avgMaxProb | supportSize | entropy | l2Norm | colluderMass | ringHitProb | ringMajorityProb | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | – | – | – | – | – | – | – | – | – | – | – |
| PMQ | 0.303 ± 0.00476 | 1.92e+03 ± 45.6 | 495 ± 7.18 | 7.99 ± 0.0958 | 0.724 ± 0.0152 | 0.617 ± 0.0115 | 0.103 ± 0.00675 | 0.296 ± 0.0186 | 0.694 ± 0.0143 | 0.632 ± 0.0817 | 0.00616 ± 0.00044 |
| PME | 0.318 ± 0.0046 | 2.05e+03 ± 48.3 | 504 ± 7.01 | 7.98 ± 0.0944 | 0.804 ± 0.0197 | 0.671 ± 0.0102 | 0.136 ± 0.0112 | 0.315 ± 0.0225 | 0.693 ± 0.0138 | 0.632 ± 0.0819 | 0.00647 ± 0.000585 |
| explicit-avgMaxProb | 0.246 ± 0.00504 | 1.33e+03 ± 19.6 | 434 ± 5.2 | 8.56 ± 0.0879 | 0.638 ± 0.0264 | 0.56 ± 0.018 | 0.0789 ± 0.0106 | 0.24 ± 0.0204 | 0.69 ± 0.0145 | 0.633 ± 0.0823 | 0.0104 ± 0.000796 |
| explicit-l2 | 0.335 ± 0.00482 | 2.24e+03 ± 54.5 | 513 ± 7.06 | 7.97 ± 0.0929 | 0.841 ± 0.0161 | 0.692 ± 0.00682 | 0.148 ± 0.0107 | 0.344 ± 0.0197 | 0.692 ± 0.0144 | 0.632 ± 0.0814 | 0.00616 ± 0.000494 |
| explicit-entropy | 0.437 ± 0.00446 | 1.89e+03 ± 31 | 496 ± 5.75 | 8.51 ± 0.0798 | 1.28 ± 0.0336 | 0.876 ± 0.014 | 0.414 ± 0.024 | 0.51 ± 0.0457 | 0.689 ± 0.014 | 0.628 ± 0.0817 | 0.0125 ± 0.00132 |
| explicit-support | 0.776 ± 0.0125 | 1.99e+03 ± 28.3 | 444 ± 7.08 | 10.9 ± 0.125 | 1.88 ± 0.0484 | 0.987 ± 0.012 | 0.89 ± 0.0391 | 0.816 ± 0.0507 | 0.688 ± 0.015 | 0.629 ± 0.0758 | 0.036 ± 0.00292 |

### At true quality 0.9

| family | avgMaxProb | supportSize | entropy | l2Norm | colluderMass | ringHitProb | ringMajorityProb | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.354 ± 0.00725 | 893 ± 14.6 | 322 ± 5.28 | 10.2 ± 0.0934 | 0.708 ± 0.0145 | 0.612 ± 0.014 | 0.0979 ± 0.00633 | 0.354 ± 0.00725 | 0.663 ± 0.0161 | 0.633 ± 0.0845 | 0.0233 ± 0.00131 |
| PMQ | 0.412 ± 0.00533 | 1.43e+03 ± 24.2 | 405 ± 5 | 9.32 ± 0.0773 | 0.984 ± 0.0223 | 0.768 ± 0.012 | 0.214 ± 0.0161 | 0.437 ± 0.025 | 0.661 ± 0.0166 | 0.63 ± 0.0851 | 0.0156 ± 0.00134 |
| PME | 0.432 ± 0.00414 | 1.49e+03 ± 25.9 | 408 ± 4.78 | 9.38 ± 0.0721 | 1.07 ± 0.0259 | 0.801 ± 0.00924 | 0.265 ± 0.0196 | 0.471 ± 0.0326 | 0.661 ± 0.0165 | 0.63 ± 0.0849 | 0.0176 ± 0.00142 |
| explicit-avgMaxProb | 0.328 ± 0.00447 | 997 ± 8.28 | 347 ± 2.95 | 9.9 ± 0.0664 | 0.881 ± 0.0443 | 0.719 ± 0.022 | 0.161 ± 0.0255 | 0.332 ± 0.0247 | 0.656 ± 0.0172 | 0.628 ± 0.0862 | 0.0255 ± 0.00231 |
| explicit-l2 | 0.441 ± 0.00399 | 1.59e+03 ± 26.9 | 417 ± 4.74 | 9.31 ± 0.0705 | 1.1 ± 0.0225 | 0.823 ± 0.0114 | 0.276 ± 0.0174 | 0.488 ± 0.0261 | 0.66 ± 0.0168 | 0.63 ± 0.0852 | 0.0156 ± 0.00107 |
| explicit-entropy | 0.59 ± 0.00554 | 1.53e+03 ± 20.2 | 411 ± 3.94 | 10 ± 0.052 | 1.58 ± 0.0492 | 0.947 ± 0.0156 | 0.632 ± 0.0353 | 0.733 ± 0.0469 | 0.658 ± 0.0175 | 0.628 ± 0.0831 | 0.0311 ± 0.00252 |
| explicit-support | 0.907 ± 0.00831 | 1.64e+03 ± 15 | 356 ± 3.63 | 12.3 ± 0.0636 | 1.93 ± 0.0406 | 0.993 ± 0.00854 | 0.936 ± 0.0333 | 0.905 ± 0.0558 | 0.66 ± 0.0176 | 0.625 ± 0.0785 | 0.0718 ± 0.00383 |

### At true quality 0.95

| family | avgMaxProb | supportSize | entropy | l2Norm | colluderMass | ringHitProb | ringMajorityProb | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.555 ± 0.00635 | 545 ± 6.35 | 178 ± 3.47 | 12.9 ± 0.0743 | 1.11 ± 0.0127 | 0.86 ± 0.0086 | 0.252 ± 0.0118 | 0.544 ± 0.0249 | 0.625 ± 0.0188 | 0.63 ± 0.0905 | 0.119 ± 0.000557 |
| PMQ | 0.661 ± 0.0123 | 919 ± 12.7 | 265 ± 3.69 | 11.9 ± 0.0876 | 1.5 ± 0.0496 | 0.936 ± 0.0127 | 0.562 ± 0.0376 | 0.731 ± 0.0375 | 0.626 ± 0.0191 | 0.628 ± 0.0851 | 0.0889 ± 0.00649 |
| PME | 0.645 ± 0.00675 | 949 ± 29.5 | 278 ± 5.71 | 11.6 ± 0.0724 | 1.48 ± 0.0801 | 0.931 ± 0.0257 | 0.547 ± 0.0569 | 0.756 ± 0.0373 | 0.623 ± 0.0182 | 0.63 ± 0.159 | 0.0625 ± 0.00266 |
| explicit-avgMaxProb | 0.529 ± 0.00998 | 634 ± 10.4 | 209 ± 5.35 | 12.5 ± 0.11 | 1.48 ± 0.0544 | 0.932 ± 0.0166 | 0.549 ± 0.0482 | 0.604 ± 0.0671 | 0.622 ± 0.0203 | 0.63 ± 0.0822 | 0.136 ± 0.0117 |
| explicit-l2 | 0.673 ± 0.00956 | 994 ± 14.1 | 278 ± 2.96 | 11.7 ± 0.0646 | 1.59 ± 0.0542 | 0.959 ± 0.0138 | 0.631 ± 0.0397 | 0.795 ± 0.042 | 0.625 ± 0.0193 | 0.627 ± 0.0844 | 0.0687 ± 0.00431 |
| explicit-entropy | 0.83 ± 0.0101 | 1.09e+03 ± 11.8 | 284 ± 3.95 | 12.4 ± 0.0932 | 1.84 ± 0.0658 | 0.985 ± 0.0103 | 0.853 ± 0.0563 | 0.892 ± 0.0506 | 0.626 ± 0.0198 | 0.626 ± 0.0826 | 0.0973 ± 0.00778 |
| explicit-support | 0.989 ± 0.00411 | 1.18e+03 ± 16.5 | 241 ± 4.19 | 14 ± 0.0602 | 1.95 ± 0.0362 | 0.996 ± 0.00654 | 0.952 ± 0.0312 | 0.932 ± 0.0504 | 0.627 ± 0.0194 | 0.622 ± 0.0825 | 0.168 ± 0.00743 |

### Summary: best family per desideratum at matched quality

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

