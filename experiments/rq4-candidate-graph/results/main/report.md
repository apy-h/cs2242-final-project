# Random candidate graph vs BvN

Quality = total similarity of the assignment relative to Default (1 = Default). Mean quality ± 95% CI over the runs (candidate graph) or draws (BvN), where the run recorded its spread. Violations are per assignment, averaged over runs/draws.

## 1. Quality and rule violations

| dataset | objective | candidate graph quality (mean / min) | BvN quality (mean / min) | candidate graph violations | BvN violations |
|---|---|---|---|---|---|
| aamas2015 | PLRA | 0.767 / 0.759 | 0.832 / 0.818 | 0 | 456 |
| aamas2015 | PM | 0.764 / 0.754 | 0.825 / 0.815 | 0 | 450 |
| aamas2015 | RAMP | 0.762 / 0.75 | 0.807 / 0.794 | 0 | 233 |
| iclr2018 | PLRA | 0.85 / 0.844 | 0.909 / 0.9 | 0 | 1.14e+03 |
| iclr2018 | PM | 0.85 / 0.843 | 0.855 / 0.843 | 0 | 991 |
| iclr2018 | RAMP | 0.849 / 0.842 | 0.888 / 0.879 | 0 | 572 |
| synthetic bids | PLRA | 0.837 / 0.828 | 0.95 / 0.943 | 0 | 337 |
| synthetic bids | PM | 0.835 / 0.818 | 0.95 / 0.942 | 0 | 335 |
| synthetic bids | RAMP | 0.836 / 0.823 | 0.95 / 0.943 | 0 | 221 |
| synthetic mixed | PLRA | 0.894 / 0.887 | 0.955 / 0.95 | 0 | 332 |
| synthetic mixed | PM | 0.894 / 0.887 | 0.915 / 0.907 | 0 | 317 |
| synthetic mixed | RAMP | 0.893 / 0.885 | 0.947 / 0.942 | 0 | 212 |
| synthetic text | PLRA | 0.965 / 0.964 | 0.983 / 0.981 | 0 | 415 |
| synthetic text | PM | 0.964 / 0.962 | 0.93 / 0.926 | 0 | 344 |
| synthetic text | RAMP | 0.965 / 0.963 | 0.971 / 0.969 | 0 | 234 |

## 2. Violations per assignment, by rule

region = papers with two reviewers from one region; seniority = papers with no senior; coauthor = coauthor pairs on one paper; twoCycle = pairs of authors reviewing each other.

| dataset | objective | pipeline | demand | capacity | conflict | region | seniority | coauthor | twoCycle |
|---|---|---|---|---|---|---|---|---|---|
| aamas2015 | PLRA | BvN | 0 | 0 | 0 | 279 | 63.3 | 60.2 | 53.5 |
| aamas2015 | PLRA | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| aamas2015 | PM | BvN | 0 | 0 | 0 | 281 | 63.8 | 50.5 | 54.8 |
| aamas2015 | PM | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| aamas2015 | RAMP | BvN | 0 | 0 | 0 | 163 | 59.4 | 6.77 | 4.13 |
| aamas2015 | RAMP | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| iclr2018 | PLRA | BvN | 0 | 0 | 0 | 537 | 109 | 297 | 193 |
| iclr2018 | PLRA | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| iclr2018 | PM | BvN | 0 | 0 | 0 | 518 | 105 | 214 | 153 |
| iclr2018 | PM | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| iclr2018 | RAMP | BvN | 0 | 0 | 0 | 194 | 97 | 111 | 169 |
| iclr2018 | RAMP | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| synthetic bids | PLRA | BvN | 0 | 0 | 0 | 248 | 58 | 13.9 | 16.3 |
| synthetic bids | PLRA | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| synthetic bids | PM | BvN | 0 | 0 | 0 | 246 | 57.6 | 14.8 | 16.5 |
| synthetic bids | PM | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| synthetic bids | RAMP | BvN | 0 | 0 | 0 | 159 | 56 | 1.21 | 4.67 |
| synthetic bids | RAMP | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| synthetic mixed | PLRA | BvN | 0 | 0 | 0 | 235 | 54.8 | 21.6 | 20.5 |
| synthetic mixed | PLRA | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| synthetic mixed | PM | BvN | 0 | 0 | 0 | 221 | 57.5 | 19.7 | 19.2 |
| synthetic mixed | PM | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| synthetic mixed | RAMP | BvN | 0 | 0 | 0 | 152 | 54.3 | 1.21 | 4.11 |
| synthetic mixed | RAMP | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| synthetic text | PLRA | BvN | 0 | 0 | 0 | 232 | 62.6 | 70.9 | 49.9 |
| synthetic text | PLRA | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| synthetic text | PM | BvN | 0 | 0 | 0 | 208 | 58.9 | 41.5 | 35.9 |
| synthetic text | PM | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| synthetic text | RAMP | BvN | 0 | 0 | 0 | 102 | 63.1 | 22.9 | 46.6 |
| synthetic text | RAMP | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## 3. The document's open quantities (Section 7, next steps)

