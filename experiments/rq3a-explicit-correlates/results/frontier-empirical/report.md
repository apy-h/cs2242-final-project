# RQ3(a) frontier report: frontier-empirical

6 empirical instances (preflib1, preflib2, preflib3, aamas2016, aamas2015, iclr2018). trueQuality is relative to the best achievable true quality (on empirical data, the observed scores are the true ones).

## preflib1

1 instances. Every value is interpolated at the given true quality; mean ± 95% CI over instances. Directions: avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), manipulationGain (lower = better), regionDiversity (higher = better), seniorCoverage (higher = better), reviewerSetCollision (lower = better), groupMass (lower = better), groupHitProb (lower = better), groupMajorityProb (lower = better).

### At true quality 0.85

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.54 | 303 | 101 | 9.34 | 0.479 | 0.913 | 0.855 | 0.122 | 1.31 | 0.833 | 0.412 |
| PMQ | 0.517 | 1.17e+03 | 236 | 7.25 | 0.459 | 0.885 | 0.863 | 0.0312 | 1.47 | 0.879 | 0.459 |
| PME | 0.535 | 1.2e+03 | 245 | 7.17 | 0.481 | 0.886 | 0.866 | 0.0252 | 1.47 | 0.873 | 0.476 |
| explicit-avgMaxProb | 0.407 | 710 | 191 | 8.11 | 0.407 | 0.885 | 0.858 | 0.13 | 1.9 | 0.947 | 0.676 |
| explicit-l2 | 0.536 | 1.25e+03 | 252 | 7.11 | 0.477 | 0.884 | 0.865 | 0.0236 | 1.51 | 0.881 | 0.5 |
| explicit-entropy | – | – | – | – | – | – | – | – | – | – | – |
| explicit-support | – | – | – | – | – | – | – | – | – | – | – |

### At true quality 0.9

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.658 | 272 | 77.5 | 10.1 | 0.577 | 0.908 | 0.871 | 0.145 | 1.45 | 0.787 | 0.556 |
| PMQ | 0.595 | 1.05e+03 | 207 | 7.95 | 0.523 | 0.886 | 0.865 | 0.0474 | 1.67 | 0.91 | 0.561 |
| PME | 0.62 | 1.05e+03 | 214 | 7.93 | 0.551 | 0.887 | 0.866 | 0.0561 | 1.66 | 0.896 | 0.547 |
| explicit-avgMaxProb | 0.488 | 608 | 162 | 8.86 | 0.567 | 0.888 | 0.841 | 0.231 | 1.98 | 0.93 | 0.63 |
| explicit-l2 | 0.621 | 1.13e+03 | 222 | 7.86 | 0.547 | 0.886 | 0.866 | 0.0492 | 1.7 | 0.904 | 0.583 |
| explicit-entropy | – | – | – | – | – | – | – | – | – | – | – |
| explicit-support | – | – | – | – | – | – | – | – | – | – | – |

### At true quality 0.95

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.822 | 231 | 48.8 | 11.1 | 0.455 | 0.911 | 0.846 | 0.329 | 1.81 | 0.799 | 0.728 |
| PMQ | 0.705 | 888 | 175 | 8.87 | 0.596 | 0.889 | 0.862 | 0.128 | 1.85 | 0.913 | 0.61 |
| PME | 0.712 | 879 | 181 | 8.76 | 0.615 | 0.888 | 0.865 | 0.103 | 1.87 | 0.91 | 0.613 |
| explicit-avgMaxProb | 0.615 | 477 | 119 | 9.9 | 0.661 | 0.887 | 0.866 | 0.384 | 2 | 0.922 | 0.612 |
| explicit-l2 | 0.714 | 1.01e+03 | 191 | 8.67 | 0.617 | 0.89 | 0.866 | 0.0861 | 1.91 | 0.937 | 0.658 |
| explicit-entropy | 0.748 | 779 | 182 | 8.89 | 0.611 | 0.894 | 0.857 | 0.117 | 1.9 | 0.887 | 0.582 |
| explicit-support | 0.867 | 791 | 167 | 9.68 | 0.654 | 0.901 | 0.824 | 0.205 | 2.11 | 0.976 | 0.735 |

### Summary: best family per desideratum at matched quality

