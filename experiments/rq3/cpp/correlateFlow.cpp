// Network-flow approximation for explicitly optimizing a separable correlate:
//     maximize  sum_{p,r} [ s[p][r] * x[p][r] + lambda * g(x[p][r]) ]
//     s.t.      sum_r x[p][r] = ellp[p],  sum_p x[p][r] <= ellr[r],  x[p][r] in {0, 1/w, ..., cap[p][r]/w}
// with g concave (so the per-unit gains below are non-increasing in k).
//
// Adapted from PM/cpp/lib/PerturbedMaximization.hpp (Xu et al. 2023, github.com/YixuanEvenXu/
// perturbed-maximization @ 73c38bc, MIT License, Copyright (c) 2023 Yixuan Even Xu): the same
// successive-longest-path max-cost flow with Dijkstra and potentials over the dense paper/reviewer
// graph. Two changes, because PM's objective is sum s * f(x) and ours is sum s * x + lambda * g(x):
//   1. weight(): the k-th unit on (p, r) earns s[p][r] / w + inc[k] (additive) instead of
//      factor[k] * s[p][r] (multiplicative).
//   2. a per-edge unit capacity cap[p][r] (0 for conflicts, floor(maxprob * w) otherwise) instead of
//      the fixed precision, so conflicts and the probability cap are hard constraints.
//
// stdin:  P R w
//         ellp[0..P-1]
//         ellr[0..R-1]
//         inc[0..w-1]                 (lambda * (g((k+1)/w) - g(k/w)), objective units)
//         s: P rows of R doubles
//         cap: P rows of R ints
// stdout: "feasible" or "infeasible", then one line "p r units" per edge with flow.

#include <algorithm>
#include <cassert>
#include <climits>
#include <cmath>
#include <cstdio>
#include <vector>

using namespace std;
typedef long long ll;

const ll M = 100000000;  // fixed-point scale, as PM/cpp/speed.cpp
const ll INF = LLONG_MAX / 4;

int P, R, W;
vector<int> capPaper, capReviewer;
vector<ll> incScaled;
vector<vector<ll>> unitGain;  // s[p][r] * M / w
vector<vector<int>> flow, edgeCap;

vector<ll> distPaper, distReviewer, potPaper, potReviewer;
vector<int> homePaper, homeReviewer;
vector<bool> visPaper, visReviewer;
ll distT, potT;
int homeT, expectedFlow;

ll weight(int p, int r, bool forward) {
    if (forward) return unitGain[p][r] + incScaled[flow[p][r]];
    return -(unitGain[p][r] + incScaled[flow[p][r] - 1]);
}

void initPotentials() {
    potPaper.assign(P, 0);
    potReviewer.assign(R, -INF);
    for (int i = 0; i < P; i++)
        for (int j = 0; j < R; j++)
            if (edgeCap[i][j] > 0) potReviewer[j] = max(potReviewer[j], weight(i, j, true));
    potT = -INF;
    for (int j = 0; j < R; j++) {
        if (potReviewer[j] == -INF) potReviewer[j] = 0;  // reviewer with no usable edge
        potT = max(potT, potReviewer[j]);
    }
}

bool dijkstra() {
    distPaper.assign(P, -INF); visPaper.assign(P, false); homePaper.assign(P, -1);
    distReviewer.assign(R, -INF); visReviewer.assign(R, false); homeReviewer.assign(R, -1);
    distT = -INF;
    for (int i = 0; i < P; i++)
        if (capPaper[i] > 0) { homePaper[i] = -1; distPaper[i] = -potPaper[i]; }
    while (true) {
        ll longest = -INF; bool paper = false; int from = -1;
        for (int i = 0; i < P; i++)
            if (!visPaper[i] && distPaper[i] > longest) { longest = distPaper[i]; from = i; paper = true; }
        for (int j = 0; j < R; j++)
            if (!visReviewer[j] && distReviewer[j] > longest) { longest = distReviewer[j]; from = j; paper = false; }
        if (from == -1) break;
        if (paper) {
            visPaper[from] = true;
            for (int j = 0; j < R; j++)
                if (flow[from][j] < edgeCap[from][j]) {
                    ll d = distPaper[from] + potPaper[from] + weight(from, j, true) - potReviewer[j];
                    if (d > distReviewer[j]) { distReviewer[j] = d; homeReviewer[j] = from; }
                }
        } else {
            visReviewer[from] = true;
            if (capReviewer[from] > 0 && distReviewer[from] + potReviewer[from] - potT > distT) {
                distT = distReviewer[from] + potReviewer[from] - potT;
                homeT = from;
            }
            for (int i = 0; i < P; i++)
                if (flow[i][from] > 0) {
                    ll d = distReviewer[from] + potReviewer[from] + weight(i, from, false) - potPaper[i];
                    if (d > distPaper[i]) { distPaper[i] = d; homePaper[i] = from; }
                }
        }
    }
    for (int i = 0; i < P; i++) if (visPaper[i]) potPaper[i] += distPaper[i];
    for (int j = 0; j < R; j++) if (visReviewer[j]) potReviewer[j] += distReviewer[j];
    if (distT != -INF) potT += distT;
    return distT != -INF;
}

void flowPath() {  // PerturbedMaximization::Flowpath
    expectedFlow -= 1;
    bool paper = false; int pos = homeT;
    capReviewer[pos]--;
    while (true) {
        if (paper) {
            if (homePaper[pos] == -1) { capPaper[pos]--; return; }
            int nxt = homePaper[pos];
            flow[pos][nxt]--;
            pos = nxt; paper = false;
        } else {
            int nxt = homeReviewer[pos];
            flow[nxt][pos]++;
            pos = nxt; paper = true;
        }
    }
}

int main() {
    if (scanf("%d %d %d", &P, &R, &W) != 3) return 1;
    capPaper.resize(P); capReviewer.resize(R); incScaled.resize(W);
    expectedFlow = 0;
    for (int i = 0; i < P; i++) { scanf("%d", &capPaper[i]); capPaper[i] *= W; expectedFlow += capPaper[i]; }
    for (int j = 0; j < R; j++) { scanf("%d", &capReviewer[j]); capReviewer[j] *= W; }
    for (int k = 0; k < W; k++) { double v; scanf("%lf", &v); incScaled[k] = llround(v * M); }
    unitGain.assign(P, vector<ll>(R)); flow.assign(P, vector<int>(R, 0)); edgeCap.assign(P, vector<int>(R));
    for (int i = 0; i < P; i++)
        for (int j = 0; j < R; j++) { double v; scanf("%lf", &v); unitGain[i][j] = llround(v * M / W); }
    for (int i = 0; i < P; i++)
        for (int j = 0; j < R; j++) scanf("%d", &edgeCap[i][j]);
    initPotentials();
    while (expectedFlow > 0 && dijkstra()) flowPath();
    printf("%s\n", expectedFlow == 0 ? "feasible" : "infeasible");
    for (int i = 0; i < P; i++)
        for (int j = 0; j < R; j++)
            if (flow[i][j]) printf("%d %d %d\n", i, j, flow[i][j]);
    return 0;
}
