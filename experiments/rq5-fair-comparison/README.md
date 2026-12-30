# RQ5: is FIRM's comparison fair? References, matched robustness, frontiers and failures

## Question

The paper compares FIRM with the existing methods at the same *nominal* cap and reports its quality cost.
Four follow-up questions (from course feedback):
1. **Where does FIRM's quality go?** How much is the price of the rules themselves, how much is the price
   any cap-Q0 randomization must pay, and how much is FIRM's own overhead?
2. **Is FIRM better than the naive way to be random and rule-following?** Solve the rule-following ILP on
   randomly perturbed similarities.
3. **At matched *realized* robustness**, not matched nominal caps, how do the methods compare on quality?
   And does FIRM's realized max pair probability stay at its nominal cap Q0?
4. **What is FIRM's whole quality-robustness frontier** (over Q0), on RQ3(a)'s axes?
5. **How often does FIRM redraw or fail**, against the paper's bounds (Lemma 2, Lemma 3, Proposition 3),
   and where does it start to break?

## Method

### Terms

- **ILP\*** (`lib/ilpStar.py`): Step 3's ILP over *every* non-conflicted pair (no shortlists): demand ℓ,
  capacity u_r, ≤ 1 reviewer per region per paper, ≥ 1 senior per paper, no forbidden pair (two coauthors
  on a paper, or a 2-cycle). Objective: observed similarity (floored as everywhere,
  `methods.feasibleSimilarity`). The deterministic rule-following optimum.
