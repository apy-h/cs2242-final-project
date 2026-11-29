# RQ2 report: preflib-hotcrp

Directions: trueQuality (higher = better), reportedQuality (higher = better), coverage (higher = better), conflictMass (lower = better), avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), regionDiversity (higher = better), seniorCoverage (higher = better), coauthorCoReviews (lower = better), twoCycles (lower = better).

## Quality loss (1 - trueQuality) by dataset group

How much true quality each method gives up relative to the best possible assignment.

| method | aamas2015 | iclr2018 | preflib1 | preflib2 | preflib3 | synthetic bids | synthetic mixed | synthetic text |
|---|---|---|---|---|---|---|---|---|
| Default | 0 | 0 | 0 | 0 | 0 | 0.0934 | 0.0589 | 0.0168 |
| MILP | 0.0305 | 0.0474 | 0.0144 | 0.0109 | 0.00668 | 0.105 | 0.0906 | 0.0482 |
| HotCRP | 0.0483 | 0.633 | 0.00823 | 0.00543 | 0.0379 | 0.102 | 0.08 | 0.0438 |
| PM-Q (Q=0.5) | 0.175 | 0.296 | 0.171 | 0.169 | 0.156 | 0.125 | 0.103 | 0.115 |
| PM-Q (Q=0.9) | 0.13 | 0.137 | 0.0994 | 0.1 | 0.09 | 0.11 | 0.1 | 0.115 |
| RAMP (Q=0.5) | 0.195 | 0.289 | 0.184 | 0.182 | 0.161 | 0.131 | 0.104 | 0.0614 |
| RAMP (Q=0.9) | 0.086 | 0.0629 | 0.0537 | 0.0651 | 0.034 | 0.105 | 0.0878 | 0.0463 |

## aamas2015 (613 papers x 201 reviewers)

| method | n | trueQuality | reportedQuality | coverage | conflictMass | avgMaxProb | supportSize | entropy | l2Norm | regionDiversity | seniorCoverage | coauthorCoReviews | twoCycles | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Default | 1 | 1 | 1 | 1 | 0 | 1 | 1.84e+03 | 0 | 42.9 | 0.75 | 0.899 | 56 | 54 | 0.369 |
| MILP | 1 | 0.97 | 0.97 | 1 | 0 | 1 | 1.84e+03 | 0 | 42.9 | 0.868 | 0.984 | 33 | 7 | 127 |
| HotCRP | 1 | 0.952 | 0.952 | 1 | 0 | 1 | 1.84e+03 | 0 | 42.9 | 0.749 | 0.884 | 37 | 47 | 3.69 |
| PM-Q (Q=0.5) | 1 | 0.825 | 0.825 | 1 | 2.08e-08 | 0.467 | 5.49e+04 | 3.44e+03 | 23.9 | 0.767 | 0.894 | 51 | 57.1 | 1.49 |
| PM-Q (Q=0.9) | 1 | 0.87 | 0.87 | 1 | 1.06e-09 | 0.571 | 4.66e+04 | 3.12e+03 | 25.7 | 0.763 | 0.901 | 55.1 | 55.5 | 1.5 |
| RAMP (Q=0.5) | 1 | 0.805 | 0.805 | 1 | 0 | 0.471 | 8.85e+03 | 2.38e+03 | 25 | 0.874 | 0.904 | 6 | 3.93 | 14.7 |
| RAMP (Q=0.9) | 1 | 0.914 | 0.914 | 1 | 0 | 0.793 | 6.81e+03 | 1.61e+03 | 32.1 | 0.838 | 0.912 | 4.4 | 3.1 | 15.7 |

## iclr2018 (911 papers x 2435 reviewers)

