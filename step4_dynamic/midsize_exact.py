"""Sequence step 4b: networks small enough to solve exactly, to see how loose the decomposition bound is and how
far the best classical policy is from the true optimum. Design in FollowOn_Run_Log.md. No learning."""
import csv, itertools, sys, time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import dyn_model as dm

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "step3"))
import alloc_model as am
import mdp_dynamic as md

SEED0, N_INST, N_EVENTS, MAX_STATES = 20261227, 10, 300_000, 400_000
LAMS = (1.0, 2.0, 4.0)


def count_states(net, limit):
    """Number of feasible joint states (requests in progress per route), stopping once above the limit."""
    n, seen, frontier = net.n_slots, {tuple([0] * net.n_slots)}, [tuple([0] * net.n_slots)]
    use, cap = net.use, net.cap
    while frontier and len(seen) <= limit:
        nxt = []
        for s in frontier:
            load = np.dot(s, use)
            for i in range(n):
                if np.all(load + use[i] <= cap):
                    t = s[:i] + (s[i] + 1,) + s[i + 1:]
                    if t not in seen:
                        seen.add(t); nxt.append(t)
        frontier = nxt
    return len(seen)


def one(args):
    li, i = args
    lam = LAMS[li]
    seed = SEED0 + 7919 * i + 104729 * li
    kind = "ws" if i % 2 == 0 else "er"
    dm.MAX_ROUTES = 2
    net = dm.random_net(kind, 10, 20, 5, lam, seed, am.load_rates())
    rec = dict(lam=lam, instance=i, kind=kind, seed=seed, slots=net.n_slots)
    n_states = count_states(net, MAX_STATES)
    rec["states"] = n_states
    if n_states > MAX_STATES:
        rec["skipped"] = 1
        return rec
    rec["skipped"] = 0
    # the same problem in the form mdp_dynamic.Model takes
    classes = []
    for c in range(net.K):
        routes, vals = [], []
        for s in net.by_class[c]:
            routes.append({f"n{j}": u for j, u in net.slot_nodes[s]}); vals.append(net.val[s])
        classes.append(dict(name=str(c), rate=lam, value=vals[0], routes=routes, values=vals))
    t0 = time.perf_counter()
    exact = solve_exact(net, lam)
    rec["exact"] = exact; rec["exact_s"] = time.perf_counter() - t0
    u1, prices, _ = net.fluid_bound()
    u2, alpha, hs, trace = net.decomposition_bound(iters=300)
    rec.update(u1_fluid=u1, u2_decomp=u2)
    for name, pol in (("a1_fallback", net.pol_first_fit()), ("bidprice", net.pol_bid_price(prices)),
                      ("decomp_policy", net.pol_decomposition(hs))):
        v, se, _ = net.simulate(pol, N_EVENTS, seed + 23)
        rec[name] = v; rec["se_" + name] = se
    return rec


def solve_exact(net, lam, tol=1e-6, max_iter=500_000):
    """Relative value iteration on the full chain; the value of a request depends on the route it takes."""
    n = net.n_slots
    zero = tuple([0] * n)
    states, index, frontier = [zero], {zero: 0}, [zero]
    use, cap = net.use, net.cap
    while frontier:
        nxt = []
        for s in frontier:
            load = np.dot(s, use)
            for i in range(n):
                if np.all(load + use[i] <= cap):
                    t = s[:i] + (s[i] + 1,) + s[i + 1:]
                    if t not in index:
                        index[t] = len(states); states.append(t); nxt.append(t)
        frontier = nxt
    S = np.array(states); ns = len(states)
    up = np.full((ns, n), -1, dtype=np.int64); down = np.full((ns, n), -1, dtype=np.int64)
    for a, s in enumerate(states):
        for i in range(n):
            t = s[:i] + (s[i] + 1,) + s[i + 1:]
            up[a, i] = index.get(t, -1)
            if s[i] > 0:
                down[a, i] = index[s[:i] + (s[i] - 1,) + s[i + 1:]]
    lam_c = net.lam; val = net.val
    unif = lam_c.sum() + S.sum(axis=1).max() + 1e-9
    dep = S / unif
    stay = 1.0 - lam_c.sum() / unif - dep.sum(axis=1)
    h = np.zeros(ns)
    oks = [np.nonzero(up[:, i] >= 0)[0] for i in range(n)]
    dks = [np.nonzero(down[:, i] >= 0)[0] for i in range(n)]
    for it in range(max_iter):
        new = stay * h
        for i in range(n):
            new[dks[i]] += dep[dks[i], i] * h[down[dks[i], i]]
        for c in range(net.K):
            best = h.copy()
            for i in net.by_class[c]:
                cand = val[i] + h[up[oks[i], i]]
                best[oks[i]] = np.maximum(best[oks[i]], cand)
            new += (lam_c[c] / unif) * best
        diff = new - h
        h = new - new[0]
        if (diff.max() - diff.min()) * unif < tol:
            break
    return float(0.5 * (diff.max() + diff.min()) * unif)


if __name__ == "__main__":
    jobs = [(li, i) for li in range(len(LAMS)) for i in range(N_INST)]
    with Pool(5) as pool:
        rows = pool.map(one, jobs, chunksize=1)
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(HERE / "out" / "midsize_exact.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)
    print("wrote", len(rows))
