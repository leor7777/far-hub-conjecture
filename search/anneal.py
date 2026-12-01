#!/usr/bin/env python3
"""Simulated annealing over trees (Pruefer codes) to violate one WOW II tree conjecture.
usage: anneal.py CONJ n steps seed"""
import sys, math, random, heapq
src = open(__import__('os').path.join(__import__('os').path.dirname(__file__), 'trees.py')).read().split('if __name__')[0]
exec(src)

def prufer_to_adj(code, n):
    deg = [1] * n
    for x in code: deg[x] += 1
    leaves = [i for i in range(n) if deg[i] == 1]; heapq.heapify(leaves)
    adj = [[] for _ in range(n)]
    for x in code:
        l = heapq.heappop(leaves)
        adj[l].append(x); adj[x].append(l)
        deg[x] -= 1
        if deg[x] == 1: heapq.heappush(leaves, x)
    u, v = heapq.heappop(leaves), heapq.heappop(leaves)
    adj[u].append(v); adj[v].append(u)
    return adj

def margin(conj, code, n):
    adj = prufer_to_adj(code, n)
    check(n, adj, {})
    return check.margins.get(conj, 1e9), adj

conj, n, steps, seed = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
rng = random.Random(seed)
code = [rng.randrange(n) for _ in range(n - 2)]
cur, adj = margin(conj, code, n)
best = (cur, code[:])
T = 1.0
for it in range(steps):
    new = code[:]
    for _ in range(rng.choice([1, 1, 2, 3])):
        new[rng.randrange(n - 2)] = rng.randrange(n) if rng.random() < .7 else rng.choice(new)
    m, a = margin(conj, new, n)
    if m <= cur or rng.random() < math.exp(-(float(m) - float(cur)) / T):
        code, cur = new, m
        if cur < best[0]:
            best = (cur, code[:])
            if cur < 0:
                adjb = prufer_to_adj(code, n)
                edges = sorted((min(u, v), max(u, v)) for u in range(n) for v in adjb[u] if u < v)
                print(f"VIOLATION conj {conj} n={n} margin={cur} edges={edges}", flush=True)
                break
    T = max(0.02, T * 0.9995)
print(f"conj {conj} n={n} seed={seed}: best margin {best[0]} ({float(best[0]):.3f})", flush=True)
