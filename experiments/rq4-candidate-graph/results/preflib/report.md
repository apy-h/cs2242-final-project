# Random candidate graph vs BvN

Quality = total similarity of the assignment relative to Default (1 = Default). Mean quality ± 95% CI over the runs (candidate graph) or draws (BvN), where the run recorded its spread. Violations are per assignment, averaged over runs/draws.

## 1. Quality and rule violations

| dataset | objective | candidate graph quality (mean / min) | BvN quality (mean / min) | candidate graph violations | BvN violations |
|---|---|---|---|---|---|
| preflib1 | PLRA | 0.765 / 0.722 | 0.831 / 0.794 | 0 | 40.1 |
| preflib1 | PM | 0.77 / 0.722 | 0.83 / 0.774 | 0 | 43.3 |
| preflib1 | RAMP | 0.781 / 0.712 | 0.815 / 0.774 | 0 | 21.6 |
| preflib2 | PLRA | 0.756 / 0.723 | 0.836 / 0.804 | 0 | 43.5 |
| preflib2 | PM | 0.75 / 0.71 | 0.834 / 0.79 | 0 | 46.6 |
| preflib2 | RAMP | 0.749 / 0.719 | 0.825 / 0.783 | 0 | 23.6 |
| preflib3 | PLRA | 0.773 / 0.742 | 0.847 / 0.827 | 0 | 103 |
| preflib3 | PM | 0.766 / 0.731 | 0.844 / 0.826 | 0 | 105 |
| preflib3 | RAMP | 0.771 / 0.751 | 0.839 / 0.822 | 0 | 66.5 |

## 2. Violations per assignment, by rule

region = papers with two reviewers from one region; seniority = papers with no senior; coauthor = coauthor pairs on one paper; twoCycle = pairs of authors reviewing each other.

| dataset | objective | pipeline | demand | capacity | conflict | region | seniority | coauthor | twoCycle |
|---|---|---|---|---|---|---|---|---|---|
| preflib1 | PLRA | BvN | 0 | 0 | 0 | 14.9 | 8.47 | 9.32 | 7.42 |
| preflib1 | PLRA | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| preflib1 | PM | BvN | 0 | 0 | 0 | 17.8 | 7.45 | 10.3 | 7.77 |
| preflib1 | PM | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| preflib1 | RAMP | BvN | 0 | 0 | 0 | 9.82 | 8.01 | 2.41 | 1.38 |
| preflib1 | RAMP | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| preflib2 | PLRA | BvN | 0 | 0 | 0 | 16.6 | 4.2 | 12.2 | 10.4 |
| preflib2 | PLRA | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| preflib2 | PM | BvN | 0 | 0 | 0 | 18 | 4.58 | 11.8 | 12.2 |
| preflib2 | PM | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| preflib2 | RAMP | BvN | 0 | 0 | 0 | 12.1 | 3.65 | 3.08 | 4.78 |
| preflib2 | RAMP | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| preflib3 | PLRA | BvN | 0 | 0 | 0 | 76.6 | 17.9 | 4.08 | 4.44 |
| preflib3 | PLRA | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| preflib3 | PM | BvN | 0 | 0 | 0 | 78.5 | 19 | 3.89 | 3.26 |
| preflib3 | PM | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| preflib3 | RAMP | BvN | 0 | 0 | 0 | 46.4 | 19.9 | 0.1 | 0.14 |
| preflib3 | RAMP | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## 3. The document's open quantities (Section 7, next steps)

| dataset | objective | gamma (measured / Thm 2 bound) | delta (measured) | graphs per run | 2-cycle constraints (mean / Lemma 4 bound) | coauthor constraints (mean / bound) | X2 | Xco | MILP variables | Stage A s | MILP s | run s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| preflib1 | PLRA | 1 / 0.922 | 0 | 1 | 121 / 117 | 198 / 213 | 7.31 | 13.3 | 648 | 0.069 | 0.00682 | 0.014 |
| preflib1 | PM | 1 / 0.922 | 0 | 1 | 119 / 115 | 207 / 213 | 7.16 | 13.3 | 648 | 0.0118 | 0.00565 | 0.012 |
| preflib1 | RAMP | 1 / 0.922 | 0 | 1 | 70 / 73.5 | 166 / 185 | 4.6 | 11.5 | 648 | 0.247 | 0.00544 | 0.0119 |
| preflib2 | PLRA | 1 / 0.762 | 0 | 1 | 120 / 121 | 158 / 167 | 13.5 | 18.6 | 468 | 0.00543 | 0.00574 | 0.0103 |
| preflib2 | PM | 1 / 0.762 | 0.0476 | 1.05 | 124 / 122 | 162 / 167 | 13.5 | 18.6 | 468 | 0.00942 | 0.00666 | 0.0119 |
| preflib2 | RAMP | 1 / 0.762 | 0 | 1 | 84.7 / 81.3 | 135 / 144 | 9.03 | 16 | 468 | 0.0449 | 0.00498 | 0.00952 |
| preflib3 | PLRA | 1 / 0.922 | 0 | 1 | 51 / 54.4 | 85.9 / 90.1 | 3.4 | 5.63 | 2.11e+03 | 0.074 | 0.0105 | 0.0262 |
| preflib3 | PM | 1 / 0.922 | 0 | 1 | 68 / 65.2 | 87 / 88.9 | 4.07 | 5.55 | 2.11e+03 | 0.248 | 0.0108 | 0.042 |
| preflib3 | RAMP | 1 / 0.922 | 0 | 1 | 1.95 / 2.06 | 114 / 115 | 0.129 | 7.22 | 2.11e+03 | 0.679 | 0.0115 | 0.0286 |
