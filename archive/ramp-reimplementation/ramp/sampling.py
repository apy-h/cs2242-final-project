"""
Section 3.3 / Appendix F: marginal-preserving dependent rounding (BVN-style, Jecmen et al. 2020)
with the attribute-aware chain search (Algorithm 2).

Node ids: papers are 0..P-1, reviewers are P..P+R-1.
"""

import random

import numpy as np


class _Rounder:
    def __init__(self, instance, support, x, attributeAware, seed, eps):
        self.numPapers = support.numPapers
        self.edgeRev = support.edgeRev
        self.vals = [float(v) for v in x]
        self.eps = eps
        self.rng = random.Random(seed)
        self.attributeAware = attributeAware
        self.regions = instance.regions
        self.neigh = instance.coauthorSets() if attributeAware else None
        self.revCap = instance.reviewerCap

        numNodes = support.numPapers + support.numReviewers
        self.adj = [dict() for _ in range(numNodes)]  # node -> {neighbour: edge}, fractional edges only
        self.revLoad = np.zeros(support.numReviewers)
        for e, (p, r) in enumerate(zip(support.edgePaper, support.edgeRev)):
            v = self.vals[e]
            if v <= eps:
                v = 0.0
            elif v >= 1 - eps:
                v = 1.0
            else:
                rNode = self.numPapers + int(r)
                self.adj[p][rNode] = e
                self.adj[rNode][int(p)] = e
            self.vals[e] = v
            self.revLoad[r] += v

        self.active = {n for n in range(numNodes) if self.adj[n]}
        self.leaves = {n for n in self.active if len(self.adj[n]) == 1}

    def _touch(self, node):
        """Refresh active / leaf bookkeeping after node's degree changed."""
        deg = len(self.adj[node])
        (self.active.add if deg else self.active.discard)(node)
        (self.leaves.add if deg == 1 else self.leaves.discard)(node)

    def _pickNext(self, u, prev, candidates):
        """Algorithm 2 lines 15-25: at a paper, prefer coauthors of prev, then same region."""
        self.rng.shuffle(candidates)  # "arbitrary" choice = uniformly random tie-breaking
        if not (self.attributeAware and u < self.numPapers and prev is not None):
            return candidates[0]
        rPrev = prev - self.numPapers
        sameRegion = None
        for v in candidates:
            r = v - self.numPapers
            if r in self.neigh[rPrev]:
                return v
            if sameRegion is None and self.regions is not None and self.regions[r] == self.regions[rPrev]:
                sameRegion = v
        return sameRegion if sameRegion is not None else candidates[0]

    def _findChain(self):
        """Algorithm 2: greedy walk from a degree-1 node if any; returns (isCycle, nodes)."""
        start = next(iter(self.leaves)) if self.leaves else next(iter(self.active))
        stack, posOf = [start], {start: 0}
        while True:
            u = stack[-1]
            prev = stack[-2] if len(stack) > 1 else None
            candidates = [v for v in self.adj[u] if v != prev]
            if not candidates:
                return False, stack
            v = self._pickNext(u, prev, candidates)
            if v in posOf:
                return True, stack[posOf[v]:]
            posOf[v] = len(stack)
            stack.append(v)

    def _endpointBound(self, node, sign):
        """Max step at a path endpoint so the reviewer load stays <= cap (line 13)."""
        if node < self.numPapers:
            raise RuntimeError("path ended at a paper: paper demand is not integral in x")
        r = node - self.numPapers
        return self.revCap[r] - self.revLoad[r] if sign > 0 else np.inf

    def step(self):
        isCycle, nodes = self._findChain()
        hops = list(zip(nodes, nodes[1:])) + ([(nodes[-1], nodes[0])] if isCycle else [])
        edges = [self.adj[a][b] for a, b in hops]
        odd, even = edges[0::2], edges[1::2]  # 1st, 3rd, ... vs 2nd, 4th, ...
        vals = self.vals

        # Algorithm 1 lines 8-11.
        alpha = min([1 - vals[e] for e in odd] + [vals[e] for e in even])
        beta = min([vals[e] for e in odd] + [1 - vals[e] for e in even])

        if not isCycle:
            # First endpoint sits on an odd edge; last endpoint on odd iff #edges is odd.
            lastSign = 1 if len(edges) % 2 == 1 else -1
            alpha = min(alpha, self._endpointBound(nodes[0], 1), self._endpointBound(nodes[-1], lastSign))
            beta = min(beta, self._endpointBound(nodes[0], -1), self._endpointBound(nodes[-1], -lastSign))
        if alpha + beta <= 0:
            raise RuntimeError("rounding made no progress")

        # Lines 15-20: marginal-preserving coin flip.
        delta = alpha if self.rng.random() < beta / (alpha + beta) else -beta
        for i, ((a, b), e) in enumerate(zip(hops, edges)):
            old = vals[e]
            new = old + delta if i % 2 == 0 else old - delta
            if new <= self.eps or new >= 1 - self.eps:
                new = float(round(new))
                del self.adj[a][b], self.adj[b][a]
                self._touch(a)
                self._touch(b)
            vals[e] = new
            self.revLoad[self.edgeRev[e]] += new - old

    def run(self):
        while self.active:
            self.step()
        return np.rint(self.vals).astype(np.int8)


def sampleAssignment(instance, support, x, attributeAware=True, seed=None, eps=1e-7):
    """Round marginals x (per support edge) to a 0/1 assignment with E[X] = x."""
    return _Rounder(instance, support, x, attributeAware, seed, eps).run()
