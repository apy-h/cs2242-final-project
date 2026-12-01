# RQ3(a) frontier report: frontier-benchmark

9 benchmark instances (benchmark text, benchmark bids, benchmark mixed). trueQuality is relative to the best achievable true quality (on empirical data, the observed scores are the true ones).

## benchmark text

3 instances. Every value is interpolated at the given true quality; mean ± 95% CI over instances. Directions: avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), manipulationGain (lower = better), regionDiversity (higher = better), seniorCoverage (higher = better), reviewerSetCollision (lower = better), groupMass (lower = better), groupHitProb (lower = better), groupMajorityProb (lower = better).

### At true quality 0.85

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | – | – | – | – | – | – | – | – | – | – | – |
| PMQ | 0.243 ± 0.0122 | 5.27e+03 ± 90.5 | 1.16e+03 ± 9.31 | 9.86 ± 0.0851 | 0.32 ± 0.0413 | 0.833 ± 0.039 | 0.891 ± 0.098 | 0.0028 ± 0.000365 | 0.907 ± 0.0576 | 0.698 ± 0.103 | 0.186 ± 0.0517 |
| PME | 0.253 ± 0.0169 | 5.53e+03 ± 52.5 | 1.18e+03 ± 4.57 | 9.86 ± 0.0436 | 0.361 ± 0.0652 | 0.834 ± 0.0362 | 0.89 ± 0.0983 | 0.00299 ± 7.77e-05 | 0.992 ± 0.094 | 0.751 ± 0.114 | 0.241 ± 0.0557 |
| explicit-avgMaxProb | 0.188 ± 0.00434 | 3.47e+03 ± 196 | 1.03e+03 ± 22.7 | 10.6 ± 0.125 | 0.219 ± 0.0747 | 0.833 ± 0.0373 | 0.89 ± 0.0877 | 0.00464 ± 0.000583 | 0.867 ± 0.267 | 0.69 ± 0.0901 | 0.195 ± 0.188 |
| explicit-l2 | 0.263 ± 0.015 | 5.87e+03 ± 57.5 | 1.19e+03 ± 8.83 | 9.85 ± 0.0925 | 0.425 ± 0.063 | 0.833 ± 0.0385 | 0.89 ± 0.0982 | 0.00292 ± 0.000577 | 1.16 ± 0.121 | 0.809 ± 0.0853 | 0.31 ± 0.0185 |
| explicit-entropy | 0.33 ± 0.0341 | 4.43e+03 ± 39.6 | 1.12e+03 ± 7 | 10.4 ± 0.143 | 0.899 ± 0.181 | 0.831 ± 0.038 | 0.888 ± 0.101 | 0.00491 ± 0.0012 | 1.94 ± 0.466 | 0.952 ± 0.0779 | 0.711 ± 0.247 |
| explicit-support | 0.615 ± 0.026 | 4.57e+03 ± 28.1 | 1.04e+03 ± 8.12 | 13.4 ± 0.184 | 0.994 ± 0.027 | 0.828 ± 0.0382 | 0.893 ± 0.109 | 0.0194 ± 0.00929 | 2.49 ± 0.37 | 0.999 ± 0.00276 | 0.97 ± 0.0444 |

### At true quality 0.9

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | – | – | – | – | – | – | – | – | – | – | – |
| PMQ | 0.367 ± 0.0281 | 3.6e+03 ± 57.1 | 927 ± 21.8 | 12.1 ± 0.283 | 0.556 ± 0.107 | 0.815 ± 0.0454 | 0.886 ± 0.105 | 0.00999 ± 0.00133 | 1.48 ± 0.278 | 0.892 ± 0.0661 | 0.477 ± 0.123 |
| PME | 0.369 ± 0.0337 | 3.72e+03 ± 95.9 | 940 ± 23.9 | 12 ± 0.329 | 0.594 ± 0.128 | 0.814 ± 0.0449 | 0.886 ± 0.103 | 0.00925 ± 0.00177 | 1.54 ± 0.331 | 0.921 ± 0.0937 | 0.531 ± 0.178 |
| explicit-avgMaxProb | 0.275 ± 0.0189 | 2.36e+03 ± 177 | 798 ± 44.4 | 12.8 ± 0.439 | 0.369 ± 0.162 | 0.815 ± 0.0505 | 0.884 ± 0.11 | 0.014 ± 0.00193 | 1.92 ± 1.13 | 0.944 ± 0.149 | 0.652 ± 0.343 |
| explicit-l2 | 0.382 ± 0.028 | 3.91e+03 ± 86.2 | 949 ± 20.1 | 12 ± 0.267 | 0.703 ± 0.135 | 0.814 ± 0.0447 | 0.886 ± 0.104 | 0.00959 ± 0.000786 | 1.78 ± 0.374 | 0.945 ± 0.0686 | 0.647 ± 0.202 |
| explicit-entropy | 0.507 ± 0.0445 | 3.52e+03 ± 77.4 | 929 ± 18.6 | 12.8 ± 0.3 | 0.986 ± 0.0528 | 0.812 ± 0.0429 | 0.885 ± 0.104 | 0.0157 ± 0.00101 | 2.52 ± 0.52 | 0.988 ± 0.0392 | 0.907 ± 0.185 |
| explicit-support | 0.82 ± 0.0438 | 3.74e+03 ± 119 | 831 ± 27.1 | 16.1 ± 0.239 | 1 ± 0 | 0.812 ± 0.0398 | 0.89 ± 0.116 | 0.0456 ± 0.00686 | 2.74 ± 0.244 | 1 ± 0 | 1 ± 0 |

