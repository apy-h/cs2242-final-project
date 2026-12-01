# RQ3(a) frontier report: frontier-empirical

6 empirical instances (preflib1, preflib2, preflib3, aamas2016, aamas2015, iclr2018). trueQuality is relative to the best achievable true quality (on empirical data, the observed scores are the true ones).

## preflib1

1 instances. Every value is interpolated at the given true quality; mean ± 95% CI over instances. Directions: avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), manipulationGain (lower = better), regionDiversity (higher = better), seniorCoverage (higher = better), reviewerSetCollision (lower = better), groupMass (lower = better), groupHitProb (lower = better), groupMajorityProb (lower = better).

### At true quality 0.85

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.54 | 303 | 101 | 9.34 | 0.371 | 0.911 | 0.848 | 0.121 | 1.37 | 0.87 | 0.448 |
| PMQ | 0.517 | 1.16e+03 | 236 | 7.25 | 0.459 | 0.884 | 0.863 | 0.0299 | 1.47 | 0.879 | 0.456 |
| PME | 0.535 | 1.2e+03 | 245 | 7.17 | 0.481 | 0.887 | 0.866 | 0.0242 | 1.47 | 0.873 | 0.482 |
| explicit-avgMaxProb | 0.407 | 710 | 191 | 8.11 | 0.407 | 0.883 | 0.857 | 0.129 | 1.9 | 0.906 | 0.666 |
| explicit-l2 | 0.536 | 1.25e+03 | 252 | 7.11 | 0.477 | 0.885 | 0.866 | 0.0234 | 1.51 | 0.892 | 0.49 |
| explicit-entropy | – | – | – | – | – | – | – | – | – | – | – |
| explicit-support | – | – | – | – | – | – | – | – | – | – | – |

### At true quality 0.9

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.658 | 272 | 77.5 | 10.1 | 0.527 | 0.909 | 0.87 | 0.144 | 1.39 | 0.765 | 0.506 |
| PMQ | 0.595 | 1.05e+03 | 207 | 7.95 | 0.523 | 0.885 | 0.862 | 0.0457 | 1.67 | 0.925 | 0.559 |
| PME | 0.62 | 1.05e+03 | 214 | 7.93 | 0.551 | 0.887 | 0.866 | 0.0551 | 1.66 | 0.896 | 0.548 |
| explicit-avgMaxProb | 0.488 | 608 | 162 | 8.86 | 0.567 | 0.888 | 0.843 | 0.231 | 1.98 | 0.906 | 0.632 |
| explicit-l2 | 0.621 | 1.13e+03 | 222 | 7.86 | 0.547 | 0.887 | 0.866 | 0.0503 | 1.7 | 0.909 | 0.56 |
| explicit-entropy | – | – | – | – | – | – | – | – | – | – | – |
| explicit-support | – | – | – | – | – | – | – | – | – | – | – |

### At true quality 0.95

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.822 | 233 | 49.3 | 11.1 | 0.455 | 0.904 | 0.859 | 0.325 | 1.66 | 0.791 | 0.644 |
| PMQ | 0.705 | 886 | 175 | 8.87 | 0.596 | 0.888 | 0.859 | 0.127 | 1.85 | 0.925 | 0.601 |
| PME | 0.712 | 885 | 181 | 8.76 | 0.615 | 0.887 | 0.866 | 0.102 | 1.87 | 0.917 | 0.612 |
| explicit-avgMaxProb | 0.615 | 477 | 119 | 9.9 | 0.661 | 0.888 | 0.868 | 0.384 | 2 | 0.932 | 0.634 |
| explicit-l2 | 0.714 | 1.01e+03 | 191 | 8.67 | 0.617 | 0.888 | 0.865 | 0.0893 | 1.91 | 0.918 | 0.629 |
| explicit-entropy | 0.748 | 779 | 182 | 8.89 | 0.611 | 0.894 | 0.855 | 0.115 | 1.9 | 0.904 | 0.588 |
| explicit-support | 0.867 | 791 | 167 | 9.68 | 0.654 | 0.899 | 0.824 | 0.202 | 2.11 | 0.969 | 0.729 |

### Summary: best family per desideratum at matched quality

"explicit beats PM" compares the best explicit program with the better of PM-Q and PM-E.

