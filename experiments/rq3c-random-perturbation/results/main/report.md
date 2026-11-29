# RQ3(c): randomized perturbation functions

Gains = expected number of attackers on the target after the attack minus before (lower = more robust). worstGain: the attacker best-responds to the family without seeing the draw. valueOfHidingF = (attacker who sees the draw) - (attacker who does not). Adversarial and benchmark rows average over seeds (mean ± 95% CI).

## Adversarial (synthetic)

| arm | param | quality | worstGain | awareWorstGain | valueOfHidingF | groupHitProb | ringHitProb | avgMaxProb | solve s |
|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.3 | 0.871 ± 0.00424 | 0.9 ± 1.54e-16 | 0.9 ± 1.54e-16 | 0 ± 0 | 0.756 ± 0.0444 | 0.536 ± 0.00887 | 0.3 ± 6.89e-17 | 0.0172 ± 0.000593 |
| PLRA | 0.4 | 0.915 ± 0.00195 | 1.2 ± 0 | 1.2 ± 0 | 0 ± 0 | 0.924 ± 0.0689 | 0.677 ± 0.00943 | 0.4 ± 2.9e-16 | 0.0191 ± 0.00613 |
| PLRA | 0.5 | 0.943 ± 0.00261 | 1.5 ± 0 | 1.5 ± 0 | 0 ± 0 | 1 ± 0 | 0.808 ± 0.0163 | 0.5 ± 0 | 0.0168 ± 0.000443 |
| PLRA | 0.7 | 0.974 ± 0.00158 | 2.1 ± 0 | 2.1 ± 0 | 0 ± 0 | 1 ± 0 | 0.97 ± 0.00308 | 0.7 ± 0 | 0.0172 ± 0.000573 |
| PLRA | 1.0 | 1 ± 0 | 3 ± 0 | 3 ± 0 | 0 ± 0 | 1 ± 0 | 1 ± 0 | 1 ± 0 | 0.0184 ± 0.00414 |
| fixed beta | 0.1 | 0.986 ± 0.000577 | 2.71 ± 0.338 | 2.71 ± 0.338 | 0 ± 0 | 1 ± 0 | 0.989 ± 0.013 | 0.874 ± 0.0133 | 0.0366 ± 0.00334 |
| fixed beta | 0.25 | 0.946 ± 0.00156 | 1.82 ± 0.232 | 1.82 ± 0.232 | 0 ± 0 | 0.986 ± 0.0272 | 0.92 ± 0.019 | 0.586 ± 0.00492 | 0.0352 ± 0.000651 |
| fixed beta | 0.5 | 0.898 ± 0.00337 | 1.21 ± 0.134 | 1.21 ± 0.134 | 0 ± 0 | 0.866 ± 0.0478 | 0.762 ± 0.0183 | 0.408 ± 0.0088 | 0.0351 ± 0.000824 |
| fixed beta | 0.75 | 0.859 ± 0.00212 | 0.936 ± 0.133 | 0.936 ± 0.133 | 0 ± 0 | 0.748 ± 0.0688 | 0.662 ± 0.0175 | 0.324 ± 0.00764 | 0.0447 ± 0.0224 |
| fixed beta | 1.0 | 0.825 ± 0.00166 | 0.783 ± 0.103 | 0.783 ± 0.103 | 0 ± 0 | 0.674 ± 0.0689 | 0.562 ± 0.0195 | 0.273 ± 0.00665 | 0.035 ± 0.000687 |
| random beta | U{0.1,0.25,0.5,0.75,1} | 0.902 ± 0.00147 | 1.47 ± 0.188 | 1.49 ± 0.171 | 0.0174 ± 0.0239 | 0.85 ± 0.0303 | 0.779 ± 0.00965 | 0.491 ± 0.00521 | 0.0373 ± 0.00447 |
| A_mix | average of fixed | 0.902 ± 0.00147 | 1.47 ± 0.188 | 1.47 ± 0.188 | 0 ± 0 | 0.926 ± 0.0242 | 0.832 ± 0.0203 | 0.491 ± 0.00521 | – |
| per-pair beta | U[0.1,1] | 0.907 ± 0.00331 | 1.42 ± 0.175 | 1.57 ± 0.184 | 0.154 ± 0.161 | 0.912 ± 0.0648 | 0.789 ± 0.0407 | 0.522 ± 0.012 | 0.0367 ± 0.00166 |

