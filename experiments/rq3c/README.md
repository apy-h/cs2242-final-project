# RQ3(c): randomized perturbation functions

**Question.** Does randomizing PM's concave perturbation function bring runtime or robustness benefits,
like choosing a random hash function for a hash table?

## The analogy, and where it breaks

- **Hashing.** With a fixed, public hash function, an adversary picks keys that all collide. If the hash is
  drawn at random *after* the keys are fixed, every input gets good expected cost.
- **PM.** f(x) = x − βx² is public, so a manipulator can compute PM's output offline and choose the most
  profitable score inflation. If f is drawn at random *after* bids, they must commit without knowing f.

**Prediction 1 (runtime): no benefit.** Every arm is still one PM solve per assignment.

**Prediction 2 (expected gain).** A manipulator's chance of getting a paper is *linear* in the
randomness. So with a random global β, their expected gain equals that of one deterministic algorithm,
**A_mix**: the average of the fixed-β probability matrices. Randomizing β alone can only beat every fixed β
if averaging helps, i.e. if different β's have different weak spots.

**Where it can differ: joint events.** BvN-rounding each drawn matrix gives different *joint* behavior
than rounding the averaged matrix once. Joint events include a coordinated group hitting its target, or a
collusion ring landing a reviewer. A_mix is included to isolate exactly this.

## Arms (`randomPerturbation.py`)

| Arm | What | The attacker knows |
|---|---|---|
| fixed β | PM-Q at β ∈ {0.1, 0.25, 0.5, 0.75, 1} (today's PM) | β |
| PLRA | PLRA at Q ∈ {0.3, 0.4, 0.5, 0.7, 1} (reference frontier) | Q |
| **random β** | β drawn uniformly from the fixed grid after bids (the "random hash function") | the family, not the draw |
| A_mix | the deterministic average of the fixed-β matrices | everything |
| **per-pair β** | every pair gets its own β ~ U[0.1, 1]: a random concave function per pair (5 draws) | the family, not the draw |

All solves use `perturbation.solvePmq`: PM-Q in gurobipy's matrix API with a scalar or per-pair β. With a
scalar β it matches `PM/python/algorithms.py` PMQ exactly (tested).

**Attacks**, each a target paper plus the reviewers who raise their score on it to 1:
- 8 single-reviewer inflations of mid-ranked pairs (as in RQ1);
- 4 coordinated 3-reviewer inflations.

ICLR uses 4 and 2.

**Metrics:**

| Metric | Meaning |
|---|---|
| `worstGain` | max over attacks of the *expected* extra attackers on the target. The attacker best-responds to the family without seeing the draw. |
| `awareWorstGain` | the same, but the attacker sees the draw first. `valueOfHidingF` = the difference: **the hashing benefit**. |
| `groupHitProb` | max over coordinated attacks of P(≥ 1 attacker on the target), from 100 BvN draws |
| `ringHitProb` | P(a planted ring lands a colluder) (synthetic only, RQ1's rings, 200 BvN draws) |
| `colluderMass` | expected colluders on a ring paper (synthetic only) |

Each random arm is compared with the fixed-β and PLRA frontiers, interpolated at **its own quality**.

**Data:**
- RQ1's synthetic adversarial instances (100 × 60, 5 seeds, planted rings);
- every real dataset from RQ1's real-data run: PrefLib 1–3, AAMAS 2016, AAMAS 2015, and ICLR 2018 with
  PLRA's conflicts.

## Running

```bash
.venv/bin/python experiments/rq3c/randomPerturbation.py --quick                            # ~10 s
.venv/bin/python experiments/rq3c/randomPerturbation.py --out experiments/rq3c/results/main
cd experiments/rq3c && ../../.venv/bin/python -m pytest -q
```
