# Archive

Retired code that is not part of the algorithm comparison. It was replaced by the authors' implementations
in `../RAMP/`.

- `ramp-reimplementation/`: our own re-implementation of RAMP from the paper (vectorized Gurobi model,
  Python BVN sampler, tests). Its README records the interpretation choices we made.
- `default-taylor/`: a standalone implementation of Taylor (2008), *On the Optimal Assignment of Conference
  Papers to Reviewers* (scipy/HiGHS, no Gurobi).

Both still run from inside their own folder: `../../.venv/bin/python -m pytest -q`.