### At true quality 0.95

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.53 ± 0.0327 | 1.14e+03 ± 65.4 | 383 ± 35.7 | 17.8 ± 0.54 | 0.53 ± 0.0327 | 0.796 ± 0.0459 | 0.882 ± 0.118 | 0.122 ± 0.00385 | 1.57 ± 0.133 | 0.975 ± 0.054 | 0.551 ± 0.15 |
| PMQ | 0.65 ± 0.0356 | 2.08e+03 ± 158 | 581 ± 44.1 | 16.2 ± 0.543 | 0.905 ± 0.0995 | 0.794 ± 0.0409 | 0.881 ± 0.118 | 0.0657 ± 0.00878 | 2.45 ± 0.419 | 0.986 ± 0.0336 | 0.867 ± 0.171 |
| PME | – | – | – | – | – | – | – | – | – | – | – |
| explicit-avgMaxProb | 0.51 ± 0.0251 | 1.34e+03 ± 72.6 | 444 ± 30.2 | 17.4 ± 0.433 | 0.86 ± 0.132 | 0.795 ± 0.0395 | 0.882 ± 0.124 | 0.117 ± 0.0194 | 2.74 ± 0.509 | 0.988 ± 0.0272 | 0.921 ± 0.171 |
| explicit-l2 | 0.657 ± 0.0367 | 2.19e+03 ± 189 | 596 ± 47.7 | 16.1 ± 0.58 | 0.979 ± 0.0663 | 0.793 ± 0.0421 | 0.88 ± 0.119 | 0.0622 ± 0.0117 | 2.65 ± 0.378 | 0.994 ± 0.0238 | 0.93 ± 0.14 |
| explicit-entropy | 0.795 ± 0.0255 | 2.38e+03 ± 183 | 625 ± 42.5 | 16.8 ± 0.471 | 1 ± 0.00183 | 0.793 ± 0.0416 | 0.881 ± 0.121 | 0.0704 ± 0.0109 | 2.77 ± 0.289 | 0.998 ± 0.00721 | 0.97 ± 0.109 |
| explicit-support | 0.976 ± 0.0148 | 2.55e+03 ± 306 | 531 ± 73.6 | 19.3 ± 0.65 | 1 ± 0 | 0.794 ± 0.0373 | 0.882 ± 0.122 | 0.153 ± 0.0593 | 2.83 ± 0.184 | 1 ± 0 | 1 ± 0 |

### Summary: best family per desideratum at matched quality

"explicit beats PM" compares the best explicit program with the better of PM-Q and PM-E.

| true quality | desideratum | best family | best explicit | explicit beats PM |
|---|---|---|---|---|
| 0.85 | manipulationGain | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | regionDiversity | PME | explicit-l2 | no |
| 0.85 | seniorCoverage | explicit-support | explicit-support | yes |
| 0.85 | reviewerSetCollision | PMQ | explicit-l2 | no |
| 0.85 | groupMass | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | groupHitProb | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | groupMajorityProb | PMQ | explicit-avgMaxProb | no |
| 0.9 | manipulationGain | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.9 | regionDiversity | PMQ | explicit-avgMaxProb | no |
| 0.9 | seniorCoverage | explicit-support | explicit-support | yes |
| 0.9 | reviewerSetCollision | PME | explicit-l2 | no |
| 0.9 | groupMass | PMQ | explicit-l2 | no |
| 0.9 | groupHitProb | PMQ | explicit-avgMaxProb | no |
| 0.9 | groupMajorityProb | PMQ | explicit-l2 | no |
| 0.95 | manipulationGain | PLRA | explicit-avgMaxProb | yes |
| 0.95 | regionDiversity | PLRA | explicit-avgMaxProb | yes |
| 0.95 | seniorCoverage | PLRA | explicit-avgMaxProb | yes |
| 0.95 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |
| 0.95 | groupMass | PLRA | explicit-l2 | no |
| 0.95 | groupHitProb | PLRA | explicit-avgMaxProb | no |
| 0.95 | groupMajorityProb | PLRA | explicit-avgMaxProb | no |