## PrefLib 1 (bids)

| arm | param | quality | worstGain | awareWorstGain | valueOfHidingF | groupHitProb | ringHitProb | avgMaxProb | solve s |
|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.3 | 0.69 | 0.9 | 0.9 | 0 | 0.7 | – | 0.3 | 0.00553 |
| PLRA | 0.4 | 0.77 | 1.2 | 1.2 | 0 | 0.87 | – | 0.4 | 0.00553 |
| PLRA | 0.5 | 0.83 | 1.5 | 1.5 | 0 | 1 | – | 0.5 | 0.00525 |
| PLRA | 0.7 | 0.914 | 2.1 | 2.1 | 0 | 1 | – | 0.7 | 0.00555 |
| PLRA | 1.0 | 1 | 2 | 2 | 0 | 1 | – | 1 | 0.00505 |
| fixed beta | 0.1 | 1 | 2.01 | 2.01 | 0 | 1 | – | 0.832 | 0.00923 |
| fixed beta | 0.25 | 0.989 | 2.02 | 2.02 | 0 | 1 | – | 0.808 | 0.00936 |
| fixed beta | 0.5 | 0.9 | 1.98 | 1.98 | 0 | 1 | – | 0.605 | 0.00913 |
| fixed beta | 0.75 | 0.798 | 1.28 | 1.28 | 0 | 0.94 | – | 0.443 | 0.00879 |
| fixed beta | 1.0 | 0.728 | 0.974 | 0.974 | 0 | 0.88 | – | 0.352 | 0.00915 |
| random beta | U{0.1,0.25,0.5,0.75,1} | 0.883 | 1.62 | 1.65 | 0.0287 | 0.964 | – | 0.608 | 0.00913 |
| A_mix | average of fixed | 0.883 | 1.62 | 1.62 | 0 | 0.98 | – | 0.608 | – |
| per-pair beta | U[0.1,1] | 0.884 | 2 | 2.16 | 0.165 | 1 | – | 0.663 | 0.00989 |

## PrefLib 2 (bids)

| arm | param | quality | worstGain | awareWorstGain | valueOfHidingF | groupHitProb | ringHitProb | avgMaxProb | solve s |
|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.3 | 0.671 | 0.9 | 0.9 | 0 | 0.76 | – | 0.3 | 0.0043 |
| PLRA | 0.4 | 0.766 | 1.2 | 1.2 | 0 | 0.93 | – | 0.4 | 0.0042 |
| PLRA | 0.5 | 0.841 | 1 | 1 | 0 | 1 | – | 0.5 | 0.00413 |
| PLRA | 0.7 | 0.938 | 1.6 | 1.6 | 0 | 1 | – | 0.7 | 0.00399 |
| PLRA | 1.0 | 1 | 2 | 2 | 0 | 1 | – | 1 | 0.00379 |
| fixed beta | 0.1 | 1 | 1.95 | 1.95 | 0 | 1 | – | 0.869 | 0.00721 |
| fixed beta | 0.25 | 0.991 | 1.99 | 1.99 | 0 | 1 | – | 0.838 | 0.00678 |
| fixed beta | 0.5 | 0.904 | 1.81 | 1.81 | 0 | 1 | – | 0.622 | 0.00697 |
| fixed beta | 0.75 | 0.809 | 1.24 | 1.24 | 0 | 0.92 | – | 0.47 | 0.00679 |
| fixed beta | 1.0 | 0.73 | 0.923 | 0.923 | 0 | 0.8 | – | 0.377 | 0.00695 |
| random beta | U{0.1,0.25,0.5,0.75,1} | 0.887 | 1.56 | 1.58 | 0.0222 | 0.944 | – | 0.635 | 0.00694 |
| A_mix | average of fixed | 0.887 | 1.56 | 1.56 | 0 | 0.99 | – | 0.635 | – |
| per-pair beta | U[0.1,1] | 0.894 | 1.82 | 1.89 | 0.0731 | 0.98 | – | 0.69 | 0.00759 |

