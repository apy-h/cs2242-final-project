# TODO: wire the four new datasets into the experiments and rerun

For Prisha's agents. Written Dec 31, 2026; the SEA submission is in early February, so the order below matters.
Everything here was checked against the code at commit `825f9aa`. Numbers marked **measured** come from files
committed under `experiments/*/results/`; numbers marked **estimate** are scaled from those and should be
re-calibrated with the pilot in section 5.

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
