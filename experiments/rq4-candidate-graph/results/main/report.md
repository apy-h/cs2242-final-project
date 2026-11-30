# FIRM vs BvN

Quality = total similarity of the assignment relative to Default (1 = Default). Mean quality ± 95% CI over instances (synthetic seeds), or over the runs (FIRM) / draws (BvN) of a single instance. Violations are per assignment, averaged over runs/draws and instances.

## 1. Quality and rule violations

| dataset | objective | FIRM quality (mean / min) | BvN quality (mean / min) | FIRM violations | BvN violations |
|---|---|---|---|---|---|
| adversarial | PLRA | 0.845 ± 0.0103 / 0.835 | 0.941 ± 0.00134 / 0.932 | 0 | 131 |
| adversarial | PM | 0.845 ± 0.00993 / 0.834 | 0.895 ± 0.0018 / 0.88 | 0 | 119 |
| adversarial | RAMP | 0.845 ± 0.0106 / 0.833 | 0.937 ± 0.00134 / 0.927 | 0 | 108 |
| benchmark text | PLRA | 0.927 ± 0.00853 / 0.923 | 0.967 ± 0.00151 / 0.963 | 0 | 224 |
| benchmark text | PM | 0.927 ± 0.00763 / 0.922 | 0.912 ± 0.00711 / 0.904 | 0 | 195 |
| benchmark text | RAMP | 0.927 ± 0.00659 / 0.923 | 0.96 ± 0.000555 / 0.955 | 0 | 156 |
| benchmark bids | PLRA | 0.69 ± 0.0673 / 0.668 | 0.848 ± 0.0121 / 0.83 | 0 | 184 |
| benchmark bids | PM | 0.689 ± 0.07 / 0.672 | 0.844 ± 0.0112 / 0.822 | 0 | 184 |
| benchmark bids | RAMP | 0.692 ± 0.0696 / 0.663 | 0.843 ± 0.0177 / 0.823 | 0 | 131 |
| benchmark mixed | PLRA | 0.795 ± 0.053 / 0.782 | 0.898 ± 0.00981 / 0.885 | 0 | 205 |
| benchmark mixed | PM | 0.794 ± 0.0528 / 0.781 | 0.871 ± 0.00786 / 0.855 | 0 | 201 |
| benchmark mixed | RAMP | 0.792 ± 0.0498 / 0.779 | 0.88 ± 0.0271 / 0.868 | 0 | 126 |
| preflib1 | PLRA | 0.775 ± 0.00761 / 0.753 | 0.831 ± 0.00286 / 0.794 | 0 | 39.2 |
| preflib1 | PM | 0.771 ± 0.0095 / 0.751 | 0.833 ± 0.00405 / 0.757 | 0 | 43.6 |
| preflib1 | RAMP | 0.778 ± 0.0107 / 0.737 | 0.817 ± 0.00353 / 0.772 | 0 | 22.2 |
| preflib2 | PLRA | 0.759 ± 0.00962 / 0.717 | 0.838 ± 0.00249 / 0.803 | 0 | 43.6 |
| preflib2 | PM | 0.759 ± 0.00471 / 0.743 | 0.831 ± 0.00305 / 0.783 | 0 | 46.3 |
| preflib2 | RAMP | 0.741 ± 0.00991 / 0.688 | 0.817 ± 0.0035 / 0.761 | 0 | 23.3 |
| preflib3 | PLRA | 0.771 ± 0.00464 / 0.753 | 0.847 ± 0.00157 / 0.826 | 0 | 104 |
| preflib3 | PM | 0.771 ± 0.00477 / 0.754 | 0.843 ± 0.00187 / 0.817 | 0 | 104 |
| preflib3 | RAMP | 0.773 ± 0.00502 / 0.754 | 0.84 ± 0.00163 / 0.821 | 0 | 67.1 |
| aamas2016 | PLRA | 0.747 ± 0.00346 / 0.734 | 0.812 ± 0.00127 / 0.793 | 0 | 337 |
| aamas2016 | PM | 0.745 ± 0.00355 / 0.733 | 0.807 ± 0.00126 / 0.793 | 0 | 327 |
| aamas2016 | RAMP | 0.737 ± 0.00368 / 0.721 | 0.779 ± 0.00114 / 0.767 | 0 | 154 |
| aamas2015 | PLRA | 0.767 ± 0.00277 / 0.756 | 0.832 ± 0.000792 / 0.823 | 0 | 454 |
| aamas2015 | PM | 0.767 ± 0.00298 / 0.757 | 0.824 ± 0.000934 / 0.813 | 0 | 451 |
| aamas2015 | RAMP | 0.762 ± 0.00203 / 0.752 | 0.806 ± 0.000957 / 0.795 | 0 | 231 |
| iclr2018 | PLRA | 0.851 ± 0.0017 / 0.844 | 0.909 ± 0.000536 / 0.902 | 0 | 1.13e+03 |
| iclr2018 | PM | 0.85 ± 0.00136 / 0.842 | 0.856 ± 0.000837 / 0.845 | 0 | 994 |
| iclr2018 | RAMP | 0.851 ± 0.00133 / 0.846 | 0.888 ± 0.000722 / 0.877 | 0 | 570 |