## benchmark bids

3 instances. Every value is interpolated at the given true quality; mean ± 95% CI over instances. Directions: avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), manipulationGain (lower = better), regionDiversity (higher = better), seniorCoverage (higher = better), reviewerSetCollision (lower = better), groupMass (lower = better), groupHitProb (lower = better), groupMajorityProb (lower = better).

### At true quality 0.85

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.388 ± 0.0375 | 1.65e+03 ± 150 | 595 ± 54.4 | 15 ± 0.681 | 0.378 ± 0.0779 | 0.781 ± 0.0546 | 0.892 ± 0.097 | 0.0288 ± 0.00672 | 1.16 ± 0.113 | 0.825 ± 0.074 | 0.323 ± 0.0858 |
| PMQ | 0.384 ± 0.0393 | 4.91e+03 ± 899 | 766 ± 70.6 | 13.8 ± 0.746 | 0.376 ± 0.00976 | 0.782 ± 0.0577 | 0.888 ± 0.106 | 0.0191 ± 0.006 | 0.933 ± 0.112 | 0.723 ± 0.077 | 0.216 ± 0.0454 |
| PME | – | – | – | – | – | – | – | – | – | – | – |
| explicit-avgMaxProb | 0.39 ± 0.187 | 2.45e+03 ± 820 | 634 ± 275 | 15.3 ± 3.57 | 0.444 ± 0.0426 | 0.782 ± 0.207 | 0.896 ± 0.522 | 0.0434 ± 0.0772 | 1.19 ± 1.6 | 0.834 ± 0.866 | 0.318 ± 1.1 |
| explicit-l2 | 0.519 ± 0.0598 | 7.06e+03 ± 1.53e+03 | 764 ± 82.9 | 15 ± 0.968 | 0.498 ± 0.0675 | 0.778 ± 0.0562 | 0.887 ± 0.103 | 0.0335 ± 0.0135 | 1.16 ± 0.159 | 0.817 ± 0.0888 | 0.304 ± 0.103 |
| explicit-entropy | – | – | – | – | – | – | – | – | – | – | – |
| explicit-support | – | – | – | – | – | – | – | – | – | – | – |

### At true quality 0.9

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.823 ± 0.328 | 835 ± 366 | 165 ± 250 | 21.6 ± 4.33 | 0.643 ± 0.531 | 0.757 ± 0.055 | 0.89 ± 0.101 | 0.43 ± 0.636 | 1.31 ± 0.678 | 0.898 ± 0.143 | 0.386 ± 0.591 |
| PMQ | 0.745 ± 0.188 | 1.29e+03 ± 281 | 319 ± 206 | 19.6 ± 3.23 | 0.716 ± 0.114 | 0.765 ± 0.25 | 0.907 ± 0.381 | 0.241 ± 0.195 | 1.28 ± 0.407 | 0.862 ± 0.15 | 0.366 ± 0.223 |
| PME | 0.748 ± 0.23 | 1.33e+03 ± 94.2 | 339 ± 264 | 19.4 ± 4.16 | 0.687 ± 0.176 | 0.766 ± 0.255 | 0.906 ± 0.375 | 0.196 ± 0.222 | 1.29 ± 0.429 | 0.874 ± 0.186 | 0.395 ± 0.282 |
| explicit-avgMaxProb | 0.703 ± 0.193 | 967 ± 221 | 248 ± 160 | 20.4 ± 2.69 | 0.808 ± 0.453 | 0.766 ± 0.266 | 0.909 ± 0.299 | 0.342 ± 0.295 | 1.27 ± 0.527 | 0.853 ± 0.056 | 0.385 ± 0.502 |
| explicit-l2 | 0.777 ± 0.14 | 1.76e+03 ± 2.18e+03 | 323 ± 190 | 19.8 ± 2.65 | 0.736 ± 0.254 | 0.766 ± 0.245 | 0.909 ± 0.37 | 0.232 ± 0.161 | 1.28 ± 0.54 | 0.864 ± 0.0616 | 0.359 ± 0.535 |
| explicit-entropy | 0.825 ± 0.0533 | 1.19e+03 ± 468 | 291 ± 158 | 20.3 ± 1.85 | 0.742 ± 0.486 | 0.765 ± 0.255 | 0.907 ± 0.401 | 0.296 ± 0.135 | 1.3 ± 1.01 | 0.874 ± 0.0216 | 0.407 ± 0.806 |
| explicit-support | 0.935 ± 0.277 | 1.17e+03 ± 826 | 237 ± 59.5 | 21.4 ± 1.66 | 0.764 ± 0.576 | 0.77 ± 0.292 | 0.908 ± 0.434 | 0.422 ± 0.19 | 1.28 ± 1.08 | 0.846 ± 0.377 | 0.393 ± 0.54 |

