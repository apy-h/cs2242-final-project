# RQ3(a) frontier report: frontier-benchmark

9 benchmark instances (benchmark text, benchmark bids, benchmark mixed). trueQuality is relative to the best achievable true quality (on empirical data, the observed scores are the true ones).

## benchmark text

3 instances. Every value is interpolated at the given true quality; mean ± 95% CI over instances. Directions: avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), manipulationGain (lower = better), regionDiversity (higher = better), seniorCoverage (higher = better), reviewerSetCollision (lower = better), groupMass (lower = better), groupHitProb (lower = better), groupMajorityProb (lower = better).

### At true quality 0.85

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | – | – | – | – | – | – | – | – | – | – | – |
| PMQ | 0.243 ± 0.0122 | 5.27e+03 ± 90.5 | 1.16e+03 ± 9.31 | 9.86 ± 0.0851 | 0.32 ± 0.0413 | 0.834 ± 0.0367 | 0.889 ± 0.1 | 0.00279 ± 0.000452 | 0.907 ± 0.0576 | 0.717 ± 0.0801 | 0.183 ± 0.0513 |
| PME | 0.253 ± 0.0169 | 5.53e+03 ± 52.5 | 1.18e+03 ± 4.57 | 9.86 ± 0.0436 | 0.361 ± 0.0652 | 0.834 ± 0.0366 | 0.89 ± 0.102 | 0.00294 ± 0.000166 | 0.992 ± 0.094 | 0.742 ± 0.107 | 0.24 ± 0.0475 |
| explicit-avgMaxProb | 0.188 ± 0.00434 | 3.47e+03 ± 196 | 1.03e+03 ± 22.7 | 10.6 ± 0.125 | 0.219 ± 0.0747 | 0.834 ± 0.0376 | 0.889 ± 0.0904 | 0.0046 ± 0.00058 | 0.867 ± 0.267 | 0.68 ± 0.0858 | 0.177 ± 0.143 |
| explicit-l2 | 0.263 ± 0.015 | 5.87e+03 ± 57.5 | 1.19e+03 ± 8.83 | 9.85 ± 0.0925 | 0.425 ± 0.063 | 0.833 ± 0.0374 | 0.89 ± 0.101 | 0.00297 ± 0.000445 | 1.16 ± 0.121 | 0.8 ± 0.116 | 0.298 ± 0.0646 |
| explicit-entropy | 0.33 ± 0.0341 | 4.43e+03 ± 39.6 | 1.12e+03 ± 7 | 10.4 ± 0.143 | 0.899 ± 0.181 | 0.83 ± 0.0367 | 0.889 ± 0.102 | 0.00494 ± 0.00122 | 1.94 ± 0.466 | 0.953 ± 0.104 | 0.701 ± 0.224 |
| explicit-support | 0.615 ± 0.026 | 4.57e+03 ± 28.1 | 1.04e+03 ± 8.12 | 13.4 ± 0.184 | 0.994 ± 0.027 | 0.829 ± 0.0366 | 0.891 ± 0.108 | 0.0192 ± 0.00881 | 2.49 ± 0.37 | 0.999 ± 0.00414 | 0.971 ± 0.0417 |

