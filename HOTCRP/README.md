# HotCRP autoassigner (Python port)

A port of the review autoassigner in [HotCRP](https://github.com/kohler/hotcrp), the conference management
system used by many CS conferences. It reproduces HotCRP's default `review` autoassigner (`method=mincost`)
from `src/autoassigner.php` and `src/autoassigners/aa_review.php` at commit `14b019d`. HotCRP's license
(MIT-style, © Eddie Kohler) permits this.

Unlike the other folders, this is **code written for this repository**, not vendored upstream code: HotCRP itself is a PHP + MariaDB web
application. The algorithm needs only numpy and scipy. No Gurobi or CPLEX is required.

```python
from hotcrp import autoassign

out = autoassign(preference, count=3, conflicts=conflictMask, maxLoad=6, seed=0)
out.B                  # (papers x reviewers) 0/1 assignment
out.incompletePapers   # papers that got fewer than `count` reviews
```

Run the tests from `HOTCRP/` with `../.venv/bin/python -m pytest -q`.

## The algorithm, as an LP

HotCRP builds a flow network and solves **min-cost max-flow**: first send as many reviews as possible, then
minimize cost among those maximum flows. The network has these edges:

| Edge | Capacity | Cost |
|---|---|---|
| source → reviewer r, the i-th unit edge | 1 each | `assignment_cost · i` (100·i): each extra paper costs more, which balances load |
| reviewer r → paper p (skipped for conflicts) | 1 | `⌊60 · prefIndex[p,r] / #rank groups of r⌋` |
| paper p → sink | `count` | 0 |

`prefIndex` is the paper's **rank** in reviewer r's own preference list. Equal preferences share a rank. A
paper with no preference (0) is ranked by its topic score ÷ 100.

In round 1, each reviewer can take at most `min(max_load, ⌈papers·count / reviewers⌉)` papers. If that leaves
reviews unassigned (for example, because of conflicts), HotCRP runs more rounds with a higher cap.

**Is it an LP?** Yes. Min-cost flow is a linear program with one variable per edge, flow-conservation
equalities, and capacity bounds. The constraint matrix (a network's node-edge incidence matrix) is
**totally unimodular**, so every vertex of the polytope is integral. An LP solver that returns a vertex
therefore yields a 0/1 assignment with no rounding. `autoassign` solves two LPs per round with HiGHS
(interior point + crossover): max flow F*, then min cost subject to flow = F*. It checks that the result is
integral.

Because HotCRP uses only each reviewer's **rank order**, any strictly increasing transform of the
preferences gives the same assignment. To feed it the similarity matrices the other algorithms use, pass
similarity as `preference`.

## Supported options

| HotCRP | Here |
|---|---|
| `count=K` | `count` |
| `max_load=` / `max_load_tag` | `maxLoad` (scalar or per reviewer) |
| `review_gadget=expertise` (X / Y expertise bonuses −200 / −140) | `expertiseGadget=True`, `expertise` |
| `preference_fuzz=` | `preferenceFuzz` |
| `--disjoint USER1,USER2` (don't co-assign) | `avoidPairs` |
| custom `*_cost` | `costs=HotcrpCosts(...)` |
| conflicts / review refusals | `conflicts` |

**Not supported:** existing reviews (`review_ensure`, `review_adjust`, `balance=all`), the `review_per_user`
autoassigner, and the non-default `method=random` / `stupid`.

## Differences from HotCRP

- **Tie-breaking.** HotCRP shuffles the flow network (`MinCostMaxFlow::shuffle`), so among equal-cost optima
  it returns a random one.
  - `seed=None` (the default) is deterministic.
  - `seed=k` adds a tiny random perturbation to the costs. The perturbation sums to < ½, so the result is still a
    true optimum, and it breaks ties at random.
- **`preference_fuzz` tie order.** HotCRP orders ties with a per-user hash (`StableIDPermutation`); this port
  uses a seeded permutation.
- **Avoid-pair conflicts.** When two avoid-paired reviewers are both chosen for a paper, HotCRP applies them
  in order of the cost of the most expensive flow path. This port orders them by the reviewer → paper edge cost.

## Validation

- `tests/test_autoassign.py` checks the first round against brute-force enumeration of every allowed
  assignment: same number of reviews and same cost.
- It also checks conflicts, load caps, rank invariance, the topic-score fallback, avoid pairs, the
  expertise gadget, and tie-breaking.
- This port has **not** been run side by side with a live HotCRP instance.
- Speed: 1000 papers × 400 reviewers (count 3) takes about 7 s.