| true quality | desideratum | best family | best explicit | explicit beats PM |
|---|---|---|---|---|
| 0.85 | manipulationGain | PLRA | explicit-avgMaxProb | yes |
| 0.85 | regionDiversity | PLRA | explicit-l2 | no |
| 0.85 | seniorCoverage | explicit-l2 | explicit-l2 | yes |
| 0.85 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |
| 0.85 | groupMass | PLRA | explicit-l2 | no |
| 0.85 | groupHitProb | PLRA | explicit-l2 | no |
| 0.85 | groupMajorityProb | PLRA | explicit-l2 | no |
| 0.9 | manipulationGain | PMQ | explicit-l2 | no |
| 0.9 | regionDiversity | PLRA | explicit-avgMaxProb | yes |
| 0.9 | seniorCoverage | PLRA | explicit-l2 | yes |
| 0.9 | reviewerSetCollision | PMQ | explicit-l2 | no |
| 0.9 | groupMass | PLRA | explicit-l2 | no |
| 0.9 | groupHitProb | PLRA | explicit-avgMaxProb | no |
| 0.9 | groupMajorityProb | PLRA | explicit-l2 | no |
| 0.95 | manipulationGain | PLRA | explicit-entropy | no |
| 0.95 | regionDiversity | PLRA | explicit-support | yes |
| 0.95 | seniorCoverage | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.95 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |
| 0.95 | groupMass | PLRA | explicit-entropy | no |
| 0.95 | groupHitProb | PLRA | explicit-entropy | yes |
| 0.95 | groupMajorityProb | explicit-entropy | explicit-entropy | yes |


## preflib2

1 instances. Every value is interpolated at the given true quality; mean ± 95% CI over instances. Directions: avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), manipulationGain (lower = better), regionDiversity (higher = better), seniorCoverage (higher = better), reviewerSetCollision (lower = better), groupMass (lower = better), groupHitProb (lower = better), groupMajorityProb (lower = better).

### At true quality 0.85

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.524 | 302 | 102 | 9.01 | 0.449 | 0.878 | 0.918 | 0.121 | 1.51 | 0.939 | 0.494 |
| PMQ | 0.55 | 693 | 173 | 7.86 | 0.477 | 0.875 | 0.91 | 0.0436 | 1.37 | 0.843 | 0.453 |
| PME | 0.571 | 765 | 180 | 7.79 | 0.485 | 0.873 | 0.905 | 0.0402 | 1.37 | 0.867 | 0.455 |
| explicit-avgMaxProb | 0.457 | 464 | 144 | 8.42 | 0.419 | 0.876 | 0.914 | 0.0879 | 1.49 | 0.882 | 0.522 |
| explicit-l2 | 0.575 | 825 | 188 | 7.72 | 0.508 | 0.881 | 0.905 | 0.0357 | 1.4 | 0.874 | 0.474 |
| explicit-entropy | 0.667 | 727 | 186 | 7.97 | 0.564 | 0.883 | 0.903 | 0.0446 | 1.37 | 0.853 | 0.462 |
| explicit-support | – | – | – | – | – | – | – | – | – | – | – |

### At true quality 0.9

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.623 | 270 | 81.2 | 9.7 | 0.591 | 0.873 | 0.908 | 0.124 | 1.56 | 0.955 | 0.539 |
| PMQ | 0.631 | 559 | 143 | 8.57 | 0.544 | 0.871 | 0.905 | 0.0663 | 1.49 | 0.872 | 0.502 |
| PME | 0.66 | 625 | 148 | 8.57 | 0.548 | 0.871 | 0.899 | 0.0835 | 1.47 | 0.895 | 0.498 |
| explicit-avgMaxProb | 0.545 | 381 | 114 | 9.19 | 0.446 | 0.885 | 0.903 | 0.161 | 1.61 | 0.939 | 0.568 |
| explicit-l2 | 0.669 | 675 | 157 | 8.49 | 0.581 | 0.878 | 0.899 | 0.0708 | 1.5 | 0.902 | 0.534 |
| explicit-entropy | 0.754 | 632 | 158 | 8.71 | 0.576 | 0.876 | 0.9 | 0.0929 | 1.45 | 0.881 | 0.504 |
| explicit-support | – | – | – | – | – | – | – | – | – | – | – |

