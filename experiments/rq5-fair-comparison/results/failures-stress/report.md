# RQ5 experiment 5: FIRM's failures and redraws (stress)

theta = 0.6 for the bounds (Table 3); the pivotal sampler (FIRM as run) always draws exactly c*ell reviewers, so its lists are never too short and the bounds, which assume independent coins, are a reference only. eps_hat = failed raw lists / raw lists; delta_hat = infeasible ILPs / ILPs; deltaAdmUB = inf means Lemma 3 is vacuous (rho >= theta(1 - eps_UB) = rhoThreshold).

| instance | objective | sampler | c | rho | keep | status | eps_hat (worst paper) | eps_UB | no senior / few regions / short | delta_hat | delta_adm UB | rho threshold | attempts (max) | gave up | ILP vars (UB) | ILP rows (UB) | run s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| adversarial-0 | PLRA | pivotal | 2 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | independent | 2 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | pivotal | 2 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | independent | 2 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | pivotal | 2 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | independent | 2 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | pivotal | 2 | 0.9 | 1.0 | ok | 0.0367 (0.188) | 1.41 | 55 / 44 / 0 | 0.615 | inf (vacuous) | -0.247 | 2.6 (8) | 0 | 600 (6e+05) | 553 (1.54e+08) | 0.05 |
| adversarial-0 | PLRA | independent | 2 | 0.9 | 1.0 | ok | 0.126 (0.268) | 1.41 | 111 / 153 / 329 | 0.756 | inf (vacuous) | -0.247 | 4.1 (7) | 0 | 639 (6e+05) | 592 (1.54e+08) | 0.0656 |
| adversarial-0 | PLRA | pivotal | 2 | 1 | 1.0 | ok | 0.0312 (0.139) | 1.41 | 50 / 50 / 0 | 0.677 | inf (vacuous) | -0.247 | 3.1 (8) | 0 | 600 (6e+05) | 564 (1.68e+08) | 0.0597 |
| adversarial-0 | PLRA | independent | 2 | 1 | 1.0 | ok | 0.117 (0.292) | 1.41 | 115 / 146 / 418 | 0.804 | inf (vacuous) | -0.247 | 5.1 (9) | 0 | 636 (6e+05) | 600 (1.68e+08) | 0.0833 |
| adversarial-0 | PLRA | pivotal | 3 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | independent | 3 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | pivotal | 3 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | independent | 3 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | pivotal | 3 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | independent | 3 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | pivotal | 3 | 0.9 | 1.0 | ok | 0.002 (0.0909) | 0.669 | 2 / 0 / 0 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 900 (2.72e+03) | 784 (3.73e+03) | 0.0519 |
| adversarial-0 | PLRA | independent | 3 | 0.9 | 1.0 | ok | 0.0423 (0.2) | 0.669 | 6 / 5 / 42 | 0.167 | inf (vacuous) | 0.199 | 1.2 (2) | 0 | 924 (2.72e+03) | 813 (3.73e+03) | 0.0525 |
| adversarial-0 | PLRA | pivotal | 3 | 1 | 1.0 | ok | 0.000999 (0.0909) | 0.669 | 1 / 0 / 0 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 900 (2.72e+03) | 812 (3.85e+03) | 0.0552 |
| adversarial-0 | PLRA | independent | 3 | 1 | 1.0 | ok | 0.0394 (0.167) | 0.669 | 2 / 1 / 38 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 925 (2.72e+03) | 838 (3.85e+03) | 0.0629 |
| adversarial-0 | PLRA | pivotal | 4 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | independent | 4 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | pivotal | 4 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | independent | 4 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | pivotal | 4 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | independent | 4 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | pivotal | 4 | 0.9 | 1.0 | ok | 0.000999 (0.0909) | 0.404 | 1 / 0 / 0 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 1.2e+03 (2.01e+03) | 1.08e+03 (2.41e+03) | 0.0781 |
| adversarial-0 | PLRA | independent | 4 | 0.9 | 1.0 | ok | 0.0263 (0.167) | 0.404 | 0 / 0 / 27 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 1.22e+03 (2.01e+03) | 1.11e+03 (2.41e+03) | 0.0677 |
| adversarial-0 | PLRA | pivotal | 4 | 1 | 1.0 | ok | 0 (0) | 0.404 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 1.2e+03 (2.01e+03) | 1.09e+03 (2.47e+03) | 0.0787 |
| adversarial-0 | PLRA | independent | 4 | 1 | 1.0 | ok | 0.0283 (0.154) | 0.404 | 1 / 1 / 30 | 0.0909 | inf (vacuous) | 0.358 | 1.1 (2) | 0 | 1.23e+03 (2.01e+03) | 1.15e+03 (2.47e+03) | 0.0824 |
| adversarial-0 | PLRA | pivotal | 6 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | independent | 6 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | pivotal | 6 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | independent | 6 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | pivotal | 6 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | independent | 6 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | pivotal | 6 | 0.9 | 1.0 | ok | 0 (0) | 0.196 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 1.8e+03 (2.24e+03) | 1.73e+03 (2.56e+03) | 0.0971 |
| adversarial-0 | PLRA | independent | 6 | 0.9 | 1.0 | ok | 0.00398 (0.0909) | 0.196 | 0 / 0 / 4 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 1.82e+03 (2.24e+03) | 1.78e+03 (2.56e+03) | 0.128 |
| adversarial-0 | PLRA | pivotal | 6 | 1 | 1.0 | ok | 0 (0) | 0.196 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 1.8e+03 (2.24e+03) | 1.78e+03 (2.64e+03) | 0.124 |
| adversarial-0 | PLRA | independent | 6 | 1 | 1.0 | ok | 0.002 (0.0909) | 0.196 | 0 / 0 / 2 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 1.82e+03 (2.24e+03) | 1.83e+03 (2.64e+03) | 0.132 |
| adversarial-0 | PLRA | pivotal | 8 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | independent | 8 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | pivotal | 8 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | independent | 8 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | pivotal | 8 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | independent | 8 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0 | PLRA | pivotal | 8 | 0.9 | 1.0 | ok | 0 (0) | 0.107 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 2.4e+03 (2.69e+03) | 2.59e+03 (3.15e+03) | 0.161 |
| adversarial-0 | PLRA | independent | 8 | 0.9 | 1.0 | ok | 0.002 (0.0909) | 0.107 | 0 / 0 / 2 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 2.41e+03 (2.69e+03) | 2.59e+03 (3.15e+03) | 0.135 |
| adversarial-0 | PLRA | pivotal | 8 | 1 | 1.0 | ok | 0 (0) | 0.107 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 2.4e+03 (2.69e+03) | 2.66e+03 (3.22e+03) | 0.184 |
| adversarial-0 | PLRA | independent | 8 | 1 | 1.0 | ok | 0 (0) | 0.107 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 2.41e+03 (2.69e+03) | 2.69e+03 (3.22e+03) | 0.139 |
| adversarial-0-keep0.85 | PLRA | pivotal | 2 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | independent | 2 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | pivotal | 2 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | independent | 2 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | pivotal | 2 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | independent | 2 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | pivotal | 2 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | independent | 2 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | pivotal | 2 | 1 | 0.85 | ok | 0.021 (0.13) | 1.41 | 27 / 16 / 0 | 0.5 | inf (vacuous) | -0.247 | 2 (6) | 0 | 600 (6e+05) | 531 (1.4e+08) | 0.0728 |
| adversarial-0-keep0.85 | PLRA | independent | 2 | 1 | 0.85 | ok | 0.112 (0.232) | 1.41 | 95 / 132 / 315 | 0.767 | inf (vacuous) | -0.247 | 4.3 (11) | 0 | 633 (6e+05) | 564 (1.4e+08) | 0.0725 |
| adversarial-0-keep0.85 | PLRA | pivotal | 3 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | independent | 3 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | pivotal | 3 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | independent | 3 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | pivotal | 3 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | independent | 3 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | pivotal | 3 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | independent | 3 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | pivotal | 3 | 1 | 0.85 | ok | 0.002 (0.0909) | 0.669 | 1 / 1 / 0 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 900 (2.72e+03) | 767 (3.5e+03) | 0.109 |
| adversarial-0-keep0.85 | PLRA | independent | 3 | 1 | 0.85 | ok | 0.0443 (0.267) | 0.669 | 6 / 3 / 42 | 0.0909 | inf (vacuous) | 0.199 | 1.1 (2) | 0 | 934 (2.72e+03) | 784 (3.5e+03) | 0.13 |
| adversarial-0-keep0.85 | PLRA | pivotal | 4 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | independent | 4 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | pivotal | 4 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | independent | 4 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | pivotal | 4 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | independent | 4 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | pivotal | 4 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | independent | 4 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | pivotal | 4 | 1 | 0.85 | ok | 0 (0) | 0.404 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 1.2e+03 (2.01e+03) | 1.04e+03 (2.3e+03) | 0.121 |
| adversarial-0-keep0.85 | PLRA | independent | 4 | 1 | 0.85 | ok | 0.0301 (0.167) | 0.404 | 1 / 0 / 30 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 1.23e+03 (2.01e+03) | 1.07e+03 (2.3e+03) | 0.125 |
| adversarial-0-keep0.85 | PLRA | pivotal | 6 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | independent | 6 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | pivotal | 6 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | independent | 6 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | pivotal | 6 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | independent | 6 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | pivotal | 6 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | independent | 6 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | pivotal | 6 | 1 | 0.85 | ok | 0 (0) | 0.196 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 1.8e+03 (2.24e+03) | 1.68e+03 (2.47e+03) | 0.192 |
| adversarial-0-keep0.85 | PLRA | independent | 6 | 1 | 0.85 | ok | 0.00299 (0.0909) | 0.196 | 0 / 0 / 3 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 1.81e+03 (2.24e+03) | 1.71e+03 (2.47e+03) | 0.208 |
| adversarial-0-keep0.85 | PLRA | pivotal | 8 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | independent | 8 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | pivotal | 8 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | independent | 8 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | pivotal | 8 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | independent | 8 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | pivotal | 8 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | independent | 8 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.85 | PLRA | pivotal | 8 | 1 | 0.85 | ok | 0 (0) | 0.107 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 2.4e+03 (2.69e+03) | 2.46e+03 (3.03e+03) | 0.249 |
| adversarial-0-keep0.85 | PLRA | independent | 8 | 1 | 0.85 | ok | 0.002 (0.0909) | 0.107 | 0 / 0 / 2 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 2.41e+03 (2.69e+03) | 2.51e+03 (3.03e+03) | 0.282 |
| adversarial-0-keep0.9 | PLRA | pivotal | 2 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | independent | 2 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | pivotal | 2 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | independent | 2 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | pivotal | 2 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | independent | 2 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | pivotal | 2 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | independent | 2 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | pivotal | 2 | 1 | 0.9 | ok | 0.033 (0.185) | 1.41 | 45 / 30 / 0 | 0.545 | inf (vacuous) | -0.247 | 2.2 (4) | 0 | 600 (6e+05) | 560 (1.67e+08) | 0.0716 |
| adversarial-0-keep0.9 | PLRA | independent | 2 | 1 | 0.9 | ok | 0.126 (0.254) | 1.41 | 151 / 168 / 356 | 0.787 | inf (vacuous) | -0.247 | 4.7 (20) | 0 | 636 (6e+05) | 593 (1.67e+08) | 0.0963 |
| adversarial-0-keep0.9 | PLRA | pivotal | 3 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | independent | 3 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | pivotal | 3 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | independent | 3 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | pivotal | 3 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | independent | 3 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | pivotal | 3 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | independent | 3 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | pivotal | 3 | 1 | 0.9 | ok | 0.00299 (0.0909) | 0.669 | 3 / 0 / 0 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 900 (2.72e+03) | 811 (3.93e+03) | 0.107 |
| adversarial-0-keep0.9 | PLRA | independent | 3 | 1 | 0.9 | ok | 0.042 (0.188) | 0.669 | 2 / 2 / 53 | 0.231 | inf (vacuous) | 0.199 | 1.3 (2) | 0 | 923 (2.72e+03) | 826 (3.93e+03) | 0.131 |
| adversarial-0-keep0.9 | PLRA | pivotal | 4 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | independent | 4 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | pivotal | 4 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | independent | 4 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | pivotal | 4 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | independent | 4 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | pivotal | 4 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | independent | 4 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | pivotal | 4 | 1 | 0.9 | ok | 0.002 (0.0909) | 0.404 | 2 / 0 / 0 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 1.2e+03 (2.01e+03) | 1.12e+03 (2.51e+03) | 0.0991 |
| adversarial-0-keep0.9 | PLRA | independent | 4 | 1 | 0.9 | ok | 0.0282 (0.231) | 0.404 | 0 / 0 / 29 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 1.22e+03 (2.01e+03) | 1.14e+03 (2.51e+03) | 0.129 |
| adversarial-0-keep0.9 | PLRA | pivotal | 6 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | independent | 6 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | pivotal | 6 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | independent | 6 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | pivotal | 6 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | independent | 6 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | pivotal | 6 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | independent | 6 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | pivotal | 6 | 1 | 0.9 | ok | 0 (0) | 0.196 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 1.8e+03 (2.24e+03) | 1.85e+03 (2.71e+03) | 0.226 |
| adversarial-0-keep0.9 | PLRA | independent | 6 | 1 | 0.9 | ok | 0.00398 (0.0909) | 0.196 | 0 / 0 / 4 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 1.81e+03 (2.24e+03) | 1.85e+03 (2.71e+03) | 0.185 |
| adversarial-0-keep0.9 | PLRA | pivotal | 8 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | independent | 8 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | pivotal | 8 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | independent | 8 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | pivotal | 8 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | independent | 8 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | pivotal | 8 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | independent | 8 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-0-keep0.9 | PLRA | pivotal | 8 | 1 | 0.9 | ok | 0 (0) | 0.107 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 2.4e+03 (2.69e+03) | 2.71e+03 (3.34e+03) | 0.218 |
| adversarial-0-keep0.9 | PLRA | independent | 8 | 1 | 0.9 | ok | 0.00299 (0.0909) | 0.107 | 0 / 0 / 3 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 2.41e+03 (2.69e+03) | 2.73e+03 (3.34e+03) | 0.203 |
| adversarial-1 | PLRA | pivotal | 2 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | independent | 2 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | pivotal | 2 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | independent | 2 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | pivotal | 2 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | independent | 2 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | pivotal | 2 | 0.9 | 1.0 | ok | 0.0302 (0.182) | 1.41 | 24 / 60 / 0 | 0.63 | inf (vacuous) | -0.247 | 2.7 (5) | 0 | 600 (6e+05) | 571 (1.64e+08) | 0.05 |
| adversarial-1 | PLRA | independent | 2 | 0.9 | 1.0 | ok | 0.125 (0.262) | 1.41 | 94 / 203 / 390 | 0.792 | inf (vacuous) | -0.247 | 4.8 (15) | 0 | 636 (6e+05) | 609 (1.64e+08) | 0.0745 |
| adversarial-1 | PLRA | pivotal | 2 | 1 | 1.0 | ok | 0.0316 (0.167) | 1.41 | 39 / 59 / 0 | 0.667 | inf (vacuous) | -0.247 | 3 (7) | 0 | 600 (6e+05) | 562 (1.58e+08) | 0.0537 |
| adversarial-1 | PLRA | independent | 2 | 1 | 1.0 | ok | 0.126 (0.268) | 1.41 | 78 / 178 / 334 | 0.756 | inf (vacuous) | -0.247 | 4.1 (8) | 0 | 636 (6e+05) | 598 (1.58e+08) | 0.0658 |
| adversarial-1 | PLRA | pivotal | 3 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | independent | 3 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | pivotal | 3 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | independent | 3 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | pivotal | 3 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | independent | 3 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | pivotal | 3 | 0.9 | 1.0 | ok | 0.000999 (0.0909) | 0.669 | 0 / 1 / 0 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 900 (2.72e+03) | 823 (3.91e+03) | 0.0459 |
| adversarial-1 | PLRA | independent | 3 | 0.9 | 1.0 | ok | 0.0544 (0.25) | 0.669 | 4 / 4 / 61 | 0.167 | inf (vacuous) | 0.199 | 1.2 (2) | 0 | 922 (2.72e+03) | 840 (3.91e+03) | 0.0528 |
| adversarial-1 | PLRA | pivotal | 3 | 1 | 1.0 | ok | 0.00332 (0.143) | 0.669 | 2 / 2 / 0 | 0.167 | inf (vacuous) | 0.199 | 1.2 (2) | 0 | 900 (2.72e+03) | 800 (3.9e+03) | 0.0563 |
| adversarial-1 | PLRA | independent | 3 | 1 | 1.0 | ok | 0.0503 (0.167) | 0.669 | 1 / 4 / 48 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 921 (2.72e+03) | 830 (3.9e+03) | 0.0505 |
| adversarial-1 | PLRA | pivotal | 4 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | independent | 4 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | pivotal | 4 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | independent | 4 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | pivotal | 4 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | independent | 4 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | pivotal | 4 | 0.9 | 1.0 | ok | 0 (0) | 0.404 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 1.2e+03 (2.01e+03) | 1.08e+03 (2.46e+03) | 0.071 |
| adversarial-1 | PLRA | independent | 4 | 0.9 | 1.0 | ok | 0.0357 (0.231) | 0.404 | 0 / 1 / 36 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 1.22e+03 (2.01e+03) | 1.11e+03 (2.46e+03) | 0.0562 |
| adversarial-1 | PLRA | pivotal | 4 | 1 | 1.0 | ok | 0 (0) | 0.404 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 1.2e+03 (2.01e+03) | 1.09e+03 (2.48e+03) | 0.07 |
| adversarial-1 | PLRA | independent | 4 | 1 | 1.0 | ok | 0.0291 (0.167) | 0.404 | 1 / 0 / 29 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 1.21e+03 (2.01e+03) | 1.1e+03 (2.48e+03) | 0.0659 |
| adversarial-1 | PLRA | pivotal | 6 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | independent | 6 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | pivotal | 6 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | independent | 6 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | pivotal | 6 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | independent | 6 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | pivotal | 6 | 0.9 | 1.0 | ok | 0 (0) | 0.196 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 1.8e+03 (2.24e+03) | 1.75e+03 (2.64e+03) | 0.086 |
| adversarial-1 | PLRA | independent | 6 | 0.9 | 1.0 | ok | 0.00596 (0.167) | 0.196 | 0 / 0 / 6 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 1.8e+03 (2.24e+03) | 1.79e+03 (2.64e+03) | 0.0799 |
| adversarial-1 | PLRA | pivotal | 6 | 1 | 1.0 | ok | 0 (0) | 0.196 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 1.8e+03 (2.24e+03) | 1.77e+03 (2.65e+03) | 0.0879 |
| adversarial-1 | PLRA | independent | 6 | 1 | 1.0 | ok | 0.00498 (0.0909) | 0.196 | 0 / 0 / 5 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 1.8e+03 (2.24e+03) | 1.76e+03 (2.65e+03) | 0.0824 |
| adversarial-1 | PLRA | pivotal | 8 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | independent | 8 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | pivotal | 8 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | independent | 8 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | pivotal | 8 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | independent | 8 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1 | PLRA | pivotal | 8 | 0.9 | 1.0 | ok | 0 (0) | 0.107 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 2.4e+03 (2.69e+03) | 2.63e+03 (3.25e+03) | 0.127 |
| adversarial-1 | PLRA | independent | 8 | 0.9 | 1.0 | ok | 0.002 (0.0909) | 0.107 | 0 / 0 / 2 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 2.4e+03 (2.69e+03) | 2.58e+03 (3.25e+03) | 0.106 |
| adversarial-1 | PLRA | pivotal | 8 | 1 | 1.0 | ok | 0 (0) | 0.107 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 2.4e+03 (2.69e+03) | 2.61e+03 (3.26e+03) | 0.126 |
| adversarial-1 | PLRA | independent | 8 | 1 | 1.0 | ok | 0.000999 (0.0909) | 0.107 | 0 / 0 / 1 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 2.4e+03 (2.69e+03) | 2.62e+03 (3.26e+03) | 0.132 |
| adversarial-1-keep0.85 | PLRA | pivotal | 2 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | independent | 2 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | pivotal | 2 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | independent | 2 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | pivotal | 2 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | independent | 2 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | pivotal | 2 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | independent | 2 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | pivotal | 2 | 1 | 0.85 | ok | 0.033 (0.15) | 1.41 | 39 / 77 / 0 | 0.706 | inf (vacuous) | -0.247 | 3.4 (12) | 0 | 600 (6e+05) | 556 (1.51e+08) | 0.0809 |
| adversarial-1-keep0.85 | PLRA | independent | 2 | 1 | 0.85 | ok | 0.128 (0.253) | 1.41 | 109 / 287 / 512 | 0.839 | inf (vacuous) | -0.247 | 6.2 (23) | 0 | 639 (6e+05) | 595 (1.51e+08) | 0.115 |
| adversarial-1-keep0.85 | PLRA | pivotal | 3 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | independent | 3 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | pivotal | 3 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | independent | 3 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | pivotal | 3 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | independent | 3 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | pivotal | 3 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | independent | 3 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | pivotal | 3 | 1 | 0.85 | ok | 0 (0) | 0.669 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 900 (2.72e+03) | 795 (3.74e+03) | 0.163 |
| adversarial-1-keep0.85 | PLRA | independent | 3 | 1 | 0.85 | ok | 0.0566 (0.214) | 0.669 | 5 / 0 / 61 | 0.0909 | inf (vacuous) | 0.199 | 1.1 (2) | 0 | 929 (2.72e+03) | 818 (3.74e+03) | 0.147 |
| adversarial-1-keep0.85 | PLRA | pivotal | 4 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | independent | 4 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | pivotal | 4 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | independent | 4 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | pivotal | 4 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | independent | 4 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | pivotal | 4 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | independent | 4 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | pivotal | 4 | 1 | 0.85 | ok | 0 (0) | 0.404 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 1.2e+03 (2.01e+03) | 1.07e+03 (2.47e+03) | 0.129 |
| adversarial-1-keep0.85 | PLRA | independent | 4 | 1 | 0.85 | ok | 0.0357 (0.231) | 0.404 | 1 / 0 / 36 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 1.22e+03 (2.01e+03) | 1.11e+03 (2.47e+03) | 0.16 |
| adversarial-1-keep0.85 | PLRA | pivotal | 6 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | independent | 6 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | pivotal | 6 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | independent | 6 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | pivotal | 6 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | independent | 6 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | pivotal | 6 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | independent | 6 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | pivotal | 6 | 1 | 0.85 | ok | 0 (0) | 0.196 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 1.8e+03 (2.24e+03) | 1.82e+03 (2.71e+03) | 0.195 |
| adversarial-1-keep0.85 | PLRA | independent | 6 | 1 | 0.85 | ok | 0.00498 (0.0909) | 0.196 | 0 / 0 / 5 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 1.82e+03 (2.24e+03) | 1.84e+03 (2.71e+03) | 0.191 |
| adversarial-1-keep0.85 | PLRA | pivotal | 8 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | independent | 8 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | pivotal | 8 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | independent | 8 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | pivotal | 8 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | independent | 8 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | pivotal | 8 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | independent | 8 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.85 | PLRA | pivotal | 8 | 1 | 0.85 | ok | 0 (0) | 0.107 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 2.4e+03 (2.69e+03) | 2.69e+03 (3.38e+03) | 0.263 |
| adversarial-1-keep0.85 | PLRA | independent | 8 | 1 | 0.85 | ok | 0.000999 (0.0909) | 0.107 | 0 / 0 / 1 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 2.42e+03 (2.69e+03) | 2.72e+03 (3.38e+03) | 0.266 |
| adversarial-1-keep0.9 | PLRA | pivotal | 2 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | independent | 2 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | pivotal | 2 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | independent | 2 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | pivotal | 2 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | independent | 2 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | pivotal | 2 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | independent | 2 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | pivotal | 2 | 1 | 0.9 | ok | 0.0255 (0.161) | 1.41 | 18 / 50 / 0 | 0.615 | inf (vacuous) | -0.247 | 2.6 (4) | 0 | 600 (6e+05) | 565 (1.61e+08) | 0.047 |
| adversarial-1-keep0.9 | PLRA | independent | 2 | 1 | 0.9 | ok | 0.12 (0.266) | 1.41 | 73 / 195 / 371 | 0.787 | inf (vacuous) | -0.247 | 4.7 (14) | 0 | 636 (6e+05) | 604 (1.61e+08) | 0.0771 |
| adversarial-1-keep0.9 | PLRA | pivotal | 3 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | independent | 3 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | pivotal | 3 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | independent | 3 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | pivotal | 3 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | independent | 3 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | pivotal | 3 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | independent | 3 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | pivotal | 3 | 1 | 0.9 | ok | 0.000999 (0.0909) | 0.669 | 0 / 1 / 0 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 900 (2.72e+03) | 823 (3.85e+03) | 0.0663 |
| adversarial-1-keep0.9 | PLRA | independent | 3 | 1 | 0.9 | ok | 0.0566 (0.2) | 0.669 | 0 / 5 / 67 | 0.167 | inf (vacuous) | 0.199 | 1.2 (2) | 0 | 934 (2.72e+03) | 846 (3.85e+03) | 0.0705 |
| adversarial-1-keep0.9 | PLRA | pivotal | 4 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | independent | 4 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | pivotal | 4 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | independent | 4 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | pivotal | 4 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | independent | 4 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | pivotal | 4 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | independent | 4 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | pivotal | 4 | 1 | 0.9 | ok | 0 (0) | 0.404 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 1.2e+03 (2.01e+03) | 1.08e+03 (2.44e+03) | 0.0813 |
| adversarial-1-keep0.9 | PLRA | independent | 4 | 1 | 0.9 | ok | 0.0375 (0.167) | 0.404 | 0 / 0 / 39 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 1.23e+03 (2.01e+03) | 1.11e+03 (2.44e+03) | 0.0711 |
| adversarial-1-keep0.9 | PLRA | pivotal | 6 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | independent | 6 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | pivotal | 6 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | independent | 6 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | pivotal | 6 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | independent | 6 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | pivotal | 6 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | independent | 6 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | pivotal | 6 | 1 | 0.9 | ok | 0 (0) | 0.196 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 1.8e+03 (2.24e+03) | 1.75e+03 (2.66e+03) | 0.0869 |
| adversarial-1-keep0.9 | PLRA | independent | 6 | 1 | 0.9 | ok | 0.00498 (0.0909) | 0.196 | 0 / 0 / 5 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 1.8e+03 (2.24e+03) | 1.79e+03 (2.66e+03) | 0.107 |
| adversarial-1-keep0.9 | PLRA | pivotal | 8 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | independent | 8 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | pivotal | 8 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | independent | 8 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | pivotal | 8 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | independent | 8 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | pivotal | 8 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | independent | 8 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-1-keep0.9 | PLRA | pivotal | 8 | 1 | 0.9 | ok | 0 (0) | 0.107 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 2.4e+03 (2.69e+03) | 2.6e+03 (3.28e+03) | 0.136 |
| adversarial-1-keep0.9 | PLRA | independent | 8 | 1 | 0.9 | ok | 0.00299 (0.0909) | 0.107 | 0 / 0 / 3 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 2.4e+03 (2.69e+03) | 2.59e+03 (3.28e+03) | 0.123 |
| adversarial-2 | PLRA | pivotal | 2 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | independent | 2 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | pivotal | 2 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | independent | 2 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | pivotal | 2 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | independent | 2 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | pivotal | 2 | 0.9 | 1.0 | ok | 0.0254 (0.109) | 1.41 | 47 / 60 / 0 | 0.756 | inf (vacuous) | -0.247 | 4.1 (10) | 0 | 600 (6e+05) | 592 (1.87e+08) | 0.0734 |
| adversarial-2 | PLRA | independent | 2 | 0.9 | 1.0 | ok | 0.123 (0.219) | 1.41 | 154 / 313 / 683 | 0.878 | inf (vacuous) | -0.247 | 8.2 (19) | 0 | 638 (6e+05) | 630 (1.87e+08) | 0.121 |
| adversarial-2 | PLRA | pivotal | 2 | 1 | 1.0 | ok | 0.0252 (0.122) | 1.41 | 36 / 75 / 0 | 0.767 | inf (vacuous) | -0.247 | 4.3 (11) | 0 | 600 (6e+05) | 595 (1.96e+08) | 0.0723 |
| adversarial-2 | PLRA | independent | 2 | 1 | 1.0 | ok | 0.119 (0.272) | 1.41 | 113 / 227 / 460 | 0.831 | inf (vacuous) | -0.247 | 5.9 (11) | 0 | 635 (6e+05) | 632 (1.96e+08) | 0.0865 |
| adversarial-2 | PLRA | pivotal | 3 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | independent | 3 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | pivotal | 3 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | independent | 3 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | pivotal | 3 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | independent | 3 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | pivotal | 3 | 0.9 | 1.0 | ok | 0.00181 (0.0833) | 0.669 | 0 / 2 / 0 | 0.0909 | inf (vacuous) | 0.199 | 1.1 (2) | 0 | 900 (2.72e+03) | 864 (4.37e+03) | 0.0755 |
| adversarial-2 | PLRA | independent | 3 | 0.9 | 1.0 | ok | 0.0542 (0.267) | 0.669 | 2 / 1 / 60 | 0.0909 | inf (vacuous) | 0.199 | 1.1 (2) | 0 | 923 (2.72e+03) | 898 (4.37e+03) | 0.0973 |
| adversarial-2 | PLRA | pivotal | 3 | 1 | 1.0 | ok | 0.000999 (0.0909) | 0.669 | 1 / 0 / 0 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 900 (2.72e+03) | 870 (4.44e+03) | 0.105 |
| adversarial-2 | PLRA | independent | 3 | 1 | 1.0 | ok | 0.0575 (0.231) | 0.669 | 5 / 2 / 54 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 925 (2.72e+03) | 905 (4.44e+03) | 0.148 |
| adversarial-2 | PLRA | pivotal | 4 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | independent | 4 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | pivotal | 4 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | independent | 4 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | pivotal | 4 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | independent | 4 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | pivotal | 4 | 0.9 | 1.0 | ok | 0 (0) | 0.404 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 1.2e+03 (2.01e+03) | 1.15e+03 (2.64e+03) | 0.251 |
| adversarial-2 | PLRA | independent | 4 | 0.9 | 1.0 | ok | 0.0338 (0.167) | 0.404 | 0 / 0 / 35 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 1.22e+03 (2.01e+03) | 1.17e+03 (2.64e+03) | 0.172 |
| adversarial-2 | PLRA | pivotal | 4 | 1 | 1.0 | ok | 0 (0) | 0.404 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 1.2e+03 (2.01e+03) | 1.18e+03 (2.68e+03) | 0.119 |
| adversarial-2 | PLRA | independent | 4 | 1 | 1.0 | ok | 0.0338 (0.167) | 0.404 | 1 / 0 / 34 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 1.22e+03 (2.01e+03) | 1.18e+03 (2.68e+03) | 0.172 |
| adversarial-2 | PLRA | pivotal | 6 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | independent | 6 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | pivotal | 6 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | independent | 6 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | pivotal | 6 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | independent | 6 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | pivotal | 6 | 0.9 | 1.0 | ok | 0 (0) | 0.196 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 1.8e+03 (2.24e+03) | 1.8e+03 (2.66e+03) | 0.184 |
| adversarial-2 | PLRA | independent | 6 | 0.9 | 1.0 | ok | 0.00794 (0.0909) | 0.196 | 0 / 0 / 8 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 1.81e+03 (2.24e+03) | 1.81e+03 (2.66e+03) | 0.173 |
| adversarial-2 | PLRA | pivotal | 6 | 1 | 1.0 | ok | 0 (0) | 0.196 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 1.8e+03 (2.24e+03) | 1.79e+03 (2.7e+03) | 0.172 |
| adversarial-2 | PLRA | independent | 6 | 1 | 1.0 | ok | 0.00794 (0.0909) | 0.196 | 0 / 0 / 8 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 1.81e+03 (2.24e+03) | 1.81e+03 (2.7e+03) | 0.177 |
| adversarial-2 | PLRA | pivotal | 8 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | independent | 8 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | pivotal | 8 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | independent | 8 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | pivotal | 8 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | independent | 8 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2 | PLRA | pivotal | 8 | 0.9 | 1.0 | ok | 0 (0) | 0.107 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 2.4e+03 (2.69e+03) | 2.6e+03 (3.19e+03) | 0.172 |
| adversarial-2 | PLRA | independent | 8 | 0.9 | 1.0 | ok | 0.000999 (0.0909) | 0.107 | 0 / 0 / 1 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 2.4e+03 (2.69e+03) | 2.59e+03 (3.19e+03) | 0.17 |
| adversarial-2 | PLRA | pivotal | 8 | 1 | 1.0 | ok | 0 (0) | 0.107 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 2.4e+03 (2.69e+03) | 2.6e+03 (3.19e+03) | 0.191 |
| adversarial-2 | PLRA | independent | 8 | 1 | 1.0 | ok | 0.00398 (0.0909) | 0.107 | 0 / 0 / 4 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 2.41e+03 (2.69e+03) | 2.6e+03 (3.19e+03) | 0.145 |
| adversarial-2-keep0.85 | PLRA | pivotal | 2 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | independent | 2 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | pivotal | 2 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | independent | 2 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | pivotal | 2 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | independent | 2 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | pivotal | 2 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | independent | 2 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | pivotal | 2 | 1 | 0.85 | ok | 0.0225 (0.122) | 1.41 | 38 / 45 / 0 | 0.722 | inf (vacuous) | -0.247 | 3.6 (8) | 0 | 600 (6e+05) | 566 (1.71e+08) | 0.115 |
| adversarial-2-keep0.85 | PLRA | independent | 2 | 1 | 0.85 | ok | 0.117 (0.257) | 1.41 | 98 / 185 / 408 | 0.808 | inf (vacuous) | -0.247 | 5.2 (22) | 0 | 634 (6e+05) | 600 (1.71e+08) | 0.156 |
| adversarial-2-keep0.85 | PLRA | pivotal | 3 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | independent | 3 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | pivotal | 3 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | independent | 3 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | pivotal | 3 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | independent | 3 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | pivotal | 3 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | independent | 3 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | pivotal | 3 | 1 | 0.85 | ok | 0.000999 (0.0909) | 0.669 | 0 / 1 / 0 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 900 (2.72e+03) | 794 (3.89e+03) | 0.198 |
| adversarial-2-keep0.85 | PLRA | independent | 3 | 1 | 0.85 | ok | 0.0412 (0.231) | 0.669 | 2 / 3 / 38 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 924 (2.72e+03) | 818 (3.89e+03) | 0.138 |
| adversarial-2-keep0.85 | PLRA | pivotal | 4 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | independent | 4 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | pivotal | 4 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | independent | 4 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | pivotal | 4 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | independent | 4 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | pivotal | 4 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | independent | 4 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | pivotal | 4 | 1 | 0.85 | ok | 0 (0) | 0.404 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 1.2e+03 (2.01e+03) | 1.06e+03 (2.38e+03) | 0.184 |
| adversarial-2-keep0.85 | PLRA | independent | 4 | 1 | 0.85 | ok | 0.0329 (0.167) | 0.404 | 2 / 0 / 32 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 1.23e+03 (2.01e+03) | 1.11e+03 (2.38e+03) | 0.141 |
| adversarial-2-keep0.85 | PLRA | pivotal | 6 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | independent | 6 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | pivotal | 6 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | independent | 6 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | pivotal | 6 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | independent | 6 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | pivotal | 6 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | independent | 6 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | pivotal | 6 | 1 | 0.85 | ok | 0 (0) | 0.196 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 1.8e+03 (2.24e+03) | 1.71e+03 (2.47e+03) | 0.184 |
| adversarial-2-keep0.85 | PLRA | independent | 6 | 1 | 0.85 | ok | 0.00398 (0.0909) | 0.196 | 0 / 0 / 4 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 1.82e+03 (2.24e+03) | 1.71e+03 (2.47e+03) | 0.159 |
| adversarial-2-keep0.85 | PLRA | pivotal | 8 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | independent | 8 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | pivotal | 8 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | independent | 8 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | pivotal | 8 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | independent | 8 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | pivotal | 8 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | independent | 8 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.85 | PLRA | pivotal | 8 | 1 | 0.85 | ok | 0 (0) | 0.107 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 2.4e+03 (2.69e+03) | 2.42e+03 (2.97e+03) | 0.197 |
| adversarial-2-keep0.85 | PLRA | independent | 8 | 1 | 0.85 | ok | 0.002 (0.0909) | 0.107 | 0 / 0 / 2 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 2.41e+03 (2.69e+03) | 2.5e+03 (2.97e+03) | 0.213 |
| adversarial-2-keep0.9 | PLRA | pivotal | 2 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | independent | 2 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | pivotal | 2 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | independent | 2 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | pivotal | 2 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | independent | 2 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | pivotal | 2 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | independent | 2 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | pivotal | 2 | 1 | 0.9 | ok | 0.0296 (0.156) | 1.41 | 63 / 53 / 0 | 0.737 | inf (vacuous) | -0.247 | 3.8 (9) | 0 | 600 (6e+05) | 576 (1.77e+08) | 0.0908 |
| adversarial-2-keep0.9 | PLRA | independent | 2 | 1 | 0.9 | ok | 0.128 (0.244) | 1.41 | 200 / 379 / 744 | 0.889 | inf (vacuous) | -0.247 | 9 (18) | 0 | 639 (6e+05) | 617 (1.77e+08) | 0.195 |
| adversarial-2-keep0.9 | PLRA | pivotal | 3 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | independent | 3 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | pivotal | 3 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | independent | 3 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | pivotal | 3 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | independent | 3 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | pivotal | 3 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | independent | 3 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | pivotal | 3 | 1 | 0.9 | ok | 0.002 (0.0909) | 0.669 | 1 / 1 / 0 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 900 (2.72e+03) | 833 (4.09e+03) | 0.0867 |
| adversarial-2-keep0.9 | PLRA | independent | 3 | 1 | 0.9 | ok | 0.0485 (0.231) | 0.669 | 5 / 6 / 40 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 921 (2.72e+03) | 866 (4.09e+03) | 0.094 |
| adversarial-2-keep0.9 | PLRA | pivotal | 4 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | independent | 4 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | pivotal | 4 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | independent | 4 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | pivotal | 4 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | independent | 4 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | pivotal | 4 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | independent | 4 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | pivotal | 4 | 1 | 0.9 | ok | 0.000999 (0.0909) | 0.404 | 1 / 0 / 0 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 1.2e+03 (2.01e+03) | 1.1e+03 (2.5e+03) | 0.147 |
| adversarial-2-keep0.9 | PLRA | independent | 4 | 1 | 0.9 | ok | 0.0244 (0.231) | 0.404 | 1 / 0 / 24 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 1.21e+03 (2.01e+03) | 1.11e+03 (2.5e+03) | 0.0999 |
| adversarial-2-keep0.9 | PLRA | pivotal | 6 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | independent | 6 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | pivotal | 6 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | independent | 6 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | pivotal | 6 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | independent | 6 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | pivotal | 6 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | independent | 6 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | pivotal | 6 | 1 | 0.9 | ok | 0 (0) | 0.196 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 1.8e+03 (2.24e+03) | 1.74e+03 (2.55e+03) | 0.17 |
| adversarial-2-keep0.9 | PLRA | independent | 6 | 1 | 0.9 | ok | 0.00299 (0.0909) | 0.196 | 0 / 0 / 3 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 1.81e+03 (2.24e+03) | 1.75e+03 (2.55e+03) | 0.185 |
| adversarial-2-keep0.9 | PLRA | pivotal | 8 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | independent | 8 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | pivotal | 8 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | independent | 8 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | pivotal | 8 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | independent | 8 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | pivotal | 8 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | independent | 8 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| adversarial-2-keep0.9 | PLRA | pivotal | 8 | 1 | 0.9 | ok | 0 (0) | 0.107 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 2.4e+03 (2.69e+03) | 2.54e+03 (3.07e+03) | 0.244 |
| adversarial-2-keep0.9 | PLRA | independent | 8 | 1 | 0.9 | ok | 0.002 (0.0909) | 0.107 | 0 / 0 / 2 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 2.41e+03 (2.69e+03) | 2.55e+03 (3.07e+03) | 0.266 |
| benchmark-text-0 | PLRA | pivotal | 2 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | independent | 2 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | pivotal | 2 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | independent | 2 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | pivotal | 2 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | independent | 2 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | pivotal | 2 | 0.9 | 1.0 | ok | 0.0108 (0.15) | 1.41 | 5 / 32 / 0 | 0.412 | inf (vacuous) | -0.247 | 1.7 (3) | 0 | 1.2e+03 (1.2e+06) | 1.01e+03 (2.19e+08) | 0.0611 |
| benchmark-text-0 | PLRA | independent | 2 | 0.9 | 1.0 | ok | 0.108 (0.236) | 1.41 | 62 / 414 / 1164 | 0.853 | inf (vacuous) | -0.247 | 6.8 (18) | 0 | 1.27e+03 (1.2e+06) | 1.06e+03 (2.19e+08) | 0.16 |
| benchmark-text-0 | PLRA | pivotal | 2 | 1 | 1.0 | ok | 0.0143 (0.152) | 1.41 | 13 / 68 / 0 | 0.643 | inf (vacuous) | -0.247 | 2.8 (6) | 0 | 1.2e+03 (1.2e+06) | 1.02e+03 (2.31e+08) | 0.0905 |
| benchmark-text-0 | PLRA | independent | 2 | 1 | 1.0 | ok | 0.103 (0.185) | 1.41 | 85 / 626 / 1603 | 0.901 | inf (vacuous) | -0.247 | 10.1 (27) | 0 | 1.27e+03 (1.2e+06) | 1.07e+03 (2.31e+08) | 0.237 |
| benchmark-text-0 | PLRA | pivotal | 3 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | independent | 3 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | pivotal | 3 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | independent | 3 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | pivotal | 3 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | independent | 3 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | pivotal | 3 | 0.9 | 1.0 | ok | 0.0005 (0.0909) | 0.669 | 0 / 1 / 0 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 1.8e+03 (5.43e+03) | 1.42e+03 (6.04e+03) | 0.0774 |
| benchmark-text-0 | PLRA | independent | 3 | 0.9 | 1.0 | ok | 0.0499 (0.231) | 0.669 | 1 / 5 / 99 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 1.85e+03 (5.43e+03) | 1.48e+03 (6.04e+03) | 0.0741 |
| benchmark-text-0 | PLRA | pivotal | 3 | 1 | 1.0 | ok | 0.0005 (0.0909) | 0.669 | 0 / 1 / 0 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 1.8e+03 (5.43e+03) | 1.42e+03 (6.09e+03) | 0.0759 |
| benchmark-text-0 | PLRA | independent | 3 | 1 | 1.0 | ok | 0.0468 (0.267) | 0.669 | 0 / 5 / 103 | 0.0909 | inf (vacuous) | 0.199 | 1.1 (2) | 0 | 1.84e+03 (5.43e+03) | 1.46e+03 (6.09e+03) | 0.0819 |
| benchmark-text-0 | PLRA | pivotal | 4 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | independent | 4 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | pivotal | 4 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | independent | 4 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | pivotal | 4 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | independent | 4 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | pivotal | 4 | 0.9 | 1.0 | ok | 0 (0) | 0.404 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 2.4e+03 (4.03e+03) | 1.81e+03 (3.93e+03) | 0.0918 |
| benchmark-text-0 | PLRA | independent | 4 | 0.9 | 1.0 | ok | 0.0357 (0.231) | 0.404 | 0 / 1 / 73 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 2.45e+03 (4.03e+03) | 1.84e+03 (3.93e+03) | 0.0912 |
| benchmark-text-0 | PLRA | pivotal | 4 | 1 | 1.0 | ok | 0 (0) | 0.404 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 2.4e+03 (4.03e+03) | 1.83e+03 (3.93e+03) | 0.0934 |
| benchmark-text-0 | PLRA | independent | 4 | 1 | 1.0 | ok | 0.0287 (0.231) | 0.404 | 0 / 2 / 57 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 2.44e+03 (4.03e+03) | 1.87e+03 (3.93e+03) | 0.0889 |
| benchmark-text-0 | PLRA | pivotal | 6 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | independent | 6 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | pivotal | 6 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | independent | 6 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | pivotal | 6 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | independent | 6 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | pivotal | 6 | 0.9 | 1.0 | ok | 0 (0) | 0.196 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 3.6e+03 (4.48e+03) | 2.62e+03 (3.86e+03) | 0.139 |
| benchmark-text-0 | PLRA | independent | 6 | 0.9 | 1.0 | ok | 0.00596 (0.0909) | 0.196 | 0 / 0 / 12 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 3.62e+03 (4.48e+03) | 2.66e+03 (3.86e+03) | 0.132 |
| benchmark-text-0 | PLRA | pivotal | 6 | 1 | 1.0 | ok | 0 (0) | 0.196 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 3.6e+03 (4.48e+03) | 2.62e+03 (3.85e+03) | 0.137 |
| benchmark-text-0 | PLRA | independent | 6 | 1 | 1.0 | ok | 0.00498 (0.0909) | 0.196 | 0 / 0 / 10 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 3.62e+03 (4.48e+03) | 2.63e+03 (3.85e+03) | 0.144 |
| benchmark-text-0 | PLRA | pivotal | 8 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | independent | 8 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | pivotal | 8 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | independent | 8 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | pivotal | 8 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | independent | 8 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0 | PLRA | pivotal | 8 | 0.9 | 1.0 | ok | 0 (0) | 0.107 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 4.8e+03 (5.38e+03) | 3.41e+03 (4.2e+03) | 0.186 |
| benchmark-text-0 | PLRA | independent | 8 | 0.9 | 1.0 | ok | 0.00299 (0.0909) | 0.107 | 0 / 0 / 6 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 4.8e+03 (5.38e+03) | 3.41e+03 (4.2e+03) | 0.183 |
| benchmark-text-0 | PLRA | pivotal | 8 | 1 | 1.0 | ok | 0 (0) | 0.107 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 4.8e+03 (5.38e+03) | 3.42e+03 (4.23e+03) | 0.198 |
| benchmark-text-0 | PLRA | independent | 8 | 1 | 1.0 | ok | 0.00249 (0.0909) | 0.107 | 0 / 0 / 5 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 4.8e+03 (5.38e+03) | 3.42e+03 (4.23e+03) | 0.164 |
| benchmark-text-0-keep0.85 | PLRA | pivotal | 2 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | independent | 2 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | pivotal | 2 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | independent | 2 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | pivotal | 2 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | independent | 2 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | pivotal | 2 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | independent | 2 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | pivotal | 2 | 1 | 0.85 | ok | 0.0131 (0.148) | 1.41 | 14 / 47 / 0 | 0.565 | inf (vacuous) | -0.247 | 2.3 (4) | 0 | 1.2e+03 (1.2e+06) | 992 (2.18e+08) | 0.105 |
| benchmark-text-0-keep0.85 | PLRA | independent | 2 | 1 | 0.85 | ok | 0.104 (0.236) | 1.41 | 81 / 406 / 1094 | 0.853 | inf (vacuous) | -0.247 | 6.8 (27) | 0 | 1.26e+03 (1.2e+06) | 1.05e+03 (2.18e+08) | 0.175 |
| benchmark-text-0-keep0.85 | PLRA | pivotal | 3 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | independent | 3 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | pivotal | 3 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | independent | 3 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | pivotal | 3 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | independent | 3 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | pivotal | 3 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | independent | 3 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | pivotal | 3 | 1 | 0.85 | ok | 0.0005 (0.0909) | 0.669 | 0 / 1 / 0 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 1.8e+03 (5.43e+03) | 1.36e+03 (5.6e+03) | 0.13 |
| benchmark-text-0-keep0.85 | PLRA | independent | 3 | 1 | 0.85 | ok | 0.0499 (0.286) | 0.669 | 0 / 9 / 96 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 1.84e+03 (5.43e+03) | 1.4e+03 (5.6e+03) | 0.0881 |
| benchmark-text-0-keep0.85 | PLRA | pivotal | 4 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | independent | 4 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | pivotal | 4 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | independent | 4 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | pivotal | 4 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | independent | 4 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | pivotal | 4 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | independent | 4 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | pivotal | 4 | 1 | 0.85 | ok | 0 (0) | 0.404 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 2.4e+03 (4.03e+03) | 1.73e+03 (3.7e+03) | 0.13 |
| benchmark-text-0-keep0.85 | PLRA | independent | 4 | 1 | 0.85 | ok | 0.0361 (0.231) | 0.404 | 1 / 0 / 74 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 2.43e+03 (4.03e+03) | 1.75e+03 (3.7e+03) | 0.134 |
| benchmark-text-0-keep0.85 | PLRA | pivotal | 6 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | independent | 6 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | pivotal | 6 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | independent | 6 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | pivotal | 6 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | independent | 6 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | pivotal | 6 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | independent | 6 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | pivotal | 6 | 1 | 0.85 | ok | 0 (0) | 0.196 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 3.6e+03 (4.48e+03) | 2.49e+03 (3.63e+03) | 0.208 |
| benchmark-text-0-keep0.85 | PLRA | independent | 6 | 1 | 0.85 | ok | 0.00498 (0.0909) | 0.196 | 0 / 0 / 10 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 3.6e+03 (4.48e+03) | 2.48e+03 (3.63e+03) | 0.2 |
| benchmark-text-0-keep0.85 | PLRA | pivotal | 8 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | independent | 8 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | pivotal | 8 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | independent | 8 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | pivotal | 8 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | independent | 8 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | pivotal | 8 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | independent | 8 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.85 | PLRA | pivotal | 8 | 1 | 0.85 | ok | 0 (0) | 0.107 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 4.8e+03 (5.38e+03) | 3.26e+03 (4.01e+03) | 0.267 |
| benchmark-text-0-keep0.85 | PLRA | independent | 8 | 1 | 0.85 | ok | 0.0015 (0.0909) | 0.107 | 0 / 0 / 3 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 4.8e+03 (5.38e+03) | 3.27e+03 (4.01e+03) | 0.2 |
| benchmark-text-0-keep0.9 | PLRA | pivotal | 2 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | independent | 2 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | pivotal | 2 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | independent | 2 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | pivotal | 2 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | independent | 2 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | pivotal | 2 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | independent | 2 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | pivotal | 2 | 1 | 0.9 | ok | 0.00861 (0.136) | 1.41 | 7 / 26 / 0 | 0.474 | inf (vacuous) | -0.247 | 1.9 (3) | 0 | 1.2e+03 (1.2e+06) | 967 (1.88e+08) | 0.0696 |
| benchmark-text-0-keep0.9 | PLRA | independent | 2 | 1 | 0.9 | ok | 0.103 (0.208) | 1.41 | 52 / 304 / 957 | 0.825 | inf (vacuous) | -0.247 | 5.7 (14) | 0 | 1.26e+03 (1.2e+06) | 1.01e+03 (1.88e+08) | 0.141 |
| benchmark-text-0-keep0.9 | PLRA | pivotal | 3 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | independent | 3 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | pivotal | 3 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | independent | 3 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | pivotal | 3 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | independent | 3 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | pivotal | 3 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | independent | 3 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | pivotal | 3 | 1 | 0.9 | ok | 0 (0) | 0.669 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 1.8e+03 (5.43e+03) | 1.35e+03 (5.42e+03) | 0.0735 |
| benchmark-text-0-keep0.9 | PLRA | independent | 3 | 1 | 0.9 | ok | 0.0584 (0.231) | 0.669 | 1 / 7 / 116 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 1.83e+03 (5.43e+03) | 1.37e+03 (5.42e+03) | 0.0884 |
| benchmark-text-0-keep0.9 | PLRA | pivotal | 4 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | independent | 4 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | pivotal | 4 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | independent | 4 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | pivotal | 4 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | independent | 4 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | pivotal | 4 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | independent | 4 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | pivotal | 4 | 1 | 0.9 | ok | 0 (0) | 0.404 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 2.4e+03 (4.03e+03) | 1.71e+03 (3.65e+03) | 0.0984 |
| benchmark-text-0-keep0.9 | PLRA | independent | 4 | 1 | 0.9 | ok | 0.0338 (0.231) | 0.404 | 0 / 0 / 70 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 2.4e+03 (4.03e+03) | 1.72e+03 (3.65e+03) | 0.0947 |
| benchmark-text-0-keep0.9 | PLRA | pivotal | 6 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | independent | 6 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | pivotal | 6 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | independent | 6 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | pivotal | 6 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | independent | 6 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | pivotal | 6 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | independent | 6 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | pivotal | 6 | 1 | 0.9 | ok | 0 (0) | 0.196 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 3.6e+03 (4.48e+03) | 2.43e+03 (3.54e+03) | 0.137 |
| benchmark-text-0-keep0.9 | PLRA | independent | 6 | 1 | 0.9 | ok | 0.00695 (0.0909) | 0.196 | 0 / 0 / 14 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 3.59e+03 (4.48e+03) | 2.42e+03 (3.54e+03) | 0.141 |
| benchmark-text-0-keep0.9 | PLRA | pivotal | 8 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | independent | 8 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | pivotal | 8 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | independent | 8 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | pivotal | 8 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | independent | 8 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | pivotal | 8 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | independent | 8 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-text-0-keep0.9 | PLRA | pivotal | 8 | 1 | 0.9 | ok | 0 (0) | 0.107 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 4.8e+03 (5.38e+03) | 3.17e+03 (3.88e+03) | 0.192 |
| benchmark-text-0-keep0.9 | PLRA | independent | 8 | 1 | 0.9 | ok | 0.00299 (0.0909) | 0.107 | 0 / 0 / 6 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 4.79e+03 (5.38e+03) | 3.17e+03 (3.88e+03) | 0.198 |
| benchmark-bids-0 | PLRA | pivotal | 2 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | independent | 2 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | pivotal | 2 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | independent | 2 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | pivotal | 2 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | independent | 2 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | pivotal | 2 | 0.9 | 1.0 | ok | 0.0123 (0.2) | 1.41 | 12 / 18 / 0 | 0.167 | inf (vacuous) | -0.247 | 1.2 (2) | 0 | 1.2e+03 (1.2e+06) | 900 (1.19e+08) | 0.0379 |
| benchmark-bids-0 | PLRA | independent | 2 | 0.9 | 1.0 | ok | 0.105 (0.258) | 1.41 | 43 / 120 / 379 | 0.565 | inf (vacuous) | -0.247 | 2.3 (5) | 0 | 1.26e+03 (1.2e+06) | 941 (1.19e+08) | 0.0555 |
| benchmark-bids-0 | PLRA | pivotal | 2 | 1 | 1.0 | ok | 0.0103 (0.154) | 1.41 | 5 / 18 / 0 | 0.0909 | inf (vacuous) | -0.247 | 1.1 (2) | 0 | 1.2e+03 (1.2e+06) | 907 (1.25e+08) | 0.0372 |
| benchmark-bids-0 | PLRA | independent | 2 | 1 | 1.0 | ok | 0.111 (0.308) | 1.41 | 35 / 98 / 317 | 0.444 | inf (vacuous) | -0.247 | 1.8 (4) | 0 | 1.26e+03 (1.2e+06) | 947 (1.25e+08) | 0.0492 |
| benchmark-bids-0 | PLRA | pivotal | 3 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | independent | 3 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | pivotal | 3 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | independent | 3 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | pivotal | 3 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | independent | 3 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | pivotal | 3 | 0.9 | 1.0 | ok | 0 (0) | 0.669 | 0 / 0 / 0 | 0.0909 | inf (vacuous) | 0.199 | 1.1 (2) | 0 | 1.8e+03 (5.43e+03) | 1.24e+03 (4.21e+03) | 0.046 |
| benchmark-bids-0 | PLRA | independent | 3 | 0.9 | 1.0 | ok | 0.0494 (0.231) | 0.669 | 3 / 2 / 99 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 1.84e+03 (5.43e+03) | 1.26e+03 (4.21e+03) | 0.0504 |
| benchmark-bids-0 | PLRA | pivotal | 3 | 1 | 1.0 | ok | 0 (0) | 0.669 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 1.8e+03 (5.43e+03) | 1.21e+03 (4.14e+03) | 0.0488 |
| benchmark-bids-0 | PLRA | independent | 3 | 1 | 1.0 | ok | 0.0512 (0.231) | 0.669 | 8 / 6 / 94 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 1.84e+03 (5.43e+03) | 1.24e+03 (4.14e+03) | 0.0499 |
| benchmark-bids-0 | PLRA | pivotal | 4 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | independent | 4 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | pivotal | 4 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | independent | 4 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | pivotal | 4 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | independent | 4 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | pivotal | 4 | 0.9 | 1.0 | ok | 0 (0) | 0.404 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 2.4e+03 (4.03e+03) | 1.59e+03 (3.15e+03) | 0.0865 |
| benchmark-bids-0 | PLRA | independent | 4 | 0.9 | 1.0 | ok | 0.0343 (0.231) | 0.404 | 0 / 0 / 71 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 2.43e+03 (4.03e+03) | 1.61e+03 (3.15e+03) | 0.0646 |
| benchmark-bids-0 | PLRA | pivotal | 4 | 1 | 1.0 | ok | 0 (0) | 0.404 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 2.4e+03 (4.03e+03) | 1.57e+03 (3.12e+03) | 0.0632 |
| benchmark-bids-0 | PLRA | independent | 4 | 1 | 1.0 | ok | 0.0347 (0.286) | 0.404 | 0 / 0 / 72 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 2.43e+03 (4.03e+03) | 1.58e+03 (3.12e+03) | 0.0567 |
| benchmark-bids-0 | PLRA | pivotal | 6 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | independent | 6 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | pivotal | 6 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | independent | 6 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | pivotal | 6 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | independent | 6 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | pivotal | 6 | 0.9 | 1.0 | ok | 0 (0) | 0.196 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 3.6e+03 (4.48e+03) | 2.3e+03 (3.26e+03) | 0.119 |
| benchmark-bids-0 | PLRA | independent | 6 | 0.9 | 1.0 | ok | 0.00794 (0.167) | 0.196 | 0 / 0 / 16 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 3.6e+03 (4.48e+03) | 2.33e+03 (3.26e+03) | 0.109 |
| benchmark-bids-0 | PLRA | pivotal | 6 | 1 | 1.0 | ok | 0 (0) | 0.196 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 3.6e+03 (4.48e+03) | 2.3e+03 (3.25e+03) | 0.0974 |
| benchmark-bids-0 | PLRA | independent | 6 | 1 | 1.0 | ok | 0.00547 (0.0909) | 0.196 | 0 / 0 / 11 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 3.59e+03 (4.48e+03) | 2.29e+03 (3.25e+03) | 0.131 |
| benchmark-bids-0 | PLRA | pivotal | 8 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | independent | 8 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | pivotal | 8 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | independent | 8 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | pivotal | 8 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | independent | 8 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0 | PLRA | pivotal | 8 | 0.9 | 1.0 | ok | 0 (0) | 0.107 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 4.8e+03 (5.38e+03) | 3.12e+03 (3.75e+03) | 0.156 |
| benchmark-bids-0 | PLRA | independent | 8 | 0.9 | 1.0 | ok | 0.0015 (0.0909) | 0.107 | 0 / 0 / 3 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 4.79e+03 (5.38e+03) | 3.12e+03 (3.75e+03) | 0.12 |
| benchmark-bids-0 | PLRA | pivotal | 8 | 1 | 1.0 | ok | 0 (0) | 0.107 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 4.8e+03 (5.38e+03) | 3.08e+03 (3.74e+03) | 0.122 |
| benchmark-bids-0 | PLRA | independent | 8 | 1 | 1.0 | ok | 0.0015 (0.0909) | 0.107 | 0 / 0 / 3 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 4.78e+03 (5.38e+03) | 3.11e+03 (3.74e+03) | 0.114 |
| benchmark-bids-0-keep0.85 | PLRA | pivotal | 2 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | independent | 2 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | pivotal | 2 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | independent | 2 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | pivotal | 2 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | independent | 2 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | pivotal | 2 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | independent | 2 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | pivotal | 2 | 1 | 0.85 | ok | 0.014 (0.143) | 1.41 | 10 / 24 / 0 | 0.167 | inf (vacuous) | -0.247 | 1.2 (2) | 0 | 1.2e+03 (1.2e+06) | 890 (1.18e+08) | 0.0515 |
| benchmark-bids-0-keep0.85 | PLRA | independent | 2 | 1 | 0.85 | ok | 0.103 (0.259) | 1.41 | 49 / 93 / 319 | 0.5 | inf (vacuous) | -0.247 | 2 (4) | 0 | 1.26e+03 (1.2e+06) | 929 (1.18e+08) | 0.0594 |
| benchmark-bids-0-keep0.85 | PLRA | pivotal | 3 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | independent | 3 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | pivotal | 3 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | independent | 3 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | pivotal | 3 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | independent | 3 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | pivotal | 3 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | independent | 3 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | pivotal | 3 | 1 | 0.85 | ok | 0.000999 (0.0909) | 0.669 | 2 / 0 / 0 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 1.8e+03 (5.43e+03) | 1.22e+03 (4.25e+03) | 0.0574 |
| benchmark-bids-0-keep0.85 | PLRA | independent | 3 | 1 | 0.85 | ok | 0.0512 (0.333) | 0.669 | 3 / 0 / 105 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 1.85e+03 (5.43e+03) | 1.26e+03 (4.25e+03) | 0.0558 |
| benchmark-bids-0-keep0.85 | PLRA | pivotal | 4 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | independent | 4 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | pivotal | 4 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | independent | 4 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | pivotal | 4 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | independent | 4 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | pivotal | 4 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | independent | 4 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | pivotal | 4 | 1 | 0.85 | ok | 0 (0) | 0.404 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 2.4e+03 (4.03e+03) | 1.58e+03 (3.16e+03) | 0.0799 |
| benchmark-bids-0-keep0.85 | PLRA | independent | 4 | 1 | 0.85 | ok | 0.031 (0.231) | 0.404 | 0 / 1 / 63 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 2.43e+03 (4.03e+03) | 1.6e+03 (3.16e+03) | 0.0699 |
| benchmark-bids-0-keep0.85 | PLRA | pivotal | 6 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | independent | 6 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | pivotal | 6 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | independent | 6 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | pivotal | 6 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | independent | 6 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | pivotal | 6 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | independent | 6 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | pivotal | 6 | 1 | 0.85 | ok | 0 (0) | 0.196 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 3.6e+03 (4.48e+03) | 2.38e+03 (3.36e+03) | 0.133 |
| benchmark-bids-0-keep0.85 | PLRA | independent | 6 | 1 | 0.85 | ok | 0.00398 (0.167) | 0.196 | 0 / 0 / 8 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 3.61e+03 (4.48e+03) | 2.38e+03 (3.36e+03) | 0.107 |
| benchmark-bids-0-keep0.85 | PLRA | pivotal | 8 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | independent | 8 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | pivotal | 8 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | independent | 8 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | pivotal | 8 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | independent | 8 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | pivotal | 8 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | independent | 8 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.85 | PLRA | pivotal | 8 | 1 | 0.85 | ok | 0 (0) | 0.107 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 4.8e+03 (5.38e+03) | 3.19e+03 (3.83e+03) | 0.174 |
| benchmark-bids-0-keep0.85 | PLRA | independent | 8 | 1 | 0.85 | ok | 0.0005 (0.0909) | 0.107 | 0 / 0 / 1 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 4.8e+03 (5.38e+03) | 3.19e+03 (3.83e+03) | 0.143 |
| benchmark-bids-0-keep0.9 | PLRA | pivotal | 2 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | independent | 2 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | pivotal | 2 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | independent | 2 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | pivotal | 2 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | independent | 2 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | pivotal | 2 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | independent | 2 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | pivotal | 2 | 1 | 0.9 | ok | 0.00952 (0.133) | 1.41 | 5 / 20 / 0 | 0.231 | inf (vacuous) | -0.247 | 1.3 (3) | 0 | 1.2e+03 (1.2e+06) | 899 (1.22e+08) | 0.0399 |
| benchmark-bids-0-keep0.9 | PLRA | independent | 2 | 1 | 0.9 | ok | 0.106 (0.304) | 1.41 | 24 / 84 / 271 | 0.375 | inf (vacuous) | -0.247 | 1.6 (4) | 0 | 1.26e+03 (1.2e+06) | 933 (1.22e+08) | 0.0479 |
| benchmark-bids-0-keep0.9 | PLRA | pivotal | 3 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | independent | 3 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | pivotal | 3 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | independent | 3 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | pivotal | 3 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | independent | 3 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | pivotal | 3 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | independent | 3 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | pivotal | 3 | 1 | 0.9 | ok | 0 (0) | 0.669 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 1.8e+03 (5.43e+03) | 1.21e+03 (4.1e+03) | 0.0491 |
| benchmark-bids-0-keep0.9 | PLRA | independent | 3 | 1 | 0.9 | ok | 0.0538 (0.267) | 0.669 | 3 / 1 / 121 | 0.0909 | inf (vacuous) | 0.199 | 1.1 (2) | 0 | 1.84e+03 (5.43e+03) | 1.23e+03 (4.1e+03) | 0.0512 |
| benchmark-bids-0-keep0.9 | PLRA | pivotal | 4 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | independent | 4 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | pivotal | 4 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | independent | 4 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | pivotal | 4 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | independent | 4 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | pivotal | 4 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | independent | 4 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | pivotal | 4 | 1 | 0.9 | ok | 0 (0) | 0.404 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 2.4e+03 (4.03e+03) | 1.55e+03 (3.1e+03) | 0.0654 |
| benchmark-bids-0-keep0.9 | PLRA | independent | 4 | 1 | 0.9 | ok | 0.0371 (0.231) | 0.404 | 0 / 1 / 76 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 2.43e+03 (4.03e+03) | 1.58e+03 (3.1e+03) | 0.0639 |
| benchmark-bids-0-keep0.9 | PLRA | pivotal | 6 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | independent | 6 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | pivotal | 6 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | independent | 6 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | pivotal | 6 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | independent | 6 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | pivotal | 6 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | independent | 6 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | pivotal | 6 | 1 | 0.9 | ok | 0 (0) | 0.196 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 3.6e+03 (4.48e+03) | 2.29e+03 (3.21e+03) | 0.0952 |
| benchmark-bids-0-keep0.9 | PLRA | independent | 6 | 1 | 0.9 | ok | 0.00398 (0.0909) | 0.196 | 0 / 0 / 8 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 3.59e+03 (4.48e+03) | 2.26e+03 (3.21e+03) | 0.0903 |
| benchmark-bids-0-keep0.9 | PLRA | pivotal | 8 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | independent | 8 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | pivotal | 8 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | independent | 8 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | pivotal | 8 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | independent | 8 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | pivotal | 8 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | independent | 8 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-bids-0-keep0.9 | PLRA | pivotal | 8 | 1 | 0.9 | ok | 0 (0) | 0.107 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 4.8e+03 (5.38e+03) | 3.05e+03 (3.68e+03) | 0.133 |
| benchmark-bids-0-keep0.9 | PLRA | independent | 8 | 1 | 0.9 | ok | 0.002 (0.0909) | 0.107 | 0 / 0 / 4 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 4.78e+03 (5.38e+03) | 3.06e+03 (3.68e+03) | 0.12 |
| benchmark-mixed-0 | PLRA | pivotal | 2 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | independent | 2 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | pivotal | 2 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | independent | 2 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | pivotal | 2 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | independent | 2 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | pivotal | 2 | 0.9 | 1.0 | ok | 0.0125 (0.133) | 1.41 | 9 / 24 / 0 | 0.231 | inf (vacuous) | -0.247 | 1.3 (2) | 0 | 1.2e+03 (1.2e+06) | 959 (1.77e+08) | 0.0482 |
| benchmark-mixed-0 | PLRA | independent | 2 | 0.9 | 1.0 | ok | 0.103 (0.282) | 1.41 | 31 / 152 / 461 | 0.643 | inf (vacuous) | -0.247 | 2.8 (7) | 0 | 1.27e+03 (1.2e+06) | 1.01e+03 (1.77e+08) | 0.0784 |
| benchmark-mixed-0 | PLRA | pivotal | 2 | 1 | 1.0 | ok | 0.00794 (0.167) | 1.41 | 4 / 12 / 0 | 0 | inf (vacuous) | -0.247 | 1 (1) | 0 | 1.2e+03 (1.2e+06) | 958 (1.81e+08) | 0.0455 |
| benchmark-mixed-0 | PLRA | independent | 2 | 1 | 1.0 | ok | 0.106 (0.29) | 1.41 | 34 / 121 / 369 | 0.545 | inf (vacuous) | -0.247 | 2.2 (4) | 0 | 1.27e+03 (1.2e+06) | 1e+03 (1.81e+08) | 0.0731 |
| benchmark-mixed-0 | PLRA | pivotal | 3 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | independent | 3 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | pivotal | 3 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | independent | 3 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | pivotal | 3 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | independent | 3 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | pivotal | 3 | 0.9 | 1.0 | ok | 0 (0) | 0.669 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 1.8e+03 (5.43e+03) | 1.35e+03 (5.47e+03) | 0.0602 |
| benchmark-mixed-0 | PLRA | independent | 3 | 0.9 | 1.0 | ok | 0.0494 (0.286) | 0.669 | 0 / 6 / 98 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 1.85e+03 (5.43e+03) | 1.4e+03 (5.47e+03) | 0.0566 |
| benchmark-mixed-0 | PLRA | pivotal | 3 | 1 | 1.0 | ok | 0 (0) | 0.669 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 1.8e+03 (5.43e+03) | 1.37e+03 (5.54e+03) | 0.0572 |
| benchmark-mixed-0 | PLRA | independent | 3 | 1 | 1.0 | ok | 0.0557 (0.231) | 0.669 | 1 / 4 / 113 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 1.86e+03 (5.43e+03) | 1.4e+03 (5.54e+03) | 0.0558 |
| benchmark-mixed-0 | PLRA | pivotal | 4 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | independent | 4 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | pivotal | 4 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | independent | 4 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | pivotal | 4 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | independent | 4 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | pivotal | 4 | 0.9 | 1.0 | ok | 0 (0) | 0.404 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 2.4e+03 (4.03e+03) | 1.78e+03 (3.8e+03) | 0.0745 |
| benchmark-mixed-0 | PLRA | independent | 4 | 0.9 | 1.0 | ok | 0.0329 (0.333) | 0.404 | 0 / 0 / 68 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 2.44e+03 (4.03e+03) | 1.83e+03 (3.8e+03) | 0.0765 |
| benchmark-mixed-0 | PLRA | pivotal | 4 | 1 | 1.0 | ok | 0 (0) | 0.404 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 2.4e+03 (4.03e+03) | 1.81e+03 (3.82e+03) | 0.0786 |
| benchmark-mixed-0 | PLRA | independent | 4 | 1 | 1.0 | ok | 0.0338 (0.167) | 0.404 | 0 / 0 / 70 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 2.44e+03 (4.03e+03) | 1.83e+03 (3.82e+03) | 0.0733 |
| benchmark-mixed-0 | PLRA | pivotal | 6 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | independent | 6 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | pivotal | 6 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | independent | 6 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | pivotal | 6 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | independent | 6 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | pivotal | 6 | 0.9 | 1.0 | ok | 0 (0) | 0.196 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 3.6e+03 (4.48e+03) | 2.58e+03 (3.79e+03) | 0.117 |
| benchmark-mixed-0 | PLRA | independent | 6 | 0.9 | 1.0 | ok | 0.00398 (0.0909) | 0.196 | 0 / 0 / 8 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 3.62e+03 (4.48e+03) | 2.62e+03 (3.79e+03) | 0.108 |
| benchmark-mixed-0 | PLRA | pivotal | 6 | 1 | 1.0 | ok | 0 (0) | 0.196 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 3.6e+03 (4.48e+03) | 2.59e+03 (3.79e+03) | 0.113 |
| benchmark-mixed-0 | PLRA | independent | 6 | 1 | 1.0 | ok | 0.00299 (0.0909) | 0.196 | 0 / 0 / 6 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 3.62e+03 (4.48e+03) | 2.63e+03 (3.79e+03) | 0.11 |
| benchmark-mixed-0 | PLRA | pivotal | 8 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | independent | 8 | 0.3 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | pivotal | 8 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | independent | 8 | 0.5 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | pivotal | 8 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | independent | 8 | 0.7 | 1.0 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0 | PLRA | pivotal | 8 | 0.9 | 1.0 | ok | 0 (0) | 0.107 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 4.8e+03 (5.38e+03) | 3.41e+03 (4.18e+03) | 0.168 |
| benchmark-mixed-0 | PLRA | independent | 8 | 0.9 | 1.0 | ok | 0.00249 (0.0909) | 0.107 | 0 / 0 / 5 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 4.83e+03 (5.38e+03) | 3.47e+03 (4.18e+03) | 0.182 |
| benchmark-mixed-0 | PLRA | pivotal | 8 | 1 | 1.0 | ok | 0 (0) | 0.107 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 4.8e+03 (5.38e+03) | 3.43e+03 (4.21e+03) | 0.176 |
| benchmark-mixed-0 | PLRA | independent | 8 | 1 | 1.0 | ok | 0.00249 (0.0909) | 0.107 | 0 / 0 / 5 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 4.83e+03 (5.38e+03) | 3.49e+03 (4.21e+03) | 0.15 |
| benchmark-mixed-0-keep0.85 | PLRA | pivotal | 2 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | independent | 2 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | pivotal | 2 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | independent | 2 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | pivotal | 2 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | independent | 2 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | pivotal | 2 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | independent | 2 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | pivotal | 2 | 1 | 0.85 | ok | 0.0116 (0.125) | 1.41 | 8 / 25 / 0 | 0.286 | inf (vacuous) | -0.247 | 1.4 (2) | 0 | 1.2e+03 (1.2e+06) | 946 (1.79e+08) | 0.0835 |
| benchmark-mixed-0-keep0.85 | PLRA | independent | 2 | 1 | 0.85 | ok | 0.107 (0.231) | 1.41 | 62 / 252 / 648 | 0.75 | inf (vacuous) | -0.247 | 4 (17) | 0 | 1.27e+03 (1.2e+06) | 1e+03 (1.79e+08) | 0.118 |
| benchmark-mixed-0-keep0.85 | PLRA | pivotal | 3 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | independent | 3 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | pivotal | 3 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | independent | 3 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | pivotal | 3 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | independent | 3 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | pivotal | 3 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | independent | 3 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | pivotal | 3 | 1 | 0.85 | ok | 0.0005 (0.0909) | 0.669 | 1 / 0 / 0 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 1.8e+03 (5.43e+03) | 1.33e+03 (5.38e+03) | 0.0681 |
| benchmark-mixed-0-keep0.85 | PLRA | independent | 3 | 1 | 0.85 | ok | 0.0463 (0.167) | 0.669 | 1 / 2 / 94 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 1.86e+03 (5.43e+03) | 1.39e+03 (5.38e+03) | 0.0726 |
| benchmark-mixed-0-keep0.85 | PLRA | pivotal | 4 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | independent | 4 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | pivotal | 4 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | independent | 4 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | pivotal | 4 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | independent | 4 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | pivotal | 4 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | independent | 4 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | pivotal | 4 | 1 | 0.85 | ok | 0 (0) | 0.404 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 2.4e+03 (4.03e+03) | 1.72e+03 (3.65e+03) | 0.0922 |
| benchmark-mixed-0-keep0.85 | PLRA | independent | 4 | 1 | 0.85 | ok | 0.0296 (0.167) | 0.404 | 0 / 1 / 60 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 2.45e+03 (4.03e+03) | 1.76e+03 (3.65e+03) | 0.0846 |
| benchmark-mixed-0-keep0.85 | PLRA | pivotal | 6 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | independent | 6 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | pivotal | 6 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | independent | 6 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | pivotal | 6 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | independent | 6 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | pivotal | 6 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | independent | 6 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | pivotal | 6 | 1 | 0.85 | ok | 0 (0) | 0.196 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 3.6e+03 (4.48e+03) | 2.48e+03 (3.61e+03) | 0.121 |
| benchmark-mixed-0-keep0.85 | PLRA | independent | 6 | 1 | 0.85 | ok | 0.00547 (0.0909) | 0.196 | 0 / 0 / 11 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 3.62e+03 (4.48e+03) | 2.52e+03 (3.61e+03) | 0.126 |
| benchmark-mixed-0-keep0.85 | PLRA | pivotal | 8 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | independent | 8 | 0.3 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | pivotal | 8 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | independent | 8 | 0.5 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | pivotal | 8 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | independent | 8 | 0.7 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | pivotal | 8 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | independent | 8 | 0.9 | 0.85 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.85 | PLRA | pivotal | 8 | 1 | 0.85 | ok | 0 (0) | 0.107 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 4.8e+03 (5.38e+03) | 3.22e+03 (3.96e+03) | 0.171 |
| benchmark-mixed-0-keep0.85 | PLRA | independent | 8 | 1 | 0.85 | ok | 0.00398 (0.0909) | 0.107 | 0 / 0 / 8 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 4.82e+03 (5.38e+03) | 3.27e+03 (3.96e+03) | 0.173 |
| benchmark-mixed-0-keep0.9 | PLRA | pivotal | 2 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | independent | 2 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | pivotal | 2 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | independent | 2 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | pivotal | 2 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | independent | 2 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | pivotal | 2 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | independent | 2 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | pivotal | 2 | 1 | 0.9 | ok | 0.012 (0.176) | 1.41 | 9 / 25 / 0 | 0.286 | inf (vacuous) | -0.247 | 1.4 (3) | 0 | 1.2e+03 (1.2e+06) | 946 (1.74e+08) | 0.0539 |
| benchmark-mixed-0-keep0.9 | PLRA | independent | 2 | 1 | 0.9 | ok | 0.102 (0.231) | 1.41 | 45 / 208 / 657 | 0.75 | inf (vacuous) | -0.247 | 4 (14) | 0 | 1.26e+03 (1.2e+06) | 986 (1.74e+08) | 0.106 |
| benchmark-mixed-0-keep0.9 | PLRA | pivotal | 3 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | independent | 3 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | pivotal | 3 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | independent | 3 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | pivotal | 3 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | independent | 3 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | pivotal | 3 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | independent | 3 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | pivotal | 3 | 1 | 0.9 | ok | 0 (0) | 0.669 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 1.8e+03 (5.43e+03) | 1.33e+03 (5.37e+03) | 0.0684 |
| benchmark-mixed-0-keep0.9 | PLRA | independent | 3 | 1 | 0.9 | ok | 0.0557 (0.286) | 0.669 | 3 / 4 / 111 | 0 | inf (vacuous) | 0.199 | 1 (1) | 0 | 1.86e+03 (5.43e+03) | 1.37e+03 (5.37e+03) | 0.0672 |
| benchmark-mixed-0-keep0.9 | PLRA | pivotal | 4 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | independent | 4 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | pivotal | 4 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | independent | 4 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | pivotal | 4 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | independent | 4 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | pivotal | 4 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | independent | 4 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | pivotal | 4 | 1 | 0.9 | ok | 0 (0) | 0.404 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 2.4e+03 (4.03e+03) | 1.72e+03 (3.66e+03) | 0.0802 |
| benchmark-mixed-0-keep0.9 | PLRA | independent | 4 | 1 | 0.9 | ok | 0.038 (0.231) | 0.404 | 0 / 0 / 79 | 0 | inf (vacuous) | 0.358 | 1 (1) | 0 | 2.44e+03 (4.03e+03) | 1.75e+03 (3.66e+03) | 0.0814 |
| benchmark-mixed-0-keep0.9 | PLRA | pivotal | 6 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | independent | 6 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | pivotal | 6 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | independent | 6 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | pivotal | 6 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | independent | 6 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | pivotal | 6 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | independent | 6 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | pivotal | 6 | 1 | 0.9 | ok | 0 (0) | 0.196 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 3.6e+03 (4.48e+03) | 2.51e+03 (3.65e+03) | 0.126 |
| benchmark-mixed-0-keep0.9 | PLRA | independent | 6 | 1 | 0.9 | ok | 0.00744 (0.0909) | 0.196 | 0 / 0 / 15 | 0 | inf (vacuous) | 0.483 | 1 (1) | 0 | 3.61e+03 (4.48e+03) | 2.53e+03 (3.65e+03) | 0.122 |
| benchmark-mixed-0-keep0.9 | PLRA | pivotal | 8 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | independent | 8 | 0.3 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | pivotal | 8 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | independent | 8 | 0.5 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | pivotal | 8 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | independent | 8 | 0.7 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | pivotal | 8 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | independent | 8 | 0.9 | 0.9 | step1Infeasible | – | – | – | – | – | – | – | – | – | – | – |
| benchmark-mixed-0-keep0.9 | PLRA | pivotal | 8 | 1 | 0.9 | ok | 0 (0) | 0.107 | 0 / 0 / 0 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 4.8e+03 (5.38e+03) | 3.31e+03 (4.02e+03) | 0.159 |
| benchmark-mixed-0-keep0.9 | PLRA | independent | 8 | 1 | 0.9 | ok | 0.00249 (0.0909) | 0.107 | 0 / 0 / 5 | 0 | inf (vacuous) | 0.536 | 1 (1) | 0 | 4.8e+03 (5.38e+03) | 3.31e+03 (4.02e+03) | 0.191 |