"explicit beats PM" compares the best explicit program with the better of PM-Q and PM-E.

| true quality | desideratum | best family | best explicit | explicit beats PM |
|---|---|---|---|---|
| 0.85 | manipulationGain | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | regionDiversity | PLRA | explicit-avgMaxProb | no |
| 0.85 | seniorCoverage | PME | explicit-l2 | no |
| 0.85 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |
| 0.85 | groupMass | PLRA | explicit-l2 | no |
| 0.85 | groupHitProb | PLRA | explicit-l2 | no |
| 0.85 | groupMajorityProb | PLRA | explicit-l2 | no |
| 0.9 | manipulationGain | PMQ | explicit-l2 | no |
| 0.9 | regionDiversity | PLRA | explicit-avgMaxProb | yes |
| 0.9 | seniorCoverage | PLRA | explicit-l2 | no |
| 0.9 | reviewerSetCollision | PMQ | explicit-l2 | no |
| 0.9 | groupMass | PLRA | explicit-l2 | no |
| 0.9 | groupHitProb | PLRA | explicit-l2 | no |
| 0.9 | groupMajorityProb | PME | explicit-l2 | no |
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
| PLRA | 0.524 | 302 | 102 | 9.02 | 0.524 | 0.888 | 0.921 | 0.121 | 1.49 | 0.933 | 0.482 |
| PMQ | 0.55 | 692 | 173 | 7.86 | 0.477 | 0.875 | 0.907 | 0.0437 | 1.37 | 0.87 | 0.473 |
| PME | 0.571 | 765 | 180 | 7.79 | 0.485 | 0.874 | 0.909 | 0.0401 | 1.37 | 0.864 | 0.436 |
| explicit-avgMaxProb | 0.457 | 464 | 144 | 8.42 | 0.419 | 0.877 | 0.911 | 0.0875 | 1.49 | 0.87 | 0.499 |
| explicit-l2 | 0.575 | 825 | 188 | 7.72 | 0.508 | 0.877 | 0.907 | 0.0363 | 1.4 | 0.886 | 0.468 |
| explicit-entropy | 0.667 | 727 | 186 | 7.97 | 0.564 | 0.883 | 0.903 | 0.0452 | 1.37 | 0.849 | 0.418 |
| explicit-support | – | – | – | – | – | – | – | – | – | – | – |

### At true quality 0.9

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.623 | 269 | 80.6 | 9.72 | 0.623 | 0.877 | 0.915 | 0.123 | 1.45 | 0.929 | 0.471 |
| PMQ | 0.631 | 560 | 143 | 8.57 | 0.544 | 0.874 | 0.902 | 0.0665 | 1.49 | 0.908 | 0.544 |
| PME | 0.66 | 625 | 148 | 8.57 | 0.548 | 0.872 | 0.904 | 0.0836 | 1.47 | 0.898 | 0.515 |
| explicit-avgMaxProb | 0.545 | 381 | 114 | 9.19 | 0.446 | 0.884 | 0.903 | 0.162 | 1.61 | 0.951 | 0.566 |
| explicit-l2 | 0.669 | 675 | 157 | 8.49 | 0.581 | 0.876 | 0.903 | 0.0704 | 1.5 | 0.898 | 0.51 |
| explicit-entropy | 0.754 | 632 | 158 | 8.71 | 0.576 | 0.878 | 0.896 | 0.0947 | 1.45 | 0.883 | 0.513 |
| explicit-support | – | – | – | – | – | – | – | – | – | – | – |

### At true quality 0.95

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.77 | 243 | 57.6 | 10.6 | 0.77 | 0.872 | 0.892 | 0.257 | 1.63 | 0.95 | 0.584 |
| PMQ | 0.754 | 444 | 106 | 9.58 | 0.619 | 0.87 | 0.892 | 0.197 | 1.57 | 0.906 | 0.554 |
| PME | 0.766 | 487 | 114 | 9.47 | 0.622 | 0.869 | 0.895 | 0.157 | 1.56 | 0.915 | 0.576 |
| explicit-avgMaxProb | 0.666 | 299 | 80 | 10.1 | 0.625 | 0.875 | 0.906 | 0.305 | 1.61 | 0.945 | 0.582 |
| explicit-l2 | 0.773 | 524 | 121 | 9.39 | 0.647 | 0.874 | 0.893 | 0.149 | 1.6 | 0.916 | 0.566 |
| explicit-entropy | 0.845 | 516 | 125 | 9.52 | 0.662 | 0.871 | 0.898 | 0.168 | 1.62 | 0.928 | 0.599 |
| explicit-support | 0.993 | 533 | 106 | 10.5 | 0.691 | 0.871 | 0.898 | 0.336 | 1.65 | 0.998 | 0.627 |