### At true quality 0.9

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | – | – | – | – | – | – | – | – | – | – | – |
| PMQ | 0.367 ± 0.0281 | 3.6e+03 ± 57.1 | 927 ± 21.8 | 12.1 ± 0.283 | 0.556 ± 0.107 | 0.815 ± 0.0455 | 0.886 ± 0.103 | 0.01 ± 0.00139 | 1.48 ± 0.278 | 0.887 ± 0.0946 | 0.491 ± 0.113 |
| PME | 0.369 ± 0.0337 | 3.72e+03 ± 95.9 | 940 ± 23.9 | 12 ± 0.329 | 0.594 ± 0.128 | 0.814 ± 0.0434 | 0.887 ± 0.102 | 0.00923 ± 0.00187 | 1.54 ± 0.331 | 0.909 ± 0.115 | 0.514 ± 0.144 |
| explicit-avgMaxProb | 0.275 ± 0.0189 | 2.36e+03 ± 177 | 798 ± 44.4 | 12.8 ± 0.439 | 0.369 ± 0.162 | 0.816 ± 0.0494 | 0.883 ± 0.106 | 0.0141 ± 0.00178 | 1.92 ± 1.13 | 0.946 ± 0.136 | 0.655 ± 0.344 |
| explicit-l2 | 0.382 ± 0.028 | 3.91e+03 ± 86.2 | 949 ± 20.1 | 12 ± 0.267 | 0.703 ± 0.135 | 0.814 ± 0.0445 | 0.886 ± 0.102 | 0.00957 ± 0.00103 | 1.78 ± 0.374 | 0.951 ± 0.0765 | 0.66 ± 0.161 |
| explicit-entropy | 0.507 ± 0.0445 | 3.52e+03 ± 77.4 | 929 ± 18.6 | 12.8 ± 0.3 | 0.986 ± 0.0528 | 0.812 ± 0.0421 | 0.887 ± 0.104 | 0.0158 ± 0.00201 | 2.52 ± 0.52 | 0.991 ± 0.0325 | 0.898 ± 0.204 |
| explicit-support | 0.82 ± 0.0438 | 3.74e+03 ± 119 | 831 ± 27.1 | 16.1 ± 0.239 | 1 ± 0 | 0.812 ± 0.0396 | 0.889 ± 0.116 | 0.0455 ± 0.00586 | 2.74 ± 0.244 | 1 ± 0 | 1 ± 0 |

### At true quality 0.95

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.53 ± 0.0327 | 1.14e+03 ± 65.4 | 383 ± 35.7 | 17.8 ± 0.54 | 0.53 ± 0.0327 | 0.796 ± 0.0474 | 0.882 ± 0.119 | 0.122 ± 0.00325 | 1.57 ± 0.133 | 0.97 ± 0.0637 | 0.556 ± 0.112 |
| PMQ | 0.65 ± 0.0356 | 2.08e+03 ± 158 | 581 ± 44.1 | 16.2 ± 0.543 | 0.905 ± 0.0995 | 0.794 ± 0.0426 | 0.881 ± 0.118 | 0.0659 ± 0.00831 | 2.45 ± 0.419 | 0.989 ± 0.023 | 0.872 ± 0.149 |
| PME | – | – | – | – | – | – | – | – | – | – | – |
| explicit-avgMaxProb | 0.51 ± 0.0251 | 1.34e+03 ± 72.6 | 444 ± 30.2 | 17.4 ± 0.433 | 0.86 ± 0.132 | 0.795 ± 0.0376 | 0.881 ± 0.121 | 0.117 ± 0.0188 | 2.74 ± 0.509 | 0.991 ± 0.0208 | 0.918 ± 0.182 |
| explicit-l2 | 0.657 ± 0.0367 | 2.19e+03 ± 189 | 596 ± 47.7 | 16.1 ± 0.58 | 0.979 ± 0.0663 | 0.793 ± 0.0421 | 0.88 ± 0.119 | 0.0625 ± 0.0128 | 2.65 ± 0.378 | 0.994 ± 0.0266 | 0.929 ± 0.157 |
| explicit-entropy | 0.795 ± 0.0255 | 2.38e+03 ± 183 | 625 ± 42.5 | 16.8 ± 0.471 | 1 ± 0.00183 | 0.792 ± 0.0403 | 0.881 ± 0.124 | 0.071 ± 0.00943 | 2.77 ± 0.289 | 0.999 ± 0.0036 | 0.967 ± 0.123 |
| explicit-support | 0.976 ± 0.0148 | 2.55e+03 ± 306 | 531 ± 73.6 | 19.3 ± 0.65 | 1 ± 0 | 0.794 ± 0.038 | 0.881 ± 0.126 | 0.153 ± 0.0577 | 2.83 ± 0.184 | 1 ± 0 | 1 ± 0 |

### Summary: best family per desideratum at matched quality

