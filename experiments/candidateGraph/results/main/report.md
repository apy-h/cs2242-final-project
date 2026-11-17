# Random candidate graph vs BvN

Quality = observed similarity relative to Default (1 = Default); trueQuality = latent similarity relative to the best possible (synthetic only; = observed on real data). Violations are per assignment, averaged over runs/draws. Synthetic rows average over seeds.

## 1. Quality and rule violations

| dataset | objective | candidate graph quality (mean / min) | BvN quality (mean / min) | candidate graph true quality | BvN true quality | candidate graph violations | BvN violations |
|---|---|---|---|---|---|---|---|
| aamas2015 | PLRA | 0.767 / 0.759 | 0.831 / 0.821 | 0.767 | 0.831 | 0 | 453 |
| aamas2015 | PM | 0.764 / 0.754 | 0.826 / 0.814 | 0.764 | 0.826 | 0 | 449 |
| aamas2015 | RAMP | 0.762 / 0.75 | 0.806 / 0.796 | 0.762 | 0.806 | 0 | 230 |
| iclr2018 | PLRA | 0.658 / 0.644 | 0.721 / 0.707 | 0.658 | 0.721 | 0 | 711 |
| iclr2018 | PM | 0.657 / 0.643 | 0.703 / 0.682 | 0.657 | 0.703 | 0 | 695 |
| iclr2018 | RAMP | 0.66 / 0.652 | 0.713 / 0.691 | 0.66 | 0.713 | 0 | 343 |
| synthetic bids | PLRA | 0.837 / 0.828 | 0.95 / 0.944 | 0.842 | 0.876 | 0 | 336 |
| synthetic bids | PM | 0.835 / 0.818 | 0.95 / 0.941 | 0.841 | 0.877 | 0 | 336 |
| synthetic bids | RAMP | 0.836 / 0.823 | 0.95 / 0.943 | 0.839 | 0.872 | 0 | 218 |
| synthetic mixed | PLRA | 0.894 / 0.887 | 0.955 / 0.951 | 0.892 | 0.914 | 0 | 333 |
| synthetic mixed | PM | 0.894 / 0.887 | 0.915 / 0.907 | 0.891 | 0.89 | 0 | 318 |
| synthetic mixed | RAMP | 0.893 / 0.885 | 0.947 / 0.942 | 0.891 | 0.901 | 0 | 211 |
| synthetic text | PLRA | 0.965 / 0.964 | 0.983 / 0.981 | 0.942 | 0.962 | 0 | 416 |
| synthetic text | PM | 0.964 / 0.962 | 0.93 / 0.926 | 0.941 | 0.902 | 0 | 344 |
| synthetic text | RAMP | 0.965 / 0.963 | 0.971 / 0.968 | 0.942 | 0.948 | 0 | 235 |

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
| iclr2018 | PLRA | BvN | 0 | 0 | 0 | 529 | 107 | 36.7 | 37.8 |
| iclr2018 | PLRA | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| iclr2018 | PM | BvN | 0 | 0 | 0 | 518 | 106 | 36.5 | 35 |
| iclr2018 | PM | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| iclr2018 | RAMP | BvN | 0 | 0 | 0 | 199 | 99.6 | 8.79 | 35.2 |
| iclr2018 | RAMP | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| synthetic bids | PLRA | BvN | 0 | 0 | 0 | 247 | 58.2 | 14.2 | 16.4 |
| synthetic bids | PLRA | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| synthetic bids | PM | BvN | 0 | 0 | 0 | 247 | 57.1 | 15.2 | 16.9 |
| synthetic bids | PM | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| synthetic bids | RAMP | BvN | 0 | 0 | 0 | 157 | 55.4 | 1.12 | 4.25 |
| synthetic bids | RAMP | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| synthetic mixed | PLRA | BvN | 0 | 0 | 0 | 235 | 55.9 | 21.4 | 20.7 |
| synthetic mixed | PLRA | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| synthetic mixed | PM | BvN | 0 | 0 | 0 | 222 | 57.1 | 19.5 | 19.2 |
| synthetic mixed | PM | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| synthetic mixed | RAMP | BvN | 0 | 0 | 0 | 152 | 53.5 | 1.3 | 4.32 |
| synthetic mixed | RAMP | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| synthetic text | PLRA | BvN | 0 | 0 | 0 | 231 | 62.4 | 71.2 | 50.7 |
| synthetic text | PLRA | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| synthetic text | PM | BvN | 0 | 0 | 0 | 208 | 59.6 | 40.8 | 35.5 |
| synthetic text | PM | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| synthetic text | RAMP | BvN | 0 | 0 | 0 | 103 | 62.9 | 22.7 | 46.8 |
| synthetic text | RAMP | candidateGraph | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## 3. The document's open quantities (Section 7, next steps)

