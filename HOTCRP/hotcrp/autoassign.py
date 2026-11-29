"""
Python port of HotCRP's default review autoassigner ("review" autoassigner, method=mincost).

Source: github.com/kohler/hotcrp @ 14b019d (MIT-style license, (c) Eddie Kohler):
src/autoassigner.php and src/autoassigners/aa_review.php. HotCRP solves a min-cost max-flow
problem in PHP (lib/mincostmaxflow.php). Here each round's flow network is built the same way and
solved as a linear program: the node-edge incidence matrix of a network is totally unimodular, so
every vertex is integral. HiGHS interior point + crossover returns a vertex (much faster than dual
simplex on the max-flow stage).

Scope: a fresh run (no existing reviews) of `php batch/autoassign.php review count=K`, with optional
max_load, review_gadget=expertise, preference_fuzz, and --disjoint (avoid co-assignment) pairs.
"""

import math
from dataclasses import dataclass, field

import numpy as np
import scipy.sparse as sp
from scipy.optimize import linprog

# Autoassigner::$eass states (autoassigner.php). Order matters: 0 < avoid < no < new.
EFREE, EAVOID, ENOASSIGN, ENEWASSIGN = 0, 1, 2, 5


@dataclass
class HotcrpCosts:
    """Autoassigner cost defaults (autoassigner.php, `*_cost` fields)."""
    assignmentCost: int = 100
    preferenceCost: int = 60
    expertiseXCost: int = -200
    expertiseYCost: int = -140


@dataclass
class HotcrpAssignment:
    """The result of autoassign: the assignment plus the per-round diagnostics HotCRP keeps."""
    B: np.ndarray                 # (P x R) 0/1 assignment
    prefIndex: np.ndarray         # (P x R) rank group of each paper in each reviewer's preferences
    prefIndexBound: np.ndarray    # (R,) number of rank groups per reviewer
    unhappiness: np.ndarray       # (R,) sum of prefIndex over each reviewer's assignments
    rounds: int                   # MCMF rounds run (assign_mcmf loop)
    reviewsPerPaper: np.ndarray   # (P,) reviews assigned to each paper
    loadPerReviewer: np.ndarray   # (R,) papers assigned to each reviewer
    count: int                    # reviews requested per paper (`count=`)
    roundCosts: list = field(default_factory=list)

    @property
    def incompletePapers(self):
        return np.flatnonzero(self.reviewsPerPaper < self.count)


def preferenceIndex(preference, topicScore, preferenceFuzz=0, rng=None):
    """
    compute_pref_index_direct / _fuzz: per reviewer, rank papers by
    cpref = max(pref, -1000), or topicScore / 100 when pref == 0. Equal cpref share a group index;
    with preferenceFuzz > 1, ties are ordered by a per-reviewer permutation and a new group starts
    only after at least preferenceFuzz papers.
    """
    cpref = np.maximum(preference, -1000.0)
    cpref = np.where(cpref == 0, topicScore / 100.0, cpref)
    numPapers, numReviewers = cpref.shape
    rng = rng or np.random.default_rng(0)
    prefIndex = np.zeros((numPapers, numReviewers), dtype=np.int64)
    bound = np.zeros(numReviewers, dtype=np.int64)
    for r in range(numReviewers):
        col = cpref[:, r]
        if preferenceFuzz > 1:
            # HotCRP uses StableIDPermutation (a per-user hash); a seeded permutation stands in.
            perm = rng.permutation(numPapers)
            order = np.lexsort((perm, -col))
        else:
            order = np.argsort(-col, kind="stable")
        group, inGroup, last = -1, 0, None
        for p in order:
            newGroup = last is None or (col[p] != last and (preferenceFuzz <= 1 or inGroup >= preferenceFuzz))
            if newGroup:
                group += 1
                inGroup = 0
            prefIndex[p, r] = group
            inGroup += 1
            last = col[p]
        bound[r] = group + 1
    return prefIndex, bound


