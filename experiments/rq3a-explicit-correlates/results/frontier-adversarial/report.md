# RQ3(a) frontier report: frontier-adversarial

10 adversarial instances. trueQuality is relative to the best achievable true quality (on empirical data, the observed scores are the true ones).

## adversarial

10 instances. Every value is interpolated at the given true quality; mean ± 95% CI over instances. Directions: avgMaxProb (lower = better), supportSize (higher = better), entropy (higher = better), l2Norm (lower = better), colluderMass (lower = better), ringHitProb (lower = better), ringMajorityProb (lower = better), manipulationGain (lower = better), regionDiversity (higher = better), seniorCoverage (higher = better), reviewerSetCollision (lower = better), groupMass (lower = better), groupHitProb (lower = better), groupMajorityProb (lower = better).

### At true quality 0.85

| family | avgMaxProb | supportSize | entropy | l2Norm | colluderMass | ringHitProb | ringMajorityProb | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| PMQ | 0.314 ± 0.00408 | 1.87e+03 ± 45.4 | 486 ± 6.93 | 8.13 ± 0.0912 | 0.736 ± 0.0154 | 0.63 ± 0.0135 | 0.109 ± 0.011 | 0.3 ± 0.0142 | 0.776 ± 0.0167 | 0.889 ± 0.0317 | 0.00672 ± 0.000478 | 0.87 ± 0.0151 | 0.695 ± 0.0161 | 0.18 ± 0.0147 |
| PME | 0.329 ± 0.00412 | 2e+03 ± 47.5 | 495 ± 6.84 | 8.12 ± 0.0901 | 0.814 ± 0.0206 | 0.675 ± 0.0118 | 0.138 ± 0.0127 | 0.316 ± 0.0143 | 0.775 ± 0.0167 | 0.89 ± 0.0309 | 0.00711 ± 0.000581 | 0.889 ± 0.021 | 0.696 ± 0.0254 | 0.179 ± 0.0122 |
| explicit-avgMaxProb | 0.255 ± 0.00458 | 1.29e+03 ± 15.9 | 423 ± 4.44 | 8.72 ± 0.0779 | 0.657 ± 0.0303 | 0.576 ± 0.0215 | 0.0845 ± 0.0116 | 0.271 ± 0.021 | 0.771 ± 0.0167 | 0.888 ± 0.0317 | 0.0116 ± 0.000856 | 0.828 ± 0.0314 | 0.667 ± 0.0253 | 0.163 ± 0.0143 |
| explicit-l2 | 0.347 ± 0.00399 | 2.19e+03 ± 52.7 | 504 ± 6.89 | 8.11 ± 0.0886 | 0.856 ± 0.0167 | 0.703 ± 0.00794 | 0.157 ± 0.0127 | 0.347 ± 0.0132 | 0.774 ± 0.0172 | 0.889 ± 0.0323 | 0.00678 ± 0.000496 | 0.982 ± 0.0199 | 0.745 ± 0.0209 | 0.219 ± 0.0106 |
| explicit-entropy | 0.452 ± 0.00337 | 1.86e+03 ± 31.3 | 487 ± 5.77 | 8.66 ± 0.0788 | 1.29 ± 0.039 | 0.876 ± 0.017 | 0.416 ± 0.0256 | 0.481 ± 0.0447 | 0.77 ± 0.0183 | 0.888 ± 0.0317 | 0.0135 ± 0.00136 | 1.14 ± 0.0664 | 0.803 ± 0.0285 | 0.312 ± 0.0365 |
| explicit-support | 0.787 ± 0.011 | 1.95e+03 ± 28.3 | 436 ± 7.42 | 11 ± 0.139 | 1.87 ± 0.0529 | 0.987 ± 0.0119 | 0.883 ± 0.0431 | 0.757 ± 0.0564 | 0.77 ± 0.0173 | 0.884 ± 0.0339 | 0.0389 ± 0.00294 | 1.5 ± 0.144 | 0.881 ± 0.0428 | 0.53 ± 0.0921 |

### At true quality 0.9

