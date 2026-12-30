"""
FIRM's rules over every non-conflicted pair, without shortlists: the reference programs of RQ5.

- ILP* (relax=False): Step 3's ILP over all allowed pairs (firm.solveInGraph's constraints, no list
  restriction): demand ellp, capacity ellr, <= 1 reviewer per region per paper, >= 1 senior per paper, and
  no forbidden pair (two coauthors on one paper, or a 2-cycle). The deterministic rule-following optimum.
- LP*_rules(Q0) (relax=True, cap=Q0): the same rows on x in [0, Q0]. The marginals of any distribution over
  rule-following assignments with every pair probability <= Q0 satisfy them (a forbidden pair is never both
  assigned, so x_e + x_e' = Pr[e or e'] <= 1), so its value upper-bounds the expected objective of every such
  distribution. It is an upper bound, not an achievable optimum. With Q0 <= 1/2 the forbidden-pair rows
  can never bind (x_e + x_e' <= 2 Q0 <= 1).
- Perturbed ILP*: the ILP with a noisy objective, re-solved per draw on the same model (solve(similarity)).

There are too many forbidden pairs to write out on the large datasets (ICLR 2018: up to ~9.8M 2-cycle and
~5.4M coauthor rows), so they are generated lazily: solve without them, add the rows the solution violates,
repeat. Rows added for one objective stay valid for every other, so a perturbed model accumulates them
across draws. Every round's Gurobi bound is a valid upper bound on the full program (it has a subset of
its rows), so the reported bound is the smallest of them.

For the largest instance (ICLR 2018), restarting branch-and-bound every round is too slow, so solve(lazy=True)
instead adds the violated rows inside one search, from Gurobi's MIPSOL callback (LazyConstraints = 1):
every incumbent then obeys every rule, and the bound is Gurobi's. A MIP start (e.g. a FIRM output, which is
always feasible for ILP*) guarantees an incumbent from the start.
"""

import time

import gurobipy as gp
import numpy as np
from scipy import sparse

from assignmentMetrics import coauthorPairArray, isSenior
from methods import feasibleSimilarity

TOL = 1e-6