"explicit beats PM" compares the best explicit program with the better of PM-Q and PM-E.

| true quality | desideratum | best family | best explicit | explicit beats PM |
|---|---|---|---|---|
| 0.85 | manipulationGain | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | regionDiversity | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | seniorCoverage | explicit-support | explicit-support | yes |
| 0.85 | reviewerSetCollision | PMQ | explicit-l2 | no |
| 0.85 | groupMass | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | groupHitProb | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | groupMajorityProb | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.9 | manipulationGain | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.9 | regionDiversity | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.9 | seniorCoverage | explicit-support | explicit-support | yes |
| 0.9 | reviewerSetCollision | PME | explicit-l2 | no |
| 0.9 | groupMass | PMQ | explicit-l2 | no |
| 0.9 | groupHitProb | PMQ | explicit-avgMaxProb | no |
| 0.9 | groupMajorityProb | PMQ | explicit-avgMaxProb | no |
| 0.95 | manipulationGain | PLRA | explicit-avgMaxProb | yes |
| 0.95 | regionDiversity | PLRA | explicit-avgMaxProb | yes |
| 0.95 | seniorCoverage | PLRA | explicit-support | yes |
| 0.95 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |
| 0.95 | groupMass | PLRA | explicit-l2 | no |
| 0.95 | groupHitProb | PLRA | explicit-avgMaxProb | no |
| 0.95 | groupMajorityProb | PLRA | explicit-avgMaxProb | no |


## benchmark bids

3 instances. Every value is interpolated at the given true quality; mean ± 95% CI over instances. Directions: avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), manipulationGain (lower = better), regionDiversity (higher = better), seniorCoverage (higher = better), reviewerSetCollision (lower = better), groupMass (lower = better), groupHitProb (lower = better), groupMajorityProb (lower = better).

### At true quality 0.85

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.392 ± 0.0443 | 1.63e+03 ± 178 | 588 ± 66.1 | 15.1 ± 0.834 | 0.392 ± 0.0443 | 0.781 ± 0.0527 | 0.892 ± 0.097 | 0.032 ± 0.0164 | 1.16 ± 0.125 | 0.828 ± 0.126 | 0.299 ± 0.0331 |
| PMQ | 0.384 ± 0.0393 | 4.88e+03 ± 851 | 766 ± 70.7 | 13.8 ± 0.747 | 0.376 ± 0.00983 | 0.781 ± 0.0603 | 0.888 ± 0.111 | 0.0193 ± 0.00603 | 0.933 ± 0.111 | 0.724 ± 0.116 | 0.213 ± 0.0927 |
| PME | – | – | – | – | – | – | – | – | – | – | – |
| explicit-avgMaxProb | 0.39 ± 0.187 | 2.45e+03 ± 820 | 634 ± 275 | 15.3 ± 3.57 | 0.444 ± 0.0426 | 0.784 ± 0.203 | 0.896 ± 0.517 | 0.0435 ± 0.0769 | 1.19 ± 1.6 | 0.807 ± 0.819 | 0.284 ± 0.871 |
| explicit-l2 | 0.519 ± 0.0598 | 7.06e+03 ± 1.53e+03 | 764 ± 82.9 | 15 ± 0.968 | 0.498 ± 0.0675 | 0.779 ± 0.0563 | 0.888 ± 0.103 | 0.0333 ± 0.0139 | 1.16 ± 0.159 | 0.826 ± 0.0862 | 0.322 ± 0.123 |
| explicit-entropy | – | – | – | – | – | – | – | – | – | – | – |
| explicit-support | – | – | – | – | – | – | – | – | – | – | – |