### Summary: best family per desideratum at matched quality

"explicit beats PM" compares the best explicit program with the better of PM-Q and PM-E.

| true quality | desideratum | best family | best explicit | explicit beats PM |
|---|---|---|---|---|
| 0.85 | manipulationGain | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | regionDiversity | PLRA | explicit-entropy | yes |
| 0.85 | seniorCoverage | PLRA | explicit-avgMaxProb | yes |
| 0.85 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |
| 0.85 | groupMass | PME | explicit-entropy | no |
| 0.85 | groupHitProb | explicit-entropy | explicit-entropy | yes |
| 0.85 | groupMajorityProb | explicit-entropy | explicit-entropy | yes |
| 0.9 | manipulationGain | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.9 | regionDiversity | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.9 | seniorCoverage | PLRA | explicit-l2 | no |
| 0.9 | reviewerSetCollision | PMQ | explicit-l2 | no |
| 0.9 | groupMass | PLRA | explicit-entropy | yes |
| 0.9 | groupHitProb | explicit-entropy | explicit-entropy | yes |
| 0.9 | groupMajorityProb | PLRA | explicit-l2 | yes |
| 0.95 | manipulationGain | PMQ | explicit-avgMaxProb | no |
| 0.95 | regionDiversity | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.95 | seniorCoverage | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.95 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |
| 0.95 | groupMass | PME | explicit-l2 | no |
| 0.95 | groupHitProb | PMQ | explicit-l2 | no |
| 0.95 | groupMajorityProb | PMQ | explicit-l2 | no |


## preflib3

1 instances. Every value is interpolated at the given true quality; mean ± 95% CI over instances. Directions: avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), manipulationGain (lower = better), regionDiversity (higher = better), seniorCoverage (higher = better), reviewerSetCollision (lower = better), groupMass (lower = better), groupHitProb (lower = better), groupMajorityProb (lower = better).

### At true quality 0.85

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.507 | 1.04e+03 | 360 | 16.4 | 0.405 | 0.838 | 0.897 | 0.124 | 1.52 | 0.951 | 0.51 |
| PMQ | 0.472 | 1.41e+04 | 957 | 12.9 | 0.481 | 0.837 | 0.892 | 0.0294 | 1.51 | 0.923 | 0.538 |
| PME | 0.484 | 1.46e+04 | 991 | 12.8 | 0.497 | 0.836 | 0.892 | 0.0269 | 1.53 | 0.932 | 0.549 |
| explicit-avgMaxProb | 0.386 | 7.85e+03 | 848 | 14.2 | 0.468 | 0.835 | 0.885 | 0.101 | 1.89 | 0.968 | 0.775 |
| explicit-l2 | 0.481 | 1.6e+04 | 1.04e+03 | 12.6 | 0.504 | 0.837 | 0.892 | 0.024 | 1.61 | 0.956 | 0.563 |
| explicit-entropy | – | – | – | – | – | – | – | – | – | – | – |
| explicit-support | – | – | – | – | – | – | – | – | – | – | – |

### At true quality 0.9

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.619 | 880 | 263 | 18 | 0.495 | 0.831 | 0.901 | 0.124 | 1.81 | 1 | 0.714 |
| PMQ | 0.547 | 1.13e+04 | 800 | 14.4 | 0.551 | 0.831 | 0.892 | 0.05 | 1.71 | 0.952 | 0.651 |
| PME | 0.561 | 1.2e+04 | 833 | 14.3 | 0.572 | 0.83 | 0.892 | 0.0584 | 1.7 | 0.953 | 0.651 |
| explicit-avgMaxProb | 0.462 | 6.45e+03 | 718 | 15.6 | 0.514 | 0.829 | 0.886 | 0.184 | 1.97 | 0.978 | 0.819 |
| explicit-l2 | 0.565 | 1.33e+04 | 885 | 14.2 | 0.581 | 0.831 | 0.892 | 0.0581 | 1.76 | 0.965 | 0.674 |
| explicit-entropy | 0.611 | 2.54e+03 | 634 | 14.9 | 0.65 | 0.835 | 0.899 | 0.0765 | 1.78 | 0.952 | 0.682 |
| explicit-support | – | – | – | – | – | – | – | – | – | – | – |