### At true quality 0.95

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.77 | 242 | 57.8 | 10.6 | 0.695 | 0.863 | 0.877 | 0.253 | 1.68 | 0.967 | 0.619 |
| PMQ | 0.754 | 443 | 106 | 9.58 | 0.619 | 0.869 | 0.893 | 0.2 | 1.57 | 0.906 | 0.551 |
| PME | 0.766 | 488 | 114 | 9.47 | 0.622 | 0.868 | 0.892 | 0.157 | 1.56 | 0.897 | 0.534 |
| explicit-avgMaxProb | 0.666 | 299 | 80 | 10.1 | 0.625 | 0.876 | 0.905 | 0.305 | 1.61 | 0.945 | 0.572 |
| explicit-l2 | 0.773 | 524 | 121 | 9.39 | 0.647 | 0.875 | 0.892 | 0.151 | 1.6 | 0.919 | 0.582 |
| explicit-entropy | 0.845 | 516 | 125 | 9.52 | 0.662 | 0.872 | 0.897 | 0.172 | 1.62 | 0.944 | 0.595 |
| explicit-support | 0.993 | 533 | 106 | 10.5 | 0.691 | 0.87 | 0.896 | 0.336 | 1.65 | 0.998 | 0.647 |

### Summary: best family per desideratum at matched quality

"explicit beats PM" compares the best explicit program with the better of PM-Q and PM-E.

| true quality | desideratum | best family | best explicit | explicit beats PM |
|---|---|---|---|---|
| 0.85 | manipulationGain | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | regionDiversity | explicit-entropy | explicit-entropy | yes |
| 0.85 | seniorCoverage | PLRA | explicit-avgMaxProb | yes |
| 0.85 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |
| 0.85 | groupMass | PME | explicit-entropy | no |
| 0.85 | groupHitProb | PMQ | explicit-entropy | no |
| 0.85 | groupMajorityProb | PMQ | explicit-entropy | no |
| 0.9 | manipulationGain | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.9 | regionDiversity | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.9 | seniorCoverage | PLRA | explicit-avgMaxProb | no |
| 0.9 | reviewerSetCollision | PMQ | explicit-l2 | no |
| 0.9 | groupMass | explicit-entropy | explicit-entropy | yes |
| 0.9 | groupHitProb | PMQ | explicit-entropy | no |
| 0.9 | groupMajorityProb | PME | explicit-entropy | no |
| 0.95 | manipulationGain | PMQ | explicit-avgMaxProb | no |
| 0.95 | regionDiversity | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.95 | seniorCoverage | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.95 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |
| 0.95 | groupMass | PME | explicit-l2 | no |
| 0.95 | groupHitProb | PME | explicit-l2 | no |
| 0.95 | groupMajorityProb | PME | explicit-avgMaxProb | no |


## preflib3

1 instances. Every value is interpolated at the given true quality; mean ± 95% CI over instances. Directions: avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), manipulationGain (lower = better), regionDiversity (higher = better), seniorCoverage (higher = better), reviewerSetCollision (lower = better), groupMass (lower = better), groupHitProb (lower = better), groupMajorityProb (lower = better).

### At true quality 0.85

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.507 | 1.04e+03 | 360 | 16.4 | 0.405 | 0.838 | 0.902 | 0.124 | 1.52 | 0.981 | 0.52 |
| PMQ | 0.472 | 1.41e+04 | 957 | 12.9 | 0.481 | 0.836 | 0.893 | 0.0295 | 1.51 | 0.924 | 0.539 |
| PME | 0.484 | 1.46e+04 | 991 | 12.8 | 0.497 | 0.837 | 0.892 | 0.0274 | 1.53 | 0.939 | 0.538 |
| explicit-avgMaxProb | 0.386 | 7.85e+03 | 848 | 14.2 | 0.468 | 0.836 | 0.886 | 0.101 | 1.89 | 0.963 | 0.755 |
| explicit-l2 | 0.481 | 1.6e+04 | 1.04e+03 | 12.6 | 0.504 | 0.838 | 0.892 | 0.0239 | 1.61 | 0.95 | 0.582 |
| explicit-entropy | – | – | – | – | – | – | – | – | – | – | – |
| explicit-support | – | – | – | – | – | – | – | – | – | – | – |

