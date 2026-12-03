# RQ3(a) frontier report: frontier-adversarial

10 adversarial instances. trueQuality is relative to the best achievable true quality (on empirical data, the observed scores are the true ones).

## adversarial

10 instances. Every value is interpolated at the given true quality; mean ± 95% CI over instances. Directions: avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), colluderMass (lower = better), ringHitProb (lower = better), ringMajorityProb (lower = better), manipulationGain (lower = better), regionDiversity (higher = better), seniorCoverage (higher = better), reviewerSetCollision (lower = better), groupMass (lower = better), groupHitProb (lower = better), groupMajorityProb (lower = better).

### At true quality 0.85

| family | avgMaxProb | supportSize | entropy | l2Norm | colluderMass | ringHitProb | ringMajorityProb | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| PMQ | 0.314 ± 0.00408 | 1.87e+03 ± 44.6 | 486 ± 6.93 | 8.13 ± 0.0912 | 0.736 ± 0.0154 | 0.625 ± 0.011 | 0.108 ± 0.00812 | 0.3 ± 0.0142 | 0.776 ± 0.0163 | 0.889 ± 0.0318 | 0.00667 ± 0.000468 | 0.87 ± 0.0151 | 0.682 ± 0.0204 | 0.172 ± 0.0086 |
| PME | 0.329 ± 0.00412 | 2e+03 ± 47.4 | 495 ± 6.84 | 8.12 ± 0.0901 | 0.814 ± 0.0206 | 0.677 ± 0.00819 | 0.141 ± 0.0121 | 0.316 ± 0.0143 | 0.775 ± 0.0168 | 0.888 ± 0.0316 | 0.0071 ± 0.000504 | 0.889 ± 0.021 | 0.702 ± 0.0267 | 0.182 ± 0.0184 |
| explicit-avgMaxProb | 0.255 ± 0.00458 | 1.29e+03 ± 15.9 | 423 ± 4.44 | 8.72 ± 0.0779 | 0.657 ± 0.0303 | 0.576 ± 0.0204 | 0.0834 ± 0.0106 | 0.271 ± 0.021 | 0.771 ± 0.0166 | 0.889 ± 0.0312 | 0.0116 ± 0.000839 | 0.828 ± 0.0314 | 0.66 ± 0.0289 | 0.158 ± 0.0156 |
| explicit-l2 | 0.347 ± 0.00399 | 2.19e+03 ± 52.7 | 504 ± 6.89 | 8.11 ± 0.0886 | 0.856 ± 0.0167 | 0.704 ± 0.00735 | 0.158 ± 0.0102 | 0.347 ± 0.0132 | 0.773 ± 0.0173 | 0.889 ± 0.0322 | 0.00686 ± 0.000485 | 0.982 ± 0.0199 | 0.745 ± 0.0242 | 0.232 ± 0.0102 |
| explicit-entropy | 0.452 ± 0.00337 | 1.86e+03 ± 31.3 | 487 ± 5.77 | 8.66 ± 0.0788 | 1.29 ± 0.039 | 0.88 ± 0.018 | 0.419 ± 0.0239 | 0.481 ± 0.0447 | 0.77 ± 0.0185 | 0.887 ± 0.0329 | 0.0137 ± 0.00144 | 1.14 ± 0.0664 | 0.803 ± 0.029 | 0.312 ± 0.04 |
| explicit-support | 0.787 ± 0.011 | 1.95e+03 ± 28.3 | 436 ± 7.42 | 11 ± 0.139 | 1.87 ± 0.0529 | 0.988 ± 0.0112 | 0.883 ± 0.0444 | 0.757 ± 0.0564 | 0.77 ± 0.0176 | 0.884 ± 0.0333 | 0.0389 ± 0.00303 | 1.5 ± 0.144 | 0.881 ± 0.0417 | 0.534 ± 0.096 |

### At true quality 0.9

