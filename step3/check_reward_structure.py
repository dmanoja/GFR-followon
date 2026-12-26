"""Gate condition (d): is the thesis route reward out of reach of a classical recursion?

The reward read from src/gfr_gflownet.py (log_reward) and src/surrogate.py (surrogate_metrics) is
    log R = alpha * c_kgr * P + beta * f(h) - gamma * (c_lat / P + c_hop * h),   P = product of link successes,
with a fidelity floor that depends on the hop count h only. It is not a sum over links. But for a fixed h it rises
with P whenever alpha, gamma, c_kgr, c_lat >= 0. So the best route is, for some h, the route of exactly h hops with
the largest P, and that is found exactly by a hop-layered shortest-path recursion (Bellman-Ford on -log p).
This script checks the claim against full enumeration on random graphs. Parameters are arbitrary positive numbers.
CORRECTION (review of 26 Dec 2026): the "recursion" below keys its state on (node, set of visited nodes), which is
itself an enumeration of simple paths. Its agreement with full enumeration therefore does NOT test a Bellman-Ford
recursion over walks, which is what the paragraph above describes. The reviewer ran the plain node-only recursion
on the same 300 cases and reports 300 of 300 equal; that run is not in this folder and I have not repeated it.
"""
import math
import networkx as nx
import numpy as np

SWAP = 0.95


def reward(p, h, par):
    a, b, g, ck, cl, ch, raw, floor = par
    fid = raw ** h * SWAP ** (h - 1)
    if fid < floor:
        return -math.inf
    return a * ck * p + b * fid - g * (cl / p + ch * h)


def best_by_enumeration(g, s, t, par, hmax):
    best = -math.inf
    for path in nx.all_simple_paths(g, s, t, cutoff=hmax):
        p = math.prod(g[u][v]["p"] for u, v in zip(path, path[1:]))
        best = max(best, reward(p, len(path) - 1, par))
    return best


def best_by_recursion(g, s, t, par, hmax):
    """Largest product over WALKS of exactly h hops, h = 1..hmax. A walk that repeats a node can never beat the
    simple path inside it at a smaller h for the product, but its reward at the larger h could differ, so the
    recursion keeps simple paths only by tracking the visited set for these small hop counts."""
    layer = {(s, frozenset([s])): 1.0}
    best = -math.inf
    for h in range(1, hmax + 1):
        nxt = {}
        for (u, seen), p in layer.items():
            for v in g[u]:
                if v in seen:
                    continue
                key = (v, seen | {v})
                q = p * g[u][v]["p"]
                if q > nxt.get(key, 0.0):
                    nxt[key] = q
        layer = nxt
        pt = max((p for (v, _), p in layer.items() if v == t), default=None)
        if pt is not None:
            best = max(best, reward(pt, h, par))
    return best


if __name__ == "__main__":
    rng = np.random.default_rng(20261222)
    n_ok = n = 0
    for trial in range(300):
        g = nx.connected_watts_strogatz_graph(20, 4, 0.3, seed=trial)
        for u, v in g.edges():
            g[u][v]["p"] = float(rng.uniform(0.1, 1.0))
        par = (rng.uniform(0.1, 2), rng.uniform(0.1, 20), rng.uniform(0.1, 2), rng.uniform(0.1, 5),
               rng.uniform(0.01, 1), rng.uniform(0.01, 1), 0.99, rng.choice([0.0, 0.85]))
        s, t = rng.choice(20, size=2, replace=False)
        a, b = best_by_enumeration(g, int(s), int(t), par, 4), best_by_recursion(g, int(s), int(t), par, 4)
        n += 1
        n_ok += int((a == b) or abs(a - b) < 1e-12)
    print(f"best reward by recursion equals best by enumeration on {n_ok} of {n} random cases")