### At true quality 0.9

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.619 | 880 | 263 | 18 | 0.495 | 0.831 | 0.901 | 0.124 | 1.81 | 0.999 | 0.694 |
| PMQ | 0.547 | 1.13e+04 | 800 | 14.4 | 0.551 | 0.83 | 0.894 | 0.0504 | 1.71 | 0.946 | 0.653 |
| PME | 0.561 | 1.2e+04 | 833 | 14.3 | 0.572 | 0.831 | 0.892 | 0.0596 | 1.7 | 0.963 | 0.645 |
| explicit-avgMaxProb | 0.462 | 6.45e+03 | 718 | 15.6 | 0.514 | 0.829 | 0.885 | 0.183 | 1.97 | 0.97 | 0.804 |
| explicit-l2 | 0.565 | 1.33e+04 | 885 | 14.2 | 0.581 | 0.832 | 0.893 | 0.0577 | 1.76 | 0.965 | 0.682 |
| explicit-entropy | 0.611 | 2.54e+03 | 634 | 14.9 | 0.65 | 0.834 | 0.898 | 0.0751 | 1.78 | 0.952 | 0.694 |
| explicit-support | – | – | – | – | – | – | – | – | – | – | – |

### At true quality 0.95

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.784 | 791 | 181 | 19.7 | 0.678 | 0.819 | 0.901 | 0.281 | 1.87 | 0.98 | 0.737 |
| PMQ | 0.644 | 8.8e+03 | 639 | 16.2 | 0.631 | 0.823 | 0.896 | 0.155 | 1.86 | 0.964 | 0.741 |
| PME | 0.653 | 9.19e+03 | 670 | 16 | 0.659 | 0.825 | 0.893 | 0.125 | 1.87 | 0.966 | 0.757 |
| explicit-avgMaxProb | 0.564 | 4.82e+03 | 559 | 17.2 | 0.62 | 0.822 | 0.888 | 0.313 | 1.97 | 0.975 | 0.824 |
| explicit-l2 | 0.651 | 1.04e+04 | 718 | 15.8 | 0.66 | 0.826 | 0.895 | 0.116 | 1.91 | 0.978 | 0.779 |
| explicit-entropy | 0.693 | 2.15e+03 | 532 | 16.3 | 0.726 | 0.829 | 0.899 | 0.129 | 1.88 | 0.973 | 0.751 |
| explicit-support | 0.9 | 2.2e+03 | 453 | 18.4 | 0.729 | 0.83 | 0.893 | 0.273 | 1.75 | 0.864 | 0.67 |

### Summary: best family per desideratum at matched quality

"explicit beats PM" compares the best explicit program with the better of PM-Q and PM-E.

| true quality | desideratum | best family | best explicit | explicit beats PM |
|---|---|---|---|---|
| 0.85 | manipulationGain | PLRA | explicit-avgMaxProb | yes |
| 0.85 | regionDiversity | PLRA | explicit-l2 | yes |
| 0.85 | seniorCoverage | PLRA | explicit-l2 | no |
| 0.85 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |
| 0.85 | groupMass | PMQ | explicit-l2 | no |
| 0.85 | groupHitProb | PMQ | explicit-l2 | no |
| 0.85 | groupMajorityProb | PLRA | explicit-l2 | no |
| 0.9 | manipulationGain | PLRA | explicit-avgMaxProb | yes |
| 0.9 | regionDiversity | explicit-entropy | explicit-entropy | yes |
| 0.9 | seniorCoverage | PLRA | explicit-entropy | yes |
| 0.9 | reviewerSetCollision | PMQ | explicit-l2 | no |
| 0.9 | groupMass | PME | explicit-l2 | no |
| 0.9 | groupHitProb | PMQ | explicit-entropy | no |
| 0.9 | groupMajorityProb | PME | explicit-l2 | no |
| 0.95 | manipulationGain | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.95 | regionDiversity | explicit-support | explicit-support | yes |
| 0.95 | seniorCoverage | PLRA | explicit-entropy | yes |
| 0.95 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |
| 0.95 | groupMass | explicit-support | explicit-support | yes |
| 0.95 | groupHitProb | explicit-support | explicit-support | yes |
| 0.95 | groupMajorityProb | explicit-support | explicit-support | yes |


## aamas2016

1 instances. Every value is interpolated at the given true quality; mean ± 95% CI over instances. Directions: avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), manipulationGain (lower = better), regionDiversity (higher = better), seniorCoverage (higher = better), reviewerSetCollision (lower = better), groupMass (lower = better), groupHitProb (lower = better), groupMajorityProb (lower = better).

