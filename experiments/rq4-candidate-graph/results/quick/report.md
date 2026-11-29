# FIRM vs BvN

Quality = total similarity of the assignment relative to Default (1 = Default). Mean quality ± 95% CI over the runs (FIRM) or draws (BvN), where the run recorded its spread. Violations are per assignment, averaged over runs/draws.

## 1. Quality and rule violations

| dataset | objective | FIRM quality (mean / min) | BvN quality (mean / min) | FIRM violations | BvN violations |
|---|---|---|---|---|---|
| synthetic mixed | PLRA | 0.897 / 0.891 | 0.954 / 0.948 | 0 | 86.3 |
| synthetic mixed | PM | 0.896 / 0.894 | 0.916 / 0.905 | 0 | 83.4 |
| synthetic mixed | RAMP | 0.892 / 0.887 | 0.945 / 0.939 | 0 | 48 |

## 2. Violations per assignment, by rule

region = papers with two reviewers from one region; seniority = papers with no senior; coauthor = coauthor pairs on one paper; twoCycle = pairs of authors reviewing each other.

| dataset | objective | pipeline | demand | capacity | conflict | region | seniority | coauthor | twoCycle |
|---|---|---|---|---|---|---|---|---|---|
| synthetic mixed | PLRA | BvN | 0 | 0 | 0 | 54.2 | 10.1 | 11.7 | 10.3 |
| synthetic mixed | PLRA | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| synthetic mixed | PM | BvN | 0 | 0 | 0 | 54.8 | 9.55 | 9.1 | 9.95 |
| synthetic mixed | PM | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| synthetic mixed | RAMP | BvN | 0 | 0 | 0 | 36.5 | 8.55 | 0.55 | 2.4 |
| synthetic mixed | RAMP | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## 3. FIRM's measured quantities

| dataset | objective | gamma (measured / Thm 2 bound) | delta (measured) | graphs per run | 2-cycle constraints (mean / Lemma 4 bound) | coauthor constraints (mean / bound) | X2 | Xco | MILP variables | Stage A s | MILP s | run s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| synthetic mixed | PLRA | 1 / 0.922 | 0 | 1 | 98.3 / 95.8 | 116 / 128 | 5.98 | 7.98 | 1.44e+03 | 0.101 | 0.0107 | 0.0232 |
| synthetic mixed | PM | 1 / 0.922 | 0 | 1 | 99 / 96.4 | 135 / 128 | 6.03 | 8.01 | 1.44e+03 | 0.166 | 0.0104 | 0.024 |
| synthetic mixed | RAMP | 1 / 0.922 | 0 | 1 | 96 / 91.5 | 121 / 128 | 5.72 | 7.98 | 1.44e+03 | 0.336 | 0.0107 | 0.023 |