class _Network:
    """Directed graph with unit-cost edges, mirroring MinCostMaxFlow::add_node/add_edge."""

    def __init__(self):
        self.nodeIndex = {".source": 0, ".sink": 1}
        self.tail, self.head, self.cap, self.cost, self.tag = [], [], [], [], []

    def node(self, name):
        return self.nodeIndex.setdefault(name, len(self.nodeIndex))

    def addEdge(self, src, dst, cap, cost, tag=None):
        if cap <= 0:
            return
        self.tail.append(self.node(src))
        self.head.append(self.node(dst))
        self.cap.append(cap)
        self.cost.append(cost)
        self.tag.append(tag)

    def minCostMaxFlow(self, rng=None):
        """Max flow, then min cost among max flows (MinCostMaxFlow::run), as two LPs."""
        numEdges, numNodes = len(self.tail), len(self.nodeIndex)
        if numEdges == 0:
            return np.zeros(0), 0.0
        cols = np.arange(numEdges)
        incidence = (sp.csr_matrix((np.ones(numEdges), (self.head, cols)), shape=(numNodes, numEdges))
                     - sp.csr_matrix((np.ones(numEdges), (self.tail, cols)), shape=(numNodes, numEdges)))
        conserve = incidence[2:]  # every node except source and sink
        bounds = list(zip([0] * numEdges, self.cap))
        fromSource = (np.asarray(self.tail) == 0).astype(float)

        res = linprog(-fromSource, A_eq=conserve, b_eq=np.zeros(numNodes - 2), bounds=bounds,
                      method="highs-ipm")
        if res.status != 0:
            raise RuntimeError(f"max-flow LP failed: {res.message}")
        maxFlow = round(-res.fun)

        cost = np.asarray(self.cost, dtype=float)
        if rng is not None:
            # MinCostMaxFlow::shuffle breaks ties between equal-cost optima at random. Integer costs
            # plus a perturbation summing to < 1/2 pick a random optimum without changing the optimal cost.
            cost = cost + 0.5 / max(sum(self.cap), 1) * rng.random(numEdges)
        aEq = sp.vstack([conserve, sp.csr_matrix(fromSource)])
        res = linprog(cost, A_eq=aEq, b_eq=np.append(np.zeros(numNodes - 2), maxFlow), bounds=bounds,
                      method="highs-ipm")
        if res.status != 0:
            raise RuntimeError(f"min-cost LP failed: {res.message}")
        flow = np.rint(res.x)
        if not np.allclose(res.x, flow, atol=1e-6):
            raise RuntimeError("min-cost flow LP returned a fractional vertex")
        return flow, float(np.dot(self.cost, flow))