### At true quality 0.85

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.572 | 2.33e+03 | 744 | 27.5 | 0.572 | 0.837 | 0.89 | 0.117 | 1.72 | 0.987 | 0.656 |
| PMQ | 0.571 | 3.87e+04 | 2.4e+03 | 21.5 | 0.661 | 0.836 | 0.898 | 0.0359 | 1.8 | 0.962 | 0.66 |
| PME | 0.588 | 4.01e+04 | 2.53e+03 | 21.2 | 0.711 | 0.835 | 0.899 | 0.0457 | 1.88 | 0.97 | 0.682 |
| explicit-avgMaxProb | 0.437 | 2.21e+04 | 2.16e+03 | 24 | 0.505 | 0.831 | 0.902 | 0.204 | 2.41 | 0.988 | 0.854 |
| explicit-l2 | 0.59 | 4.6e+04 | 2.81e+03 | 20.7 | 0.756 | 0.839 | 0.898 | 0.0446 | 2.02 | 0.987 | 0.788 |
| explicit-entropy | 0.648 | 8.51e+03 | 1.93e+03 | 22.9 | 0.92 | 0.841 | 0.9 | 0.0698 | 2.26 | 0.961 | 0.789 |
| explicit-support | – | – | – | – | – | – | – | – | – | – | – |

### At true quality 0.9

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.683 | 2.22e+03 | 604 | 29.4 | 0.683 | 0.828 | 0.903 | 0.161 | 1.97 | 1 | 0.804 |
| PMQ | 0.676 | 3.19e+04 | 1.98e+03 | 24.2 | 0.77 | 0.829 | 0.901 | 0.104 | 2.04 | 0.984 | 0.763 |
| PME | 0.686 | 3.34e+04 | 2.1e+03 | 23.8 | 0.81 | 0.828 | 0.901 | 0.0866 | 2.07 | 0.985 | 0.774 |
| explicit-avgMaxProb | 0.54 | 1.71e+04 | 1.72e+03 | 26.6 | 0.668 | 0.827 | 0.908 | 0.316 | 2.61 | 1 | 0.933 |
| explicit-l2 | 0.682 | 3.95e+04 | 2.43e+03 | 23.2 | 0.875 | 0.831 | 0.9 | 0.0788 | 2.23 | 0.997 | 0.885 |
| explicit-entropy | 0.707 | 7.15e+03 | 1.67e+03 | 24.5 | 0.943 | 0.832 | 0.9 | 0.12 | 2.47 | 0.996 | 0.898 |
| explicit-support | 0.762 | 7.35e+03 | 1.56e+03 | 26.5 | 0.982 | 0.831 | 0.9 | 0.249 | 2.61 | 1 | 0.992 |

### At true quality 0.95

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.829 | 1.85e+03 | 381 | 32 | 0.829 | 0.817 | 0.911 | 0.341 | 2.26 | 1 | 0.918 |
| PMQ | 0.791 | 2.5e+04 | 1.54e+03 | 27.2 | 0.882 | 0.822 | 0.905 | 0.196 | 2.29 | 0.993 | 0.851 |
| PME | 0.784 | 2.66e+04 | 1.68e+03 | 26.5 | 0.91 | 0.821 | 0.904 | 0.128 | 2.26 | 1 | 0.866 |
| explicit-avgMaxProb | 0.658 | 1.21e+04 | 1.22e+03 | 29.4 | 0.915 | 0.821 | 0.911 | 0.452 | 2.61 | 1 | 0.927 |
| explicit-l2 | 0.779 | 3.15e+04 | 1.9e+03 | 26.1 | 0.961 | 0.824 | 0.904 | 0.155 | 2.46 | 1 | 0.929 |
| explicit-entropy | 0.787 | 5.49e+03 | 1.29e+03 | 26.8 | 1 | 0.822 | 0.907 | 0.2 | 2.56 | 1 | 0.927 |
| explicit-support | 0.864 | 5.49e+03 | 1.1e+03 | 29.4 | 0.992 | 0.82 | 0.908 | 0.37 | 2.59 | 1 | 0.964 |

### Summary: best family per desideratum at matched quality

"explicit beats PM" compares the best explicit program with the better of PM-Q and PM-E.

