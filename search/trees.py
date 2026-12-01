#!/usr/bin/env python3
"""Test open WOW II (Graffiti.pc) tree conjectures #340-381 on all trees.
usage: gentreeg -q N | python3 -I trees.py N"""
import sys
from collections import deque
from fractions import Fraction as F
from math import ceil

INF = 10 ** 9


def g6(line):
    b = [c - 63 for c in line.strip().encode()]
    n = b[0]
    bits = [(x >> s) & 1 for x in b[1:] for s in range(5, -1, -1)]
    adj = [[] for _ in range(n)]
    k = 0
    for j in range(1, n):
        for i in range(j):
            if bits[k]:
                adj[i].append(j); adj[j].append(i)
            k += 1
    return n, adj


def rooted(n, adj):
    order, parent = [0], [-1] * n
    seen = [False] * n; seen[0] = True
    for v in order:
        for w in adj[v]:
            if not seen[w]:
                seen[w] = True; parent[w] = v; order.append(w)
    kids = [[] for _ in range(n)]
    for v in order[1:]:
        kids[parent[v]].append(v)
    return order, kids


def total_dom(n, adj, order, kids):
    a, b, c, d = [0] * n, [0] * n, [0] * n, [0] * n
    for v in reversed(order):
        ks = kids[v]
        if not ks:
            a[v], b[v], c[v], d[v] = INF, 1, INF, 0
            continue
        any_ = [min(a[u], b[u], c[u], d[u]) for u in ks]
        inn = [min(a[u], b[u]) for u in ks]
        a[v] = 1 + sum(any_) + min(i - y for i, y in zip(inn, any_))
        b[v] = 1 + sum(min(c[u], d[u]) for u in ks)
        ac = [min(a[u], c[u]) for u in ks]
        c[v] = sum(ac) + min(a[u] - x for u, x in zip(ks, ac))
        d[v] = sum(c[u] for u in ks)
        for arr in (a, b, c, d):
            arr[v] = min(arr[v], INF)
    return min(a[0], c[0])


def dom(n, adj, order, kids):
    i_, c_, d_ = [0] * n, [0] * n, [0] * n  # in D; out & dominated by child; out & needs parent
    for v in reversed(order):
        ks = kids[v]
        i_[v] = 1 + sum(min(i_[u], c_[u], d_[u]) for u in ks)
        if ks:
            ic = [min(i_[u], c_[u]) for u in ks]
            c_[v] = sum(ic) + min(i_[u] - x for u, x in zip(ks, ic))
        else:
            c_[v] = INF
        d_[v] = sum(c_[u] for u in ks)
        c_[v] = min(c_[v], INF); d_[v] = min(d_[v], INF)
    return min(i_[0], c_[0])


def indep(n, order, kids):
    inn, out = [0] * n, [0] * n
    for v in reversed(order):
        inn[v] = 1 + sum(out[u] for u in kids[v])
        out[v] = sum(max(inn[u], out[u]) for u in kids[v])
    return max(inn[0], out[0])


def path_cover(n, order, kids):
    # f0: best edges in subtree, v has 0/1/2 chosen child edges -> g[v][k]
    g = [[0, 0, 0] for _ in range(n)]
    for v in reversed(order):
        best = [0, -INF, -INF]
        for u in kids[v]:
            free = max(g[u])          # edge (v,u) not chosen
            link = max(g[u][0], g[u][1]) + 1  # chosen: u uses <=1 child edge
            nb = [best[0] + free, max(best[1] + free, best[0] + link), max(best[2] + free, best[1] + link)]
            best = nb
        g[v] = best
    return n - max(g[0])


def bfs_all(n, adj):
    D = []
    for s in range(n):
        dist = [-1] * n; dist[s] = 0; q = deque([s])
        while q:
            v = q.popleft()
            for w in adj[v]:
                if dist[w] < 0:
                    dist[w] = dist[v] + 1; q.append(w)
        D.append(dist)
    return D


def components(n, adj, S):
    S = set(S); seen = set(); comps = []
    for s in S:
        if s in seen:
            continue
        comp = [s]; seen.add(s); st = [s]
        while st:
            v = st.pop()
            for w in adj[v]:
                if w in S and w not in seen:
                    seen.add(w); comp.append(w); st.append(w)
        comps.append(comp)
    return comps


def annihilation(deg):
    ds = sorted(deg); m = sum(ds) // 2; s = 0; k = 0
    for x in ds:
        if s + x <= m:
            s += x; k += 1
        else:
            break
    return k


def hh_k(deg):
    seq = sorted(deg, reverse=True); k = 0
    while True:
        if not seq:
            return k
        d1 = seq.pop(0)
        for i in range(d1):
            seq[i] -= 1
        k += 1
        if 0 in seq:
            return k
        seq.sort(reverse=True)


def dist_to_set(D, S, v):
    return min(D[s][v] for s in S)


def distavg_set(n, D, S):           # def 109: avg of dist(S,v) > 0
    vals = [dist_to_set(D, S, v) for v in range(n)]
    vals = [x for x in vals if x > 0]
    return F(sum(vals), len(vals)) if vals else None


def distavg_within(D, S):           # def 83-style: avg nonzero pairwise distance within S
    vals = [D[u][v] for u in S for v in S if u != v]
    return F(sum(vals), len(vals)) if vals else None


def distavg_from(n, D, S):          # def 95: avg of dist(s,v) > 0, s in S, v in V
    vals = [D[s][v] for s in S for v in range(n) if D[s][v] > 0]
    return F(sum(vals), len(vals))