class RuleProgram:
    """One Gurobi model of FIRM's rules over the instance's allowed pairs; solve() for any objective."""

    def __init__(self, instance, relax=False, cap=1.0, threads=None):
        self.instance, self.relax, self.cap = instance, relax, cap
        allowed = ~instance.conflicts()
        self.rows, self.cols = np.nonzero(allowed)
        numPairs = len(self.rows)
        self.index = np.full(allowed.shape, -1, dtype=np.int64)
        self.index[self.rows, self.cols] = np.arange(numPairs)
        model = gp.Model()
        model.Params.OutputFlag = 0
        if threads is not None:  # otherwise the default environment's (scripts' --threads)
            model.Params.Threads = threads
        self.model = model
        self.x = model.addMVar(numPairs, lb=0.0, ub=cap if relax else 1.0,
                               vtype=gp.GRB.CONTINUOUS if relax else gp.GRB.BINARY)
        ones = np.ones(numPairs)
        numPapers, numReviewers = allowed.shape

        def incidence(rowIds, numRows, keep=None):
            matrix = sparse.csr_matrix((ones, (rowIds, np.arange(numPairs))), shape=(numRows, numPairs))
            return matrix if keep is None else matrix[keep]

        model.addMConstr(incidence(self.rows, numPapers), self.x, "=", np.full(numPapers, instance.ellp))
        model.addMConstr(incidence(self.cols, numReviewers), self.x, "<", np.full(numReviewers, instance.ellr))
        regionRow = self.rows * instance.numRegions + instance.region[self.cols]
        counts = np.bincount(regionRow, minlength=numPapers * instance.numRegions)
        keep = np.flatnonzero(counts > 1)  # a region with one eligible reviewer cannot be overrepresented
        if len(keep):
            model.addMConstr(incidence(regionRow, numPapers * instance.numRegions, keep), self.x, "<",
                             np.ones(len(keep)))
        senior = isSenior(instance.seniority)[self.cols]
        seniorMatrix = sparse.csr_matrix((ones[senior], (self.rows[senior], np.flatnonzero(senior))),
                                         shape=(numPapers, numPairs))
        model.addMConstr(seniorMatrix, self.x, ">", np.ones(numPapers))
        model.ModelSense = gp.GRB.MAXIMIZE
        model.update()
        self.vars = self.x.tolist()
        self.coauthorPairs = coauthorPairArray(instance.coauthorPairs)
        self.authors = [list(a) for a in instance.authors]
        self.authoredBy = instance.authoredBy()
        self.forbiddenRows = set()

    def fixedRows(self):
        """Rows written up front (demand, capacity, region, seniority)."""
        return self.model.NumConstrs - len(self.forbiddenRows)

    def violatedPairs(self, values):
        """Forbidden pairs (e, e') with values[e] + values[e'] > 1, as index pairs into self.vars."""
        X = np.zeros(self.index.shape)
        X[self.rows, self.cols] = values
        found = set()
        if len(self.coauthorPairs):
            a, b = self.coauthorPairs[:, 0], self.coauthorPairs[:, 1]
            papers, which = np.nonzero(X[:, a] + X[:, b] > 1 + TOL)
            for p, j in zip(papers, which):
                found.add(frozenset((int(self.index[p, a[j]]), int(self.index[p, b[j]]))))
        # 2-cycle: r1 reviews p2 (written by r2) and r2 reviews p1 (written by r1); one side must be > 1/2.
        for p2, r1 in zip(*np.nonzero(X > 0.5 + TOL)):
            for p1 in self.authoredBy[r1]:
                if p1 == p2:
                    continue
                for r2 in self.authors[p2]:
                    if r2 != r1 and X[p2, r1] + X[p1, r2] > 1 + TOL:
                        found.add(frozenset((int(self.index[p2, r1]), int(self.index[p1, r2]))))
        return found - self.forbiddenRows

    def solve(self, similarity=None, timeLimit=3600, maxRounds=200, lazy=False, start=None):
        """
        Maximize sum similarity * x (default: the observed similarity, floored on allowed pairs as everywhere,
        methods.feasibleSimilarity) under every rule. Returns a dict:
        x (P x R; 0/1 for the ILP, None if no rule-following solution was found), objective, bound (the
        smallest round bound), gap, status, rounds, rowsAdded, forbiddenRows, fixedRows, seconds, complete
        (every forbidden pair holds and the last round was solved to optimality).
        """
        s = feasibleSimilarity(self.instance) if similarity is None else similarity
        self.x.Obj = s[self.rows, self.cols]
        if start is not None:  # a (P x R) 0/1 MIP start
            self.x.Start = np.asarray(start, dtype=float)[self.rows, self.cols]
        if lazy:
            if self.relax:
                raise ValueError("lazy constraints are for the ILP")
            return self._solveLazy(s, timeLimit)
        start, bound, rowsAdded, rounds = time.time(), np.inf, 0, 0
        status, values = None, None
        while rounds < maxRounds:
            rounds += 1
            remaining = timeLimit - (time.time() - start)
            if remaining <= 0:
                break
            self.model.Params.TimeLimit = remaining
            self.model.optimize()
            status = self.model.Status
            if status in (gp.GRB.INFEASIBLE, gp.GRB.INF_OR_UNBD):
                values = None
                break
            bound = min(bound, self.model.ObjVal if self.relax else self.model.ObjBound)
            if self.model.SolCount == 0:
                values = None
                break
            values = self.x.X
            violated = self.violatedPairs(values)
            if not violated:
                break
            for i, j in violated:
                self.model.addConstr(self.vars[i] + self.vars[j] <= 1)
            self.forbiddenRows |= violated
            rowsAdded += len(violated)
            values = None  # this round's solution breaks a rule
        complete = values is not None and status == gp.GRB.OPTIMAL
        out = {"x": None, "objective": np.nan, "bound": float(bound), "gap": np.nan, "status": status,
               "rounds": rounds, "rowsAdded": rowsAdded, "forbiddenRows": len(self.forbiddenRows),
               "fixedRows": self.fixedRows(), "seconds": time.time() - start, "complete": complete}
        if values is not None:
            x = np.zeros(self.index.shape)
            x[self.rows, self.cols] = values if self.relax else np.round(values)
            objective = float((s * x).sum())
            out.update(x=x if self.relax else x.astype(bool), objective=objective,
                       gap=float((bound - objective) / max(abs(objective), 1e-12)))
        return out

    def _solveLazy(self, s, timeLimit):
        """One branch-and-bound; forbidden-pair rows added from the MIPSOL callback as incumbents violate them."""
        added = set()

        def callback(model, where):
            if where == gp.GRB.Callback.MIPSOL:
                values = np.array(model.cbGetSolution(self.vars))
                for i, j in self.violatedPairs(values) - added:
                    model.cbLazy(self.vars[i] + self.vars[j] <= 1)
                    added.add(frozenset((i, j)))

        model = self.model
        model.Params.LazyConstraints = 1
        model.Params.TimeLimit = timeLimit
        begin = time.time()
        model.optimize(callback)
        model.Params.LazyConstraints = 0
        out = {"x": None, "objective": np.nan, "bound": float(model.ObjBound) if model.SolCount else np.nan,
               "gap": np.nan, "status": model.Status, "rounds": 1, "rowsAdded": len(added),
               "fixedRows": self.fixedRows(), "seconds": time.time() - begin,
               "complete": model.Status == gp.GRB.OPTIMAL}
        if model.SolCount:
            x = np.zeros(self.index.shape)
            x[self.rows, self.cols] = np.round(self.x.X)
            objective = float((s * x).sum())
            out.update(x=x.astype(bool), objective=objective, gap=float(model.MIPGap))
        for i, j in added - self.forbiddenRows:  # keep the rows for later solves on this model
            model.addConstr(self.vars[i] + self.vars[j] <= 1)
        self.forbiddenRows |= added
        out["forbiddenRows"] = len(self.forbiddenRows)
        return out
