# RQ3(c): randomized perturbation functions

Gains = expected number of attackers on the target after the attack minus before (lower = more robust). worstGain: the attacker best-responds to the family without seeing the draw. valueOfHidingF = (attacker who sees the draw) - (attacker who does not). Synthetic rows average over seeds (mean ± 95% CI).

## synthetic

| arm | param | quality | worstGain | awareWorstGain | valueOfHidingF | groupHitProb | ringHitProb | avgMaxProb | solve s |
|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.3 | 0.728 | 0.6 | 0.6 | 0 | 0.733 | 0.533 | 0.3 | 0.00321 |
| PLRA | 0.4 | 0.799 | 1.2 | 1.2 | 0 | 0.867 | 0.681 | 0.4 | 0.00302 |
| PLRA | 0.5 | 0.852 | 1.5 | 1.5 | 0 | 0.833 | 0.747 | 0.5 | 0.00302 |
| PLRA | 0.7 | 0.925 | 2.1 | 2.1 | 0 | 1 | 0.964 | 0.7 | 0.003 |
| PLRA | 1.0 | 1 | 3 | 3 | 0 | 1 | 1 | 1 | 0.00293 |
| fixed beta | 0.1 | 0.993 | 2.39 | 2.39 | 0 | 1 | 1 | 0.962 | 0.0179 |
| fixed beta | 0.25 | 0.96 | 1.84 | 1.84 | 0 | 1 | 1 | 0.826 | 0.00548 |
| fixed beta | 0.5 | 0.866 | 1.72 | 1.72 | 0 | 0.967 | 0.905 | 0.566 | 0.00615 |
| fixed beta | 0.75 | 0.791 | 1.3 | 1.3 | 0 | 0.867 | 0.801 | 0.431 | 0.00534 |
| fixed beta | 1.0 | 0.737 | 0.872 | 0.872 | 0 | 0.833 | 0.633 | 0.351 | 0.00538 |
| random beta | U{0.1,0.25,0.5,0.75,1} | 0.869 | 1.43 | 1.62 | 0.197 | 0.933 | 0.868 | 0.626 | 0.00805 |
| A_mix | average of fixed | 0.869 | 1.43 | 1.43 | 0 | 0.967 | 0.932 | 0.626 | – |
| per-pair beta | U[0.1,1] | 0.875 | 1.61 | 1.61 | 0 | 0.983 | 0.913 | 0.753 | 0.00591 |

## preflib1

| arm | param | quality | worstGain | awareWorstGain | valueOfHidingF | groupHitProb | ringHitProb | avgMaxProb | solve s |
|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.3 | 0.69 | 0.9 | 0.9 | 0 | 0.8 | – | 0.3 | 0.0056 |
| PLRA | 0.4 | 0.77 | 1.2 | 1.2 | 0 | 0.933 | – | 0.4 | 0.00562 |
| PLRA | 0.5 | 0.83 | 1.5 | 1.5 | 0 | 1 | – | 0.5 | 0.00536 |
| PLRA | 0.7 | 0.914 | 2.1 | 2.1 | 0 | 1 | – | 0.7 | 0.0054 |
| PLRA | 1.0 | 1 | 2 | 2 | 0 | 1 | – | 1 | 0.00488 |
| fixed beta | 0.1 | 1 | 2.26 | 2.26 | 0 | 1 | – | 0.832 | 0.00938 |
| fixed beta | 0.25 | 0.989 | 2.02 | 2.02 | 0 | 1 | – | 0.808 | 0.01 |
| fixed beta | 0.5 | 0.9 | 1.63 | 1.63 | 0 | 1 | – | 0.605 | 0.00888 |
| fixed beta | 0.75 | 0.798 | 1.32 | 1.32 | 0 | 0.933 | – | 0.443 | 0.00898 |
| fixed beta | 1.0 | 0.728 | 0.938 | 0.938 | 0 | 0.933 | – | 0.352 | 0.00876 |
| random beta | U{0.1,0.25,0.5,0.75,1} | 0.883 | 1.63 | 1.63 | 0 | 0.973 | – | 0.608 | 0.00921 |
| A_mix | average of fixed | 0.883 | 1.63 | 1.63 | 0 | 1 | – | 0.608 | – |
| per-pair beta | U[0.1,1] | 0.887 | 1.5 | 1.5 | 0 | 0.983 | – | 0.731 | 0.0105 |

## Random arms vs the deterministic frontiers at the same quality

Lower is better for every metric here. '–' = the frontier does not reach that quality.

| dataset | random arm | quality | metric | random arm | fixed beta at same quality | PLRA at same quality | A_mix |
|---|---|---|---|---|---|---|---|
| synthetic | random beta | 0.869 | worstGain | 1.43 | 1.72 | 1.64 | 1.43 |
| synthetic | random beta | 0.869 | groupHitProb | 0.933 | 0.968 | 0.872 | 0.967 |
| synthetic | random beta | 0.869 | ringHitProb | 0.868 | 0.909 | 0.797 | 0.932 |
| synthetic | per-pair beta | 0.875 | worstGain | 1.61 | 1.73 | 1.68 | – |
| synthetic | per-pair beta | 0.875 | groupHitProb | 0.983 | 0.97 | 0.884 | – |
| synthetic | per-pair beta | 0.875 | ringHitProb | 0.913 | 0.914 | 0.813 | – |
| preflib1 | random beta | 0.883 | worstGain | 1.63 | 1.58 | 1.88 | 1.63 |
| preflib1 | random beta | 0.883 | groupHitProb | 0.973 | 0.989 | 1 | 1 |
| preflib1 | per-pair beta | 0.887 | worstGain | 1.5 | 1.59 | 1.91 | – |
| preflib1 | per-pair beta | 0.887 | groupHitProb | 0.983 | 0.991 | 1 | – |