### At true quality 0.95

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.784 | 791 | 181 | 19.7 | 0.678 | 0.82 | 0.9 | 0.28 | 1.87 | 0.979 | 0.735 |
| PMQ | 0.644 | 8.8e+03 | 639 | 16.2 | 0.631 | 0.824 | 0.895 | 0.155 | 1.86 | 0.969 | 0.76 |
| PME | 0.653 | 9.16e+03 | 670 | 16 | 0.659 | 0.824 | 0.894 | 0.123 | 1.87 | 0.967 | 0.733 |
| explicit-avgMaxProb | 0.564 | 4.82e+03 | 559 | 17.2 | 0.62 | 0.823 | 0.89 | 0.313 | 1.97 | 0.971 | 0.815 |
| explicit-l2 | 0.651 | 1.04e+04 | 718 | 15.8 | 0.66 | 0.826 | 0.893 | 0.117 | 1.91 | 0.971 | 0.775 |
| explicit-entropy | 0.693 | 2.15e+03 | 532 | 16.3 | 0.726 | 0.829 | 0.901 | 0.13 | 1.88 | 0.96 | 0.746 |
| explicit-support | 0.9 | 2.2e+03 | 453 | 18.4 | 0.729 | 0.83 | 0.893 | 0.273 | 1.75 | 0.862 | 0.664 |

### Summary: best family per desideratum at matched quality

"explicit beats PM" compares the best explicit program with the better of PM-Q and PM-E.

| true quality | desideratum | best family | best explicit | explicit beats PM |
|---|---|---|---|---|
| 0.85 | manipulationGain | PLRA | explicit-avgMaxProb | yes |
| 0.85 | regionDiversity | PLRA | explicit-l2 | yes |
| 0.85 | seniorCoverage | PLRA | explicit-l2 | yes |
| 0.85 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |
| 0.85 | groupMass | PMQ | explicit-l2 | no |
| 0.85 | groupHitProb | PMQ | explicit-l2 | no |
| 0.85 | groupMajorityProb | PLRA | explicit-l2 | no |
| 0.9 | manipulationGain | PLRA | explicit-avgMaxProb | yes |
| 0.9 | regionDiversity | explicit-entropy | explicit-entropy | yes |
| 0.9 | seniorCoverage | PLRA | explicit-entropy | yes |
| 0.9 | reviewerSetCollision | PMQ | explicit-l2 | no |
| 0.9 | groupMass | PME | explicit-l2 | no |
| 0.9 | groupHitProb | explicit-entropy | explicit-entropy | yes |
| 0.9 | groupMajorityProb | PME | explicit-l2 | no |
| 0.95 | manipulationGain | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.95 | regionDiversity | explicit-support | explicit-support | yes |
| 0.95 | seniorCoverage | explicit-entropy | explicit-entropy | yes |
| 0.95 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |
| 0.95 | groupMass | explicit-support | explicit-support | yes |
| 0.95 | groupHitProb | explicit-support | explicit-support | yes |
| 0.95 | groupMajorityProb | explicit-support | explicit-support | yes |


## aamas2016

1 instances. Every value is interpolated at the given true quality; mean ± 95% CI over instances. Directions: avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), manipulationGain (lower = better), regionDiversity (higher = better), seniorCoverage (higher = better), reviewerSetCollision (lower = better), groupMass (lower = better), groupHitProb (lower = better), groupMajorityProb (lower = better).