## PrefLib 3 (bids)

| arm | param | quality | worstGain | awareWorstGain | valueOfHidingF | groupHitProb | ringHitProb | avgMaxProb | solve s |
|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.3 | 0.71 | 0.9 | 0.9 | 0 | 0.78 | – | 0.3 | 0.0806 |
| PLRA | 0.4 | 0.793 | 1.2 | 1.2 | 0 | 0.86 | – | 0.4 | 0.0797 |
| PLRA | 0.5 | 0.853 | 1.5 | 1.5 | 0 | 1 | – | 0.5 | 0.0801 |
| PLRA | 0.7 | 0.931 | 2.1 | 2.1 | 0 | 1 | – | 0.7 | 0.0755 |
| PLRA | 1.0 | 1 | 3 | 3 | 0 | 1 | – | 1 | 0.0759 |
| fixed beta | 0.1 | 1 | 2.98 | 2.98 | 0 | 1 | – | 0.74 | 0.19 |
| fixed beta | 0.25 | 0.994 | 2.93 | 2.93 | 0 | 1 | – | 0.729 | 0.175 |
| fixed beta | 0.5 | 0.912 | 2.19 | 2.19 | 0 | 1 | – | 0.557 | 0.174 |
| fixed beta | 0.75 | 0.823 | 1.45 | 1.45 | 0 | 0.93 | – | 0.422 | 0.2 |
| fixed beta | 1.0 | 0.75 | 1.08 | 1.08 | 0 | 0.79 | – | 0.337 | 0.176 |
| random beta | U{0.1,0.25,0.5,0.75,1} | 0.896 | 2.11 | 2.13 | 0.0145 | 0.944 | – | 0.557 | 0.183 |
| A_mix | average of fixed | 0.896 | 2.11 | 2.11 | 0 | 1 | – | 0.557 | – |
| per-pair beta | U[0.1,1] | 0.905 | 2.23 | 2.23 | 0 | 0.998 | – | 0.637 | 0.187 |

## AAMAS 2016 (bids)

| arm | param | quality | worstGain | awareWorstGain | valueOfHidingF | groupHitProb | ringHitProb | avgMaxProb | solve s |
|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.3 | 0.676 | 0.9 | 0.9 | 0 | 0.74 | – | 0.3 | 0.243 |
| PLRA | 0.4 | 0.752 | 1.2 | 1.2 | 0 | 0.86 | – | 0.4 | 0.251 |
| PLRA | 0.5 | 0.815 | 1.5 | 1.5 | 0 | 0.9 | – | 0.5 | 0.244 |
| PLRA | 0.7 | 0.91 | 2.1 | 2.1 | 0 | 1 | – | 0.7 | 0.23 |
| PLRA | 1.0 | 1 | 3 | 3 | 0 | 1 | – | 1 | 0.231 |
| fixed beta | 0.1 | 1 | 3 | 3 | 0 | 1 | – | 0.901 | 0.54 |
| fixed beta | 0.25 | 0.986 | 3 | 3 | 0 | 1 | – | 0.87 | 0.501 |
| fixed beta | 0.5 | 0.865 | 2.01 | 2.01 | 0 | 1 | – | 0.592 | 0.487 |
| fixed beta | 0.75 | 0.766 | 1.46 | 1.46 | 0 | 0.94 | – | 0.426 | 0.459 |
| fixed beta | 1.0 | 0.694 | 1.1 | 1.1 | 0 | 0.84 | – | 0.331 | 0.46 |
| random beta | U{0.1,0.25,0.5,0.75,1} | 0.862 | 2.11 | 2.11 | 0.00816 | 0.956 | – | 0.623 | 0.489 |
| A_mix | average of fixed | 0.862 | 2.11 | 2.11 | 0 | 1 | – | 0.623 | – |
| per-pair beta | U[0.1,1] | 0.864 | 1.95 | 1.99 | 0.0373 | 0.994 | – | 0.657 | 0.528 |

## AAMAS 2015 (bids)

