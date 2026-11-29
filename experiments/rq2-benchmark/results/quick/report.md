# RQ2 report: quick

Directions: trueQuality (higher = better), reportedQuality (higher = better), coverage (higher = better), conflictMass (lower = better), avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), regionDiversity (higher = better), seniorCoverage (higher = better), coauthorCoReviews (lower = better), twoCycles (lower = better).

Synthetic groups: mean ± 95% CI over seeds; real datasets (one run each): BvN-sampled metrics show their Monte Carlo 95% interval over draws.

## Quality loss (1 - trueQuality) by dataset group

How much true quality each method gives up relative to the best possible assignment.

| method | synthetic bids | synthetic mixed | synthetic text |
|---|---|---|---|
| Default | 0.0821 | 0.0433 | 0.0187 |
| MILP | 0.0947 | 0.0841 | 0.0509 |
| PM-Q (Q=0.5) | 0.183 | 0.152 | 0.157 |
| PM-Q (Q=0.9) | 0.137 | 0.121 | 0.148 |
| RAMP (Q=0.5) | 0.188 | 0.153 | 0.117 |
| RAMP (Q=0.9) | 0.114 | 0.081 | 0.0423 |

## synthetic bids (60 papers x 36 reviewers)

| method | n | trueQuality | reportedQuality | coverage | conflictMass | avgMaxProb | supportSize | entropy | l2Norm | regionDiversity | seniorCoverage | coauthorCoReviews | twoCycles | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Default | 1 | 0.918 | 1 | 1 | 0 | 1 | 180 | 0 | 13.4 | 0.683 | 0.983 | 16 | 10 | 0.00562 |
| MILP | 1 | 0.905 | 0.984 | 1 | 0 | 1 | 180 | 0 | 13.4 | 0.806 | 1 | 7 | 3 | 1.59 |
| PM-Q (Q=0.5) | 1 | 0.817 | 0.82 | 1 | 7.8e-07 | 0.499 | 655 | 166 | 8.86 | 0.767 | 0.988 | 8.2 | 6.7 | 0.0227 |
| PM-Q (Q=0.9) | 1 | 0.863 | 0.901 | 1 | 9.03e-08 | 0.648 | 485 | 132 | 9.76 | 0.739 | 0.982 | 11.3 | 7.45 | 0.0226 |
| RAMP (Q=0.5) | 1 | 0.812 | 0.819 | 1 | 0 | 0.5 | 454 | 148 | 9.11 | 0.816 | 0.99 | 2.45 | 3.65 | 0.0208 |
| RAMP (Q=0.9) | 1 | 0.886 | 0.958 | 1 | 0 | 0.853 | 320 | 74 | 11.4 | 0.785 | 0.978 | 3.6 | 2.95 | 0.0221 |

## synthetic mixed (60 papers x 36 reviewers)

| method | n | trueQuality | reportedQuality | coverage | conflictMass | avgMaxProb | supportSize | entropy | l2Norm | regionDiversity | seniorCoverage | coauthorCoReviews | twoCycles | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Default | 1 | 0.957 | 1 | 1 | 0 | 1 | 180 | 0 | 13.4 | 0.683 | 0.983 | 6 | 15 | 0.00556 |
| MILP | 1 | 0.916 | 0.973 | 1 | 0 | 1 | 180 | 0 | 13.4 | 0.794 | 1 | 0 | 7 | 1.33 |
| PM-Q (Q=0.5) | 1 | 0.848 | 0.839 | 1 | 1.27e-09 | 0.495 | 554 | 173 | 8.59 | 0.747 | 0.989 | 10.8 | 10.6 | 0.0222 |
| PM-Q (Q=0.9) | 1 | 0.879 | 0.879 | 1 | 2.67e-10 | 0.585 | 510 | 157 | 9.09 | 0.726 | 0.985 | 9.4 | 12.2 | 0.0224 |
| RAMP (Q=0.5) | 1 | 0.847 | 0.842 | 1 | 0 | 0.5 | 420 | 142 | 9.17 | 0.804 | 0.99 | 1.1 | 7.6 | 0.0216 |
| RAMP (Q=0.9) | 1 | 0.919 | 0.951 | 1 | 0 | 0.872 | 314 | 73.9 | 11.4 | 0.744 | 0.991 | 1.15 | 4.05 | 0.0231 |

## synthetic text (60 papers x 36 reviewers)

| method | n | trueQuality | reportedQuality | coverage | conflictMass | avgMaxProb | supportSize | entropy | l2Norm | regionDiversity | seniorCoverage | coauthorCoReviews | twoCycles | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Default | 1 | 0.981 | 1 | 1 | 0 | 1 | 180 | 0 | 13.4 | 0.694 | 1 | 21 | 10 | 0.00559 |
| MILP | 1 | 0.949 | 0.971 | 1 | 0 | 1 | 180 | 0 | 13.4 | 0.833 | 1 | 2 | 12 | 1.75 |
| PM-Q (Q=0.5) | 1 | 0.843 | 0.878 | 1 | 1.22e-09 | 0.45 | 760 | 218 | 7.71 | 0.759 | 0.977 | 12.7 | 8.15 | 0.025 |
| PM-Q (Q=0.9) | 1 | 0.852 | 0.887 | 1 | 2.04e-10 | 0.477 | 738 | 214 | 7.85 | 0.753 | 0.973 | 11.8 | 8.05 | 0.0227 |
| RAMP (Q=0.5) | 1 | 0.883 | 0.912 | 1 | 0 | 0.5 | 439 | 148 | 9.05 | 0.799 | 0.972 | 7.6 | 8.45 | 0.0176 |
| RAMP (Q=0.9) | 1 | 0.958 | 0.978 | 1 | 0 | 0.855 | 341 | 88 | 11 | 0.769 | 0.992 | 15.7 | 10.8 | 0.0152 |