| method | n | trueQuality | reportedQuality | coverage | conflictMass | avgMaxProb | supportSize | entropy | l2Norm | regionDiversity | seniorCoverage | coauthorCoReviews | twoCycles | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Default | 1 | 1 | 1 | 1 | 0 | 1 | 2.73e+03 | 0 | 52.3 | 0.714 | 0.87 | 44 | 39 | 8.46 |
| MILP | 1 | 0.953 | 0.953 | 1 | 0 | 1 | 2.73e+03 | 0 | 52.3 | 0.92 | 0.992 | 2 | 31 | 53.5 |
| HotCRP | 1 | 0.367 | 0.367 | 1 | 0 | 1 | 2.73e+03 | 0 | 52.3 | 0.74 | 0.898 | 9 | 6 | 94 |
| PM-Q (Q=0.5) | 1 | 0.704 | 0.704 | 1 | 1.59e-11 | 0.474 | 1.74e+04 | 3.91e+03 | 28.6 | 0.732 | 0.884 | 37.2 | 34.5 | 31.4 |
| PM-Q (Q=0.9) | 1 | 0.863 | 0.863 | 1 | 1.32e-11 | 0.671 | 1.5e+04 | 3.22e+03 | 33.9 | 0.725 | 0.883 | 37.9 | 34.5 | 35.7 |
| RAMP (Q=0.5) | 1 | 0.711 | 0.711 | 1 | 0 | 0.5 | 7.4e+03 | 2.43e+03 | 34.5 | 0.913 | 0.893 | 8.9 | 34.3 | 12.8 |
| RAMP (Q=0.9) | 1 | 0.937 | 0.937 | 1 | 0 | 0.887 | 5.48e+03 | 1.25e+03 | 44.2 | 0.876 | 0.88 | 37.1 | 32 | 13.2 |

## preflib1 (54 papers x 31 reviewers)

| method | n | trueQuality | reportedQuality | coverage | conflictMass | avgMaxProb | supportSize | entropy | l2Norm | regionDiversity | seniorCoverage | coauthorCoReviews | twoCycles | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Default | 1 | 1 | 1 | 1 | 0 | 1 | 162 | 0 | 12.7 | 0.852 | 0.889 | 12 | 9 | 0.0051 |
| MILP | 1 | 0.986 | 0.986 | 1 | 0 | 1 | 162 | 0 | 12.7 | 0.944 | 1 | 0 | 4 | 2.54 |
| HotCRP | 1 | 0.992 | 0.992 | 1 | 0 | 1 | 162 | 0 | 12.7 | 0.821 | 0.852 | 9 | 9 | 0.0298 |
| PM-Q (Q=0.5) | 1 | 0.829 | 0.829 | 1 | 1.14e-09 | 0.458 | 1.15e+03 | 238 | 7.11 | 0.814 | 0.861 | 10.7 | 8.2 | 0.0201 |
| PM-Q (Q=0.9) | 1 | 0.901 | 0.901 | 1 | 2.23e-10 | 0.596 | 1.04e+03 | 207 | 7.96 | 0.819 | 0.865 | 10.2 | 8.2 | 0.0185 |
| RAMP (Q=0.5) | 1 | 0.816 | 0.816 | 1 | 0 | 0.485 | 684 | 197 | 7.53 | 0.901 | 0.836 | 3.23 | 1.37 | 0.043 |
| RAMP (Q=0.9) | 1 | 0.946 | 0.946 | 1 | 0 | 0.833 | 512 | 130 | 9.61 | 0.889 | 0.859 | 1.57 | 0.767 | 0.0435 |

## preflib2 (52 papers x 24 reviewers)