- **LP\*_rules(Q0)**: the same rows relaxed to x ∈ [0, Q0] (forbidden pairs as x_e + x_e' ≤ 1). The marginals of
  any distribution over rule-following assignments with every pair probability ≤ Q0 satisfy these rows,
  so LP\*_rules(Q0) **upper-bounds** the expected observed quality of every such distribution. It is a bound,
  not an achievable optimum. For Q0 ≤ ½ its forbidden-pair rows cannot bind.
- **Perturbed ILP\*** (`lib/drawers.py`): ILP\* on s + σ·scale·noise, a new noise matrix per draw (standard
  Gaussian, or Gumbel standardized to mean 0, variance 1); scale = the mean observed similarity of Default's
  assigned pairs (RQ3(a)'s scale for λ). Random and rule-following, but with no per-pair cap and no ring
  bound.
- **Realized max pair probability**: max over pairs of Pr[(p, r) ∈ A]. Exact from x for BvN methods (RQ3(a)'s
  `maxProb`); for FIRM and the perturbed ILP\*, estimated from draws by a **split sample** (the top pair is
  chosen on half the draws and its probability estimated on the other half, with a 95% Clopper-Pearson
  interval), because the plain max of 10⁵-10⁶ estimated frequencies is biased upward (`lib/sampledDraws.py`).
  AvgMaxProb is estimated the same way per paper.

### Forbidden pairs at scale

There are too many forbidden pairs to write out on the large datasets (ICLR 2018: up to ~9.8M 2-cycle and
~5.4M coauthor rows), so they are generated lazily:
- **Row generation** (everywhere but ICLR): solve without them, add the rows the solution violates, repeat.
  Every round's bound is a valid upper bound (a subset of the rows). A perturbed model keeps its rows across
  draws, so later draws are fast.
- **Lazy constraints** (ICLR 2018): one branch-and-bound with Gurobi's MIPSOL callback (LazyConstraints = 1),
  under a 1 h limit, with **FIRM's best draw as the MIP start** (every FIRM output is feasible for ILP\*), so
  FIRM-best ≤ ILP\* incumbent ≤ bound always holds with a real gap.

### Experiments

| # | Script | What it does |
|---|---|---|
| 1 | `decomposition.py` | Default, ILP\*, LP\*_rules(Q0) (Q0 ∈ {0.2, …, 1.0} and 0.9; {0.5, 0.9} on ICLR) and FIRM with each Step-1 objective (PLRA, PM-Q, RAMP) at Q0 ∈ {0.5, 0.9}, 20 runs each. At Q0 = 0.5 FIRM's runs are RQ4's (same stream). Decomposition: Default − ILP\* = rules; ILP\* − LP\*_rules(Q0) = the cap; LP\*_rules(Q0) − FIRM = FIRM's overhead (Q0/c + shortlists). |
| 2, 4 | `sweep.py --data <kind>` | FIRM (PLRA Step 1, as in the paper's §7.2) over Q0 ∈ {0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.85, 1.0}; perturbed ILP\* (Gaussian; Gumbel on adversarial only) over σ ∈ {0.02, 0.05, 0.1, 0.2, 0.5, 1.0}. One row per (instance, method, parameter) with RQ3(a)'s frontier fields plus the realized max pair probability. |
| 3 | `matched.py` | Reads RQ3(a)'s PLRA / PM-Q / PM-E sweeps (read-only) and the RQ5 sweeps; for each method, the best true quality at realized max pair probability, manipulation gain and colluders per ring paper / group mass ≤ a level (interpolated along its sweep). FIRM's realized max pair probability vs nominal Q0. |
| 5 | `failures.py --mode log / stress` | FIRM observed through `shared/firm.py`'s hooks: list failures by reason, draws per paper, infeasible ILPs, attempts, ILP size and time, vs Lemma 2, Lemma 3 and Proposition 3 with each run's c, ρ, ℓ, \|G\|, u_r (θ = 0.6). `log`: the paper's setting on every dataset, 3 objectives (with the pivotal sampler these are RQ4's runs). `stress`: c ∈ {2, 3, 4, 6, 8} × ρ ∈ {0.3, …, 1.0} (not raised) × reviewers kept ∈ {100%, 90%, 85%}, on adversarial seeds 0-2 and one benchmark seed per observation. Both samplers: pivotal (FIRM as run) and independent coins with the length test (what the proofs assume). |
| | `figures.py` | `rq5Frontier<Kind>.png`, `rq5CapInflation.png`, `rq5Decomposition.png`, `rq5Failures.png`. |

**Protocols shared with RQ3(a).** Attack trials are RQ3(a)'s exactly (`attackTrials.drawTrials`, same seed,
5 single + 5 group trials, 3 + 3 on ICLR): attackers raise their score on the target paper to 1 and the method
is re-run (FIRM: Step 1 re-solved, new draws). A sampled method's manipulation gain is a difference of two
estimates, so the draws before and after share a random stream (`instanceRng(seed, name + "/draws")`):
identical noise for the perturbed ILP\*, partial coupling for FIRM. Draws: FIRM 1,000 per point (200 per
attack trial); perturbed ILP\* 500 (100 per trial); on AAMAS the perturbed ILP\* is reduced (σ ∈ {0.05, 0.1,
0.2, 0.5}, 200 draws, no group trials) and on ICLR it is not run (every draw is an ICLR-sized ILP).

**FIRM's c floor.** FIRM keeps the c it uses at Q0 = 0.5 (4; 3 on PrefLib 2). A smaller Q0 needs
c·ℓ/Q0 eligible reviewers per paper; where that fails the point is not run and is marked `skipped` in the CSV
and with × in the frontier figures.

**Reused results.** PLRA, PM-Q and PM-E come from RQ3(a)'s frontier runs
(`experiments/rq3a-explicit-correlates/results/frontier-<kind>/frontier.csv`), read only. **RQ3(a) ran PM-Q
and PM-E (and its explicit-correlate programs) uncapped (maxprob 1)**; PLRA is swept over its cap Q. Their
robustness outcomes are exact (marginals and BvN draws), not estimated from method draws.

**Randomness.** Every draw uses `instances.instanceRng(seed, name …)`: the instance gets the same trials and
draws in every run. `--threads` sets Gurobi's threads for every model of a run (the full runs used 2 per
process, four processes in parallel on 8 cores).

### Change to shared code

`shared/firm.py` gained optional hooks, all defaulting to FIRM as run everywhere else: `sampler`
(`pivotalSample` / `independentSample`), `minLength` (the |L_p| ≥ θcℓ test), `onList(paper, reviewers,
reason)` and `onGraph(info)`, and solveInGraph's info now records the ILP's row count. A regression test
(`rq4-candidate-graph/tests/test_firm.py::testHooksLeaveFirmUnchanged`) checks FIRM's outputs are
byte-identical to those recorded before the change.

## Data