| true quality | desideratum | best family | best explicit | explicit beats PM |
|---|---|---|---|---|
| 0.85 | manipulationGain | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | regionDiversity | explicit-entropy | explicit-entropy | yes |
| 0.85 | seniorCoverage | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | reviewerSetCollision | PMQ | explicit-l2 | no |
| 0.85 | groupMass | PLRA | explicit-l2 | no |
| 0.85 | groupHitProb | explicit-entropy | explicit-entropy | yes |
| 0.85 | groupMajorityProb | PLRA | explicit-l2 | no |
| 0.9 | manipulationGain | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.9 | regionDiversity | explicit-entropy | explicit-entropy | yes |
| 0.9 | seniorCoverage | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.9 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |
| 0.9 | groupMass | PLRA | explicit-l2 | no |
| 0.9 | groupHitProb | PMQ | explicit-entropy | no |
| 0.9 | groupMajorityProb | PMQ | explicit-l2 | no |
| 0.95 | manipulationGain | PLRA | explicit-avgMaxProb | no |
| 0.95 | regionDiversity | explicit-l2 | explicit-l2 | yes |
| 0.95 | seniorCoverage | PLRA | explicit-avgMaxProb | yes |
| 0.95 | reviewerSetCollision | PME | explicit-l2 | no |
| 0.95 | groupMass | PME | explicit-l2 | no |
| 0.95 | groupHitProb | PMQ | explicit-avgMaxProb | no |
| 0.95 | groupMajorityProb | PMQ | explicit-avgMaxProb | no |


## aamas2015

1 instances. Every value is interpolated at the given true quality; mean ± 95% CI over instances. Directions: avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), manipulationGain (lower = better), regionDiversity (higher = better), seniorCoverage (higher = better), reviewerSetCollision (lower = better), groupMass (lower = better), groupHitProb (lower = better), groupMajorityProb (lower = better).

### At true quality 0.85

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.538 | 3.45e+03 | 1.15e+03 | 31.4 | 0.538 | 0.824 | 0.898 | 0.121 | 1.57 | 0.949 | 0.569 |
| PMQ | 0.536 | 5.24e+04 | 3.36e+03 | 24.6 | 0.55 | 0.831 | 0.899 | 0.0325 | 1.45 | 0.923 | 0.454 |
| PME | 0.555 | 5.76e+04 | 3.54e+03 | 24.3 | 0.573 | 0.833 | 0.898 | 0.0372 | 1.39 | 0.898 | 0.469 |
| explicit-avgMaxProb | 0.414 | 3.34e+04 | 3.01e+03 | 27.5 | 0.584 | 0.824 | 0.899 | 0.157 | 1.58 | 0.951 | 0.538 |
| explicit-l2 | 0.559 | 6.88e+04 | 3.94e+03 | 23.8 | 0.61 | 0.838 | 0.898 | 0.0362 | 1.53 | 0.931 | 0.496 |
| explicit-entropy | – | – | – | – | – | – | – | – | – | – | – |
| explicit-support | – | – | – | – | – | – | – | – | – | – | – |

### At true quality 0.9

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.655 | 3.07e+03 | 872 | 34.2 | 0.655 | 0.819 | 0.903 | 0.145 | 1.78 | 0.95 | 0.707 |
| PMQ | 0.646 | 4.1e+04 | 2.78e+03 | 27.8 | 0.631 | 0.826 | 0.902 | 0.0886 | 1.61 | 0.949 | 0.555 |
| PME | 0.66 | 4.5e+04 | 2.93e+03 | 27.5 | 0.636 | 0.828 | 0.901 | 0.0781 | 1.57 | 0.939 | 0.57 |
| explicit-avgMaxProb | 0.506 | 2.67e+04 | 2.49e+03 | 30.4 | 0.604 | 0.82 | 0.899 | 0.259 | 1.68 | 0.958 | 0.606 |
| explicit-l2 | 0.655 | 5.66e+04 | 3.36e+03 | 26.8 | 0.687 | 0.833 | 0.9 | 0.0669 | 1.65 | 0.957 | 0.618 |
| explicit-entropy | 0.71 | 1.02e+04 | 2.33e+03 | 28.9 | 0.757 | 0.835 | 0.897 | 0.111 | 1.71 | 0.952 | 0.631 |
| explicit-support | 0.782 | 1.04e+04 | 2.23e+03 | 30.8 | 0.652 | 0.837 | 0.899 | 0.172 | 1.84 | 0.816 | 0.705 |