| method | n | trueQuality | reportedQuality | coverage | conflictMass | avgMaxProb | supportSize | entropy | l2Norm | regionDiversity | seniorCoverage | coauthorCoReviews | twoCycles | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Default | 1 | 1 | 1 | 1 | 0 | 1 | 156 | 0 | 12.5 | 0.795 | 0.846 | 11 | 13 | 0.00436 |
| MILP | 1 | 0.989 | 0.989 | 1 | 0 | 1 | 156 | 0 | 12.5 | 0.91 | 0.923 | 0 | 8 | 1.83 |
| HotCRP | 1 | 0.995 | 0.995 | 1 | 0 | 1 | 156 | 0 | 12.5 | 0.808 | 0.885 | 11 | 13 | 0.0258 |
| PM-Q (Q=0.5) | 1 | 0.831 | 0.831 | 1 | 1.11e-10 | 0.487 | 694 | 175 | 7.73 | 0.807 | 0.913 | 11.3 | 12.2 | 0.0149 |
| PM-Q (Q=0.9) | 1 | 0.9 | 0.9 | 1 | 8.88e-10 | 0.631 | 560 | 143 | 8.56 | 0.803 | 0.894 | 10.6 | 12.3 | 0.0197 |
| RAMP (Q=0.5) | 1 | 0.818 | 0.818 | 1 | 0 | 0.5 | 443 | 143 | 8.17 | 0.881 | 0.942 | 2.67 | 4.4 | 0.0609 |
| RAMP (Q=0.9) | 1 | 0.935 | 0.935 | 1 | 0 | 0.854 | 355 | 89.1 | 10.1 | 0.856 | 0.923 | 1.57 | 4.57 | 0.0916 |

## preflib3 (176 papers x 146 reviewers)

| method | n | trueQuality | reportedQuality | coverage | conflictMass | avgMaxProb | supportSize | entropy | l2Norm | regionDiversity | seniorCoverage | coauthorCoReviews | twoCycles | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Default | 1 | 1 | 1 | 1 | 0 | 1 | 528 | 0 | 23 | 0.761 | 0.903 | 4 | 4 | 0.0709 |
| MILP | 1 | 0.993 | 0.993 | 1 | 0 | 1 | 528 | 0 | 23 | 0.9 | 0.96 | 0 | 0 | 3.87 |
| HotCRP | 1 | 0.962 | 0.962 | 1 | 0 | 1 | 528 | 0 | 23 | 0.761 | 0.892 | 7 | 9 | 0.529 |
| PM-Q (Q=0.5) | 1 | 0.844 | 0.844 | 1 | 8.69e-10 | 0.44 | 1.38e+04 | 929 | 13.1 | 0.775 | 0.892 | 3 | 3.6 | 0.304 |
| PM-Q (Q=0.9) | 1 | 0.91 | 0.91 | 1 | 6.33e-10 | 0.562 | 1.07e+04 | 769 | 14.7 | 0.768 | 0.884 | 3.6 | 3.37 | 0.315 |
| RAMP (Q=0.5) | 1 | 0.839 | 0.839 | 1 | 0 | 0.474 | 2.35e+03 | 647 | 13.7 | 0.882 | 0.889 | 0.0667 | 0.1 | 0.5 |
| RAMP (Q=0.9) | 1 | 0.966 | 0.966 | 1 | 0 | 0.767 | 1.63e+03 | 398 | 17.7 | 0.848 | 0.899 | 0.5 | 0.1 | 0.553 |

## synthetic bids (200 papers x 120 reviewers)

| method | n | trueQuality | reportedQuality | coverage | conflictMass | avgMaxProb | supportSize | entropy | l2Norm | regionDiversity | seniorCoverage | coauthorCoReviews | twoCycles | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Default | 3 | 0.907 | 1 | 1 | 0 | 1 | 600 | 0 | 24.5 | 0.718 | 0.89 | 20.3 | 27 | 0.0702 |
| MILP | 3 | 0.895 | 0.985 | 1 | 0 | 1 | 600 | 0 | 24.5 | 0.823 | 0.962 | 2.33 | 9.33 | 5.53 |
| HotCRP | 3 | 0.898 | 0.99 | 1 | 0 | 1 | 600 | 0 | 24.5 | 0.717 | 0.89 | 17.3 | 25.7 | 0.4 |
| PM-Q (Q=0.5) | 3 | 0.875 | 0.844 | 1 | 1.92e-06 | 0.489 | 2.54e+03 | 554 | 16.1 | 0.726 | 0.89 | 19.3 | 25.5 | 0.262 |
| PM-Q (Q=0.9) | 3 | 0.89 | 0.91 | 1 | 1.03e-05 | 0.619 | 1.7e+03 | 454 | 17.5 | 0.722 | 0.89 | 19.3 | 25.8 | 0.278 |
| RAMP (Q=0.5) | 3 | 0.869 | 0.844 | 1 | 0 | 0.499 | 1.47e+03 | 488 | 16.6 | 0.789 | 0.895 | 1.65 | 13.9 | 0.216 |
| RAMP (Q=0.9) | 3 | 0.895 | 0.972 | 1 | 0 | 0.846 | 1.06e+03 | 256 | 20.6 | 0.764 | 0.893 | 2.49 | 7.1 | 0.161 |