### At true quality 0.85

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.572 | 2.33e+03 | 744 | 27.5 | 0.572 | 0.836 | 0.894 | 0.118 | 1.72 | 0.98 | 0.656 |
| PMQ | 0.571 | 3.87e+04 | 2.4e+03 | 21.5 | 0.661 | 0.836 | 0.898 | 0.0363 | 1.8 | 0.964 | 0.689 |
| PME | 0.588 | 4.01e+04 | 2.53e+03 | 21.2 | 0.711 | 0.837 | 0.898 | 0.0456 | 1.88 | 0.959 | 0.712 |
| explicit-avgMaxProb | 0.437 | 2.21e+04 | 2.16e+03 | 24 | 0.505 | 0.831 | 0.902 | 0.204 | 2.41 | 0.989 | 0.865 |
| explicit-l2 | 0.59 | 4.6e+04 | 2.81e+03 | 20.7 | 0.756 | 0.839 | 0.898 | 0.0447 | 2.02 | 0.99 | 0.785 |
| explicit-entropy | 0.648 | 8.51e+03 | 1.93e+03 | 22.9 | 0.92 | 0.84 | 0.902 | 0.0717 | 2.26 | 0.961 | 0.797 |
| explicit-support | – | – | – | – | – | – | – | – | – | – | – |

### At true quality 0.9

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.683 | 2.22e+03 | 603 | 29.4 | 0.683 | 0.828 | 0.905 | 0.161 | 1.97 | 1 | 0.77 |
| PMQ | 0.676 | 3.19e+04 | 1.98e+03 | 24.2 | 0.77 | 0.828 | 0.901 | 0.105 | 2.04 | 0.986 | 0.792 |
| PME | 0.686 | 3.33e+04 | 2.1e+03 | 23.8 | 0.81 | 0.83 | 0.901 | 0.0863 | 2.07 | 0.978 | 0.788 |
| explicit-avgMaxProb | 0.54 | 1.71e+04 | 1.72e+03 | 26.6 | 0.668 | 0.827 | 0.907 | 0.316 | 2.61 | 1 | 0.92 |
| explicit-l2 | 0.682 | 3.95e+04 | 2.43e+03 | 23.2 | 0.875 | 0.832 | 0.899 | 0.0785 | 2.23 | 0.997 | 0.871 |
| explicit-entropy | 0.707 | 7.15e+03 | 1.67e+03 | 24.5 | 0.943 | 0.832 | 0.899 | 0.12 | 2.47 | 0.998 | 0.896 |
| explicit-support | 0.762 | 7.35e+03 | 1.56e+03 | 26.5 | 0.982 | 0.83 | 0.9 | 0.25 | 2.61 | 1 | 0.993 |

### At true quality 0.95

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.829 | 1.85e+03 | 382 | 32 | 0.829 | 0.818 | 0.918 | 0.34 | 2.26 | 1 | 0.909 |
| PMQ | 0.791 | 2.49e+04 | 1.54e+03 | 27.2 | 0.882 | 0.821 | 0.906 | 0.195 | 2.29 | 0.994 | 0.868 |
| PME | 0.784 | 2.66e+04 | 1.68e+03 | 26.5 | 0.91 | 0.822 | 0.903 | 0.127 | 2.26 | 0.998 | 0.864 |
| explicit-avgMaxProb | 0.658 | 1.21e+04 | 1.22e+03 | 29.4 | 0.915 | 0.82 | 0.911 | 0.452 | 2.61 | 1 | 0.933 |
| explicit-l2 | 0.779 | 3.15e+04 | 1.9e+03 | 26.1 | 0.961 | 0.824 | 0.904 | 0.155 | 2.46 | 1 | 0.918 |
| explicit-entropy | 0.787 | 5.49e+03 | 1.29e+03 | 26.8 | 1 | 0.823 | 0.907 | 0.2 | 2.56 | 1 | 0.934 |
| explicit-support | 0.864 | 5.49e+03 | 1.1e+03 | 29.4 | 0.992 | 0.819 | 0.908 | 0.37 | 2.59 | 1 | 0.965 |

### Summary: best family per desideratum at matched quality

"explicit beats PM" compares the best explicit program with the better of PM-Q and PM-E.