## 2. Violations per assignment, by rule

region = papers with two reviewers from one region; seniority = papers with no senior; coauthor = coauthor pairs on one paper; twoCycle = pairs of authors reviewing each other.

| dataset | objective | pipeline | demand | capacity | conflict | region | seniority | coauthor | twoCycle |
|---|---|---|---|---|---|---|---|---|---|
| adversarial | PLRA | BvN | 0 | 0 | 0 | 71.2 | 11.4 | 21.8 | 26.7 |
| adversarial | PLRA | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| adversarial | PM | BvN | 0 | 0 | 0 | 64.1 | 11.3 | 19.8 | 23.9 |
| adversarial | PM | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| adversarial | RAMP | BvN | 0 | 0 | 0 | 59.9 | 11.4 | 11 | 26.1 |
| adversarial | RAMP | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| benchmark text | PLRA | BvN | 0 | 0 | 0 | 105 | 23.5 | 48.8 | 46.1 |
| benchmark text | PLRA | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| benchmark text | PM | BvN | 0 | 0 | 0 | 95.5 | 22.4 | 39.1 | 37.8 |
| benchmark text | PM | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| benchmark text | RAMP | BvN | 0 | 0 | 0 | 69.2 | 22.8 | 20.4 | 43.8 |
| benchmark text | RAMP | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| benchmark bids | PLRA | BvN | 0 | 0 | 0 | 116 | 22.3 | 19.5 | 26.1 |
| benchmark bids | PLRA | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| benchmark bids | PM | BvN | 0 | 0 | 0 | 117 | 22 | 18.9 | 25.8 |
| benchmark bids | PM | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| benchmark bids | RAMP | BvN | 0 | 0 | 0 | 94.1 | 20.9 | 1.66 | 14.4 |
| benchmark bids | RAMP | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| benchmark mixed | PLRA | BvN | 0 | 0 | 0 | 114 | 22.4 | 34.1 | 35.1 |
| benchmark mixed | PLRA | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| benchmark mixed | PM | BvN | 0 | 0 | 0 | 110 | 22 | 34.4 | 34.6 |
| benchmark mixed | PM | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| benchmark mixed | RAMP | BvN | 0 | 0 | 0 | 84.4 | 21.8 | 4.16 | 16.2 |
| benchmark mixed | RAMP | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| preflib1 | PLRA | BvN | 0 | 0 | 0 | 14.6 | 8.47 | 8.89 | 7.21 |
| preflib1 | PLRA | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| preflib1 | PM | BvN | 0 | 0 | 0 | 17.9 | 7.25 | 10.7 | 7.74 |
| preflib1 | PM | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| preflib1 | RAMP | BvN | 0 | 0 | 0 | 10.1 | 7.78 | 2.79 | 1.54 |
| preflib1 | RAMP | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| preflib2 | PLRA | BvN | 0 | 0 | 0 | 16.8 | 4.25 | 12.2 | 10.4 |
| preflib2 | PLRA | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| preflib2 | PM | BvN | 0 | 0 | 0 | 18.1 | 4.74 | 11.6 | 11.9 |
| preflib2 | PM | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| preflib2 | RAMP | BvN | 0 | 0 | 0 | 12.7 | 3.32 | 2.9 | 4.34 |
| preflib2 | RAMP | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| preflib3 | PLRA | BvN | 0 | 0 | 0 | 77.8 | 17.6 | 4.17 | 4.7 |
| preflib3 | PLRA | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| preflib3 | PM | BvN | 0 | 0 | 0 | 77.3 | 19.3 | 3.63 | 3.27 |
| preflib3 | PM | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| preflib3 | RAMP | BvN | 0 | 0 | 0 | 47 | 19.8 | 0.1 | 0.23 |
| preflib3 | RAMP | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| aamas2016 | PLRA | BvN | 0 | 0 | 0 | 191 | 51.1 | 49.4 | 45.5 |
| aamas2016 | PLRA | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| aamas2016 | PM | BvN | 0 | 0 | 0 | 190 | 45.5 | 48.5 | 42.5 |
| aamas2016 | PM | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| aamas2016 | RAMP | BvN | 0 | 0 | 0 | 103 | 45.2 | 1.73 | 4.49 |
| aamas2016 | RAMP | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| aamas2015 | PLRA | BvN | 0 | 0 | 0 | 280 | 62.9 | 58.8 | 53.1 |
| aamas2015 | PLRA | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| aamas2015 | PM | BvN | 0 | 0 | 0 | 282 | 63.3 | 51.1 | 55.2 |
| aamas2015 | PM | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| aamas2015 | RAMP | BvN | 0 | 0 | 0 | 162 | 58.3 | 6.74 | 3.97 |
| aamas2015 | RAMP | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| iclr2018 | PLRA | BvN | 0 | 0 | 0 | 530 | 109 | 298 | 194 |
| iclr2018 | PLRA | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| iclr2018 | PM | BvN | 0 | 0 | 0 | 518 | 105 | 217 | 153 |
| iclr2018 | PM | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| iclr2018 | RAMP | BvN | 0 | 0 | 0 | 193 | 96 | 111 | 170 |
| iclr2018 | RAMP | FIRM | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## 3. FIRM's measured quantities