| family | avgMaxProb | supportSize | entropy | l2Norm | colluderMass | ringHitProb | ringMajorityProb | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.364 ± 0.00634 | 873 ± 12.6 | 315 ± 4.58 | 10.3 ± 0.0812 | 0.728 ± 0.0127 | 0.626 ± 0.00946 | 0.102 ± 0.00508 | 0.357 ± 0.016 | 0.734 ± 0.0211 | 0.888 ± 0.0302 | 0.025 ± 0.00106 | 1.09 ± 0.024 | 0.801 ± 0.0192 | 0.265 ± 0.0173 |
| PMQ | 0.423 ± 0.00512 | 1.39e+03 ± 25.5 | 395 ± 4.83 | 9.46 ± 0.0715 | 0.992 ± 0.024 | 0.777 ± 0.0107 | 0.219 ± 0.0161 | 0.422 ± 0.0138 | 0.734 ± 0.021 | 0.887 ± 0.0316 | 0.0172 ± 0.00136 | 1.15 ± 0.036 | 0.814 ± 0.0176 | 0.305 ± 0.0225 |
| PME | 0.444 ± 0.00354 | 1.46e+03 ± 27.5 | 399 ± 4.61 | 9.52 ± 0.0672 | 1.07 ± 0.0274 | 0.806 ± 0.0111 | 0.268 ± 0.0206 | 0.447 ± 0.0174 | 0.733 ± 0.0219 | 0.887 ± 0.0317 | 0.0191 ± 0.00143 | 1.18 ± 0.0472 | 0.826 ± 0.0215 | 0.332 ± 0.0293 |
| explicit-avgMaxProb | 0.339 ± 0.00413 | 967 ± 9.59 | 338 ± 2.76 | 10.1 ± 0.0597 | 0.896 ± 0.0443 | 0.728 ± 0.021 | 0.166 ± 0.0296 | 0.373 ± 0.0258 | 0.728 ± 0.0215 | 0.889 ± 0.0314 | 0.028 ± 0.00256 | 1.1 ± 0.0674 | 0.807 ± 0.0234 | 0.286 ± 0.0381 |
| explicit-l2 | 0.453 ± 0.00353 | 1.56e+03 ± 33.8 | 409 ± 4.87 | 9.45 ± 0.0681 | 1.11 ± 0.0248 | 0.83 ± 0.00985 | 0.282 ± 0.0189 | 0.471 ± 0.0179 | 0.733 ± 0.0217 | 0.887 ± 0.0315 | 0.017 ± 0.00129 | 1.26 ± 0.0443 | 0.858 ± 0.0259 | 0.361 ± 0.0205 |
| explicit-entropy | 0.603 ± 0.00496 | 1.51e+03 ± 20.9 | 403 ± 3.95 | 10.2 ± 0.0514 | 1.58 ± 0.055 | 0.945 ± 0.0175 | 0.634 ± 0.0394 | 0.648 ± 0.0663 | 0.732 ± 0.0228 | 0.885 ± 0.0342 | 0.0338 ± 0.00304 | 1.49 ± 0.0862 | 0.904 ± 0.0227 | 0.499 ± 0.0491 |
| explicit-support | 0.912 ± 0.00591 | 1.61e+03 ± 16.4 | 350 ± 4.32 | 12.5 ± 0.0812 | 1.92 ± 0.0474 | 0.994 ± 0.00751 | 0.927 ± 0.041 | 0.83 ± 0.0462 | 0.734 ± 0.0232 | 0.883 ± 0.034 | 0.0754 ± 0.00416 | 1.83 ± 0.142 | 0.957 ± 0.0282 | 0.715 ± 0.0998 |

### At true quality 0.95

