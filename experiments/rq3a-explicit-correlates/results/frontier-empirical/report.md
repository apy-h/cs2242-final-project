# RQ3(a) frontier report: frontier-empirical

3 empirical instances (preflib1, preflib2, preflib3). trueQuality is relative to the best achievable true quality (on empirical data, the observed scores are the true ones).

## preflib1

1 instances. Every value is interpolated at the given true quality; mean ± 95% CI over instances. Directions: avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), manipulationGain (lower = better), reviewerSetCollision (lower = better), groupMass (lower = better), groupHitProb (lower = better), groupMajorityProb (lower = better).

### At true quality 0.85

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.541 | 302 | 100 | 9.35 | 0.541 | 0.12 | 1.51 | 0.939 | 0.54 |
| PMQ | 0.526 | 1.14e+03 | 233 | 7.29 | 0.513 | 0.0308 | 1.62 | 0.912 | 0.565 |
| PME | 0.547 | 1.23e+03 | 243 | 7.22 | 0.527 | 0.0255 | 1.65 | 0.915 | 0.599 |
| explicit-avgMaxProb | 0.416 | 690 | 187 | 8.18 | 0.458 | 0.136 | 2.08 | 0.976 | 0.783 |
| explicit-l2 | 0.549 | 1.26e+03 | 250 | 7.15 | 0.543 | 0.0229 | 1.65 | 0.925 | 0.584 |
| explicit-entropy | – | – | – | – | – | – | – | – | – |
| explicit-support | – | – | – | – | – | – | – | – | – |

### At true quality 0.9

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.661 | 272 | 76.7 | 10.2 | 0.661 | 0.149 | 1.79 | 0.985 | 0.705 |
| PMQ | 0.606 | 1.01e+03 | 202 | 8.02 | 0.59 | 0.0479 | 1.87 | 0.954 | 0.694 |
| PME | 0.636 | 1.07e+03 | 211 | 8 | 0.606 | 0.056 | 1.83 | 0.945 | 0.698 |
| explicit-avgMaxProb | 0.505 | 597 | 157 | 9.01 | 0.586 | 0.26 | 2.09 | 0.985 | 0.8 |
| explicit-l2 | 0.64 | 1.12e+03 | 219 | 7.93 | 0.623 | 0.0512 | 1.84 | 0.945 | 0.683 |
| explicit-entropy | – | – | – | – | – | – | – | – | – |
| explicit-support | – | – | – | – | – | – | – | – | – |

### At true quality 0.95

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.821 | 230 | 48.3 | 11.1 | 0.757 | 0.327 | 1.95 | 0.999 | 0.796 |
| PMQ | 0.719 | 855 | 169 | 8.95 | 0.688 | 0.134 | 1.98 | 0.964 | 0.737 |
| PME | 0.731 | 867 | 176 | 8.84 | 0.687 | 0.1 | 1.99 | 0.973 | 0.777 |
| explicit-avgMaxProb | 0.627 | 484 | 119 | 10 | 0.586 | 0.416 | 2.12 | 0.988 | 0.8 |
| explicit-l2 | 0.736 | 970 | 186 | 8.74 | 0.7 | 0.087 | 2.02 | 0.957 | 0.772 |
| explicit-entropy | 0.77 | 759 | 178 | 8.97 | 0.7 | 0.124 | 2.03 | 0.958 | 0.767 |
| explicit-support | 0.891 | 773 | 163 | 9.72 | 0.881 | 0.217 | 2.1 | 0.978 | 0.841 |

### Summary: best family per desideratum at matched quality

"explicit beats PM" compares the best explicit program with the better of PM-Q and PM-E.

| true quality | desideratum | best family | best explicit | explicit beats PM |
|---|---|---|---|---|
| 0.85 | manipulationGain | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |
| 0.85 | groupMass | PLRA | explicit-l2 | no |
| 0.85 | groupHitProb | PMQ | explicit-l2 | no |
| 0.85 | groupMajorityProb | PLRA | explicit-l2 | no |
| 0.9 | manipulationGain | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.9 | reviewerSetCollision | PMQ | explicit-l2 | no |
| 0.9 | groupMass | PLRA | explicit-l2 | no |
| 0.9 | groupHitProb | explicit-l2 | explicit-l2 | yes |
| 0.9 | groupMajorityProb | explicit-l2 | explicit-l2 | yes |
| 0.95 | manipulationGain | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.95 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |
| 0.95 | groupMass | PLRA | explicit-l2 | no |
| 0.95 | groupHitProb | explicit-l2 | explicit-l2 | yes |
| 0.95 | groupMajorityProb | PMQ | explicit-entropy | no |


