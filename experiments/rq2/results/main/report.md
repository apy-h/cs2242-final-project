# RQ2 report: main

Directions: trueQuality (higher = better), reportedQuality (higher = better), coverage (higher = better), conflictMass (lower = better), avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), regionDiversity (higher = better), seniorCoverage (higher = better), coauthorCoReviews (lower = better), twoCycles (lower = better).

## Quality loss (1 - trueQuality) by dataset group

How much true quality each method gives up relative to the best possible assignment.

| method | aamas2015 | iclr2018 | synthetic bids | synthetic mixed | synthetic text |
|---|---|---|---|---|---|
| Default | 0 | 0 | 0.0934 | 0.0589 | 0.0168 |
| MILP | 0.0305 | 0.0474 | 0.105 | 0.0906 | 0.0482 |
| PM-Q (Q=0.5) | 0.175 | 0.296 | 0.125 | 0.103 | 0.115 |
| PM-Q (Q=0.9) | 0.13 | 0.137 | 0.11 | 0.1 | 0.115 |
| RAMP (Q=0.5) | 0.195 | 0.289 | 0.131 | 0.104 | 0.0614 |
| RAMP (Q=0.9) | 0.086 | 0.0629 | 0.105 | 0.0878 | 0.0463 |

## aamas2015 (613 papers x 201 reviewers)

| method | n | trueQuality | reportedQuality | coverage | conflictMass | avgMaxProb | supportSize | entropy | l2Norm | regionDiversity | seniorCoverage | coauthorCoReviews | twoCycles | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Default | 1 | 1 | 1 | 1 | 0 | 1 | 1.84e+03 | 0 | 42.9 | 0.75 | 0.899 | 56 | 54 | 0.397 |
| MILP | 1 | 0.97 | 0.97 | 1 | 0 | 1 | 1.84e+03 | 0 | 42.9 | 0.868 | 0.984 | 33 | 7 | 118 |
| PM-Q (Q=0.5) | 1 | 0.825 | 0.825 | 1 | 2.08e-08 | 0.467 | 5.49e+04 | 3.44e+03 | 23.9 | 0.768 | 0.899 | 51.5 | 55.7 | 1.5 |
| PM-Q (Q=0.9) | 1 | 0.87 | 0.87 | 1 | 1.06e-09 | 0.571 | 4.66e+04 | 3.12e+03 | 25.7 | 0.762 | 0.902 | 51.8 | 56.1 | 1.72 |
| RAMP (Q=0.5) | 1 | 0.805 | 0.805 | 1 | 0 | 0.471 | 8.85e+03 | 2.38e+03 | 25 | 0.873 | 0.908 | 6.43 | 4.9 | 15.9 |
| RAMP (Q=0.9) | 1 | 0.914 | 0.914 | 1 | 0 | 0.793 | 6.81e+03 | 1.61e+03 | 32.1 | 0.838 | 0.911 | 4.43 | 3.03 | 16.6 |

## iclr2018 (911 papers x 2435 reviewers)

| method | n | trueQuality | reportedQuality | coverage | conflictMass | avgMaxProb | supportSize | entropy | l2Norm | regionDiversity | seniorCoverage | coauthorCoReviews | twoCycles | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Default | 1 | 1 | 1 | 1 | 0 | 1 | 2.73e+03 | 0 | 52.3 | 0.714 | 0.87 | 44 | 39 | 7.78 |
| MILP | 1 | 0.953 | 0.953 | 1 | 0 | 1 | 2.73e+03 | 0 | 52.3 | 0.92 | 0.992 | 2 | 31 | 49.9 |
| PM-Q (Q=0.5) | 1 | 0.704 | 0.704 | 1 | 1.59e-11 | 0.474 | 1.74e+04 | 3.91e+03 | 28.6 | 0.73 | 0.885 | 36.5 | 35.8 | 33 |
| PM-Q (Q=0.9) | 1 | 0.863 | 0.863 | 1 | 1.32e-11 | 0.671 | 1.5e+04 | 3.22e+03 | 33.9 | 0.725 | 0.885 | 38.6 | 33 | 30.9 |
| RAMP (Q=0.5) | 1 | 0.711 | 0.711 | 1 | 0 | 0.5 | 7.4e+03 | 2.43e+03 | 34.5 | 0.914 | 0.889 | 10.1 | 34.2 | 12.6 |
| RAMP (Q=0.9) | 1 | 0.937 | 0.937 | 1 | 0 | 0.887 | 5.48e+03 | 1.25e+03 | 44.2 | 0.876 | 0.877 | 37.7 | 32.2 | 13.2 |

## synthetic bids (200 papers x 120 reviewers)