### At true quality 0.95

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | – | – | – | – | – | – | – | – | – | – | – |
| PMQ | – | – | – | – | – | – | – | – | – | – | – |
| PME | – | – | – | – | – | – | – | – | – | – | – |
| explicit-avgMaxProb | – | – | – | – | – | – | – | – | – | – | – |
| explicit-l2 | – | – | – | – | – | – | – | – | – | – | – |
| explicit-entropy | – | – | – | – | – | – | – | – | – | – | – |
| explicit-support | – | – | – | – | – | – | – | – | – | – | – |

### Summary: best family per desideratum at matched quality

"explicit beats PM" compares the best explicit program with the better of PM-Q and PM-E.

| true quality | desideratum | best family | best explicit | explicit beats PM |
|---|---|---|---|---|
| 0.85 | manipulationGain | PMQ | explicit-avgMaxProb | no |
| 0.85 | regionDiversity | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | seniorCoverage | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | reviewerSetCollision | PMQ | explicit-l2 | no |
| 0.85 | groupMass | PMQ | explicit-l2 | no |
| 0.85 | groupHitProb | PMQ | explicit-l2 | no |
| 0.85 | groupMajorityProb | PMQ | explicit-l2 | no |
| 0.9 | manipulationGain | PLRA | explicit-l2 | no |
| 0.9 | regionDiversity | explicit-support | explicit-support | yes |
| 0.9 | seniorCoverage | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.9 | reviewerSetCollision | PME | explicit-l2 | no |
| 0.9 | groupMass | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.9 | groupHitProb | explicit-support | explicit-support | yes |
| 0.9 | groupMajorityProb | explicit-l2 | explicit-l2 | yes |


## benchmark mixed

3 instances. Every value is interpolated at the given true quality; mean ± 95% CI over instances. Directions: avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), manipulationGain (lower = better), regionDiversity (higher = better), seniorCoverage (higher = better), reviewerSetCollision (lower = better), groupMass (lower = better), groupHitProb (lower = better), groupMajorityProb (lower = better).

### At true quality 0.85

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | – | – | – | – | – | – | – | – | – | – | – |
| PMQ | 0.29 ± 0.0234 | 4.69e+03 ± 177 | 1.05e+03 ± 30 | 11 ± 0.316 | 0.299 ± 0.0474 | 0.811 ± 0.0444 | 0.889 ± 0.101 | 0.00518 ± 0.000709 | 0.855 ± 0.0824 | 0.668 ± 0.0561 | 0.179 ± 0.0458 |
| PME | 0.32 ± 0.0291 | 5.47e+03 ± 268 | 1.07e+03 ± 36 | 11.1 ± 0.385 | 0.337 ± 0.0687 | 0.809 ± 0.0435 | 0.888 ± 0.103 | 0.00579 ± 0.0012 | 0.927 ± 0.114 | 0.691 ± 0.0678 | 0.211 ± 0.062 |
| explicit-avgMaxProb | – | – | – | – | – | – | – | – | – | – | – |
| explicit-l2 | 0.363 ± 0.0302 | 6.68e+03 ± 539 | 1.08e+03 ± 32 | 11.4 ± 0.33 | 0.416 ± 0.071 | 0.807 ± 0.0461 | 0.889 ± 0.104 | 0.0064 ± 0.000836 | 1.16 ± 0.117 | 0.815 ± 0.0347 | 0.321 ± 0.0832 |
| explicit-entropy | – | – | – | – | – | – | – | – | – | – | – |
| explicit-support | 0.669 ± 0.0246 | 4.16e+03 ± 14.6 | 929 ± 6.42 | 14.6 ± 0.161 | 0.997 ± 0.0149 | 0.806 ± 0.0501 | 0.891 ± 0.099 | 0.0451 ± 0.00642 | 1.98 ± 0.407 | 0.974 ± 0.0949 | 0.823 ± 0.238 |