| family | avgMaxProb | supportSize | entropy | l2Norm | colluderMass | ringHitProb | ringMajorityProb | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.364 ± 0.00634 | 873 ± 12.6 | 315 ± 4.58 | 10.3 ± 0.0812 | 0.728 ± 0.0127 | 0.63 ± 0.0131 | 0.101 ± 0.00485 | 0.357 ± 0.016 | 0.734 ± 0.021 | 0.888 ± 0.0301 | 0.025 ± 0.00105 | 1.09 ± 0.024 | 0.806 ± 0.0239 | 0.267 ± 0.0154 |
| PMQ | 0.423 ± 0.00512 | 1.39e+03 ± 27.5 | 395 ± 4.83 | 9.46 ± 0.0715 | 0.992 ± 0.024 | 0.777 ± 0.00915 | 0.217 ± 0.0197 | 0.422 ± 0.0138 | 0.734 ± 0.0216 | 0.887 ± 0.0317 | 0.0171 ± 0.00134 | 1.15 ± 0.036 | 0.819 ± 0.0247 | 0.301 ± 0.0234 |
| PME | 0.444 ± 0.00354 | 1.46e+03 ± 27.2 | 399 ± 4.61 | 9.52 ± 0.0672 | 1.07 ± 0.0274 | 0.806 ± 0.0107 | 0.266 ± 0.0205 | 0.447 ± 0.0174 | 0.733 ± 0.0219 | 0.887 ± 0.032 | 0.0191 ± 0.00144 | 1.18 ± 0.0472 | 0.827 ± 0.0207 | 0.328 ± 0.0277 |
| explicit-avgMaxProb | 0.339 ± 0.00413 | 967 ± 9.59 | 338 ± 2.76 | 10.1 ± 0.0597 | 0.896 ± 0.0443 | 0.729 ± 0.0212 | 0.168 ± 0.0275 | 0.373 ± 0.0258 | 0.728 ± 0.0217 | 0.888 ± 0.032 | 0.0281 ± 0.00249 | 1.1 ± 0.0674 | 0.801 ± 0.0259 | 0.287 ± 0.0329 |
| explicit-l2 | 0.453 ± 0.00353 | 1.56e+03 ± 33.8 | 409 ± 4.87 | 9.45 ± 0.0681 | 1.11 ± 0.0248 | 0.828 ± 0.00971 | 0.283 ± 0.0206 | 0.471 ± 0.0179 | 0.733 ± 0.0216 | 0.887 ± 0.0324 | 0.0169 ± 0.00124 | 1.26 ± 0.0443 | 0.86 ± 0.019 | 0.371 ± 0.0294 |
| explicit-entropy | 0.603 ± 0.00496 | 1.51e+03 ± 20.9 | 403 ± 3.95 | 10.2 ± 0.0514 | 1.58 ± 0.055 | 0.944 ± 0.0168 | 0.633 ± 0.0391 | 0.648 ± 0.0663 | 0.732 ± 0.0235 | 0.886 ± 0.0327 | 0.0335 ± 0.00281 | 1.49 ± 0.0862 | 0.906 ± 0.0235 | 0.508 ± 0.0481 |
| explicit-support | 0.912 ± 0.00591 | 1.61e+03 ± 16.4 | 350 ± 4.32 | 12.5 ± 0.0812 | 1.92 ± 0.0474 | 0.993 ± 0.00796 | 0.927 ± 0.0408 | 0.83 ± 0.0462 | 0.734 ± 0.0226 | 0.883 ± 0.0344 | 0.0756 ± 0.00421 | 1.83 ± 0.142 | 0.959 ± 0.028 | 0.705 ± 0.0988 |

### At true quality 0.95