| arm | param | quality | worstGain | awareWorstGain | valueOfHidingF | groupHitProb | ringHitProb | avgMaxProb | solve s |
|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.3 | 0.698 | 0.9 | 0.9 | 0 | 0.7 | – | 0.3 | 0.429 |
| PLRA | 0.4 | 0.773 | 1.2 | 1.2 | 0 | 0.88 | – | 0.4 | 0.492 |
| PLRA | 0.5 | 0.833 | 1.5 | 1.5 | 0 | 1 | – | 0.5 | 0.406 |
| PLRA | 0.7 | 0.918 | 2.1 | 2.1 | 0 | 1 | – | 0.7 | 0.406 |
| PLRA | 1.0 | 1 | 3 | 3 | 0 | 1 | – | 1 | 0.401 |
| fixed beta | 0.1 | 0.999 | 2.96 | 2.96 | 0 | 1 | – | 0.902 | 0.929 |
| fixed beta | 0.25 | 0.976 | 2.96 | 2.96 | 0 | 1 | – | 0.848 | 0.918 |
| fixed beta | 0.5 | 0.869 | 2.2 | 2.2 | 0 | 0.99 | – | 0.574 | 0.902 |
| fixed beta | 0.75 | 0.781 | 1.46 | 1.46 | 0 | 0.93 | – | 0.419 | 0.86 |
| fixed beta | 1.0 | 0.711 | 1.1 | 1.1 | 0 | 0.81 | – | 0.327 | 1.09 |
| random beta | U{0.1,0.25,0.5,0.75,1} | 0.867 | 2.13 | 2.14 | 0.00801 | 0.946 | – | 0.613 | 0.939 |
| A_mix | average of fixed | 0.867 | 2.13 | 2.13 | 0 | 0.98 | – | 0.613 | – |
| per-pair beta | U[0.1,1] | 0.872 | 2.19 | 2.32 | 0.137 | 1 | – | 0.643 | 0.987 |

## ICLR 2018 (text)

| arm | param | quality | worstGain | awareWorstGain | valueOfHidingF | groupHitProb | ringHitProb | avgMaxProb | solve s |
|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.3 | 0.842 | 0.9 | 0.9 | 0 | 0.79 | – | 0.3 | 8.86 |
| PLRA | 0.4 | 0.879 | 1.2 | 1.2 | 0 | 0.88 | – | 0.4 | 8.38 |
| PLRA | 0.5 | 0.909 | 1.5 | 1.5 | 0 | 1 | – | 0.5 | 8.72 |
| PLRA | 0.7 | 0.953 | 2.1 | 2.1 | 0 | 1 | – | 0.7 | 8.98 |
| PLRA | 1.0 | 1 | 3 | 3 | 0 | 1 | – | 1 | 8.9 |
| fixed beta | 0.1 | 0.988 | 3 | 3 | 0 | 1 | – | 0.929 | 28.9 |
| fixed beta | 0.25 | 0.942 | 3 | 3 | 0 | 1 | – | 0.662 | 26.3 |
| fixed beta | 0.5 | 0.868 | 2.71 | 2.71 | 0 | 1 | – | 0.412 | 27.4 |
| fixed beta | 0.75 | 0.817 | 1.84 | 1.84 | 0 | 0.98 | – | 0.301 | 27.2 |
| fixed beta | 1.0 | 0.781 | 1.39 | 1.39 | 0 | 0.91 | – | 0.239 | 25.6 |
| random beta | U{0.1,0.25,0.5,0.75,1} | 0.879 | 2.39 | 2.39 | 3.41e-12 | 0.978 | – | 0.507 | 27.1 |
| A_mix | average of fixed | 0.879 | 2.39 | 2.39 | 0 | 1 | – | 0.507 | – |
| per-pair beta | U[0.1,1] | 0.879 | 2.48 | 2.48 | 0.00291 | 1 | – | 0.503 | 26 |

## Random arms vs the deterministic frontiers at the same quality

Lower is better for every metric here. '–' = the frontier does not reach that quality.