### At true quality 0.9

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.46 ± 0.0896 | 1.36e+03 ± 359 | 481 ± 145 | 16.5 ± 1.87 | 0.46 ± 0.0896 | 0.782 ± 0.0439 | 0.886 ± 0.107 | 0.087 ± 0.0852 | 1.38 ± 0.269 | 0.904 ± 0.134 | 0.424 ± 0.183 |
| PMQ | 0.53 ± 0.108 | 2.08e+03 ± 319 | 614 ± 111 | 15.4 ± 1.53 | 0.534 ± 0.14 | 0.783 ± 0.0503 | 0.888 ± 0.104 | 0.0412 ± 0.0407 | 1.47 ± 0.316 | 0.908 ± 0.0639 | 0.476 ± 0.182 |
| PME | 0.555 ± 0.0934 | 2.29e+03 ± 399 | 631 ± 103 | 15.5 ± 1.33 | 0.564 ± 0.145 | 0.784 ± 0.0512 | 0.887 ± 0.107 | 0.0441 ± 0.023 | 1.5 ± 0.289 | 0.901 ± 0.0852 | 0.515 ± 0.162 |
| explicit-avgMaxProb | 0.463 ± 0.114 | 1.42e+03 ± 260 | 490 ± 129 | 16.6 ± 1.94 | 0.502 ± 0.0928 | 0.78 ± 0.0503 | 0.886 ± 0.107 | 0.071 ± 0.0633 | 1.6 ± 0.336 | 0.914 ± 0.0385 | 0.559 ± 0.251 |
| explicit-l2 | 0.571 ± 0.0821 | 2.71e+03 ± 483 | 655 ± 92.4 | 15.5 ± 1.17 | 0.633 ± 0.127 | 0.782 ± 0.0522 | 0.888 ± 0.105 | 0.0404 ± 0.0237 | 1.68 ± 0.296 | 0.945 ± 0.0533 | 0.611 ± 0.164 |
| explicit-entropy | 0.688 ± 0.0876 | 2.56e+03 ± 186 | 671 ± 60.9 | 16 ± 0.979 | 0.837 ± 0.103 | 0.784 ± 0.0536 | 0.889 ± 0.103 | 0.0555 ± 0.0202 | 1.9 ± 0.274 | 0.963 ± 0.0539 | 0.722 ± 0.126 |
| explicit-support | 0.91 ± 0.0262 | 3.09e+03 ± 85.4 | 660 ± 24.4 | 18 ± 0.336 | 1 ± 0.00186 | 0.785 ± 0.0611 | 0.892 ± 0.103 | 0.0845 ± 0.0163 | 2.21 ± 0.183 | 0.994 ± 0.0215 | 0.928 ± 0.0885 |

### At true quality 0.95

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | – | – | – | – | – | – | – | – | – | – | – |
| PMQ | – | – | – | – | – | – | – | – | – | – | – |
| PME | – | – | – | – | – | – | – | – | – | – | – |
| explicit-avgMaxProb | – | – | – | – | – | – | – | – | – | – | – |
| explicit-l2 | – | – | – | – | – | – | – | – | – | – | – |
| explicit-entropy | – | – | – | – | – | – | – | – | – | – | – |
| explicit-support | – | – | – | – | – | – | – | – | – | – | – |

### Summary: best family per desideratum at matched quality

"explicit beats PM" compares the best explicit program with the better of PM-Q and PM-E.

| true quality | desideratum | best family | best explicit | explicit beats PM |
|---|---|---|---|---|
| 0.85 | manipulationGain | PMQ | explicit-l2 | no |
| 0.85 | regionDiversity | PMQ | explicit-l2 | no |
| 0.85 | seniorCoverage | explicit-support | explicit-support | yes |
| 0.85 | reviewerSetCollision | PMQ | explicit-l2 | no |
| 0.85 | groupMass | PMQ | explicit-l2 | no |
| 0.85 | groupHitProb | PMQ | explicit-l2 | no |
| 0.85 | groupMajorityProb | PMQ | explicit-l2 | no |
| 0.9 | manipulationGain | PLRA | explicit-avgMaxProb | yes |
| 0.9 | regionDiversity | explicit-support | explicit-support | yes |
| 0.9 | seniorCoverage | explicit-support | explicit-support | yes |
| 0.9 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |
| 0.9 | groupMass | PLRA | explicit-avgMaxProb | no |
| 0.9 | groupHitProb | PME | explicit-avgMaxProb | no |
| 0.9 | groupMajorityProb | PLRA | explicit-avgMaxProb | no |