| family | avgMaxProb | supportSize | entropy | l2Norm | colluderMass | ringHitProb | ringMajorityProb | manipulationGain | regionDiversity | seniorCoverage | reviewerSetCollision | groupMass | groupHitProb | groupMajorityProb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PLRA | 0.563 ± 0.00762 | 537 ± 7.62 | 174 ± 4.17 | 13 ± 0.089 | 1.13 ± 0.0152 | 0.863 ± 0.0104 | 0.261 ± 0.00872 | 0.552 ± 0.0264 | 0.687 ± 0.0254 | 0.885 ± 0.0349 | 0.119 ± 0.000829 | 1.62 ± 0.0557 | 0.975 ± 0.00986 | 0.572 ± 0.0447 |
| PMQ | 0.666 ± 0.0127 | 901 ± 12.9 | 261 ± 4.1 | 11.9 ± 0.0966 | 1.49 ± 0.0534 | 0.935 ± 0.0118 | 0.553 ± 0.0401 | 0.66 ± 0.0411 | 0.69 ± 0.0283 | 0.885 ± 0.0339 | 0.0904 ± 0.00772 | 1.73 ± 0.113 | 0.95 ± 0.0155 | 0.622 ± 0.0684 |
| PME | 0.653 ± 0.00485 | 936 ± 33.3 | 272 ± 6.08 | 11.7 ± 0.0711 | 1.47 ± 0.0862 | 0.93 ± 0.02 | 0.536 ± 0.0686 | 0.654 ± 0.0789 | 0.672 ± 0.0231 | 0.889 ± 0.0335 | 0.0652 ± 0.00268 | 1.66 ± 0.279 | 0.946 ± 0.0345 | 0.615 ± 0.189 |
| explicit-avgMaxProb | 0.535 ± 0.00987 | 622 ± 8.67 | 204 ± 4.76 | 12.6 ± 0.107 | 1.46 ± 0.0652 | 0.928 ± 0.0149 | 0.531 ± 0.0511 | 0.59 ± 0.0619 | 0.686 ± 0.0297 | 0.887 ± 0.0354 | 0.135 ± 0.0133 | 1.8 ± 0.206 | 0.956 ± 0.0179 | 0.661 ± 0.124 |
| explicit-l2 | 0.681 ± 0.00957 | 975 ± 18.1 | 273 ± 3.54 | 11.8 ± 0.0714 | 1.58 ± 0.0563 | 0.958 ± 0.0143 | 0.626 ± 0.0459 | 0.707 ± 0.0539 | 0.69 ± 0.0283 | 0.885 ± 0.0344 | 0.0718 ± 0.00489 | 1.8 ± 0.129 | 0.958 ± 0.0166 | 0.675 ± 0.0788 |
| explicit-entropy | 0.832 ± 0.0107 | 1.07e+03 ± 14.7 | 280 ± 3.63 | 12.4 ± 0.078 | 1.84 ± 0.0713 | 0.984 ± 0.0105 | 0.851 ± 0.062 | 0.803 ± 0.0676 | 0.693 ± 0.0295 | 0.882 ± 0.036 | 0.0981 ± 0.00656 | 2 ± 0.146 | 0.975 ± 0.0138 | 0.762 ± 0.0854 |
| explicit-support | 0.99 ± 0.00317 | 1.17e+03 ± 17.4 | 238 ± 4.65 | 14.1 ± 0.07 | 1.94 ± 0.05 | 0.996 ± 0.00712 | 0.942 ± 0.0447 | 0.846 ± 0.0606 | 0.694 ± 0.0288 | 0.881 ± 0.0355 | 0.172 ± 0.00866 | 2.12 ± 0.151 | 0.979 ± 0.0245 | 0.842 ± 0.0955 |

### Summary: best family per desideratum at matched quality

"explicit beats PM" compares the best explicit program with the better of PM-Q and PM-E.

| true quality | desideratum | best family | best explicit | explicit beats PM |
|---|---|---|---|---|
| 0.85 | colluderMass | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | ringHitProb | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | ringMajorityProb | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | manipulationGain | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | regionDiversity | PMQ | explicit-l2 | no |
| 0.85 | seniorCoverage | PME | explicit-l2 | no |
| 0.85 | reviewerSetCollision | PMQ | explicit-l2 | no |
| 0.85 | groupMass | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | groupHitProb | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.85 | groupMajorityProb | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.9 | colluderMass | PLRA | explicit-avgMaxProb | yes |
| 0.9 | ringHitProb | PLRA | explicit-avgMaxProb | yes |
| 0.9 | ringMajorityProb | PLRA | explicit-avgMaxProb | yes |
| 0.9 | manipulationGain | PLRA | explicit-avgMaxProb | yes |
| 0.9 | regionDiversity | explicit-support | explicit-support | yes |
| 0.9 | seniorCoverage | PLRA | explicit-avgMaxProb | yes |
| 0.9 | reviewerSetCollision | explicit-l2 | explicit-l2 | yes |
| 0.9 | groupMass | PLRA | explicit-avgMaxProb | yes |
| 0.9 | groupHitProb | explicit-avgMaxProb | explicit-avgMaxProb | yes |
| 0.9 | groupMajorityProb | PLRA | explicit-avgMaxProb | yes |
| 0.95 | colluderMass | PLRA | explicit-avgMaxProb | yes |
| 0.95 | ringHitProb | PLRA | explicit-avgMaxProb | yes |
| 0.95 | ringMajorityProb | PLRA | explicit-avgMaxProb | yes |
| 0.95 | manipulationGain | PLRA | explicit-avgMaxProb | yes |
| 0.95 | regionDiversity | explicit-support | explicit-support | yes |
| 0.95 | seniorCoverage | PME | explicit-avgMaxProb | no |
| 0.95 | reviewerSetCollision | PME | explicit-l2 | no |
| 0.95 | groupMass | PLRA | explicit-avgMaxProb | no |
| 0.95 | groupHitProb | PME | explicit-avgMaxProb | no |
| 0.95 | groupMajorityProb | PLRA | explicit-avgMaxProb | no |