| dataset | objective | gamma (measured / theoretical lower bound) | delta (measured) | graphs per run | MILP timeouts per run | 2-cycle constraints (mean / bound) | coauthor constraints (mean / bound) | X2 | Xco | MILP variables | Step 1 s | MILP s | run s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| adversarial | PLRA | 1 / 0.922 | 0.00476 | 1.01 | 0 | 249 / 249 | 266 / 276 | 15.6 | 17.3 | 1.2e+03 | 0.0182 | 0.0281 | 0.0392 |
| adversarial | PM | 1 / 0.922 | 0 | 1 | 0 | 250 / 250 | 266 / 277 | 15.6 | 17.3 | 1.2e+03 | 0.0499 | 0.0263 | 0.0388 |
| adversarial | RAMP | 1 / 0.922 | 0 | 1 | 0 | 248 / 249 | 264 / 276 | 15.6 | 17.3 | 1.2e+03 | 0.0941 | 0.0282 | 0.0398 |
| benchmark text | PLRA | 1 / 0.922 | 0 | 1 | 0 | 423 / 424 | 503 / 526 | 26.5 | 32.9 | 2.4e+03 | 0.0705 | 0.0598 | 0.082 |
| benchmark text | PM | 1 / 0.922 | 0 | 1 | 0 | 423 / 423 | 508 / 525 | 26.4 | 32.8 | 2.4e+03 | 0.213 | 0.0589 | 0.0837 |
| benchmark text | RAMP | 1 / 0.922 | 0 | 1 | 0 | 424 / 424 | 504 / 527 | 26.5 | 32.9 | 2.4e+03 | 0.229 | 0.0628 | 0.0858 |
| benchmark bids | PLRA | 1 / 0.922 | 0 | 1 | 0 | 218 / 221 | 241 / 256 | 13.8 | 16 | 2.4e+03 | 0.0691 | 0.0193 | 0.0397 |
| benchmark bids | PM | 1 / 0.922 | 0 | 1 | 0 | 224 / 225 | 243 / 262 | 14.1 | 16.4 | 2.4e+03 | 0.192 | 0.0183 | 0.0534 |
| benchmark bids | RAMP | 1 / 0.922 | 0 | 1 | 0 | 229 / 230 | 263 / 278 | 14.4 | 17.4 | 2.4e+03 | 0.404 | 0.019 | 0.0413 |
| benchmark mixed | PLRA | 1 / 0.922 | 0 | 1 | 0 | 385 / 381 | 444 / 464 | 23.8 | 29 | 2.4e+03 | 0.0694 | 0.0355 | 0.0569 |
| benchmark mixed | PM | 1 / 0.922 | 0 | 1 | 0 | 381 / 379 | 437 / 462 | 23.7 | 28.9 | 2.4e+03 | 0.209 | 0.0348 | 0.0589 |
| benchmark mixed | RAMP | 1 / 0.922 | 0 | 1 | 0 | 372 / 375 | 440 / 464 | 23.5 | 29 | 2.4e+03 | 0.267 | 0.0357 | 0.0578 |
| preflib1 | PLRA | 0.999 / 0.922 | 0 | 1 | 0 | 112 / 117 | 201 / 213 | 7.31 | 13.3 | 648 | 0.0058 | 0.00624 | 0.0124 |
| preflib1 | PM | 1 / 0.922 | 0 | 1 | 0 | 115 / 115 | 206 / 213 | 7.16 | 13.3 | 648 | 0.0123 | 0.00644 | 0.0132 |
| preflib1 | RAMP | 1 / 0.922 | 0 | 1 | 0 | 74.9 / 73.5 | 177 / 185 | 4.6 | 11.5 | 648 | 0.0499 | 0.00666 | 0.0131 |
| preflib2 | PLRA | 1 / 0.762 | 0 | 1 | 0 | 122 / 121 | 160 / 167 | 13.5 | 18.6 | 468 | 0.00505 | 0.00716 | 0.012 |
| preflib2 | PM | 1 / 0.762 | 0 | 1 | 0 | 126 / 122 | 160 / 167 | 13.5 | 18.6 | 468 | 0.00977 | 0.00788 | 0.0141 |
| preflib2 | RAMP | 1 / 0.762 | 0 | 1 | 0 | 82.7 / 81.3 | 134 / 144 | 9.03 | 16 | 468 | 0.0471 | 0.00629 | 0.0112 |
| preflib3 | PLRA | 1 / 0.922 | 0 | 1 | 0 | 56.1 / 54.4 | 85.6 / 90 | 3.4 | 5.63 | 2.11e+03 | 0.0749 | 0.0117 | 0.0285 |
| preflib3 | PM | 1 / 0.922 | 0 | 1 | 0 | 63.8 / 65.1 | 81.7 / 88.8 | 4.07 | 5.55 | 2.11e+03 | 0.227 | 0.012 | 0.0459 |
| preflib3 | RAMP | 1 / 0.922 | 0 | 1 | 0 | 1.7 / 2.06 | 114 / 115 | 0.129 | 7.22 | 2.11e+03 | 0.689 | 0.0121 | 0.0304 |
| aamas2016 | PLRA | 1 / 0.922 | 0 | 1 | 0 | 552 / 550 | 613 / 642 | 34.3 | 40.1 | 5.3e+03 | 0.21 | 0.0389 | 0.0856 |
| aamas2016 | PM | 1 / 0.922 | 0 | 1 | 0 | 568 / 566 | 635 / 660 | 35.4 | 41.2 | 5.3e+03 | 0.675 | 0.0377 | 0.129 |
| aamas2016 | RAMP | 1 / 0.922 | 0 | 1 | 0 | 30.9 / 30.3 | 811 / 853 | 1.89 | 53.3 | 5.3e+03 | 4.17 | 0.0359 | 0.0832 |
| aamas2015 | PLRA | 1 / 0.922 | 0 | 1 | 0 | 736 / 743 | 773 / 804 | 46.5 | 50.2 | 7.36e+03 | 0.389 | 0.0882 | 0.152 |
| aamas2015 | PM | 1 / 0.922 | 0 | 1 | 0 | 746 / 764 | 716 / 768 | 47.7 | 48 | 7.36e+03 | 1.33 | 0.0799 | 0.22 |
| aamas2015 | RAMP | 1 / 0.922 | 0 | 1 | 0 | 31.5 / 31.2 | 1.04e+03 / 1.11e+03 | 1.95 | 69.3 | 7.36e+03 | 10.3 | 0.0772 | 0.143 |
| iclr2018 | PLRA | 1 / 0.922 | 0 | 1 | 0 | 1.34e+03 / 1.34e+03 | 2.39e+03 / 2.49e+03 | 83.5 | 156 | 1.09e+04 | 6.79 | 0.166 | 0.268 |
| iclr2018 | PM | 1 / 0.922 | 0 | 1 | 0 | 1.33e+03 / 1.33e+03 | 2.34e+03 / 2.44e+03 | 83.3 | 153 | 1.09e+04 | 40.5 | 0.176 | 0.309 |
| iclr2018 | RAMP | 1 / 0.922 | 0.0476 | 1.05 | 0 | 1.35e+03 / 1.34e+03 | 2.4e+03 / 2.5e+03 | 83.7 | 156 | 1.09e+04 | 23.6 | 0.194 | 0.324 |

## 4. Collusion rings (adversarial instances)

colluderMass = expected colluders on a ring paper (from the marginals); ringHitProb = share of ring papers that get >= 1 colluder, averaged over runs/draws. Lower = better.

| dataset | objective | FIRM colluderMass | BvN colluderMass | FIRM ringHitProb | BvN ringHitProb |
|---|---|---|---|---|---|
| adversarial | PLRA | 0.25 ± 0 | 1 ± 0 | 0.595 ± 0.0138 | 0.803 ± 0.0168 |
| adversarial | PM | 0.25 ± 6.7e-12 | 0.93 ± 0.0168 | 0.589 ± 0.016 | 0.752 ± 0.0153 |
| adversarial | RAMP | 0.25 ± 0 | 1 ± 0 | 0.604 ± 0.0317 | 0.798 ± 0.00712 |