def ecc_set(n, D, S):               # def 52
    rest = [v for v in range(n) if v not in S]
    return max((dist_to_set(D, S, v) for v in rest), default=0)


def check(n, adj, out):
    order, kids = rooted(n, adj)
    deg = [len(a) for a in adj]
    gt = total_dom(n, adj, order, kids)
    gm = dom(n, adj, order, kids)
    D = bfs_all(n, adj)
    ecc = [max(r) for r in D]
    rad = min(ecc); diam = max(ecc)
    C = [v for v in range(n) if ecc[v] == rad]
    B = [v for v in range(n) if ecc[v] == diam]
    L = [v for v in range(n) if deg[v] == 1]
    S = sorted({adj[l][0] for l in L})
    D2 = [v for v in range(n) if deg[v] == 2]
    Dmax = max(deg)
    M = [v for v in range(n) if deg[v] == Dmax]
    A = annihilation(deg)
    ds = sorted(deg)
    counts = {}
    for x in deg:
        counts[x] = counts.get(x, 0) + 1
    top = max(counts.values())
    modes = sorted(x for x in counts if counts[x] == top)
    mode_min = modes[0]; ddmode = len(modes)
    dd = len(counts)
    if n % 2:
        lmed = umed = med = ds[(n + 1) // 2 - 1]
    else:
        lmed, umed = ds[n // 2 - 1], ds[n // 2]; med = F(lmed + umed, 2)
    NL = set(L) | {w for l in L for w in adj[l]}
    ND2 = {w for v in D2 for w in adj[v]}
    ED2 = sum(1 for v in D2 for w in adj[v] if w in D2 and v < w)
    comps = lambda X: len(components(n, adj, X))
    isol = lambda X: sum(1 for c in components(n, adj, X) if len(c) == 1)
    alpha = indep(n, order, kids); vc = n - alpha
    p = path_cover(n, order, kids)
    tdist = [sum(r) for r in D]; Dmt = [v for v in range(n) if tdist[v] == min(tdist)]
    viol = []

    margins = {}

    def le(num, lhs, rhs):
        if rhs is not None:
            margins[num] = rhs - lhs
            if lhs > rhs:
                viol.append(num)

    def ge(num, lhs, rhs):
        if rhs is not None:
            margins[num] = lhs - rhs
            if lhs < rhs:
                viol.append(num)

    le(340, gt, comps(NL) + mode_min * gm)
    Abar = annihilation([n - 1 - x for x in deg])
    le(342, gt, Abar + ceil(F(isol(S), 2)))
    if D2:
        le(343, gt, Abar + ceil(F(comps(D2), 2)))
    le(344, gt, Abar - 1 + comps(NL))
    ge(348, gt, F(2, 3) * len(ND2 - set(D2)))
    ge(351, gt, comps(set(S) | set(L)) + comps(ND2 | set(D2)))
    ge(352, gt, comps(ND2 | set(D2)) + ceil(F(sum(ecc[v] for v in M), 2 * len(M))))
    ge(353, gt, comps(D2) + F(max(len(c) for c in components(n, adj, M)), 2))
    ge(354, gt, F(len(C), 2) * comps(ND2))
    da = distavg_set(n, D, L)
    ge(356, gt, len(C) * da if da is not None else None)
    ge(358, gt, F(ecc_set(n, D, C), 2) + isol(S))
    ge(359, gt, F(ecc_set(n, D, C), 2) + comps(set(S) | set(L)))
    ge(361, gt, isol(S) + len(C))
    ge(360, gt, comps(set(S) | set(L)) + distavg_from(n, D, C) / 2)
    ge(362, gt, comps(set(S) | set(L)) + F(1 + rad, 3))
    db = distavg_set(n, D, B)
    ge(363, gt, isol(S) + db / 2 if db is not None else None)
    ge(364, gt, len(S) + F(ED2, 2))
    ge(365, gt, isol(S) + F(ED2, 3))
    if modes == [2]:
        ge(367, gt, F(4, 3) * dd)
    ge(369, gt, ddmode + (n % 2) * hh_k(deg))
    if p > 1:
        ge(372, gt, F(vc, p - 1))
    ge(373, gt, F(2, 3) * distavg_from(n, D, B))
    ge(374, gt, db + med if db is not None else None)
    ge(375, gt, ecc_set(n, D, B) + lmed)
    ge(376, gt, isol(M) + len(Dmt))
    ge(377, gt, isol(M) + umed)
    dd2 = distavg_set(n, D, D2) if D2 else None
    ge(378, gt, comps(M) + dd2 if dd2 is not None else None)
    ge(379, gt, comps(M) + F(dd, 3))
    ec = ecc_set(n, D, C)
    if ec > 1:
        ge(380, gt, F(sum(1 for x in deg if x % 2 == 0), ec - 1))
    for num in viol:
        out.setdefault(num, []).append(n)
    if out is None or isinstance(out, dict) and out.get('__margins__'):
        pass
    check.margins = margins
    return viol


if __name__ == "__main__":
    N = int(sys.argv[1])
    out, ex, cnt = {}, {}, 0
    for line in sys.stdin:
        if line.startswith(">"):
            continue
        n, adj = g6(line)
        cnt += 1
        for num in check(n, adj, out):
            ex.setdefault(num, line.strip())
    print(f"n={N}: {cnt} trees; violated conjectures: " + (", ".join(f"#{k} ({len(v)} trees, e.g. {ex[k]})" for k, v in sorted(out.items())) or "none"))