### At true quality 0.9

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.802 ± 0.253 | 871 ± 294 | 189 ± 190 | 21.2 ± 3.23 | 0.601 ± 0.54 | 0.758 ± 0.0606 | 0.896 ± 0.09 | 0.339 ± 0.436 | 1.24 ± 0.246 | 0.928 ± 0.115 | 0.298 ± 0.219 |
| PMQ | 0.745 ± 0.189 | 1.29e+03 ± 287 | 319 ± 208 | 19.6 ± 3.26 | 0.716 ± 0.116 | 0.766 ± 0.248 | 0.906 ± 0.388 | 0.24 ± 0.187 | 1.28 ± 0.407 | 0.862 ± 0.128 | 0.376 ± 0.175 |
| PME | 0.748 ± 0.231 | 1.32e+03 ± 118 | 339 ± 266 | 19.4 ± 4.19 | 0.687 ± 0.178 | 0.765 ± 0.236 | 0.907 ± 0.363 | 0.198 ± 0.214 | 1.29 ± 0.43 | 0.87 ± 0.000313 | 0.385 ± 0.248 |
| explicit-avgMaxProb | 0.703 ± 0.193 | 967 ± 221 | 248 ± 160 | 20.4 ± 2.69 | 0.808 ± 0.453 | 0.766 ± 0.281 | 0.909 ± 0.29 | 0.342 ± 0.295 | 1.27 ± 0.527 | 0.869 ± 0.0777 | 0.368 ± 0.435 |
| explicit-l2 | 0.777 ± 0.14 | 1.76e+03 ± 2.18e+03 | 323 ± 190 | 19.8 ± 2.65 | 0.736 ± 0.254 | 0.765 ± 0.253 | 0.908 ± 0.377 | 0.233 ± 0.158 | 1.28 ± 0.54 | 0.863 ± 0.0699 | 0.396 ± 0.254 |
| explicit-entropy | 0.825 ± 0.0533 | 1.19e+03 ± 468 | 291 ± 158 | 20.3 ± 1.85 | 0.742 ± 0.486 | 0.765 ± 0.268 | 0.908 ± 0.396 | 0.297 ± 0.105 | 1.3 ± 1.01 | 0.859 ± 0.169 | 0.41 ± 0.706 |
| explicit-support | 0.935 ± 0.277 | 1.17e+03 ± 826 | 237 ± 59.5 | 21.4 ± 1.66 | 0.764 ± 0.576 | 0.77 ± 0.288 | 0.909 ± 0.434 | 0.424 ± 0.2 | 1.28 ± 1.08 | 0.867 ± 0.295 | 0.392 ± 0.451 |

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
| 0.85 | groupHitProb | PMQ | explicit-avgMaxProb | no |
| 0.85 | groupMajorityProb | PMQ | explicit-avgMaxProb | no |
| 0.9 | manipulationGain | PLRA | explicit-l2 | no |
| 0.9 | regionDiversity | explicit-support | explicit-support | yes |
| 0.9 | seniorCoverage | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.9 | reviewerSetCollision | PME | explicit-l2 | no |
| 0.9 | groupMass | PLRA | explicit-avgMaxProb | yes |
| 0.9 | groupHitProb | explicit-entropy | explicit-entropy | yes |
| 0.9 | groupMajorityProb | PLRA | explicit-avgMaxProb | yes |


## benchmark mixed

3 instances. Every value is interpolated at the given true quality; mean ± 95% CI over instances. Directions: avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), manipulationGain (lower = better), regionDiversity (higher = better), seniorCoverage (higher = better), reviewerSetCollision (lower = better), groupMass (lower = better), groupHitProb (lower = better), groupMajorityProb (lower = better).