| method | n | trueQuality | reportedQuality | coverage | conflictMass | avgMaxProb | supportSize | entropy | l2Norm | regionDiversity | seniorCoverage | coauthorCoReviews | twoCycles | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Default | 3 | 0.907 | 1 | 1 | 0 | 1 | 600 | 0 | 24.5 | 0.718 | 0.89 | 20.3 | 27 | 0.0738 |
| MILP | 3 | 0.895 | 0.985 | 1 | 0 | 1 | 600 | 0 | 24.5 | 0.823 | 0.962 | 2.33 | 9.33 | 5.26 |
| PM-Q (Q=0.5) | 3 | 0.875 | 0.844 | 1 | 1.92e-06 | 0.489 | 2.54e+03 | 554 | 16.1 | 0.727 | 0.89 | 19 | 25.4 | 0.255 |
| PM-Q (Q=0.9) | 3 | 0.89 | 0.91 | 1 | 1.03e-05 | 0.619 | 1.7e+03 | 454 | 17.5 | 0.722 | 0.89 | 19.6 | 26.2 | 0.26 |
| RAMP (Q=0.5) | 3 | 0.869 | 0.844 | 1 | 0 | 0.499 | 1.47e+03 | 488 | 16.6 | 0.789 | 0.897 | 1.65 | 13.9 | 0.165 |
| RAMP (Q=0.9) | 3 | 0.895 | 0.972 | 1 | 0 | 0.846 | 1.06e+03 | 256 | 20.6 | 0.764 | 0.893 | 2.44 | 7.26 | 0.167 |

## synthetic mixed (200 papers x 120 reviewers)

| method | n | trueQuality | reportedQuality | coverage | conflictMass | avgMaxProb | supportSize | entropy | l2Norm | regionDiversity | seniorCoverage | coauthorCoReviews | twoCycles | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Default | 3 | 0.941 | 1 | 1 | 0 | 1 | 600 | 0 | 24.5 | 0.743 | 0.893 | 41.3 | 39.7 | 0.0682 |
| MILP | 3 | 0.909 | 0.965 | 1 | 0 | 1 | 600 | 0 | 24.5 | 0.869 | 0.97 | 7 | 17.7 | 9.12 |
| PM-Q (Q=0.5) | 3 | 0.897 | 0.871 | 1 | 4.97e-09 | 0.479 | 2.14e+03 | 642 | 15 | 0.746 | 0.888 | 34.3 | 34.7 | 0.263 |
| PM-Q (Q=0.9) | 3 | 0.9 | 0.883 | 1 | 1.87e-09 | 0.52 | 2.08e+03 | 621 | 15.3 | 0.745 | 0.887 | 35.2 | 35.9 | 0.267 |
| RAMP (Q=0.5) | 3 | 0.896 | 0.881 | 1 | 0 | 0.5 | 1.47e+03 | 494 | 16.5 | 0.81 | 0.891 | 3.93 | 16.6 | 0.163 |
| RAMP (Q=0.9) | 3 | 0.912 | 0.952 | 1 | 0 | 0.862 | 1.15e+03 | 293 | 20.1 | 0.8 | 0.884 | 2.88 | 9.8 | 0.168 |

## synthetic text (200 papers x 120 reviewers)

| method | n | trueQuality | reportedQuality | coverage | conflictMass | avgMaxProb | supportSize | entropy | l2Norm | regionDiversity | seniorCoverage | coauthorCoReviews | twoCycles | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Default | 3 | 0.983 | 1 | 1 | 0 | 1 | 600 | 0 | 24.5 | 0.718 | 0.88 | 49.7 | 44.7 | 0.0669 |
| MILP | 3 | 0.952 | 0.971 | 1 | 0 | 1 | 600 | 0 | 24.5 | 0.929 | 0.995 | 1.67 | 42.3 | 19.4 |
| PM-Q (Q=0.5) | 3 | 0.885 | 0.912 | 1 | 1.87e-10 | 0.312 | 4.09e+03 | 1.01e+03 | 11.2 | 0.758 | 0.887 | 40 | 38 | 0.271 |
| PM-Q (Q=0.9) | 3 | 0.885 | 0.912 | 1 | 4.14e-10 | 0.312 | 4.1e+03 | 1.01e+03 | 11.2 | 0.756 | 0.889 | 40.3 | 37.2 | 0.263 |
| RAMP (Q=0.5) | 3 | 0.939 | 0.959 | 1 | 0 | 0.498 | 1.83e+03 | 599 | 15.4 | 0.836 | 0.882 | 21.1 | 44.9 | 0.14 |
| RAMP (Q=0.9) | 3 | 0.954 | 0.973 | 1 | 0 | 0.694 | 1.68e+03 | 516 | 16.9 | 0.838 | 0.883 | 29.3 | 46 | 0.14 |