| true quality | desideratum | best family | best explicit | explicit beats PM |
|---|---|---|---|---|
| 0.85 | manipulationGain | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | regionDiversity | explicit-entropy | explicit-entropy | yes |
| 0.85 | seniorCoverage | explicit-entropy | explicit-entropy | yes |
| 0.85 | reviewerSetCollision | PMQ | explicit-l2 | no |
| 0.85 | groupMass | PLRA | explicit-l2 | no |
| 0.85 | groupHitProb | PME | explicit-entropy | no |
| 0.85 | groupMajorityProb | PLRA | explicit-l2 | no |
| 0.9 | manipulationGain | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.9 | regionDiversity | explicit-entropy | explicit-entropy | yes |
| 0.9 | seniorCoverage | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.9 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |
| 0.9 | groupMass | PLRA | explicit-l2 | no |
| 0.9 | groupHitProb | PME | explicit-l2 | no |
| 0.9 | groupMajorityProb | PLRA | explicit-l2 | no |
| 0.95 | manipulationGain | PLRA | explicit-avgMaxProb | no |
| 0.95 | regionDiversity | explicit-l2 | explicit-l2 | yes |
| 0.95 | seniorCoverage | PLRA | explicit-avgMaxProb | yes |
| 0.95 | reviewerSetCollision | PME | explicit-l2 | no |
| 0.95 | groupMass | PME | explicit-l2 | no |
| 0.95 | groupHitProb | PMQ | explicit-avgMaxProb | no |
| 0.95 | groupMajorityProb | PME | explicit-l2 | no |


## aamas2015

1 instances. Every value is interpolated at the given true quality; mean ± 95% CI over instances. Directions: avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), manipulationGain (lower = better), regionDiversity (higher = better), seniorCoverage (higher = better), reviewerSetCollision (lower = better), groupMass (lower = better), groupHitProb (lower = better), groupMajorityProb (lower = better).

### At true quality 0.85

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.538 | 3.45e+03 | 1.15e+03 | 31.4 | 0.538 | 0.826 | 0.897 | 0.121 | 1.57 | 0.972 | 0.551 |
| PMQ | 0.536 | 5.24e+04 | 3.36e+03 | 24.6 | 0.55 | 0.831 | 0.899 | 0.0323 | 1.45 | 0.928 | 0.484 |
| PME | 0.555 | 5.73e+04 | 3.54e+03 | 24.3 | 0.573 | 0.833 | 0.899 | 0.0373 | 1.39 | 0.907 | 0.443 |
| explicit-avgMaxProb | 0.414 | 3.34e+04 | 3.01e+03 | 27.5 | 0.584 | 0.824 | 0.9 | 0.157 | 1.58 | 0.956 | 0.536 |
| explicit-l2 | 0.559 | 6.88e+04 | 3.94e+03 | 23.8 | 0.61 | 0.839 | 0.897 | 0.0366 | 1.53 | 0.924 | 0.527 |
| explicit-entropy | – | – | – | – | – | – | – | – | – | – | – |
| explicit-support | – | – | – | – | – | – | – | – | – | – | – |

### At true quality 0.9

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.655 | 3.07e+03 | 872 | 34.2 | 0.655 | 0.818 | 0.903 | 0.145 | 1.78 | 0.963 | 0.675 |
| PMQ | 0.646 | 4.1e+04 | 2.78e+03 | 27.8 | 0.631 | 0.826 | 0.902 | 0.0884 | 1.61 | 0.956 | 0.59 |
| PME | 0.66 | 4.48e+04 | 2.93e+03 | 27.5 | 0.636 | 0.827 | 0.902 | 0.0779 | 1.57 | 0.936 | 0.55 |
| explicit-avgMaxProb | 0.506 | 2.67e+04 | 2.49e+03 | 30.4 | 0.604 | 0.82 | 0.9 | 0.258 | 1.68 | 0.955 | 0.601 |
| explicit-l2 | 0.655 | 5.66e+04 | 3.36e+03 | 26.8 | 0.687 | 0.833 | 0.9 | 0.0673 | 1.65 | 0.941 | 0.628 |
| explicit-entropy | 0.71 | 1.02e+04 | 2.33e+03 | 28.9 | 0.757 | 0.835 | 0.897 | 0.111 | 1.71 | 0.948 | 0.642 |
| explicit-support | 0.782 | 1.04e+04 | 2.23e+03 | 30.8 | 0.652 | 0.838 | 0.901 | 0.17 | 1.84 | 0.821 | 0.692 |