| dataset | objective | gamma (measured / Thm 2 bound) | delta (measured) | graphs per run | 2-cycle constraints (mean / Lemma 4 bound) | coauthor constraints (mean / bound) | X2 | Xco | MILP variables | Stage A s | MILP s | run s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| aamas2015 | PLRA | 1 / 0.922 | 0 | 1 | 751 / 744 | 774 / 804 | 46.5 | 50.2 | 7.36e+03 | 0.467 | 0.132 | 0.272 |
| aamas2015 | PM | 1 / 0.922 | 0 | 1 | 748 / 764 | 699 / 768 | 47.7 | 48 | 7.36e+03 | 3.4 | 0.0894 | 0.242 |
| aamas2015 | RAMP | 1 / 0.922 | 0 | 1 | 31.8 / 31.2 | 1.07e+03 / 1.11e+03 | 1.95 | 69.3 | 7.36e+03 | 10.7 | 0.086 | 0.152 |
| iclr2018 | PLRA | 1 / 0.922 | 0 | 1 | 309 / 311 | 437 / 459 | 19.4 | 28.7 | 1.09e+04 | 7.71 | 0.166 | 0.249 |
| iclr2018 | PM | 1 / 0.922 | 0 | 1 | 307 / 310 | 438 / 458 | 19.3 | 28.6 | 1.09e+04 | 44.5 | 0.175 | 0.284 |
| iclr2018 | RAMP | 1 / 0.922 | 0 | 1 | 313 / 312 | 441 / 459 | 19.5 | 28.7 | 1.09e+04 | 18.7 | 0.193 | 0.28 |
| synthetic bids | PLRA | 1 / 0.922 | 0 | 1 | 141 / 141 | 195 / 210 | 8.83 | 13.1 | 4.8e+03 | 0.708 | 0.0347 | 0.0715 |
| synthetic bids | PM | 1 / 0.922 | 0 | 1 | 142 / 140 | 207 / 214 | 8.75 | 13.3 | 4.8e+03 | 1.99 | 0.0343 | 0.169 |
| synthetic bids | RAMP | 1 / 0.922 | 0 | 1 | 126 / 125 | 199 / 208 | 7.78 | 13 | 4.8e+03 | 1.93 | 0.0359 | 0.0757 |
| synthetic mixed | PLRA | 1 / 0.922 | 0 | 1 | 251 / 249 | 357 / 370 | 15.5 | 23.1 | 4.8e+03 | 0.514 | 0.0448 | 0.0818 |
| synthetic mixed | PM | 1 / 0.922 | 0 | 1 | 252 / 250 | 355 / 371 | 15.6 | 23.2 | 4.8e+03 | 3 | 0.0443 | 0.0907 |
| synthetic mixed | RAMP | 1 / 0.922 | 0 | 1 | 226 / 230 | 351 / 366 | 14.4 | 22.8 | 4.8e+03 | 2.16 | 0.0751 | 0.137 |
| synthetic text | PLRA | 1 / 0.922 | 0 | 1 | 455 / 462 | 645 / 674 | 28.9 | 42.1 | 4.8e+03 | 0.624 | 0.0474 | 0.0866 |
| synthetic text | PM | 0.999 / 0.922 | 0 | 1 | 454 / 453 | 620 / 650 | 28.3 | 40.6 | 4.8e+03 | 1.62 | 0.0596 | 0.115 |
| synthetic text | RAMP | 1 / 0.922 | 0 | 1 | 459 / 468 | 635 / 674 | 29.2 | 42.1 | 4.8e+03 | 1.73 | 0.0414 | 0.0836 |