| dataset | objective | gamma (measured / Thm 2 bound) | delta (measured) | graphs per run | 2-cycle constraints (mean / Lemma 4 bound) | coauthor constraints (mean / bound) | X2 | Xco | MILP variables | Stage A s | MILP s | run s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| aamas2015 | PLRA | 1 / 0.922 | 0 | 1 | 751 / 744 | 774 / 804 | 46.5 | 50.2 | 7.36e+03 | 0.695 | 0.152 | 0.267 |
| aamas2015 | PM | 1 / 0.922 | 0 | 1 | 748 / 764 | 699 / 768 | 47.7 | 48 | 7.36e+03 | 2.54 | 0.135 | 0.375 |
| aamas2015 | RAMP | 1 / 0.922 | 0 | 1 | 31.8 / 31.2 | 1.07e+03 / 1.11e+03 | 1.95 | 69.3 | 7.36e+03 | 19.6 | 0.143 | 0.258 |
| iclr2018 | PLRA | 1 / 0.922 | 0 | 1 | 1.34e+03 / 1.34e+03 | 2.38e+03 / 2.49e+03 | 83.5 | 156 | 1.09e+04 | 15.3 | 0.328 | 0.514 |
| iclr2018 | PM | 1 / 0.922 | 0 | 1 | 1.33e+03 / 1.33e+03 | 2.33e+03 / 2.44e+03 | 83.3 | 153 | 1.09e+04 | 79.7 | 0.5 | 0.786 |
| iclr2018 | RAMP | 1 / 0.922 | 0.0476 | 1.05 | 1.33e+03 / 1.34e+03 | 2.4e+03 / 2.5e+03 | 83.7 | 156 | 1.09e+04 | 37.4 | 0.428 | 0.657 |
| synthetic bids | PLRA | 1 / 0.922 | 0 | 1 | 141 / 141 | 195 / 210 | 8.83 | 13.1 | 4.8e+03 | 1.39 | 0.0695 | 0.145 |
| synthetic bids | PM | 1 / 0.922 | 0 | 1 | 142 / 140 | 207 / 214 | 8.75 | 13.3 | 4.8e+03 | 3.94 | 0.0662 | 0.307 |
| synthetic bids | RAMP | 1 / 0.922 | 0 | 1 | 126 / 125 | 199 / 208 | 7.78 | 13 | 4.8e+03 | 3.17 | 0.0929 | 0.185 |
| synthetic mixed | PLRA | 1 / 0.922 | 0 | 1 | 251 / 249 | 357 / 370 | 15.5 | 23.1 | 4.8e+03 | 0.913 | 0.076 | 0.146 |
| synthetic mixed | PM | 1 / 0.922 | 0 | 1 | 252 / 250 | 355 / 371 | 15.6 | 23.2 | 4.8e+03 | 4.01 | 0.0723 | 0.154 |
| synthetic mixed | RAMP | 1 / 0.922 | 0 | 1 | 226 / 230 | 351 / 366 | 14.4 | 22.8 | 4.8e+03 | 4.21 | 0.0787 | 0.157 |
| synthetic text | PLRA | 1 / 0.922 | 0 | 1 | 455 / 462 | 645 / 674 | 28.9 | 42.1 | 4.8e+03 | 0.951 | 0.0724 | 0.143 |
| synthetic text | PM | 0.999 / 0.922 | 0 | 1 | 454 / 453 | 620 / 650 | 28.3 | 40.6 | 4.8e+03 | 2.77 | 0.0868 | 0.177 |
| synthetic text | RAMP | 1 / 0.922 | 0 | 1 | 459 / 468 | 635 / 674 | 29.2 | 42.1 | 4.8e+03 | 2.86 | 0.0772 | 0.158 |