| dataset | random arm | quality | metric | random arm | fixed beta at same quality | PLRA at same quality | A_mix |
|---|---|---|---|---|---|---|---|
| Adversarial (synthetic) | random beta | 0.902 | worstGain | 1.47 ± 0.188 | 1.27 ± 0.157 | 1.11 ± 0.0184 | 1.47 ± 0.188 |
| Adversarial (synthetic) | random beta | 0.902 | groupHitProb | 0.85 ± 0.0303 | 0.879 ± 0.0381 | 0.877 ± 0.0604 | 0.926 ± 0.0242 |
| Adversarial (synthetic) | random beta | 0.902 | ringHitProb | 0.779 ± 0.00965 | 0.777 ± 0.0234 | 0.637 ± 0.00987 | 0.832 ± 0.0203 |
| Adversarial (synthetic) | per-pair beta | 0.907 | worstGain | 1.42 ± 0.175 | 1.33 ± 0.164 | 1.14 ± 0.0271 | – |
| Adversarial (synthetic) | per-pair beta | 0.907 | groupHitProb | 0.912 ± 0.0648 | 0.89 ± 0.0347 | 0.893 ± 0.0646 | – |
| Adversarial (synthetic) | per-pair beta | 0.907 | ringHitProb | 0.789 ± 0.0407 | 0.792 ± 0.0187 | 0.651 ± 0.0134 | – |
| PrefLib 1 (bids) | random beta | 0.883 | worstGain | 1.62 | 1.86 | 1.88 | 1.62 |
| PrefLib 1 (bids) | random beta | 0.883 | groupHitProb | 0.964 | 0.99 | 1 | 0.98 |
| PrefLib 1 (bids) | per-pair beta | 0.884 | worstGain | 2 | 1.87 | 1.89 | – |
| PrefLib 1 (bids) | per-pair beta | 0.884 | groupHitProb | 1 | 0.991 | 1 | – |
| PrefLib 2 (bids) | random beta | 0.887 | worstGain | 1.56 | 1.7 | 1.28 | 1.56 |
| PrefLib 2 (bids) | random beta | 0.887 | groupHitProb | 0.944 | 0.986 | 1 | 0.99 |
| PrefLib 2 (bids) | per-pair beta | 0.894 | worstGain | 1.82 | 1.75 | 1.33 | – |
| PrefLib 2 (bids) | per-pair beta | 0.894 | groupHitProb | 0.98 | 0.992 | 1 | – |
| PrefLib 3 (bids) | random beta | 0.896 | worstGain | 2.11 | 2.05 | 1.83 | 2.11 |
| PrefLib 3 (bids) | random beta | 0.896 | groupHitProb | 0.944 | 0.987 | 1 | 1 |
| PrefLib 3 (bids) | per-pair beta | 0.905 | worstGain | 2.23 | 2.13 | 1.9 | – |
| PrefLib 3 (bids) | per-pair beta | 0.905 | groupHitProb | 0.998 | 0.994 | 1 | – |
| AAMAS 2016 (bids) | random beta | 0.862 | worstGain | 2.11 | 2 | 1.8 | 2.11 |
| AAMAS 2016 (bids) | random beta | 0.862 | groupHitProb | 0.956 | 0.998 | 0.95 | 1 |
| AAMAS 2016 (bids) | per-pair beta | 0.864 | worstGain | 1.95 | 2.01 | 1.81 | – |
| AAMAS 2016 (bids) | per-pair beta | 0.864 | groupHitProb | 0.994 | 0.999 | 0.952 | – |
| AAMAS 2015 (bids) | random beta | 0.867 | worstGain | 2.13 | 2.19 | 1.74 | 2.13 |
| AAMAS 2015 (bids) | random beta | 0.867 | groupHitProb | 0.946 | 0.989 | 1 | 0.98 |
| AAMAS 2015 (bids) | per-pair beta | 0.872 | worstGain | 2.19 | 2.22 | 1.78 | – |
| AAMAS 2015 (bids) | per-pair beta | 0.872 | groupHitProb | 1 | 0.99 | 1 | – |
| ICLR 2018 (text) | random beta | 0.879 | worstGain | 2.39 | 2.75 | 1.2 | 2.39 |
| ICLR 2018 (text) | random beta | 0.879 | groupHitProb | 0.978 | 1 | 0.881 | 1 |
| ICLR 2018 (text) | per-pair beta | 0.879 | worstGain | 2.48 | 2.75 | 1.2 | – |
| ICLR 2018 (text) | per-pair beta | 0.879 | groupHitProb | 1 | 1 | 0.881 | – |