### At true quality 0.95

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.812 | 2.64e+03 | 568 | 37.3 | 0.752 | 0.812 | 0.907 | 0.32 | 1.87 | 0.97 | 0.666 |
| PMQ | 0.772 | 3.16e+04 | 2.21e+03 | 31.4 | 0.714 | 0.822 | 0.906 | 0.173 | 1.76 | 0.964 | 0.682 |
| PME | 0.769 | 3.27e+04 | 2.31e+03 | 30.9 | 0.71 | 0.821 | 0.905 | 0.138 | 1.76 | 0.962 | 0.662 |
| explicit-avgMaxProb | 0.627 | 2.1e+04 | 1.91e+03 | 33.8 | 0.625 | 0.815 | 0.9 | 0.42 | 1.88 | 0.964 | 0.747 |
| explicit-l2 | 0.763 | 4.38e+04 | 2.66e+03 | 30.4 | 0.786 | 0.828 | 0.902 | 0.152 | 1.85 | 0.961 | 0.727 |
| explicit-entropy | 0.786 | 8.14e+03 | 1.87e+03 | 31.5 | 0.801 | 0.828 | 0.899 | 0.197 | 2 | 0.948 | 0.75 |
| explicit-support | 0.85 | 8.16e+03 | 1.66e+03 | 34 | 0.699 | 0.832 | 0.903 | 0.327 | 2.13 | 0.972 | 0.792 |

### Summary: best family per desideratum at matched quality

"explicit beats PM" compares the best explicit program with the better of PM-Q and PM-E.

| true quality | desideratum | best family | best explicit | explicit beats PM |
|---|---|---|---|---|
| 0.85 | manipulationGain | PLRA | explicit-avgMaxProb | no |
| 0.85 | regionDiversity | explicit-l2 | explicit-l2 | yes |
| 0.85 | seniorCoverage | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | reviewerSetCollision | PMQ | explicit-l2 | no |
| 0.85 | groupMass | PME | explicit-l2 | no |
| 0.85 | groupHitProb | PME | explicit-l2 | no |
| 0.85 | groupMajorityProb | PME | explicit-l2 | no |
| 0.9 | manipulationGain | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.9 | regionDiversity | explicit-support | explicit-support | yes |
| 0.9 | seniorCoverage | PLRA | explicit-support | no |
| 0.9 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |
| 0.9 | groupMass | PME | explicit-l2 | no |
| 0.9 | groupHitProb | explicit-support | explicit-support | yes |
| 0.9 | groupMajorityProb | PME | explicit-avgMaxProb | no |
| 0.95 | manipulationGain | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.95 | regionDiversity | explicit-support | explicit-support | yes |
| 0.95 | seniorCoverage | PLRA | explicit-support | no |
| 0.95 | reviewerSetCollision | PME | explicit-l2 | no |
| 0.95 | groupMass | PME | explicit-l2 | no |
| 0.95 | groupHitProb | explicit-entropy | explicit-entropy | yes |
| 0.95 | groupMajorityProb | PME | explicit-l2 | no |


## iclr2018

1 instances. Every value is interpolated at the given true quality; mean ± 95% CI over instances. Directions: avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), manipulationGain (lower = better), regionDiversity (higher = better), seniorCoverage (higher = better), reviewerSetCollision (lower = better), groupMass (lower = better), groupHitProb (lower = better), groupMajorityProb (lower = better).

### At true quality 0.85

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.322 | 8.71e+03 | 3.15e+03 | 29.5 | 0.322 | 0.77 | 0.887 | 0.017 | 0.966 | 0.702 | 0.236 |
| PMQ | 0.372 | 2.46e+04 | 4.97e+03 | 23.6 | 0.817 | 0.774 | 0.885 | 0.00587 | 2.37 | 0.992 | 0.864 |
| PME | 0.383 | 2.98e+04 | 5.29e+03 | 23.1 | 1 | 0.775 | 0.885 | 0.00757 | 2.96 | 1 | 0.998 |
| explicit-avgMaxProb | 0.247 | 1.66e+04 | 4.41e+03 | 25.9 | 1 | 0.772 | 0.878 | 0.0471 | 3 | 1 | 1 |
| explicit-l2 | 0.38 | 4.21e+04 | 5.83e+03 | 22.3 | 1 | 0.775 | 0.883 | 0.00739 | 3 | 1 | 1 |
| explicit-entropy | 0.422 | 2.22e+04 | 5.22e+03 | 24.3 | 1 | 0.775 | 0.88 | 0.0176 | 3 | 1 | 1 |
| explicit-support | 0.467 | 2.26e+04 | 5.11e+03 | 26.8 | 1 | 0.774 | 0.879 | 0.0305 | 3 | 1 | 1 |