## preflib2

1 instances. Every value is interpolated at the given true quality; mean ± 95% CI over instances. Directions: avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), manipulationGain (lower = better), reviewerSetCollision (lower = better), groupMass (lower = better), groupHitProb (lower = better), groupMajorityProb (lower = better).

### At true quality 0.85

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.516 | 305 | 104 | 8.95 | 0.497 | 0.122 | 1.43 | 0.916 | 0.459 |
| PMQ | 0.536 | 716 | 173 | 7.86 | 0.443 | 0.0434 | 1.37 | 0.911 | 0.403 |
| PME | 0.553 | 788 | 181 | 7.79 | 0.447 | 0.0402 | 1.35 | 0.908 | 0.419 |
| explicit-avgMaxProb | 0.459 | 451 | 141 | 8.45 | 0.402 | 0.0841 | 1.58 | 0.975 | 0.563 |
| explicit-l2 | 0.557 | 862 | 189 | 7.72 | 0.452 | 0.0368 | 1.42 | 0.929 | 0.451 |
| explicit-entropy | 0.629 | 715 | 184 | 7.95 | 0.495 | 0.047 | 1.43 | 0.913 | 0.44 |
| explicit-support | – | – | – | – | – | – | – | – | – |

### At true quality 0.9

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.609 | 271 | 83.1 | 9.62 | 0.474 | 0.116 | 1.54 | 0.966 | 0.486 |
| PMQ | 0.616 | 580 | 143 | 8.57 | 0.501 | 0.0667 | 1.46 | 0.938 | 0.447 |
| PME | 0.639 | 642 | 148 | 8.56 | 0.501 | 0.0803 | 1.43 | 0.926 | 0.462 |
| explicit-avgMaxProb | 0.542 | 378 | 113 | 9.16 | 0.412 | 0.146 | 1.54 | 0.96 | 0.511 |
| explicit-l2 | 0.646 | 698 | 157 | 8.49 | 0.513 | 0.0689 | 1.49 | 0.947 | 0.493 |
| explicit-entropy | 0.718 | 619 | 156 | 8.71 | 0.528 | 0.0857 | 1.44 | 0.911 | 0.469 |
| explicit-support | – | – | – | – | – | – | – | – | – |

### At true quality 0.95

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.748 | 247 | 61.2 | 10.4 | 0.503 | 0.226 | 1.4 | 0.918 | 0.419 |
| PMQ | 0.736 | 439 | 106 | 9.55 | 0.546 | 0.181 | 1.5 | 0.944 | 0.487 |
| PME | 0.746 | 489 | 112 | 9.46 | 0.557 | 0.154 | 1.52 | 0.946 | 0.488 |
| explicit-avgMaxProb | 0.649 | 303 | 82.6 | 10 | 0.509 | 0.266 | 1.52 | 0.961 | 0.515 |
| explicit-l2 | 0.748 | 538 | 120 | 9.38 | 0.557 | 0.143 | 1.53 | 0.948 | 0.497 |
| explicit-entropy | 0.805 | 511 | 124 | 9.54 | 0.54 | 0.147 | 1.5 | 0.941 | 0.493 |
| explicit-support | 0.979 | 516 | 104 | 10.4 | 0.673 | 0.294 | 1.62 | 0.946 | 0.519 |

### Summary: best family per desideratum at matched quality

"explicit beats PM" compares the best explicit program with the better of PM-Q and PM-E.

| true quality | desideratum | best family | best explicit | explicit beats PM |
|---|---|---|---|---|
| 0.85 | manipulationGain | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |
| 0.85 | groupMass | PME | explicit-l2 | no |
| 0.85 | groupHitProb | PME | explicit-entropy | no |
| 0.85 | groupMajorityProb | PMQ | explicit-entropy | no |
| 0.9 | manipulationGain | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.9 | reviewerSetCollision | PMQ | explicit-l2 | no |
| 0.9 | groupMass | PME | explicit-entropy | no |
| 0.9 | groupHitProb | explicit-entropy | explicit-entropy | yes |
| 0.9 | groupMajorityProb | PMQ | explicit-entropy | no |
| 0.95 | manipulationGain | PLRA | explicit-avgMaxProb | yes |
| 0.95 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |
| 0.95 | groupMass | PLRA | explicit-entropy | yes |
| 0.95 | groupHitProb | PLRA | explicit-entropy | yes |
| 0.95 | groupMajorityProb | PLRA | explicit-entropy | no |


## preflib3

