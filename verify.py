#!/usr/bin/env python3
"""Counterexamples to Graffiti.pc conjectures #352 and #358 (Written on the Wall II).

Source: E. DeLaVina, "Written on the Wall II: Conjectures of Graffiti.pc",
http://cms.dt.uh.edu/faculty/delavinae/research/wowII/ (archived copy:
web.archive.org snapshot of .../wowII/all.html dated 2026-07-23, where both are
still marked "O" = open). Both conjectures were generated Feb. 18, 2009 in the
run on lower bounds for the total domination number of trees.

  #352  If T is a tree on n>2 vertices, then
        gamma_t(T) >= c(<N(D2) u D2>) + ceil( ecc_avg(M) / 2 ),
        D2 = vertices of degree 2, N(.) = open neighbourhood of a set,
        c(<X>) = number of components of the subgraph induced by X,
        M = vertices of maximum degree, ecc_avg(M) = mean eccentricity over M.

  #358  If T is a tree on n>2 vertices, then
        gamma_t(T) >= ecc(C)/2 + (number of isolated vertices of <S(T)>),
        C = center, ecc(C) = max over v not in C of dist(v, C)   [list def. 52],
        S(T) = support vertices (neighbours of leaves).

gamma_t is the total domination number: the least |D| such that every vertex
has a neighbour in D. Everything below is exact and brute force; no graph
library is used. Run: python3 verify.py
"""
from collections import deque
from fractions import Fraction
from itertools import combinations
from math import ceil

T352 = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (5, 7), (5, 8), (1, 9),
        (0, 10), (10, 11), (11, 12), (12, 13), (13, 14), (14, 15), (10, 16), (0, 17)]
T358 = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (4, 8), (1, 9),
        (0, 10), (10, 11), (11, 12), (12, 13), (13, 14), (14, 15), (15, 16), (13, 17), (10, 18)]


def check(cond, msg):
    if not cond:
        raise SystemExit("FAIL: " + msg)


def build(edges):
    n = 1 + max(max(e) for e in edges)
    nb = [set() for _ in range(n)]
    for a, b in edges:
        nb[a].add(b); nb[b].add(a)
    # it is a tree: n-1 edges and connected
    check(len(edges) == n - 1 and len(set(map(frozenset, edges))) == n - 1, "edge count")
    seen, st = {0}, [0]
    while st:
        v = st.pop()
        for w in nb[v] - seen:
            seen.add(w); st.append(w)
    check(len(seen) == n, "connected")
    return n, nb


def distances(n, nb):
    D = []
    for s in range(n):
        d = [-1] * n; d[s] = 0; q = deque([s])
        while q:
            v = q.popleft()
            for w in nb[v]:
                if d[w] < 0:
                    d[w] = d[v] + 1; q.append(w)
        D.append(d)
    return D


def total_domination_bruteforce(n, nb):
    for k in range(1, n + 1):
        for Dset in combinations(range(n), k):
            S = set(Dset)
            if all(nb[v] & S for v in range(n)):
                # certify minimality: no set of size k-1 works (checked by loop order)
                return k, Dset
    raise AssertionError


def components(nb, X):
    X, seen, c = set(X), set(), 0
    for v in X:
        if v in seen:
            continue
        c += 1; st = [v]; seen.add(v)
        while st:
            x = st.pop()
            for w in nb[x]:
                if w in X and w not in seen:
                    seen.add(w); st.append(w)
    return c


def main():
    # ---------------- #352 ----------------
    n, nb = build(T352)
    gt, wit = total_domination_bruteforce(n, nb)
    D = distances(n, nb)
    ecc = [max(r) for r in D]
    deg = [len(nb[v]) for v in range(n)]
    D2 = {v for v in range(n) if deg[v] == 2}
    closed = D2 | {w for v in D2 for w in nb[v]}
    c = components(nb, closed)
    M = [v for v in range(n) if deg[v] == max(deg)]
    ecc_avg = Fraction(sum(ecc[v] for v in M), len(M))
    rhs = c + ceil(ecc_avg / 2)
    print(f"#352: tree on {n} vertices, edges {T352}")
    print(f"      gamma_t = {gt} (a minimum total dominating set: {list(wit)})")
    print(f"      D2 = {sorted(D2)}, components of <N(D2) u D2> = {c}")
    print(f"      M = {M} (degree {max(deg)}), ecc_avg(M) = {ecc_avg}, ceil(half) = {ceil(ecc_avg / 2)}")
    print(f"      conjectured lower bound = {rhs}  >  gamma_t = {gt}")
    check(gt == 7 and rhs == 8, "#352 values")
    check(gt < rhs, "#352 violated")

    # ---------------- #358 ----------------
    n, nb = build(T358)
    gt, wit = total_domination_bruteforce(n, nb)
    D = distances(n, nb)
    ecc = [max(r) for r in D]
    deg = [len(nb[v]) for v in range(n)]
    rad = min(ecc)
    C = [v for v in range(n) if ecc[v] == rad]
    eccC = max(min(D[c][v] for c in C) for v in range(n) if v not in C)
    leaves = {v for v in range(n) if deg[v] == 1}
    S = {next(iter(nb[l])) for l in leaves}
    iso = sum(1 for s in S if not (nb[s] & S))
    rhs = Fraction(eccC, 2) + iso
    print(f"\n#358: tree on {n} vertices, edges {T358}")
    print(f"      gamma_t = {gt} (a minimum total dominating set: {list(wit)})")
    print(f"      center C = {C}, radius = {rad}, ecc(C) = {eccC}"
          f"  (C is a single vertex, so ecc(C) = radius under either reading)")
    print(f"      support vertices S = {sorted(S)}, isolated vertices of <S> = {iso}")
    print(f"      conjectured lower bound = {rhs} = {float(rhs)}  >  gamma_t = {gt}")
    check(gt == 9 and rhs == Fraction(19, 2) and len(C) == 1, "#358 values")
    check(gt < rhs, "#358 violated")

    # ---------------- #359 (same tree) ----------------
    # gamma_t(T) >= ecc(C)/2 + number of components of <S(T) u L>, L = leaves
    comp_SL = components(nb, S | leaves)
    rhs359 = Fraction(eccC, 2) + comp_SL
    print(f"\n#359: same tree; components of <S u L> = {comp_SL}")
    print(f"      conjectured lower bound = {rhs359} = {float(rhs359)}  >  gamma_t = {gt}")
    check(comp_SL == 6 and gt < rhs359, "#359 violated")

    print("\nVERIFIED: Graffiti.pc conjectures #352, #358 and #359 are false.")


if __name__ == "__main__":
    main()