### At true quality 0.95

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.812 | 2.64e+03 | 567 | 37.3 | 0.685 | 0.81 | 0.914 | 0.32 | 1.93 | 0.952 | 0.746 |
| PMQ | 0.772 | 3.16e+04 | 2.21e+03 | 31.4 | 0.714 | 0.822 | 0.906 | 0.173 | 1.76 | 0.959 | 0.657 |
| PME | 0.769 | 3.28e+04 | 2.31e+03 | 30.9 | 0.71 | 0.822 | 0.905 | 0.139 | 1.76 | 0.972 | 0.668 |
| explicit-avgMaxProb | 0.627 | 2.1e+04 | 1.91e+03 | 33.8 | 0.625 | 0.815 | 0.9 | 0.419 | 1.88 | 0.956 | 0.768 |
| explicit-l2 | 0.763 | 4.38e+04 | 2.66e+03 | 30.4 | 0.786 | 0.828 | 0.902 | 0.152 | 1.85 | 0.963 | 0.721 |
| explicit-entropy | 0.786 | 8.14e+03 | 1.87e+03 | 31.5 | 0.801 | 0.828 | 0.9 | 0.196 | 2 | 0.954 | 0.764 |
| explicit-support | 0.85 | 8.16e+03 | 1.66e+03 | 34 | 0.699 | 0.832 | 0.903 | 0.326 | 2.13 | 0.97 | 0.788 |

### Summary: best family per desideratum at matched quality

"explicit beats PM" compares the best explicit program with the better of PM-Q and PM-E.

| true quality | desideratum | best family | best explicit | explicit beats PM |
|---|---|---|---|---|
| 0.85 | manipulationGain | PLRA | explicit-avgMaxProb | no |
| 0.85 | regionDiversity | explicit-l2 | explicit-l2 | yes |
| 0.85 | seniorCoverage | PMQ | explicit-avgMaxProb | no |
| 0.85 | reviewerSetCollision | PMQ | explicit-l2 | no |
| 0.85 | groupMass | PME | explicit-l2 | no |
| 0.85 | groupHitProb | PME | explicit-l2 | no |
| 0.85 | groupMajorityProb | PMQ | explicit-l2 | no |
| 0.9 | manipulationGain | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.9 | regionDiversity | explicit-support | explicit-support | yes |
| 0.9 | seniorCoverage | PLRA | explicit-l2 | no |
| 0.9 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |
| 0.9 | groupMass | PME | explicit-l2 | no |
| 0.9 | groupHitProb | explicit-support | explicit-support | yes |
| 0.9 | groupMajorityProb | PMQ | explicit-avgMaxProb | no |
| 0.95 | manipulationGain | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.95 | regionDiversity | explicit-support | explicit-support | yes |
| 0.95 | seniorCoverage | PLRA | explicit-support | no |
| 0.95 | reviewerSetCollision | PME | explicit-l2 | no |
| 0.95 | groupMass | PME | explicit-l2 | no |
| 0.95 | groupHitProb | PLRA | explicit-entropy | yes |
| 0.95 | groupMajorityProb | PMQ | explicit-l2 | no |


## iclr2018

1 instances. Every value is interpolated at the given true quality; mean ± 95% CI over instances. Directions: avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), manipulationGain (lower = better), regionDiversity (higher = better), seniorCoverage (higher = better), reviewerSetCollision (lower = better), groupMass (lower = better), groupHitProb (lower = better), groupMajorityProb (lower = better).

### At true quality 0.85

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.322 | 8.71e+03 | 3.15e+03 | 29.5 | 0.322 | 0.769 | 0.886 | 0.0169 | 0.966 | 0.762 | 0.252 |
| PMQ | 0.372 | 2.46e+04 | 4.97e+03 | 23.6 | 0.817 | 0.773 | 0.885 | 0.00592 | 2.37 | 0.985 | 0.886 |
| PME | 0.383 | 2.98e+04 | 5.29e+03 | 23.1 | 1 | 0.774 | 0.884 | 0.00757 | 2.96 | 1 | 0.998 |
| explicit-avgMaxProb | 0.247 | 1.66e+04 | 4.41e+03 | 25.9 | 1 | 0.772 | 0.879 | 0.047 | 3 | 1 | 1 |
| explicit-l2 | 0.38 | 4.21e+04 | 5.83e+03 | 22.3 | 1 | 0.776 | 0.883 | 0.00736 | 3 | 1 | 1 |
| explicit-entropy | 0.422 | 2.22e+04 | 5.22e+03 | 24.3 | 1 | 0.775 | 0.881 | 0.0177 | 3 | 1 | 1 |
| explicit-support | 0.467 | 2.26e+04 | 5.11e+03 | 26.8 | 1 | 0.774 | 0.879 | 0.0303 | 3 | 1 | 1 |

