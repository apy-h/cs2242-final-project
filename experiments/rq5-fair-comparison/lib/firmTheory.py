"""
The paper's bounds on FIRM's failure probabilities and ILP size (Section 6.4), for given parameters, so RQ5
can set them next to measured rates. The bounds assume Step 2 draws each reviewer with an independent coin
(firm.independentSample) and the test T_p includes |L_p| >= theta*c*ell; FIRM itself uses pivotal sampling,
which always draws exactly c*ell reviewers.

- Lemma 2: eps_p <= exp(-c ell h(theta)) + exp(-c) + B(c, ell, |G|), h(theta) = 1 - theta + theta ln theta.
- Lemma 3: delta_adm <= sum_r exp(-theta c u_r psi(rho / (theta (1 - eps)))), psi(t) = t - 1 - ln t, valid
  only when rho < theta (1 - eps); otherwise the lemma says nothing (returned as inf, "vacuous").
- Proposition 3: E[variables] <= n_p c ell / (1 - eps); E[forbidden-pair rows] <= (c / (1 - eps))^2 X_F;
  E[rows] <= n_p (2 + |G|) + n_r + (c / (1 - eps))^2 X_F, with X_F = X2 + Xco the forbidden-pair mass of x.
"""

import math

import numpy as np

from assignmentMetrics import coauthorPairArray

THETA = 0.6  # the paper's size threshold (Table 3)


def h(theta):
    return 1 - theta + theta * math.log(theta)


def psi(t):
    return t - 1 - math.log(t)


def regionTerm(c, ell, numRegions):
    """B(c, ell, |G|): the too-few-regions term of Lemma 2."""
    return sum(math.comb(ell, j) * math.comb(numRegions - ell, ell - 1 - j) * math.exp(-c * (ell - j))
               for j in range(ell))


def lemma2Terms(c, ell, numRegions, theta=THETA):
    """Lemma 2's three terms (too short, no senior, too few regions) and their sum eps_UB."""
    terms = {"tooShort": math.exp(-c * ell * h(theta)), "noSenior": math.exp(-c),
             "tooFewRegions": regionTerm(c, ell, numRegions)}
    return {**terms, "epsUB": sum(terms.values())}


def lemma3Bound(c, rho, ellr, numReviewers, eps, theta=THETA):
    """Lemma 3's bound on delta_adm for numReviewers reviewers of capacity ellr; inf when rho >= theta(1-eps)."""
    if eps >= 1 or rho >= theta * (1 - eps):
        return math.inf
    return numReviewers * math.exp(-theta * c * ellr * psi(rho / (theta * (1 - eps))))


def lemma3Threshold(eps, theta=THETA):
    """The largest derating rho for which Lemma 3 says anything: theta (1 - eps)."""
    return theta * (1 - eps)


def pairMasses(instance, x):
    """X2 (2-cycle mass) and Xco (coauthor mass) of x, as RQ4 defines them (sums of x_e x_e' over F)."""
    authorship = instance.authorship().astype(float)        # [p, r]: r wrote p
    toAuthorsOf = x @ authorship.T                          # [p2, p1] = sum_{r1 wrote p1} x[p2, r1]
    np.fill_diagonal(toAuthorsOf, 0.0)
    x2 = 0.5 * float((toAuthorsOf * toAuthorsOf.T).sum())   # each unordered pattern counted twice
    pairs = coauthorPairArray(instance.coauthorPairs)
    xco = float((x[:, pairs[:, 0]] * x[:, pairs[:, 1]]).sum())
    return x2, xco


def proposition3(numPapers, numReviewers, numRegions, c, ell, eps, forbiddenMass):
    """Proposition 3's bounds: expected variables, forbidden-pair rows and rows of the Step-3 ILP."""
    factor = c / (1 - eps)
    forbidden = factor ** 2 * forbiddenMass
    return {"variablesUB": numPapers * c * ell / (1 - eps), "forbiddenRowsUB": forbidden,
            "rowsUB": numPapers * (2 + numRegions) + numReviewers + forbidden}