| family | avgMaxProb | supportSize | entropy | l2Norm | colluderMass | ringHitProb | ringMajorityProb | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.563 ± 0.00762 | 537 ± 7.62 | 174 ± 4.17 | 13 ± 0.089 | 1.13 ± 0.0152 | 0.864 ± 0.0118 | 0.263 ± 0.00747 | 0.552 ± 0.0264 | 0.687 ± 0.0255 | 0.884 ± 0.0344 | 0.119 ± 0.000726 | 1.62 ± 0.0557 | 0.976 ± 0.00815 | 0.583 ± 0.0408 |
| PMQ | 0.666 ± 0.0127 | 902 ± 14.4 | 261 ± 4.1 | 11.9 ± 0.0966 | 1.49 ± 0.0534 | 0.937 ± 0.0126 | 0.554 ± 0.0424 | 0.66 ± 0.0411 | 0.69 ± 0.0284 | 0.886 ± 0.0341 | 0.0903 ± 0.0079 | 1.73 ± 0.113 | 0.947 ± 0.0151 | 0.621 ± 0.0698 |
| PME | 0.653 ± 0.00485 | 935 ± 33.1 | 272 ± 6.08 | 11.7 ± 0.0711 | 1.47 ± 0.0862 | 0.933 ± 0.0208 | 0.547 ± 0.0672 | 0.654 ± 0.0789 | 0.672 ± 0.0236 | 0.889 ± 0.0315 | 0.0659 ± 0.00355 | 1.66 ± 0.279 | 0.953 ± 0.0257 | 0.621 ± 0.181 |
| explicit-avgMaxProb | 0.535 ± 0.00987 | 622 ± 8.67 | 204 ± 4.76 | 12.6 ± 0.107 | 1.46 ± 0.0652 | 0.927 ± 0.0154 | 0.529 ± 0.0509 | 0.59 ± 0.0619 | 0.686 ± 0.0291 | 0.886 ± 0.0356 | 0.135 ± 0.0134 | 1.8 ± 0.206 | 0.957 ± 0.0201 | 0.663 ± 0.12 |
| explicit-l2 | 0.681 ± 0.00957 | 975 ± 18.1 | 273 ± 3.54 | 11.8 ± 0.0714 | 1.58 ± 0.0563 | 0.957 ± 0.0135 | 0.627 ± 0.0397 | 0.707 ± 0.0539 | 0.69 ± 0.0287 | 0.885 ± 0.0354 | 0.072 ± 0.00501 | 1.8 ± 0.129 | 0.96 ± 0.0139 | 0.671 ± 0.0802 |
| explicit-entropy | 0.832 ± 0.0107 | 1.07e+03 ± 14.7 | 280 ± 3.63 | 12.4 ± 0.078 | 1.84 ± 0.0713 | 0.985 ± 0.0109 | 0.847 ± 0.0605 | 0.803 ± 0.0676 | 0.693 ± 0.029 | 0.883 ± 0.0361 | 0.0982 ± 0.00647 | 2 ± 0.146 | 0.973 ± 0.0118 | 0.767 ± 0.0762 |
| explicit-support | 0.99 ± 0.00317 | 1.17e+03 ± 17.4 | 238 ± 4.65 | 14.1 ± 0.07 | 1.94 ± 0.05 | 0.996 ± 0.00722 | 0.942 ± 0.0438 | 0.846 ± 0.0606 | 0.694 ± 0.0292 | 0.881 ± 0.0356 | 0.17 ± 0.00881 | 2.12 ± 0.151 | 0.979 ± 0.0253 | 0.844 ± 0.0936 |

### Summary: best family per desideratum at matched quality

"explicit beats PM" compares the best explicit program with the better of PM-Q and PM-E.

| true quality | desideratum | best family | best explicit | explicit beats PM |
|---|---|---|---|---|
| 0.85 | colluderMass | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | ringHitProb | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | ringMajorityProb | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | manipulationGain | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | regionDiversity | PMQ | explicit-l2 | no |
| 0.85 | seniorCoverage | PMQ | explicit-avgMaxProb | no |
| 0.85 | reviewerSetCollision | PMQ | explicit-l2 | no |
| 0.85 | groupMass | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | groupHitProb | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | groupMajorityProb | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.9 | colluderMass | PLRA | explicit-avgMaxProb | yes |
| 0.9 | ringHitProb | PLRA | explicit-avgMaxProb | yes |
| 0.9 | ringMajorityProb | PLRA | explicit-avgMaxProb | yes |
| 0.9 | manipulationGain | PLRA | explicit-avgMaxProb | yes |
| 0.9 | regionDiversity | PMQ | explicit-support | no |
| 0.9 | seniorCoverage | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.9 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |
| 0.9 | groupMass | PLRA | explicit-avgMaxProb | yes |
| 0.9 | groupHitProb | PLRA | explicit-avgMaxProb | yes |
| 0.9 | groupMajorityProb | PLRA | explicit-avgMaxProb | yes |
| 0.95 | colluderMass | PLRA | explicit-avgMaxProb | yes |
| 0.95 | ringHitProb | PLRA | explicit-avgMaxProb | yes |
| 0.95 | ringMajorityProb | PLRA | explicit-avgMaxProb | yes |
| 0.95 | manipulationGain | PLRA | explicit-avgMaxProb | yes |
| 0.95 | regionDiversity | explicit-support | explicit-support | yes |
| 0.95 | seniorCoverage | PME | explicit-avgMaxProb | no |
| 0.95 | reviewerSetCollision | PME | explicit-l2 | no |
| 0.95 | groupMass | PLRA | explicit-avgMaxProb | no |
| 0.95 | groupHitProb | PMQ | explicit-avgMaxProb | no |
| 0.95 | groupMajorityProb | PLRA | explicit-avgMaxProb | no |