### At true quality 0.9

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.47 | 6.01e+03 | 2.11e+03 | 35.6 | 0.47 | 0.764 | 0.882 | 0.0969 | 1.41 | 0.905 | 0.456 |
| PMQ | 0.519 | 1.73e+04 | 3.94e+03 | 28.7 | 0.957 | 0.768 | 0.884 | 0.0266 | 2.81 | 1 | 0.983 |
| PME | 0.511 | 1.94e+04 | 4.2e+03 | 27.8 | 1 | 0.77 | 0.883 | 0.0178 | 3 | 1 | 1 |
| explicit-avgMaxProb | 0.358 | 1.12e+04 | 3.33e+03 | 31.2 | 1 | 0.765 | 0.88 | 0.0957 | 3 | 1 | 1 |
| explicit-l2 | 0.515 | 2.64e+04 | 4.6e+03 | 27.4 | 1 | 0.77 | 0.881 | 0.0252 | 3 | 1 | 1 |
| explicit-entropy | 0.592 | 1.86e+04 | 4.43e+03 | 29.2 | 1 | 0.77 | 0.879 | 0.0428 | 3 | 1 | 1 |
| explicit-support | 0.662 | 1.91e+04 | 4.25e+03 | 32.2 | 1 | 0.771 | 0.877 | 0.0718 | 3 | 1 | 1 |

### At true quality 0.95

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.686 | 4.56e+03 | 1.24e+03 | 42.3 | 0.686 | 0.757 | 0.88 | 0.163 | 2.06 | 1 | 0.854 |
| PMQ | 0.707 | 1.1e+04 | 2.76e+03 | 35.1 | 1 | 0.763 | 0.881 | 0.0874 | 3 | 1 | 1 |
| PME | 0.716 | 1.19e+04 | 2.89e+03 | 34.8 | 1 | 0.764 | 0.881 | 0.0736 | 3 | 1 | 1 |
| explicit-avgMaxProb | 0.538 | 6.92e+03 | 2.09e+03 | 38.2 | 1 | 0.758 | 0.879 | 0.24 | 3 | 1 | 1 |
| explicit-l2 | 0.706 | 1.47e+04 | 3.17e+03 | 34.2 | 1 | 0.764 | 0.882 | 0.0793 | 3 | 1 | 1 |
| explicit-entropy | 0.791 | 1.36e+04 | 3.22e+03 | 35.8 | 1 | 0.766 | 0.882 | 0.118 | 3 | 1 | 1 |
| explicit-support | 0.849 | 1.44e+04 | 3.06e+03 | 38.6 | 1 | 0.766 | 0.879 | 0.16 | 3 | 1 | 1 |

### Summary: best family per desideratum at matched quality

"explicit beats PM" compares the best explicit program with the better of PM-Q and PM-E.

| true quality | desideratum | best family | best explicit | explicit beats PM |
|---|---|---|---|---|
| 0.85 | manipulationGain | PLRA | explicit-l2 | no |
| 0.85 | regionDiversity | explicit-l2 | explicit-l2 | yes |
| 0.85 | seniorCoverage | PLRA | explicit-l2 | no |
| 0.85 | reviewerSetCollision | PMQ | explicit-l2 | no |
| 0.85 | groupMass | PLRA | explicit-l2 | no |
| 0.85 | groupHitProb | PLRA | explicit-avgMaxProb | no |
| 0.85 | groupMajorityProb | PLRA | explicit-avgMaxProb | no |
| 0.9 | manipulationGain | PLRA | explicit-l2 | no |
| 0.9 | regionDiversity | explicit-support | explicit-support | yes |
| 0.9 | seniorCoverage | PMQ | explicit-l2 | no |
| 0.9 | reviewerSetCollision | PME | explicit-l2 | no |
| 0.9 | groupMass | PLRA | explicit-l2 | no |
| 0.9 | groupHitProb | PLRA | explicit-avgMaxProb | no |
| 0.9 | groupMajorityProb | PLRA | explicit-avgMaxProb | no |
| 0.95 | manipulationGain | PLRA | explicit-l2 | no |
| 0.95 | regionDiversity | explicit-support | explicit-support | yes |
| 0.95 | seniorCoverage | explicit-l2 | explicit-l2 | yes |
| 0.95 | reviewerSetCollision | PME | explicit-l2 | no |
| 0.95 | groupMass | PLRA | explicit-l2 | no |
| 0.95 | groupHitProb | PLRA | explicit-avgMaxProb | no |
| 0.95 | groupMajorityProb | PLRA | explicit-avgMaxProb | no |

