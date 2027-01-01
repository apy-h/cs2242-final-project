# TODO: wire the four new datasets into the experiments and rerun

For Prisha's agents. Written Dec 31, 2026; the SEA submission is in early February, so the order below matters.
Everything here was checked against the code at commit `825f9aa`. Numbers marked **measured** come from files
committed under `experiments/*/results/`; numbers marked **estimate** are scaled from those and should be
re-calibrated with the pilot in section 5.

**Part II (below section 7) adds six new experiments, N1 to N6, that must also run on the new datasets.** Parts I and
II share the same working agreement and data wiring.

## 0. Working agreement

- Push to `main`. Do not create branches (the repo owner's standing preference).
- **Never overwrite committed results.** Every new run goes to a new folder (names in section 4). The existing
  `results/main`, `results/all7`, `results/firm`, etc. stay exactly as they are.
- Everything runs with a full Gurobi license (the pip-bundled one is size-limited: 2 tests in
  `experiments/shared/tests/test_shared.py` fail on it, and they should pass here). Keep the laptop awake
  (`caffeinate -i -s`) and online: Gurobi's time limit is wall-clock and the WLS license needs the network.
- Commands run from the repo root with `.venv/bin/python`, as in the existing READMEs.

## 1. What already exists (pushed in `825f9aa`)

`experiments/shared/externalDatasets.py` builds canonical `Instance` objects with
`externalInstance(name)`; `scripts/fetchExternalData.py` downloads the data into `data/external/` (gitignored, never
committed). Tests: `experiments/shared/tests/test_external.py`.

| name | source | size (papers x reviewers) | similarity | conflicts / authors | regions, seniority | loads |
|---|---|---|---|---|---|---|
| `maliciousBidding` | Jecmen et al. WWW 2023 mock conference | 28 x 56 | 0.5 bid level + 0.5 subject-area match; **observed** = malicious-phase bids for the 31 reviewers who bid then, **true** = honest-phase bids | real authorship: 2 authors per paper, 56 conflicts; coauthors derived | synthetic (`attachMetadata`) | ell_p = 3, ell_r = 3 |
| `aamas2021` | PrefLib 00037 file 3 | 526 x 667 | bids: yes 1, maybe 1/2, no response 1/4, conflict 0 (PM's convention) | **2,945 declared conflicts, not authorship**, stored in `Instance.extraConflicts`; authors/coauthors synthetic | regions synthetic; seniority real (71 SPC = 3, 596 PC = 0) | 3, 12 |
| `s2orc` | Wu et al. ICML 2021 (`tensor_data.pl`, 2 JSONs) | 2,446 x 2,483 | TPMS text scores (`bids=None`; the `label` bids are unused because their levels are undocumented) | real authorship matched by normalized title; coauthors derived | synthetic | 3, 6 |
| `iclr2024` | berenslab/iclr-dataset, ICLR 2024 | 7,401 x 6,221 | TF-IDF cosine, top 1,000 per paper and per reviewer kept (9.76M nonzero of 46M pairs) | real: authors with 2+ papers are the reviewers (20,054 authorship pairs; 31,481 coauthor pairs) | regions synthetic; seniority = top quarter by ICLR paper count 2017-2024 (1,556 seniors) | 3, 6 |

`Instance.authorship()` is authors only (used for coauthors and 2-cycles); `Instance.conflicts()` is authorship
plus `extraConflicts` (used for the conflict rule). Use `authorship()` wherever a number means "wrote the paper".

Get the data (from the repo root):

```bash
.venv/bin/pip install -r requirements-external.txt
.venv/bin/python scripts/fetchExternalData.py                  # aamas2021, maliciousBidding, iclr2024 (~20 MB)
.venv/bin/python scripts/fetchExternalData.py s2orc            # ~188 MB via gdown; or download by hand (below)
.venv/bin/python -m pytest experiments/shared/tests/test_external.py -q
```

By hand: the Drive folder is https://drive.google.com/drive/folders/1khI9kaPy_8F0GtAzwR-48Jc3rsQmBhfe and the four
files go in `data/external/s2orc/` (`papers_dictionary.json` 2.7 MB, `reviewers_dictionary.json` 115.5 MB,
`tensor_data.pl` 70.3 MB, `readme.txt`). Do not commit them: GitHub rejects files over 100 MB.

**Verified so far:** `maliciousBidding` ran through FIRM end to end (0 rule violations in 5 draws);
`aamas2021` and `iclr2024` were built from real files and unit-tested; **`s2orc` has never seen the real files**
(tested only on a fake copy in the documented format). Section 3, W0 is the first thing to do.

## 2. Should every experiment run on every dataset? No.

The new datasets exist to answer "does it scale and does it hold on other real data", which is mostly a FIRM
question (RQ4, RQ5) and a method-comparison question (RQ2). The RQ1 and RQ3 experiments study PM's internals; six
empirical sets already back their conclusions, and several of them are already too slow on ICLR 2018 (RQ3(d):
about 4.5 h for one of 13 settings).

| experiment | maliciousBidding | aamas2021 | s2orc | iclr2024 | why |
|---|---|---|---|---|---|
| **RQ4** candidate graph (`rq4-candidate-graph/run.py`) | yes | yes | yes | yes, after W5 | the FIRM claim; FIRM's per-paper MILPs are tiny (about 11k variables and 0.3 s per run on ICLR 2018), so only Step 1 limits scale |
| **RQ2** benchmark (`rq2-benchmark/benchmark.py`) | yes | yes | yes | no | the eight-method comparison; the dense baselines cannot take 46M pairs |
| **RQ5** fair comparison (`rq5-fair-comparison/*`) | yes | yes | yes, as a heavy dataset | no (at most `failures.py --mode log`) | ILP* upper bound and the failure rates |
| **RQ1** correlates (`rq1-correlates/sweep.py`) | yes | yes | yes, as a heavy dataset | no | lower priority; same conclusions expected |
| **RQ3(a)** frontier + approximation | yes | yes | frontier only, heavy | no | lower priority; `approximation.py` already skips `iclr2018:entropy:exact` for cost |
| **RQ3(c)** random perturbation | yes | yes | yes, as a heavy dataset | no | lower priority |
| **RQ3(d)** quantization | no | no | no | no | needs continuous scores (S2ORC and ICLR 2024 qualify) but costs about 4.5 h per setting already on ICLR 2018, so it is untenable at 2.7x to 21x the size; bids datasets are already discrete |

Priority (SEA deadline): **P0** = RQ4, RQ2, RQ5 on `maliciousBidding`, `aamas2021`, `s2orc`. **P1** = RQ1.
**P2** = RQ3(a), RQ3(c). **Stretch** = `iclr2024` on RQ4 (needs W5). Skip RQ3(d).

## 3. Wiring work items

Do W0 to W4 first (about half a day of agent time), run the smoke tests in section 4 step 1, then start P0 runs.

**W0. Verify the S2ORC loader on the real files** (`experiments/shared/externalDatasets.py: readS2orc`).
- Run `test_external.py`; then in Python: shape must be (2446, 2483).
- Count reviewers with at least one authored submission: the collusion paper reports 984, so a count far from that
  means the title matching is off (check `_normalizeTitle`, and whether `authors` in `papers_dictionary.json` is a
  list of names that should also be used).
- Look at `tpms.min()/max()`. The loader rescales to [0, 1] only if the range is outside it; if scores can be negative
  in the source, decide whether negative means "conflict" (RAMP's paper treats negative similarity as a COI) and
  document the choice in the module docstring.
- Read `label` (bids) once; if the levels are documented in Wu et al.'s paper, map them to {0, 1/4, 1/2, 1} and
  set `bids`, otherwise leave it out.
- Feasibility: with ell_p = 3, ell_r = 6 check the minimum eligible reviewers per paper and that
  `P * ell_p <= R * ell_r * rho` for the rho FIRM will use.

**W1. Make `suite()` and `empiricalInstance()` see the new names** (`experiments/shared/instances.py`).
- `suite("empirical", datasets=...)` filters `EMPIRICAL_DATASETS` (six PM names) and calls `empiricalInstance`
  (`instances.py` lines ~313-327, ~174). Add the external names and dispatch to `externalInstance`.
- **Import cycle:** `externalDatasets.py` imports `instances.py` (for `Instance`, `attachMetadata`). So `instances.py`
  must import `externalDatasets` lazily, inside the functions, not at module top.
- Suggested: define `ALL_EMPIRICAL_DATASETS = (*EMPIRICAL_DATASETS, *EXTERNAL_DATASETS)` at the bottom of
  `externalDatasets.py` (it imports only `instances` and `repoPaths`, so CLIs and `figureStyle.py` can import it safely).
- Keep the **default** `datasets=EMPIRICAL_DATASETS` (the original six) so every existing command reproduces the
  committed results unchanged. New names are opt-in via `--datasets`.
- `QUICK_DATASETS` (`PrefLib 1-2`): add `maliciousBidding` (it is 28 x 56), so quick runs cover it. Do not add the others.

**W2. CLIs: accept the new names.** Change `choices=EMPIRICAL_DATASETS` to `choices=ALL_EMPIRICAL_DATASETS`
(keep `default=list(EMPIRICAL_DATASETS)`) in:
`rq1-correlates/sweep.py`, `rq2-benchmark/benchmark.py`, `rq2-benchmark/drawIntervalsEmpirical.py` (its
`empiricalInstance(dataset, seed=seed)` call also needs the W1 dispatch), `rq3a-explicit-correlates/frontier.py`,
`rq3a-explicit-correlates/approximation.py`, `rq3c-random-perturbation/randomPerturbation.py`,
`rq4-candidate-graph/run.py`, `rq5-fair-comparison/decomposition.py`, `sweep.py`, `failures.py`.
`rq3d-quantization/quantization.py` hard-codes `"empirical": {"datasets": ("iclr2018",)}`; leave it.

**W3. Heavy-dataset defaults** (the code treats a dataset as heavy when `instance.name` is in a list defaulting to
`["iclr2018"]`). Add `"s2orc"` (and `"iclr2024"` if it is ever run) to:
`rq1-correlates/sweep.py --heavy-datasets`, `rq3a-explicit-correlates/frontier.py --heavy-datasets`,
`rq3c-random-perturbation/randomPerturbation.py --heavy-datasets`, `rq5-fair-comparison/decomposition.py
--heavy-datasets`, `rq5-fair-comparison/sweep.py --heavy-datasets` **and** `--skip-perturbed` (every perturbed
draw on S2ORC would be an ILP the size of ICLR's, or larger). In `rq5-fair-comparison/sweep.py`,
`--reduced-datasets` (default `aamas2016 aamas2015`) should also get `aamas2021`. For `approximation.py` pass
`--skip s2orc:...` triples or just omit S2ORC (section 4).

**W4. Figures and labels** (`experiments/shared/figureStyle.py`; `rq2-benchmark/barFigure.py`).
- `figureStyle.py` keeps four tables keyed by dataset name: `DATASET_LABELS`, `DATASET_KIND` (just the word in
  parentheses in a label, e.g. "ICLR 2018 (text)"; any string works), `DATASET_COLORS` and `DATA_ORDER`
  (built from `EMPIRICAL_DATASETS`). Add labels ("Malicious bidding", "AAMAS 2021", "S2ORC", "ICLR 2024"), kinds
  (`aamas2021` "bids"; `s2orc` and `iclr2024` "text"; `maliciousBidding` "mixed"), four new colors in the empirical
  (green / teal) family (the comment block above them says how the palette was checked for color-blind separation,
  so re-check adjacent pairs), and append the new names after `iclr2018` in `DATA_ORDER`, smallest first.
- `barFigure.py` line ~215 hard-codes "(AAMAS 2015 and ICLR 2018 only)" for the timing panel. Either time the new
  datasets in `timing.py` or leave that caption as is.
- Add a test that every name in `ALL_EMPIRICAL_DATASETS` has a label, color and kind.

**W5. (Stretch, ICLR 2024 only) a sparse Step 1.** Today everything is a dense P x R matrix: `marginals.py:
_gurobiMarginals` builds `addMVar(s.shape, ...)` (7,401 x 6,221 = 46M variables, even when `topK` zeroes most of
their bounds), and `feasibleSimilarity` (`methods.py`) floors every non-conflicted pair so the loader's zeros come back
as allowed pairs. PM's own model is dense too (`feasibleSimilarity`'s docstring: "PM's dense model uses every pair"; PM-Q needs a few GB on ICLR 2018, so about 20x
that here). RAMP's own solver is sparse (it is what scaled to 20,000 papers in its paper, after sparsifying every algorithm
because even 512 GiB ran out of memory without it). So for ICLR 2024:
- Write a sparse Step 1 for FIRM (variables only on `allowedPairs(instance, topK)`; use `addVars` over the edge list
  and sparse row sums; the region, senior and capacity rows stay). Use a smaller `topK` for the LP than for the
  similarity (try 200, then 500) and report which.
- Check it against the dense model on `aamas2021` and on a random 1,000 x 1,000 subsample of `iclr2024`: same
  objective to within Gurobi's tolerance.
- FIRM Steps 2 to 4 already work per paper from sparse candidate lists; check `firm.py` for any P x R allocation
  (`np.zeros(s.shape)` at line ~167 makes a dense bool assignment, 46 MB, fine).
- If W5 is not done, a fallback is a 2,500 x 2,500 subsample of ICLR 2024 that keeps real authorship, which fits the
  dense pipeline like S2ORC. State the sampling rule in the docstring; keep `ell_p * P < rho * ell_r * R`.
- Cache the built instance (`np.savez_compressed` under `data/external/`): building it takes about 3 minutes and
  3.7 GB, almost all of it `attachMetadata`'s SVD.

**W6. Tests.** Add to `experiments/shared/tests/`: `suite("empirical", datasets=("maliciousBidding",))` yields one
instance; every CLI in W2 accepts `--datasets maliciousBidding --quick` (or at least imports); `ruleViolations`
counts an `aamas2021` declared conflict as a conflict violation (exists) and never as a 2-cycle or coauthor violation.

**W7. Optional, worth a paragraph in the paper.** `maliciousBidding` has real attack labels (31 malicious bidders
in groups, with strategies in `strategy_annotations.csv` and targets). Map groups to `Instance.rings` and
`ringPaperAuthors` so the ring metrics (colluder mass, ring hit probability) run on real attackers. Until then,
on this dataset only quality, rule violations and the observed-vs-true gap are meaningful.

## 4. Run plan

Output folders are new; nothing existing is touched. `--datasets` takes the new names (space separated).
Suggested sets: `SMALL="maliciousBidding aamas2021"`, `BIG="s2orc"`.

**Step 1, smoke (about 30 minutes total).** Every experiment with `--quick` on `maliciousBidding` only, for
example `rq4-candidate-graph/run.py --quick --data empirical --datasets maliciousBidding --out /tmp/smoke-rq4`, then
the same for rq2, rq5 (`decomposition.py`, `sweep.py --data empirical`, `failures.py --mode log`), rq1, rq3a,
rq3c. Fix wiring until all exit 0 and the reports contain a `maliciousBidding` row.

**Step 2, P0 on SMALL.**

```bash
.venv/bin/python experiments/rq4-candidate-graph/run.py --data empirical --datasets $SMALL --out experiments/rq4-candidate-graph/results/external-small
.venv/bin/python experiments/rq2-benchmark/benchmark.py --data empirical --datasets $SMALL --out experiments/rq2-benchmark/results/external-small
.venv/bin/python experiments/rq2-benchmark/benchmark.py --data empirical --datasets $SMALL --methods FIRM-PLRA FIRM-PM-Q FIRM-RAMP --out experiments/rq2-benchmark/results/external-small-firm
.venv/bin/python experiments/rq2-benchmark/drawIntervalsEmpirical.py --datasets $SMALL --draws 10000 --out experiments/rq2-benchmark/results/draws-external-small
R=experiments/rq5-fair-comparison
.venv/bin/python $R/decomposition.py --data empirical --datasets $SMALL --out $R/results/decomposition-external-small
.venv/bin/python $R/sweep.py --data empirical --datasets $SMALL --out $R/results/sweep-external-small
.venv/bin/python $R/failures.py --mode log --data empirical --datasets $SMALL --out $R/results/failures-log-external-small
```

**Step 3, P0 on S2ORC** (same commands with `--datasets s2orc` and `-external-s2orc` folder names). Run one or two
S2ORC jobs at a time: PM-Q on ICLR 2018 needs a few GB, so S2ORC (2.7x the pairs) likely needs 10 GB or more per
PM solve. Use `--threads 2` on RQ5 as before. Resume a stopped RQ5 sweep with `--resume-from` (new `--out`).

**Step 4, P1/P2 on SMALL, then S2ORC** (heavy settings from W3):

```bash
.venv/bin/python experiments/rq1-correlates/sweep.py --data empirical --datasets $SMALL --out experiments/rq1-correlates/results/external-small
.venv/bin/python experiments/rq3a-explicit-correlates/frontier.py --data empirical --datasets $SMALL --out experiments/rq3a-explicit-correlates/results/frontier-external-small
.venv/bin/python experiments/rq3a-explicit-correlates/approximation.py --data empirical --datasets $SMALL --out experiments/rq3a-explicit-correlates/results/approximation-external-small
.venv/bin/python experiments/rq3c-random-perturbation/randomPerturbation.py --data empirical --datasets $SMALL --out experiments/rq3c-random-perturbation/results/external-small
```

**Step 5, stretch.** After W5: `rq4-candidate-graph/run.py --data empirical --datasets iclr2024 --out .../external-iclr2024`
with `--runs 5` first. Report the Step-1 solve time, memory, and `topK`.

**Step 6, reports and figures.** `rq2-benchmark/report.py <old run> <new run>` merges rows (existing `all7` plus
`external-small`), same for `results/firm`; re-draw `barFigure.py`, `rq4-candidate-graph/firmFigure.py --runs ...`,
`rq5-fair-comparison/matched.py` / `figures.py` (these take folder suffixes, see their `--help`), and
`rq1-correlates/correlationFigures.py`, `rq3a-explicit-correlates/frontierFigure.py`. Update each experiment's
README "Data" section and the top-level `README.md` ("No results in `results/` use them yet" becomes a list of
which experiments used which new datasets). Commit CSVs, reports and figures; never `data/external/`.

## 5. ETA

Basis, all from committed files: RQ2 with all seven methods summed about 3.6 min on AAMAS 2015 (MILP 150 s) and 12.6 min on ICLR 2018
(PM-E 308 s, MILP 226 s, HotCRP 103 s); FIRM adds about 1.5 min and 3.8 min. RQ4 FIRM on ICLR 2018: Step 1 of 7 to
41 s, about 0.3 s per FIRM run. RQ5 decomposition: 0.10 h (AAMAS 2015) and 0.15 h (ICLR 2018). RQ3(d): about
4.5 h per ICLR setting. Size versus ICLR 2018 (911 x 2,435 = 2.2M pairs): `aamas2021` 0.16x (2.9x AAMAS 2015),
`s2orc` 2.7x, `iclr2024` 21x. LPs scale worse than linearly, so S2ORC estimates use 3x to 6x.

| job | `maliciousBidding` + `aamas2021` | `s2orc` | basis |
|---|---|---|---|
| RQ4 | 5-15 min | 0.5-1.5 h | measured scaling |
| RQ2 (7 methods + FIRM) | 10-25 min | 1-2 h | measured scaling; MILP dominates |
| RQ2 draw intervals (10,000 draws) | 10-30 min | 1-2 h | estimate |
| RQ5 decomposition | 20-40 min | 2-4 h (ILP* capped at 1 h each) | measured scaling |
| RQ5 sweep | 1-2 h | 3-6 h (perturbed skipped) | estimate |
| RQ5 failures log | 10-20 min | 0.5-1 h | estimate |
| RQ1 sweep | 0.5-1.5 h | 3-8 h | **guess**, no committed timing |
| RQ3(a) frontier + approximation | 1.5-4 h | 4-10 h (frontier only) | **guess** |
| RQ3(c) | 0.5-1.5 h | 2-5 h | **guess** |
| **P0 total (RQ4, RQ2, RQ5)** | **about 2-4 h** | **about 8-15 h** | |
| **everything except RQ3(d)** | **about 5-10 h** | **about 20-40 h** | |

Plus agent time: W0 to W4 and W6 about 3-5 h; W0 on the real files 1-2 h; W5 (sparse Step 1, with validation) about
1 day; reports, figures, README updates about 2-3 h. `iclr2024` on RQ4 after W5: **unknown**; the Step-1 LP over
about 1.5M to 9.8M edges is the only hard part (estimate 0.5-3 h and 20-40 GB), so run the pilot first.

**Calendar, if one machine runs overnight:** day 1 wiring, smoke, P0 on SMALL; day 2 P0 on S2ORC plus P1 on SMALL;
days 3-4 S2ORC P1/P2 and reports; iclr2024 adds 1-2 days. Realistic total: **3-4 days without `iclr2024`, 5-6 with
it**. The estimates above are within a factor of about 2, so run the **pilot** before committing: time each P0 experiment on
`aamas2021` alone, multiply by 5 for S2ORC, and re-plan. If S2ORC P0 looks like more than 15 h, run RQ4 and RQ2
first and RQ5 second.

## 6. Risks and things not to trust yet

- `s2orc` has not been loaded from the real files (W0). Its similarity range, bid levels, and title matching are
  unchecked. The 984 reviewer-authors figure is from the collusion paper, not re-verified.
- S2ORC's code repo (facebookresearch/secure-paper-bidding) is CC-BY-NC 4.0 and the data has no stated license.
- `iclr2024` merges different people with the same name string (no author IDs in these files) and 1,062 of its
  7,401 papers have no author in the reviewer pool, so those papers have no conflicts. ICLR 2025 has authors for
  only 79 of 10,079 papers, so it is not used.
- `maliciousBidding` is a 56-student course mock conference, not a real conference. Report it as a small
  real-attack sanity check, not as scale evidence.
- `aamas2021` has no authors, so coauthor and 2-cycle rules run on synthetic authors (as for the other bids datasets).
- Memory on Prisha's machine is unknown; check RAM before starting S2ORC.
- RAMP's paper lists AAMAS 2015 as 601 x 213; this repo and PM have 613 x 201. Cite which one you use.

## 7. Done means

- [ ] W0 to W4 and W6 merged on `main`; `pytest` passes in every experiment folder on the full license.
- [ ] P0 results committed in the new folders for `maliciousBidding`, `aamas2021`, `s2orc`; merged reports and figures updated.
- [ ] P1/P2 committed, or a line in each README saying which datasets were skipped and why.
- [ ] READMEs (each experiment's "Data" and the top-level one) list the new datasets and the runs that used them.
- [ ] `iclr2024`: either RQ4 results with the sparse Step 1 (W5), or a line saying it was not run and why.

---

# PART II: six new experiments (N1 to N6), added Jan 1, 2027

Written for the agent that has the full repo. Part I (above) wires the four new datasets into the **existing**
experiments. Part II adds **new** experiments, and every one of them must also run on the new datasets. The
reasons for each experiment come from Prof. Mitzenmacher's feedback and from what RQ5 (`experiments/rq5-fair-comparison`,
commit `e9bb20c`) found. Read `experiments/rq5-fair-comparison/FINDINGS.md` first; the new work reuses its code.

What RQ5 already did, so you do not redo it: ILP* and LP*_rules decomposition (`decomposition.py`), perturbed-ILP
baseline and FIRM's frontier over Q0 (`sweep.py`), matched realized robustness (`matched.py`), failure and redraw
rates (`failures.py`). What it did **not** do, and Part II adds:

| id | experiment | question it answers | claim it supports in the paper |
|---|---|---|---|
| N1 | worst-off-paper quality | does the average quality loss hide a few papers that get bad reviewers? | quality paragraph; fairness (his "report quality for the worst-off papers") |
| N2 | quality and failures against c | how should a chair set c, and where does FIRM's 4 to 6 point overhead come from? | FIRM overhead; the one tuning knob |
| N3 | colluding majority vs Theorem 4(d) | does a ring get a majority on a paper as rarely as the bound says, and does BvN sampling do worse? | the abstract's "independent shortlists limit collusion"; his gap 2 |
| N4 | check the feasibility lemma in its regime | is the bound on the ILP-infeasibility probability (`lem:feas`) valid, and how loose? | theory honesty: the lemma is vacuous at c = 4, so test it where it applies |
| N5 | real attackers on malicious bidding | do the robustness conclusions hold against real (not simulated) attack strategies? | limitation "our attackers are synthetic" |
| N6 | scale | does FIRM run at 5k to 20k papers, and what does it cost? | algorithm-engineering credibility (RAMP ran 20k papers) |

## II.0 Ground rules (in addition to section 0)

- **Where the code goes.** N1 to N5: new scripts in `experiments/rq5-fair-comparison/` (shared helpers in its `lib/`),
  because they reuse its `FirmDrawer`, `RuleProgram`, `DrawStats` and `evaluate`. N6: a new folder
  `experiments/rq6-scale/` (own `README.md`, `experimentPaths.py` copied from a sibling, `tests/`). Each new script
  gets a module docstring in the style of `sweep.py` (what, method, usage).
- **CLI contract.** Every script takes `--data {adversarial,benchmark,empirical}`, `--datasets` (choices
  `ALL_EMPIRICAL_DATASETS` from Part I W1, default the six original names), `--out`, `--seed`, `--quick`, `--threads`,
  and writes `config.json` through `reporting.writeConfig`. **Before W1 is merged**, use `EMPIRICAL_DATASETS` and
  add the external names to `choices` in the same commit that merges W1.
- **Regression check first.** Each script has one setting that an existing committed run also covers (listed per
  experiment). At that setting it must reproduce the committed number exactly (same stream
  `instanceRng(seed, instance.name)`, restarted per configuration the way `decomposition.py` does). If it does not, fix
  that before running anything else.
- **Uncertainty.** Synthetic suites: 95% CI over seeds (`reporting.meanCi`). Empirical datasets are one instance each,
  so report Monte Carlo CIs from draws (Clopper-Pearson for proportions, as `sampledDraws.DrawStats` does).
- **Reports.** Each script writes `report.md` (tables through `reporting.table`) and a CSV. Append to
  `rq5-fair-comparison/FINDINGS.md` as "Experiment 6" to "Experiment 10" (N1 to N5) and `rq6-scale/README.md` (N6), each with
  a "Takeaway" line and, where a result contradicts a sentence in the paper, a `> ⚠ Contradicts the paper.` block
  like Experiment 3 has. Add matching items to `PAPER_CHANGES.md` (**[must] / [should] / [could]**).
- **If a result is bad for FIRM, report it.** Do not tune until it looks good. Examples that matter: N1 showing FIRM
  hurts the worst-off papers more than PLRA does; N3 showing a measured majority probability above the bound (that is a
  bug in the theorem or the code; stop and report it).
- Never overwrite committed results; new folders only (names below).

## II.1 Dataset groups and what runs where

Groups (names as the CLIs spell them):

- `SYN` = the adversarial suite (10 seeds, 100 x 60) and the benchmark suite (text, bids, mixed x 3 seeds, 200 x 120).
- `CLASSIC` = `preflib1 preflib2 preflib3 aamas2016 aamas2015 iclr2018`.
- `SMALL` = `maliciousBidding aamas2021` (Part I); `BIG` = `s2orc`; stretch = `iclr2024` (needs W5).
- N3 also uses a new synthetic variant, `adversarial-ring6` (section N3).

| | SYN | CLASSIC | maliciousBidding | aamas2021 | s2orc | iclr2024 | why not where it is missing |
|---|---|---|---|---|---|---|---|
| N1 worst-off papers | yes | yes | yes | yes | Default, PLRA, FIRM, ILP* only | no | PM and RAMP are dense and slow on 2.4k papers |
| N2 c sweep | yes | yes | yes (c up to 8; 56 reviewers) | yes | c in {2, 4, 8}, Q0 = 0.5, 5 runs | no | full grid is too slow on S2ORC |
| N3 colluding majority | yes + `adversarial-ring6` | yes (group trials) | yes (real groups, see N5) | yes (group trials) | group trials, FIRM and PLRA only | no | rings exist only in the adversarial data; elsewhere the attack is RQ3(a)'s 3-reviewer group trial |
| N4 feasibility lemma | special synthetic instances only | no | no | no | no | no | the lemma needs c of 30 or more and no seniority or forbidden pairs, so it cannot be tested on real instances |
| N5 real attackers | no | no | yes (only place with real attack labels) | no | no | no | |
| N6 scale | synthetic ladder | `iclr2018` as a reference point | no | no | yes (first real 2.4k point) | yes, after W5 | |

Everything that can run on `SYN` and `CLASSIC` needs **no Part I wiring**. Start N1 to N4 there while W0 to W5 are
being done, then add `SMALL` and `BIG` when the names are wired.

## II.2 N1: worst-off-paper quality

**Why.** Total similarity can hide who is hurt. Conflicts, the region rule, the senior rule and the pair cap bite
hardest on papers with few good eligible reviewers. N1 shows whether FIRM's average loss is spread evenly or
concentrated on a few papers. Either answer is publishable; a reviewer will ask.

**Definitions** (put them in `lib/paperQuality.py`; unit-test on a 3 x 3 toy):
- Expected quality of paper p under method M with marginals x: `q_p = sum_r trueSimilarity[p, r] * x[p, r]`.
  Exact `x` for BvN methods (`MethodResult.x`); for FIRM and for any randomized method known by draws, `x` from
  `DrawStats.marginals()` or the mean of the assignments `runFirmMethod` returns.
- Ideal quality `I_p`: sum of the ellp largest `trueSimilarity[p, r]` over non-conflicted r (ignores capacity and
  every other rule, so it is an upper bound). Efficiency `e_p = q_p / I_p`. Drop papers with `I_p = 0` (papers with no
  bids) and report how many were dropped.
- Report per (dataset, method): mean `e_p`, 10th percentile, 5th percentile, minimum, share of papers with `e_p < 0.5`, and
  "share of the total loss carried by the worst 10% of papers" (loss = `I_p - q_p`, sorted by `e_p`).
- **Lottery risk** (randomized methods): the same 10th percentile over *realized* per-draw efficiencies pooled over
  draws and papers. It answers "how bad can one unlucky draw be for a paper", which the expectation hides.
- Paired view: for FIRM vs Default and FIRM vs ILP*, the distribution of `e_p(Default) - e_p(FIRM)` over papers.

**Methods.** Default, ILP* (`RuleProgram(instance).solve(lazy=heavy)["x"]`), HotCRP, MILP, PLRA, PM-Q, PM-E, RAMP and
FIRM-PLRA, at nominal Q in {0.5, 0.9}, with each method's **realized max pair probability printed beside it**
(the methods are not equally protected at the same nominal Q; RQ5 showed this). Reuse `methods.run*` and
`runFirmMethod(instance, "FIRM-PLRA", q, draws, rng)`. Draws: 1,000 on SYN, CLASSIC (except ICLR), SMALL; 200 on ICLR 2018
and S2ORC (the per-draw view needs fewer draws than the expectation view).

**File and command.** `experiments/rq5-fair-comparison/worstOff.py`, figure `rq5WorstOff.png` (10th-percentile
efficiency per method, one panel per dataset, mean as a dot; plus an ECDF of `e_p` for three datasets).

```bash
R=experiments/rq5-fair-comparison
.venv/bin/python $R/worstOff.py --data adversarial --out $R/results/worstoff-adversarial
.venv/bin/python $R/worstOff.py --data benchmark   --out $R/results/worstoff-benchmark
.venv/bin/python $R/worstOff.py --data empirical --datasets preflib1 preflib2 preflib3 aamas2016 aamas2015 iclr2018 --out $R/results/worstoff-classic
.venv/bin/python $R/worstOff.py --data empirical --datasets maliciousBidding aamas2021 --out $R/results/worstoff-external-small
.venv/bin/python $R/worstOff.py --data empirical --datasets s2orc --methods Default PLRA FIRM-PLRA 'ILP*' --out $R/results/worstoff-external-s2orc
```

**Checks.** (1) `sum_p q_p / sum_p I_p` must equal the method's total true quality divided by the ideal total, and
`sum_p q_p` must match `results/decomposition/decomposition.csv`'s FIRM-PLRA `trueQuality` (times the best-conflict-free
quality) within Monte Carlo error at Q0 = 0.5 on `adversarial-0`. (2) On empirical data (true = observed), Default has the largest `sum_p q_p` of all methods; if not, the
normalization or the marginals are wrong.

**Paper use.** One sentence in the quality paragraph, for example "the worst-off 10% of papers keep X% of their ideal
quality under FIRM against Y% under Default", and the figure in the appendix. Est. 2 to 4 h compute without S2ORC
(estimate: RQ2's per-dataset method costs, summed), 1 to 3 h for S2ORC.

## II.3 N2: quality and failures against c

**Why.** c is FIRM's one real knob: Step 1 caps each pair at `Q0/c`, Step 2 shortlists `c * ellp` reviewers per paper.
A bigger c gives Step 3 a larger menu and fewer redraws, but forces Step 1 to spread probability thinner, which
can lower the starting marginals' quality. The net effect is unknown. It also explains FIRM's "overhead"
(`LP*_rules(Q0) - FIRM`, 4 to 6 points at Q0 = 0.5 in RQ5).

**Procedure.** For each instance, `Q0 in {0.5, 0.9}`, `c in {2, 3, 4, 6, 8, 12}` (`ellp * c` is an integer because c is):
skip a point when `marginals.autoC(instance, c, Q0) < c` (too few eligible reviewers; write a row with
`skipped = 1` like `sweep.py` does). Objective PLRA, `rho = autoRho(instance, 0.5)`, 20 runs (5 on BIG).
Per configuration record:
- `step1Share`: the Step-1 LP's observed quality over Default's (the starting marginals' quality; isolates the
  "thinner marginals" effect);
- `share`, `trueQuality`: FIRM's final quality (as `decomposition.py`);
- `overhead = LP*_rules(Q0)_share - share` (reuse `RuleProgram(instance, relax=True, cap=Q0)`; or read it from
  `results/decomposition*/decomposition.csv` when the dataset is there);
- failures: reuse `failures.py`'s hook code (`onList`, `onGraph`): `epsHat` (raw-list failure rate), `deltaHat`
  (infeasible Step-3 ILPs / ILPs), attempts per assignment (`meanGraphs`), timeouts;
- cost: Step-1 seconds, Step-3 variables, seconds per FIRM run;
- realized max pair probability (split-sample, `DrawStats`) on SYN, CLASSIC and SMALL with 1,000 draws, to show c does not
  change how honest the cap is.

**File and command.** `experiments/rq5-fair-comparison/cSweep.py`; figure `rq5CSweep.png` (top: `share` and
`step1Share` against c with LP*_rules dotted; bottom: `deltaHat` and seconds against c, log scale).

```bash
.venv/bin/python $R/cSweep.py --data adversarial --out $R/results/csweep-adversarial
.venv/bin/python $R/cSweep.py --data benchmark   --out $R/results/csweep-benchmark
.venv/bin/python $R/cSweep.py --data empirical --datasets <CLASSIC> --out $R/results/csweep-classic
.venv/bin/python $R/cSweep.py --data empirical --datasets maliciousBidding aamas2021 --out $R/results/csweep-external-small
.venv/bin/python $R/cSweep.py --data empirical --datasets s2orc --cs 2 4 8 --Q0s 0.5 --runs 5 --out $R/results/csweep-external-s2orc
```

**Regression check.** `c = 4, Q0 = 0.5` rows must equal the committed FIRM-PLRA rows of `results/decomposition/decomposition.csv`
(same stream). **Do not predict the direction** in the write-up before you have the numbers. If quality is flat in
c beyond 4, say "c = 4 is enough"; if it rises or falls, say where the knee is.
**Paper use.** One sentence plus an appendix figure; the recommendation for chairs. Est. 3 to 8 h without S2ORC, most of it
ICLR 2018 (estimate: Step 1 is 7 to 41 s there; the runs are 0.3 s each).

## II.4 N3: colluding-majority probability against the theorem

**Why.** A ring only wins a paper if enough of its reviewers are colluders, for example 2 of 3. The paper's Theorem 4(d)
(in the SEA draft, Overleaf `main.tex`, section "Analysis of FIRM") bounds the probability that at least `k` of `m` given
colluders all review the same paper `p` by

$$\binom{m}{k}\,\frac{Q_0^{\,k}}{(1-\varepsilon_p)(1-\delta)},$$

where `eps_p` is the per-paper list-failure probability and `delta` the probability that the Step-3 ILP is infeasible
(the factor is the price of conditioning on acceptance). Each extra colluder should cost a factor of about `Q0`. BvN sampling
of the same marginals has no such decay: colluders can arrive together, so its majority probability can stay near `Q0`.
The paper's abstract claims independent shortlists limit collusion; today the evidence is only the expected number of
colluders and P(at least one), not P(majority).

**What already exists.** `drawers.evaluate` already returns `ringMajorityProb` (adversarial ring papers) and
`groupMajorityProb` (RQ3(a)'s 3-reviewer group trial: a target paper plus 3 mid-ranked reviewers who raise their score
to 1; `attackTrials.drawTrials`), where majority means `ellp // 2 + 1` of the paper's reviewers. They are measured
with only 200 attack draws per trial, too few for probabilities near 0.1. For BvN methods,
`rq3a-explicit-correlates/frontier.py` has `groupMajorityProb` from `BvnSampler` samples (committed results exist for the
classic datasets and the SYN suites).

**Procedure** (`experiments/rq5-fair-comparison/majority.py`, helper `lib/majorityBound.py`):
1. Bound function `majorityBound(m, k, q0, epsP=0.0, delta=0.0) = min(1, comb(m, k) * q0**k / ((1 - epsP) * (1 - delta)))`;
   return 0 when `m < k`. Unit-test: `majorityBound(2, 2, 0.5) == 0.25`; `majorityBound(3, 2, 0.5) == 0.75`.
2. **Ring papers** (adversarial): `m = len(colluders)` from `instance.ringPapers()` (ring size 3 gives m = 2, k = 2, so
   the bound is `Q0^2`). **Group trials** (every dataset): `m = groupSize = 3`, `k = 2`.
3. FIRM: `FirmDrawer` at `Q0 in {0.3, 0.5, 0.7, 0.9}` (the bound is informative only when it is below 1: for groups that
   means Q0 of about 0.4 or lower at m = 3, k = 2; keep the larger Q0 to show where it goes vacuous). **5,000 base draws** for
   ring papers, **2,000 attack draws per trial** for group trials (majority events are rare; use Clopper-Pearson CIs).
4. Baseline: PLRA (BvN) at the same nominal Q, computed directly with `runPlra(instance, q)` and
   `BvnSampler(y, ellr, q).sampleMany(n)` (as `frontier.py` does), with `assignmentMetrics.groupHitProbabilities`.
   Add PM-Q if time allows.
5. Two versions of the bound per row: **nominal** (`epsP = delta = 0`) and **inflated** with the measured `epsHat`, `deltaHat`
   of the same dataset from `failures.py --mode log` (`results/failures-log*/failures.csv`; if a dataset has no log, run it, it
   is cheap).
6. Row fields: instance, method, Q0, k, m, trials, measured probability (mean over trials, CI), worst trial, nominal
   bound, inflated bound, ratio measured/bound, `violation = 1` if the measured CI's lower end exceeds the bound.

**New synthetic variant so that k = 3 is tested.** Add `adversarialLargeRing(seed)` to `lib/instanceVariants.py`:
`generateAdversarial(numPapers=100, numReviewers=100, numRings=4, ringSize=6, ellp=5, ellr=8, seed=seed)` (so m = 5
colluders per ring paper, majority k = 3; check `numPapers * ellp <= numReviewers * ellr`, 500 <= 800). Name the
instances `adversarial-ring6-<seed>`, 10 seeds, and add them to `--data adversarial` only through an explicit
`--ring-variant` flag so no existing default changes.

```bash
.venv/bin/python $R/majority.py --data adversarial --out $R/results/majority-adversarial
.venv/bin/python $R/majority.py --data adversarial --ring-variant --out $R/results/majority-adversarial-ring6
.venv/bin/python $R/majority.py --data benchmark   --out $R/results/majority-benchmark
.venv/bin/python $R/majority.py --data empirical --datasets <CLASSIC> --out $R/results/majority-classic
.venv/bin/python $R/majority.py --data empirical --datasets maliciousBidding aamas2021 --out $R/results/majority-external-small
.venv/bin/python $R/majority.py --data empirical --datasets s2orc --methods FIRM PLRA --attack-draws 500 --out $R/results/majority-external-s2orc
```

**Checks / stop conditions.** (1) At Q0 = 0.5 on `adversarial-0`, the measured `ringMajorityProb` must agree (within
CI) with `results/sweep-adversarial-final/frontier.csv`. (2) If any `violation = 1` appears, **stop and report it**: it means
the theorem statement, the sampler's negative-dependence assumption or the code is wrong. Do not add slack to the bound.
**Figure:** `rq5Majority.png`: measured majority probability (log y) against Q0 for FIRM and PLRA, with the bound curve.
**Paper use.** If FIRM sits under the `Q0^k` curve and PLRA does not, that is the strongest robustness sentence in the
paper. Est. 1 to 3 h on SYN and CLASSIC (0.04 to 0.34 s per FIRM run on empirical data; 5,000 draws is 3 to 28 min per setting).

## II.5 N4: test the feasibility lemma in its regime

**Why.** The paper's `lem:feas` (appendix "Feasibility Without Seniority and Forbidden Pairs") bounds the probability
that the accepted shortlists leave the ILP with no solution. It holds only for large c and is vacuous at the paper's
operating point (c = 4, rho between 0.5 and 1.0; RQ5 measured `deltaHat <= 0.05` there). Another session checked it by simulation
but did not commit the code or write it up. N4 commits that check.

**The statement to test** (demand, capacity, conflicts and region diversity only; `c * ellp` integer; `eps >= max_p eps_p`;
analysis parameter `eta in (0, 1)` with `rho < eta (1 - eps)`; `phi(t) = 1 - t + t ln t`, `psi(t) = t - 1 - ln t`):

$$\delta \le \frac{|P|}{1-\varepsilon}\sum_{j=1}^{\ell-1}\binom{|G|}{j}\,e^{-c(\ell-j)\varphi(\eta)} \;+\; \sum_{r\in R}\exp\!\Big(-\eta c\,u_r\,\psi\!\big(\tfrac{\rho}{\eta(1-\varepsilon)}\big)\Big).$$

The proof's intermediate claims are what to measure. Let `a = eta * c` and `n_g = |L_p ∩ g|`. A paper is **spread** if
`sum_g min(n_g, a) >= a * ellp`. If every paper is spread and every reviewer appears on at most `a * u_r` lists, a feasible
assignment exists (deterministic claim); the per-paper not-spread probability and the load-violation probability are
what the two terms bound.

**Instances.** `generateBenchmark("text", numPapers=100, numReviewers=600, ellp=3, ellr=6, seed=s)` for `s` in 0..19, then
strip the unmodelled rules: `dataclasses.replace(inst, seniority=np.full(R, 3), authors=[[] for _ in range(P)],
coauthorPairs=[])` (all reviewers senior makes the senior row vacuous; no authors means no conflicts, coauthors or
2-cycles). Regions stay (|G| = 8). `rho = 0.1` (need `P * ellp / (R * ellr) = 0.083`, so it is feasible), `eta = 0.3`,
`Q0 in {0.5, 1.0}`, `c in {10, 20, 30, 40, 50, 60}` (check `c * ellp / Q0 <= eligible reviewers`: 360 of 600 at c = 60, Q0 = 0.5).

**Measure**, with `firm.drawLists` (no Step 3 needed for the first three) over 2,000 list-sets per (instance, c, Q0):
1. per-paper not-spread rate against the first term divided by `|P|` (per-paper bound);
2. load-violation rate (some reviewer with `D_r > a * u_r`) against the second term;
3. **the deterministic claim**: every list-set that is spread and load-ok must be feasible. Solve Step 3 (`solveInGraph`) on
   at least 5,000 such graphs in total (mix of small and large c) and on every not-spread or load-violating graph you meet;
   **one feasible-claimed-infeasible graph is a bug in the lemma; stop and report it**;
4. `deltaHat` (infeasible Step-3 ILPs / ILPs over 500 full FIRM runs per c) against the bound.

**File.** `experiments/rq5-fair-comparison/feasLemma.py`, `lib/feasBound.py` (the bound, unit-tested against the value the
paper states: about 0.03 at c = 40 and below 1e-4 at c = 60 for `|P| = 900`, `rho = 0.1`, `eta = 0.3` and the parameters of
the paper's parameter table, which are in the Overleaf draft, not in this repo; if you cannot get them, unit-test the bound
against values you compute by hand and say so in the report).
Output `results/feas-lemma/`. **Paper use.** One appendix sentence: "simulation confirms the bound and shows it is
loose by a factor of X at c = 40". Est. under 1 h. SYN only; it does not apply to real instances.

## II.6 N5: real attackers on the malicious-bidding data

**Why.** Every robustness result so far uses simulated attackers who only raise their score to 1. The malicious-bidding
mock conference (28 papers x 56 reviewers, Jecmen et al. WWW 2023) has real adversarial bids with labelled strategies and
targets. It is small; report it as a sanity check on the robustness ranking, not as scale evidence. **Needs Part I W7**
(mapping groups to `Instance.rings` / `ringPaperAuthors`); do W7 first and check its `strategy_annotations.csv` and group
files by opening them (do not guess the format; `externalDatasets.py`'s reader already parses the bids).

**Design.** The instance has two similarity versions: observed = malicious-phase bids for the 31 malicious bidders (honest
elsewhere), true = honest-phase bids. For each method M and each attack group g (members `S_g`, target paper `t_g`; 8 groups
of size 4, 2 of size 3, 6 of size 2, plus 6 solo reviewers with a target; strategies Basic 11, Negative-in-area 9, Cycle 4,
Overlap 3, Popularity 2, unclear 2 reviewers):
- run M on the **observed** similarity and on the **honest** similarity (true);
- `hit(M, obs) = P(at least one member of S_g reviews t_g)`, `majority(M, obs)`, expected members, and the same on honest;
- **attack gain** = `hit(obs) - hit(honest)` (also for majority and expected members);
- quality on the true similarity, relative to the best conflict-free assignment.
Deterministic methods give 0/1; randomized ones use 5,000 draws (FIRM, perturbed ILP*) or exact marginals (PLRA, PM-Q, PM-E).
Methods: Default, MILP, HotCRP, PLRA, PM-Q, PM-E, RAMP, FIRM-PLRA (Q in {0.5, 0.9}), perturbed ILP* (sigma in {0.1, 0.5}).
Aggregate by strategy type and overall, with a bootstrap CI over groups (about 22 groups, so the CIs will be wide; say so).

**File and command.** `experiments/rq5-fair-comparison/realAttackers.py`, output `results/real-attackers/`; figure
`rq5RealAttackers.png` (gain by method, one marker per strategy type).

```bash
.venv/bin/python $R/realAttackers.py --out $R/results/real-attackers
```

**Checks.** The honest-phase run has no attack, so with `S_g`'s honest bids the hit probability must equal the method's
ordinary assignment probability. Deterministic Default should give a positive gain for at least some groups; if it gives none, check the group-to-target
mapping before believing the result.
**Paper use.** A paragraph in Discussion or the appendix: "on real attack strategies the ranking is ..." If it matches the
synthetic ranking, say so; if not, say which strategies break which method.

## II.7 N6: scale

**Why.** SEA is an algorithm-engineering venue. RAMP ran 20,000 papers (after sparsifying every algorithm to the top 1,000
per paper and reviewer, because even 512 GiB ran out of memory otherwise; its published times at that size were Default 585 s,
RAMP 1,096 s, PM 1,765 s, MILP 17,258 s on 16 vCPU / 128 GiB). Nothing in this repo has run past ICLR 2018 (911 x 2,435).
FIRM's per-paper Step-3 ILPs are tiny (about 11k variables, 0.3 s on ICLR 2018), so only Step 1 limits scale.
Run this **after W5** (sparse Step 1); without it the dense model has `P * R` variables.

**Scaled synthetic generator** (`experiments/rq6-scale/scaledInstances.py`). `generateBenchmark` is unusable at scale
(dense text similarity; `attachMetadata` does an SVD of the whole matrix). Write `generateScaled(numPapers, numReviewers,
topK, seed)`: topic mixtures as in `_latentTopics`; similarity = topic cosine computed in blocks, **keep only the top-K
per paper and per reviewer** (K = 200, 500, 1000; zeros elsewhere, stored sparse where the Step-1 code allows); regions from
each reviewer's main topic (as `generateAdversarial`); seniority uniform on 0..3; authors and coauthor pairs as RAMP's
Appendix A describes (Poisson coauthors, a fraction of papers authored) or as `_drawAuthorsAndCoauthors` does, stating which.
`ellp = 3`, `ellr = 6`, rho from `autoRho`. Memory: a dense float64 20,000 x 22,000 matrix is 3.5 GB and `Instance` keeps
`similarity`, `trueSimilarity` and several bool masks, so check RAM first; use float32 if tests pass; if the ladder's top rung
does not fit, stop at the largest that does and say so.

**Ladder.** (papers x reviewers) = 1k x 1k, 2k x 2k, 5k x 5k, 10k x 10k, 20k x 22k, 3 seeds each (1 seed at the top rung);
plus the real points `iclr2018` (0.9k x 2.4k), `s2orc` (2.4k x 2.5k) and, after W5, `iclr2024` (7.4k x 6.2k).
At 1k and 2k run both the dense and the sparse Step 1 and check they agree (objective within Gurobi tolerance); that is
also W5's validation.

**Methods per rung.** FIRM-PLRA at Q0 = 0.5, c = 4 on every rung. Default (a sparse assignment LP with cap 1 and only
demand and capacity rows, the same edge set) gives the quality denominator. PLRA (sparse LP + BvN) up to the largest size the
repo's BvN sampler handles; the dense baselines (PM-Q, RAMP, MILP, HotCRP) only up to 2k x 2k. **Do not** put our
numbers next to RAMP's published times as if they were a head-to-head comparison: different hardware, different code.

**Record per rung:** Step-1 seconds and status, edges, peak RSS (`resource.getrusage(RUSAGE_SELF).ru_maxrss`), Step-2
seconds (list drawing), Step-3 seconds per graph and variables, redraws per assignment, `epsHat`, `deltaHat`, timeouts, FIRM share
of Default, realized cap check on a 1,000 x 1,000 subsample (1,000 draws), machine (CPU, RAM, Gurobi version, threads).

```bash
mkdir -p experiments/rq6-scale/results
.venv/bin/python experiments/rq6-scale/ladder.py --sizes 1000 2000 5000 10000 20000 --topK 500 --seeds 3 --out experiments/rq6-scale/results/ladder
.venv/bin/python experiments/rq6-scale/ladder.py --real s2orc iclr2018 --out experiments/rq6-scale/results/real-points
```

**Figure:** `rq6Scale.png`: seconds per FIRM assignment and Step-1 seconds against papers (log-log), with peak memory on a
second axis. **Stop and ask** if Step 1 exceeds 4 h at 10k x 10k or the run is killed for memory; report where it broke
instead of tuning to hide it. Est. 1 to 2 days including W5 (sparse Step 1) and the generator; the compute on the top rung is
unknown until the pilot (time 5k first, then extrapolate).

## II.8 Run order and ETA

Estimates within about a factor of 2; calibrate each with the smallest dataset first.

| order | job | datasets | est. compute | needs |
|---|---|---|---|---|
| 1 | N4 feasibility lemma | special synthetic | under 1 h | nothing |
| 2 | N3 colluding majority | SYN, ring6, CLASSIC | 1 to 3 h | nothing |
| 3 | N1 worst-off papers | SYN, CLASSIC | 2 to 4 h | nothing |
| 4 | N2 c sweep | SYN, CLASSIC | 3 to 8 h | nothing |
| 5 | N5 real attackers | maliciousBidding | under 1 h | W0 (data), W7 |
| 6 | N1, N2, N3 on SMALL | maliciousBidding, aamas2021 | 2 to 5 h | W1 to W4 |
| 7 | N1, N2, N3 on S2ORC | s2orc | 5 to 12 h (estimate) | W0 to W4 |
| 8 | N6 scale | ladder, real points | 1 to 2 days incl. coding | W5 |

Suggested first day: orders 1 to 4 start on the CLASSIC and SYN data while W0 to W4 are written. Run heavy jobs one or two at
a time (S2ORC on PM-Q needs 10 GB or more).

## II.9 Done means (Part II)

- [ ] N1 to N5 scripts, tests and `README` rows merged on `main`; `pytest experiments/rq5-fair-comparison -q` passes.
- [ ] Each experiment's regression check reproduces the committed number it is tied to.
- [ ] Results committed in new folders for SYN, CLASSIC, `maliciousBidding`, `aamas2021`; `s2orc` where listed in II.1.
- [ ] `FINDINGS.md` has Experiments 6 to 10 with a Takeaway each; `PAPER_CHANGES.md` has the matching items; any contradiction
      with the paper is flagged with `> ⚠ Contradicts the paper.`
- [ ] N6: `rq6-scale/README.md` with the ladder results, the hardware, and where it stopped if it stopped.
- [ ] Figures `rq5WorstOff.png`, `rq5CSweep.png`, `rq5Majority.png`, `rq5RealAttackers.png`, `rq6Scale.png` committed.
- [ ] A line in each README for any dataset that was skipped and why.

## II.10 To-dos that are not experiments (leave for the paper session)

- **Novelty framing** (Related Work): what FIRM does beyond Jecmen et al. 2020 on joint-probability constraints and beyond
  RAMP's attribute-aware sampling; a short literature paragraph on dependent rounding, contention resolution and random
  sparsification (cite Gandhi et al. JACM 2006 next to Srinivasan 2001).
- Reword the claim "FIRM keeps more quality than PM-Q on 8 of 10 datasets" (true only at equal nominal cap; at matched realized
  robustness FIRM wins on 3 of 10; see `FINDINGS.md` Experiment 3).
- Say in the text that the feasibility bound is vacuous at the paper's operating point and cite the measured rates.
- Frame PLRA's matched-robustness advantage as the price of the rules (ILP* puts the rules alone at 3 to 10%).