def autoassign(preference, count, topicScore=None, expertise=None, conflicts=None, maxLoad=None,
               avoidPairs=(), costs=None, preferenceFuzz=0, expertiseGadget=False, seed=None):
    """
    preference:      (P x R) reviewer preferences (HotCRP scale -100..100; 0 = none). Only each
                     reviewer's rank order matters.
    count:           reviews to assign per paper (`count=` parameter).
    topicScore:      (P x R) topic interest scores, used where preference == 0.
    expertise:       (P x R) floats, NaN = none, >0 = X, 0 = Y, <0 = Z (only with expertiseGadget).
    conflicts:       (P x R) bool matrix, or an (n, 2) int array of (p, r) pairs; never assigned.
    maxLoad:         scalar or length-R cap on papers per reviewer (`max_load=`).
    avoidPairs:      (r1, r2) reviewers who must not share a paper (`--disjoint`).
    preferenceFuzz:  `preference_fuzz=` (0 = off).
    seed:            None for deterministic tie-breaking; an int to randomize ties as HotCRP does.
    """
    preference = np.asarray(preference, dtype=float)
    numPapers, numReviewers = preference.shape
    topicScore = np.zeros_like(preference) if topicScore is None else np.asarray(topicScore, dtype=float)
    costs = costs or HotcrpCosts()
    if expertiseGadget:
        if expertise is None:
            raise ValueError("expertiseGadget=True needs an expertise matrix")
        expertise = np.asarray(expertise, dtype=float)
    rng = None if seed is None else np.random.default_rng(seed)

    eass = np.zeros((numPapers, numReviewers), dtype=np.int64)
    if conflicts is not None:
        conflicts = np.asarray(conflicts)
        if conflicts.dtype == bool:
            eass[conflicts] = ENOASSIGN
        elif conflicts.size:
            pairs = conflicts.reshape(-1, 2)
            eass[pairs[:, 0], pairs[:, 1]] = ENOASSIGN
    revMaxLoad = np.full(numReviewers, np.iinfo(np.int64).max) if maxLoad is None \
        else np.broadcast_to(np.asarray(maxLoad, dtype=np.int64), (numReviewers,)).copy()

    avoid = [set() for _ in range(numReviewers)]  # avoid_coassignment: stored in both directions
    for a, b in avoidPairs:
        if a != b:
            avoid[a].add(b)
            avoid[b].add(a)

    prefIndex, prefBound = preferenceIndex(preference, topicScore, preferenceFuzz, rng)
    prefCost = (prefIndex * costs.preferenceCost) // prefBound  # (int) truncation; all terms >= 0

    load = np.zeros(numReviewers, dtype=np.int64)       # fresh run: load == balance == nassigned
    paperAssigned = np.zeros(numPapers, dtype=np.int64)
    desired = numPapers * count                          # desired_assignment_count (ac->ndesired = -1)

    def assign1(p, r):
        eass[p, r] = ENEWASSIGN
        load[r] += 1
        paperAssigned[p] += 1
        for r2 in avoid[r]:
            eass[p, r2] = max(eass[p, r2], EAVOID)

    rounds, roundCosts = 0, []
    while True:
        net = _Network()
        # Paper nodes (ap->balance is false for "review"): p -> sink, capacity = remaining demand.
        nass = 0
        for p in range(numPapers):
            net.node(f"p{p}")
            remaining = max(count - paperAssigned[p], 0)
            net.addEdge(f"p{p}", ".sink", remaining, 0)
            if expertiseGadget:
                net.addEdge(f"p{p}x", f"p{p}xy", 1, costs.expertiseXCost)
                net.addEdge(f"p{p}x", f"p{p}y", count, 0)
                net.addEdge(f"p{p}y", f"p{p}xy", 2, costs.expertiseYCost)
                net.addEdge(f"p{p}y", f"p{p}", count, 0)
                net.addEdge(f"p{p}xy", f"p{p}", 2, 0)
            nass += remaining

        # Reviewer nodes: unit source edges with increasing cost (load balancing), capped at
        # min(max_load, load + maxload) where maxload = max load + ceil(nass / #reviewers).
        perReviewer = math.ceil(nass / numReviewers)
        roundMax = int(load.max()) + perReviewer
        for r in range(numReviewers):
            for i in range(load[r], min(revMaxLoad[r], load[r] + roundMax)):
                net.addEdge(".source", f"u{r}", 1, costs.assignmentCost * i)

        # Reviewer -> paper edges, skipping conflicts / avoided / already assigned / full papers.
        for p in range(numPapers):
            for r in range(numReviewers):
                if eass[p, r] != EFREE or paperAssigned[p] >= count:
                    continue
                dst = f"p{p}"
                if expertiseGadget and not np.isnan(expertise[p, r]):
                    dst = f"p{p}x" if expertise[p, r] > 0 else f"p{p}y" if expertise[p, r] == 0 else dst
                net.addEdge(f"u{r}", dst, 1, int(prefCost[p, r]), tag=(p, r))

        flow, cost = net.minCostMaxFlow(rng)
        rounds += 1
        roundCosts.append(cost)

        # mcmf_apply: make assignments that don't conflict with an avoid partner chosen this round;
        # then make the conflicting ones in order of path cost while still valid.
        chosen = [(tag, net.cost[e]) for e, tag in enumerate(net.tag) if tag is not None and flow[e] > 0.5]
        chosenSet = {tag for tag, _ in chosen}
        changed, deferred = False, []
        for (p, r), edgeCost in chosen:
            if eass[p, r] != EFREE:
                continue
            if any((p, r2) in chosenSet for r2 in avoid[r]):
                deferred.append((edgeCost, p, r))
            else:
                assign1(p, r)
                changed = True
        for _, p, r in sorted(deferred, key=lambda t: t[0]):
            if eass[p, r] == EFREE:
                assign1(p, r)
                changed = True

        if not changed or paperAssigned.sum() >= desired:
            break

    B = (eass == ENEWASSIGN).astype(np.int8)
    return HotcrpAssignment(B, prefIndex, prefBound, (prefIndex * B).sum(axis=0), rounds,
                            B.sum(axis=1), B.sum(axis=0), count, roundCosts)