The canonical instances (`shared/instances.suite`): 10 adversarial, 9 benchmark (text, bids, mixed × 3
seeds), the six empirical datasets, with the shared synthetic metadata (ICLR keeps its real conflicts as
authorship). Quality is scored on the true similarity on synthetic data and the observed one on empirical
data. The upper-bound statements about ILP\* and LP\*_rules hold for the observed similarity they maximize
(the `share` columns); on true similarity they are the true quality of the observed-optimal solution.

## Results

See `FINDINGS.md` (key numbers and takeaways) and `PAPER_CHANGES.md` (what they change in the paper). Full
tables: `results/decomposition/report.md`, `results/matched/report.md`, `results/failures-log/report.md`,
`results/failures-stress/report.md`; CSVs next to them and in `results/sweep-<kind>-final/frontier.csv`;
figures in `results/figures/`.

**How the sweeps were run.** The first sweep runs (`results/sweep-<kind>`) stopped when a perturbed-ILP\* draw
returned no solution: the laptop slept through Gurobi's wall-clock time limit. Every perturbed draw now
starts from the ILP\* assignment, solves with lazy constraints, and is solved once more if it stops with no
solution (columns `ilpSolves`, `ilpTimedOut`, `ilpRetries`). The sweeps were then resumed with
`--resume-from`, which copies the finished rows and runs only the missing points:

- `-resumed` for adversarial and empirical;
- `-resumed2` and `-resumed3` for benchmark, the second resume after a network drop broke Gurobi's license
  check.

`sweep-<kind>-final` is a copy of each complete folder; `matched.py` and `figures.py` read it through
`--sweep-suffix=-final`. Rows from before the change were solved by row generation, later ones by lazy
constraints. Both are optimal within Gurobi's 1e-4 gap, so the two can pick different near-optimal draws.

## Reproduce

From the repo root (Gurobi with a full license; `make -C RAMP/common`):

```bash
R=experiments/rq5-fair-comparison
.venv/bin/python $R/decomposition.py [--quick]                 # experiment 1 -> results/decomposition
.venv/bin/python $R/sweep.py --data adversarial [--quick]      # experiments 2 + 4 -> results/sweep-adversarial
.venv/bin/python $R/sweep.py --data benchmark
.venv/bin/python $R/sweep.py --data empirical
.venv/bin/python $R/failures.py --mode log                     # experiment 5 -> results/failures-log
.venv/bin/python $R/failures.py --mode stress                  #               -> results/failures-stress
.venv/bin/python $R/sweep.py --data adversarial --resume-from $R/results/sweep-adversarial/frontier.csv \
    --out $R/results/sweep-adversarial-resumed                 # resume a stopped sweep (new --out)
.venv/bin/python $R/matched.py --sweep-suffix=-final           # experiment 3 -> results/matched
.venv/bin/python $R/figures.py --sweep-suffix=-final           # results/figures
cd $R && ../../.venv/bin/python -m pytest -q                   # tests
```

`--quick` runs the quick suite (40 × 24 synthetic, PrefLib 1-2) with few draws, into `*-quick` folders.

## Caveats

- **Run on a laptop.** Keep it awake (`caffeinate -i -s`) and online: Gurobi's time limit is wall-clock time,
  and the WLS license must reach Gurobi's server.
- **Sampled estimates.** FIRM's and the perturbed ILP\*'s marginals, max pair probability, AvgMaxProb and
  attack outcomes are Monte Carlo estimates (1,000 / 500 draws; 200 / 100 per attack trial). Manipulation
  gains below ~0.03 are not resolvable for them (`manipulationGainSe`).
- **RQ3(a)'s rows are exact, ours sampled**, and RQ3(a)'s PM-Q / PM-E are uncapped, so their sweeps cover a
  different range of max pair probability than PLRA's and FIRM's.
- **ILP\* is solved to Gurobi's default 0.01% optimality gap** (row generation) or under a 1 h limit (ICLR);
  the CSV records each gap.
- **The bounds assume independent coins**; FIRM uses pivotal sampling, which always draws exactly c·ℓ
  reviewers (its lists are never too short), so they are a reference for FIRM as run and a check for the
  independent sampler.
- **Synthetic metadata.** As in RQ4, the rules rest on synthetic regions, seniority and authorship except
  ICLR's conflicts.
