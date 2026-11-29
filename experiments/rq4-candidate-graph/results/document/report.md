# Random candidate graph vs BvN

Quality = total similarity of the assignment relative to Default (1 = Default). Mean quality ± 95% CI over the runs (candidate graph) or draws (BvN), where the run recorded its spread. Violations are per assignment, averaged over runs/draws.

## 1. Quality and rule violations

| dataset | objective | candidate graph quality (mean / min) | BvN quality (mean / min) | candidate graph violations | BvN violations |
|---|---|---|---|---|---|
| aamas2015 | PLRA | 0.767 / 0.759 | 0.833 / 0.823 | 0 | 455 |
| aamas2015 | PM | 0.764 / 0.754 | 0.826 / 0.812 | 0 | 449 |
| aamas2015 | RAMP | 0.762 / 0.75 | 0.806 / 0.796 | 0 | 230 |
| iclr2018 | PLRA | 0.85 / 0.844 | 0.909 / 0.898 | 0 | 1.14e+03 |
| iclr2018 | PM | 0.85 / 0.843 | 0.855 / 0.845 | 0 | 984 |
| iclr2018 | RAMP | 0.849 / 0.842 | 0.888 / 0.881 | 0 | 570 |
| synthetic mixed | PLRA | 0.894 / 0.887 | 0.954 / 0.95 | 0 | 328 |
| synthetic mixed | PM | 0.894 / 0.887 | 0.915 / 0.906 | 0 | 318 |
| synthetic mixed | RAMP | 0.893 / 0.885 | 0.947 / 0.943 | 0 | 210 |

## 2. Violations per assignment, by rule

region = papers with two reviewers from one region; seniority = papers with no senior; coauthor = coauthor pairs on one paper; twoCycle = pairs of authors reviewing each other.

| dataset | objective | pipeline | demand | capacity | conflict | region | seniority | coauthor | twoCycle |
|---|---|---|---|---|---|---|---|---|---|
| aamas2015 | PLRA | BvN | 0 | 0 | 0 | 279 | 64 | 59 | 53.4 |
| aamas2015 | PLRA | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| aamas2015 | PM | BvN | 0 | 0 | 0 | 281 | 62.7 | 51.1 | 54.3 |
| aamas2015 | PM | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| aamas2015 | RAMP | BvN | 0 | 0 | 0 | 161 | 58.5 | 6.11 | 4.32 |
| aamas2015 | RAMP | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| iclr2018 | PLRA | BvN | 0 | 0 | 0 | 538 | 108 | 297 | 194 |
| iclr2018 | PLRA | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| iclr2018 | PM | BvN | 0 | 0 | 0 | 519 | 103 | 212 | 150 |
| iclr2018 | PM | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| iclr2018 | RAMP | BvN | 0 | 0 | 0 | 193 | 95.8 | 111 | 170 |
| iclr2018 | RAMP | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| synthetic mixed | PLRA | BvN | 0 | 0 | 0 | 232 | 54.5 | 20.4 | 20.5 |
| synthetic mixed | PLRA | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| synthetic mixed | PM | BvN | 0 | 0 | 0 | 222 | 56.9 | 20.1 | 18.9 |
| synthetic mixed | PM | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| synthetic mixed | RAMP | BvN | 0 | 0 | 0 | 151 | 53.3 | 1.13 | 4.35 |
| synthetic mixed | RAMP | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## 3. The document's open quantities (Section 7, next steps)

| dataset | objective | gamma (measured / Thm 2 bound) | delta (measured) | graphs per run | 2-cycle constraints (mean / Lemma 4 bound) | coauthor constraints (mean / bound) | X2 | Xco | MILP variables | Stage A s | MILP s | run s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| aamas2015 | PLRA | 1 / 0.922 | 0 | 1 | 751 / 744 | 774 / 804 | 46.5 | 50.2 | 7.36e+03 | 0.636 | 0.109 | 0.185 |
| aamas2015 | PM | 1 / 0.922 | 0 | 1 | 748 / 764 | 699 / 768 | 47.7 | 48 | 7.36e+03 | 1.69 | 0.0988 | 0.262 |
| aamas2015 | RAMP | 1 / 0.922 | 0 | 1 | 31.8 / 31.2 | 1.07e+03 / 1.11e+03 | 1.95 | 69.3 | 7.36e+03 | 13.4 | 0.111 | 0.204 |
| iclr2018 | PLRA | 1 / 0.922 | 0 | 1 | 1.34e+03 / 1.34e+03 | 2.38e+03 / 2.49e+03 | 83.5 | 156 | 1.09e+04 | 10.5 | 0.257 | 0.388 |
| iclr2018 | PM | 1 / 0.922 | 0 | 1 | 1.33e+03 / 1.33e+03 | 2.33e+03 / 2.44e+03 | 83.3 | 153 | 1.09e+04 | 55.3 | 0.262 | 0.424 |
| iclr2018 | RAMP | 1 / 0.922 | 0.0476 | 1.05 | 1.33e+03 / 1.34e+03 | 2.4e+03 / 2.5e+03 | 83.7 | 156 | 1.09e+04 | 32.7 | 0.387 | 0.605 |
| synthetic mixed | PLRA | 1 / 0.922 | 0 | 1 | 251 / 249 | 357 / 370 | 15.5 | 23.1 | 4.8e+03 | 0.701 | 0.0574 | 0.108 |
| synthetic mixed | PM | 1 / 0.922 | 0 | 1 | 252 / 250 | 355 / 371 | 15.6 | 23.2 | 4.8e+03 | 2.41 | 0.0505 | 0.105 |
| synthetic mixed | RAMP | 1 / 0.922 | 0 | 1 | 226 / 230 | 351 / 366 | 14.4 | 22.8 | 4.8e+03 | 2.69 | 0.0661 | 0.125 |