### At true quality 0.9

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.47 | 6.01e+03 | 2.11e+03 | 35.6 | 0.47 | 0.764 | 0.88 | 0.097 | 1.41 | 0.885 | 0.448 |
| PMQ | 0.519 | 1.73e+04 | 3.94e+03 | 28.7 | 0.957 | 0.769 | 0.884 | 0.0266 | 2.81 | 1 | 0.985 |
| PME | 0.511 | 1.94e+04 | 4.2e+03 | 27.8 | 1 | 0.77 | 0.883 | 0.0179 | 3 | 1 | 1 |
| explicit-avgMaxProb | 0.358 | 1.12e+04 | 3.33e+03 | 31.2 | 1 | 0.765 | 0.88 | 0.0959 | 3 | 1 | 1 |
| explicit-l2 | 0.515 | 2.64e+04 | 4.6e+03 | 27.4 | 1 | 0.77 | 0.882 | 0.0252 | 3 | 1 | 1 |
| explicit-entropy | 0.592 | 1.86e+04 | 4.43e+03 | 29.2 | 1 | 0.77 | 0.879 | 0.0426 | 3 | 1 | 1 |
| explicit-support | 0.662 | 1.91e+04 | 4.25e+03 | 32.2 | 1 | 0.77 | 0.877 | 0.0714 | 3 | 1 | 1 |

### At true quality 0.95

| family | avgMaxProb | supportSize | entropy | l2Norm | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.686 | 4.56e+03 | 1.24e+03 | 42.3 | 0.686 | 0.758 | 0.881 | 0.163 | 2.06 | 1 | 0.862 |
| PMQ | 0.707 | 1.1e+04 | 2.76e+03 | 35.1 | 1 | 0.764 | 0.881 | 0.0874 | 3 | 1 | 1 |
| PME | 0.716 | 1.2e+04 | 2.89e+03 | 34.8 | 1 | 0.764 | 0.882 | 0.0733 | 3 | 1 | 1 |
| explicit-avgMaxProb | 0.538 | 6.92e+03 | 2.09e+03 | 38.2 | 1 | 0.758 | 0.879 | 0.239 | 3 | 1 | 1 |
| explicit-l2 | 0.706 | 1.47e+04 | 3.17e+03 | 34.2 | 1 | 0.765 | 0.882 | 0.0795 | 3 | 1 | 1 |
| explicit-entropy | 0.791 | 1.36e+04 | 3.22e+03 | 35.8 | 1 | 0.765 | 0.882 | 0.118 | 3 | 1 | 1 |
| explicit-support | 0.849 | 1.44e+04 | 3.06e+03 | 38.6 | 1 | 0.766 | 0.879 | 0.159 | 3 | 1 | 1 |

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
| 0.9 | regionDiversity | PME | explicit-entropy | no |
| 0.9 | seniorCoverage | PMQ | explicit-l2 | no |
| 0.9 | reviewerSetCollision | PME | explicit-l2 | no |
| 0.9 | groupMass | PLRA | explicit-l2 | no |
| 0.9 | groupHitProb | PLRA | explicit-avgMaxProb | no |
| 0.9 | groupMajorityProb | PLRA | explicit-avgMaxProb | no |
| 0.95 | manipulationGain | PLRA | explicit-l2 | no |
| 0.95 | regionDiversity | explicit-support | explicit-support | yes |
| 0.95 | seniorCoverage | PME | explicit-l2 | no |
| 0.95 | reviewerSetCollision | PME | explicit-l2 | no |
| 0.95 | groupMass | PLRA | explicit-l2 | no |
| 0.95 | groupHitProb | PLRA | explicit-avgMaxProb | no |
| 0.95 | groupMajorityProb | PLRA | explicit-avgMaxProb | no |