### At true quality 0.85

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | – | – | – | – | – | – | – | – | – | – | – |
| PMQ | 0.29 ± 0.0234 | 4.69e+03 ± 177 | 1.05e+03 ± 30 | 11 ± 0.316 | 0.299 ± 0.0474 | 0.81 ± 0.0451 | 0.889 ± 0.102 | 0.00523 ± 0.000757 | 0.855 ± 0.0824 | 0.66 ± 0.0446 | 0.164 ± 0.047 |
| PME | 0.32 ± 0.0291 | 5.47e+03 ± 268 | 1.07e+03 ± 36 | 11.1 ± 0.385 | 0.337 ± 0.0687 | 0.809 ± 0.0457 | 0.889 ± 0.104 | 0.00567 ± 0.00106 | 0.927 ± 0.114 | 0.699 ± 0.0884 | 0.221 ± 0.0673 |
| explicit-avgMaxProb | – | – | – | – | – | – | – | – | – | – | – |
| explicit-l2 | 0.363 ± 0.0302 | 6.68e+03 ± 539 | 1.08e+03 ± 32 | 11.4 ± 0.33 | 0.416 ± 0.071 | 0.807 ± 0.0456 | 0.887 ± 0.105 | 0.00651 ± 0.000764 | 1.16 ± 0.117 | 0.81 ± 0.0549 | 0.32 ± 0.124 |
| explicit-entropy | – | – | – | – | – | – | – | – | – | – | – |
| explicit-support | 0.669 ± 0.0246 | 4.16e+03 ± 14.6 | 929 ± 6.42 | 14.6 ± 0.161 | 0.997 ± 0.0149 | 0.806 ± 0.0467 | 0.891 ± 0.0943 | 0.0451 ± 0.00593 | 1.98 ± 0.407 | 0.969 ± 0.117 | 0.812 ± 0.271 |

### At true quality 0.9

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.46 ± 0.0896 | 1.36e+03 ± 359 | 481 ± 145 | 16.5 ± 1.87 | 0.46 ± 0.0896 | 0.782 ± 0.0436 | 0.886 ± 0.106 | 0.0871 ± 0.0847 | 1.38 ± 0.269 | 0.913 ± 0.128 | 0.436 ± 0.124 |
| PMQ | 0.53 ± 0.108 | 2.08e+03 ± 319 | 614 ± 111 | 15.4 ± 1.53 | 0.534 ± 0.14 | 0.783 ± 0.0509 | 0.888 ± 0.101 | 0.041 ± 0.0411 | 1.47 ± 0.316 | 0.894 ± 0.0623 | 0.483 ± 0.131 |
| PME | 0.555 ± 0.0934 | 2.29e+03 ± 399 | 631 ± 103 | 15.5 ± 1.33 | 0.564 ± 0.145 | 0.784 ± 0.0503 | 0.889 ± 0.108 | 0.0439 ± 0.0213 | 1.5 ± 0.289 | 0.908 ± 0.0526 | 0.517 ± 0.136 |
| explicit-avgMaxProb | 0.463 ± 0.114 | 1.42e+03 ± 260 | 490 ± 129 | 16.6 ± 1.94 | 0.502 ± 0.0928 | 0.779 ± 0.0535 | 0.886 ± 0.106 | 0.0711 ± 0.0641 | 1.6 ± 0.336 | 0.923 ± 0.05 | 0.556 ± 0.233 |
| explicit-l2 | 0.571 ± 0.0821 | 2.71e+03 ± 483 | 655 ± 92.4 | 15.5 ± 1.17 | 0.633 ± 0.127 | 0.783 ± 0.0541 | 0.887 ± 0.103 | 0.0402 ± 0.0247 | 1.68 ± 0.296 | 0.937 ± 0.0588 | 0.617 ± 0.105 |
| explicit-entropy | 0.688 ± 0.0876 | 2.56e+03 ± 186 | 671 ± 60.9 | 16 ± 0.979 | 0.837 ± 0.103 | 0.784 ± 0.0521 | 0.888 ± 0.105 | 0.0562 ± 0.0195 | 1.9 ± 0.274 | 0.968 ± 0.0421 | 0.712 ± 0.149 |
| explicit-support | 0.91 ± 0.0262 | 3.09e+03 ± 85.4 | 660 ± 24.4 | 18 ± 0.336 | 1 ± 0.00186 | 0.785 ± 0.0585 | 0.893 ± 0.099 | 0.0845 ± 0.0153 | 2.21 ± 0.183 | 0.994 ± 0.0218 | 0.928 ± 0.0944 |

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
| 0.9 | groupHitProb | PMQ | explicit-avgMaxProb | no |
| 0.9 | groupMajorityProb | PLRA | explicit-avgMaxProb | no |

