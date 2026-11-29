# Random candidate graph vs BvN

Quality = total similarity of the assignment relative to Default (1 = Default). Mean quality ± 95% CI over the runs (candidate graph) or draws (BvN), where the run recorded its spread. Violations are per assignment, averaged over runs/draws.

## 1. Quality and rule violations

| dataset | objective | candidate graph quality (mean / min) | BvN quality (mean / min) | candidate graph violations | BvN violations |
|---|---|---|---|---|---|
| aamas2015 | PLRA | 0.767 / 0.759 | 0.831 / 0.821 | 0 | 453 |
| aamas2015 | PM | 0.764 / 0.754 | 0.826 / 0.814 | 0 | 449 |
| aamas2015 | RAMP | 0.762 / 0.75 | 0.806 / 0.796 | 0 | 230 |
| synthetic mixed | PLRA | 0.894 / 0.887 | 0.955 / 0.951 | 0 | 333 |
| synthetic mixed | PM | 0.894 / 0.887 | 0.915 / 0.907 | 0 | 318 |
| synthetic mixed | RAMP | 0.893 / 0.885 | 0.947 / 0.942 | 0 | 211 |

## 2. Violations per assignment, by rule

region = papers with two reviewers from one region; seniority = papers with no senior; coauthor = coauthor pairs on one paper; twoCycle = pairs of authors reviewing each other.

| dataset | objective | pipeline | demand | capacity | conflict | region | seniority | coauthor | twoCycle |
|---|---|---|---|---|---|---|---|---|---|
| aamas2015 | PLRA | BvN | 0 | 0 | 0 | 278 | 63.2 | 59.2 | 52.9 |
| aamas2015 | PLRA | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| aamas2015 | PM | BvN | 0 | 0 | 0 | 280 | 62.8 | 50.9 | 54.6 |
| aamas2015 | PM | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| aamas2015 | RAMP | BvN | 0 | 0 | 0 | 161 | 58.7 | 6.34 | 4.31 |
| aamas2015 | RAMP | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| synthetic mixed | PLRA | BvN | 0 | 0 | 0 | 235 | 55.9 | 21.4 | 20.7 |
| synthetic mixed | PLRA | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| synthetic mixed | PM | BvN | 0 | 0 | 0 | 222 | 57.1 | 19.5 | 19.2 |
| synthetic mixed | PM | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| synthetic mixed | RAMP | BvN | 0 | 0 | 0 | 152 | 53.5 | 1.3 | 4.32 |
| synthetic mixed | RAMP | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## 3. The document's open quantities (Section 7, next steps)

| dataset | objective | gamma (measured / Thm 2 bound) | delta (measured) | graphs per run | 2-cycle constraints (mean / Lemma 4 bound) | coauthor constraints (mean / bound) | X2 | Xco | MILP variables | Stage A s | MILP s | run s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| aamas2015 | PLRA | 1 / 0.922 | 0 | 1 | 751 / 744 | 774 / 804 | 46.5 | 50.2 | 7.36e+03 | 0.467 | 0.132 | 0.272 |
| aamas2015 | PM | 1 / 0.922 | 0 | 1 | 748 / 764 | 699 / 768 | 47.7 | 48 | 7.36e+03 | 3.4 | 0.0894 | 0.242 |
| aamas2015 | RAMP | 1 / 0.922 | 0 | 1 | 31.8 / 31.2 | 1.07e+03 / 1.11e+03 | 1.95 | 69.3 | 7.36e+03 | 10.7 | 0.086 | 0.152 |
| synthetic mixed | PLRA | 1 / 0.922 | 0 | 1 | 251 / 249 | 357 / 370 | 15.5 | 23.1 | 4.8e+03 | 0.514 | 0.0448 | 0.0818 |
| synthetic mixed | PM | 1 / 0.922 | 0 | 1 | 252 / 250 | 355 / 371 | 15.6 | 23.2 | 4.8e+03 | 3 | 0.0443 | 0.0907 |
| synthetic mixed | RAMP | 1 / 0.922 | 0 | 1 | 226 / 230 | 351 / 366 | 14.4 | 22.8 | 4.8e+03 | 2.16 | 0.0751 | 0.137 |