1 instances. Every value is interpolated at the given true quality; mean ± 95% CI over instances. Directions: avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), manipulationGain (lower = better), reviewerSetCollision (lower = better), groupMass (lower = better), groupHitProb (lower = better), groupMajorityProb (lower = better).

### At true quality 0.85

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.495 | 1.07e+03 | 373 | 16.1 | 0.4 | 0.12 | 1.1 | 0.756 | 0.31 |
| PMQ | 0.462 | 1.37e+04 | 952 | 12.8 | 0.462 | 0.0271 | 1.15 | 0.786 | 0.312 |
| PME | 0.473 | 1.4e+04 | 982 | 12.7 | 0.467 | 0.0268 | 1.14 | 0.777 | 0.286 |
| explicit-avgMaxProb | 0.375 | 7.69e+03 | 849 | 14 | 0.53 | 0.09 | 1.28 | 0.835 | 0.388 |
| explicit-l2 | 0.468 | 1.56e+04 | 1.04e+03 | 12.6 | 0.487 | 0.0227 | 1.19 | 0.836 | 0.333 |
| explicit-entropy | – | – | – | – | – | – | – | – | – |
| explicit-support | – | – | – | – | – | – | – | – | – |

### At true quality 0.9

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.606 | 880 | 268 | 17.8 | 0.492 | 0.118 | 1.32 | 0.891 | 0.395 |
| PMQ | 0.539 | 1.07e+04 | 799 | 14.2 | 0.528 | 0.047 | 1.24 | 0.815 | 0.375 |
| PME | 0.549 | 1.11e+04 | 824 | 14.2 | 0.524 | 0.0551 | 1.23 | 0.818 | 0.327 |
| explicit-avgMaxProb | 0.451 | 6.45e+03 | 727 | 15.4 | 0.594 | 0.171 | 1.34 | 0.838 | 0.416 |
| explicit-l2 | 0.55 | 1.26e+04 | 876 | 14.1 | 0.553 | 0.0554 | 1.26 | 0.84 | 0.363 |
| explicit-entropy | 0.593 | 2.52e+03 | 636 | 14.8 | 0.537 | 0.0754 | 1.27 | 0.795 | 0.394 |
| explicit-support | – | – | – | – | – | – | – | – | – |

### At true quality 0.95

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.776 | 796 | 186 | 19.6 | 0.69 | 0.271 | 1.3 | 0.779 | 0.44 |
| PMQ | 0.637 | 8.36e+03 | 636 | 16.1 | 0.59 | 0.149 | 1.31 | 0.828 | 0.407 |
| PME | 0.644 | 8.78e+03 | 665 | 15.9 | 0.603 | 0.12 | 1.31 | 0.832 | 0.386 |
| explicit-avgMaxProb | 0.553 | 4.9e+03 | 569 | 17 | 0.627 | 0.302 | 1.35 | 0.84 | 0.435 |
| explicit-l2 | 0.637 | 9.68e+03 | 709 | 15.7 | 0.616 | 0.114 | 1.32 | 0.844 | 0.399 |
| explicit-entropy | 0.675 | 2.13e+03 | 533 | 16.2 | 0.604 | 0.131 | 1.32 | 0.821 | 0.403 |
| explicit-support | 0.901 | 2.18e+03 | 453 | 18.3 | 0.536 | 0.263 | 1.25 | 0.723 | 0.382 |

### Summary: best family per desideratum at matched quality

"explicit beats PM" compares the best explicit program with the better of PM-Q and PM-E.

| true quality | desideratum | best family | best explicit | explicit beats PM |
|---|---|---|---|---|
| 0.85 | manipulationGain | PLRA | explicit-l2 | no |
| 0.85 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |
| 0.85 | groupMass | PLRA | explicit-l2 | no |
| 0.85 | groupHitProb | PLRA | explicit-avgMaxProb | no |
| 0.85 | groupMajorityProb | PME | explicit-l2 | no |
| 0.9 | manipulationGain | PLRA | explicit-entropy | no |
| 0.9 | reviewerSetCollision | PMQ | explicit-l2 | no |
| 0.9 | groupMass | PME | explicit-l2 | no |
| 0.9 | groupHitProb | explicit-entropy | explicit-entropy | yes |
| 0.9 | groupMajorityProb | PME | explicit-l2 | no |
| 0.95 | manipulationGain | explicit-support | explicit-support | yes |
| 0.95 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |
| 0.95 | groupMass | explicit-support | explicit-support | yes |
| 0.95 | groupHitProb | explicit-support | explicit-support | yes |
| 0.95 | groupMajorityProb | explicit-support | explicit-support | yes |