## synthetic mixed (200 papers x 120 reviewers)

| method | n | trueQuality | reportedQuality | coverage | conflictMass | avgMaxProb | supportSize | entropy | l2Norm | regionDiversity | seniorCoverage | coauthorCoReviews | twoCycles | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Default | 3 | 0.941 | 1 | 1 | 0 | 1 | 600 | 0 | 24.5 | 0.743 | 0.893 | 41.3 | 39.7 | 0.075 |
| MILP | 3 | 0.909 | 0.965 | 1 | 0 | 1 | 600 | 0 | 24.5 | 0.869 | 0.97 | 7 | 17.7 | 9.65 |
| HotCRP | 3 | 0.92 | 0.97 | 1 | 0 | 1 | 600 | 0 | 24.5 | 0.736 | 0.893 | 37.3 | 41 | 0.376 |
| PM-Q (Q=0.5) | 3 | 0.897 | 0.871 | 1 | 4.97e-09 | 0.479 | 2.14e+03 | 642 | 15 | 0.745 | 0.888 | 34.4 | 34.7 | 0.351 |
| PM-Q (Q=0.9) | 3 | 0.9 | 0.883 | 1 | 1.87e-09 | 0.52 | 2.08e+03 | 621 | 15.3 | 0.747 | 0.889 | 35.6 | 35.1 | 0.283 |
| RAMP (Q=0.5) | 3 | 0.896 | 0.881 | 1 | 0 | 0.5 | 1.47e+03 | 494 | 16.5 | 0.811 | 0.891 | 3.63 | 16.7 | 0.18 |
| RAMP (Q=0.9) | 3 | 0.912 | 0.952 | 1 | 0 | 0.862 | 1.15e+03 | 293 | 20.1 | 0.8 | 0.885 | 2.7 | 9.27 | 0.176 |

## synthetic text (200 papers x 120 reviewers)

| method | n | trueQuality | reportedQuality | coverage | conflictMass | avgMaxProb | supportSize | entropy | l2Norm | regionDiversity | seniorCoverage | coauthorCoReviews | twoCycles | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Default | 3 | 0.983 | 1 | 1 | 0 | 1 | 600 | 0 | 24.5 | 0.718 | 0.88 | 49.7 | 44.7 | 0.0661 |
| MILP | 3 | 0.952 | 0.971 | 1 | 0 | 1 | 600 | 0 | 24.5 | 0.929 | 0.995 | 1.67 | 42.3 | 17.4 |
| HotCRP | 3 | 0.956 | 0.975 | 1 | 0 | 1 | 600 | 0 | 24.5 | 0.732 | 0.875 | 48 | 49.7 | 0.389 |
| PM-Q (Q=0.5) | 3 | 0.885 | 0.912 | 1 | 1.87e-10 | 0.312 | 4.09e+03 | 1.01e+03 | 11.2 | 0.757 | 0.889 | 39.8 | 37.5 | 0.261 |
| PM-Q (Q=0.9) | 3 | 0.885 | 0.912 | 1 | 4.14e-10 | 0.312 | 4.1e+03 | 1.01e+03 | 11.2 | 0.759 | 0.888 | 39.6 | 37.6 | 0.26 |
| RAMP (Q=0.5) | 3 | 0.939 | 0.959 | 1 | 0 | 0.498 | 1.83e+03 | 599 | 15.4 | 0.836 | 0.883 | 21.3 | 44.6 | 0.128 |
| RAMP (Q=0.9) | 3 | 0.954 | 0.973 | 1 | 0 | 0.694 | 1.68e+03 | 516 | 16.9 | 0.837 | 0.883 | 28.9 | 45.6 | 0.146 |
