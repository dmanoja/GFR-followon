"""Checks that the 'exact' methods of step 3 really are exact, on instances small enough to enumerate.

Run:  python test_alloc_model.py
The rates used here are arbitrary test values, not measurements.
"""
import itertools, sys

import networkx as nx
import numpy as np

import alloc_model as am
import mdp_dynamic as md

TEST_RATES = {1: 20.0, 2: 17.0, 3: 14.0}


def brute(inst):
    best_total, best_min, best_min_total = -1.0, -1.0, -1.0
    for x in itertools.product(range(inst.demand + 1), repeat=len(inst.routes)):
        if not inst.feasible(x):
            continue
        t = inst.total(x)
        best_total = max(best_total, t)
        s = float(inst.shares(x).min())
        if s > best_min + 1e-12 or (abs(s - best_min) <= 1e-12 and t > best_min_total):
            best_min, best_min_total = s, t
    return best_total, best_min, best_min_total


def test_static():
    n_checked = 0
    for seed in range(40):
        rng = np.random.default_rng(seed)
        g = nx.connected_watts_strogatz_graph(7, 4, 0.3, seed=seed)
        dist = dict(nx.all_pairs_shortest_path_length(g, cutoff=am.MAX_HOPS))
        pairs = [(s, t) for s in g.nodes() for t in dist[s] if s < t]
        custs = [pairs[i] for i in rng.choice(len(pairs), size=3, replace=False)]
        am.MAX_ROUTES = 2
        inst = am.Instance(g, int(rng.integers(3, 7)), custs, TEST_RATES,
                           weights=[float(rng.integers(1, 4)) for _ in custs], demand=2)
        if len(inst.routes) > 6:
            continue
        bt, bm, bmt = brute(inst)
        ex = inst.solve_total()
        assert ex["status"] == 0 and abs(ex["value"] - bt) < 1e-6, (seed, ex["value"], bt)
        assert inst.feasible(ex["x"])
        mm = inst.solve_maxmin()
        assert abs(mm["minshare"] - bm) < 1e-6, (seed, mm["minshare"], bm)
        assert abs(mm["total"] - bmt) < 1e-6, (seed, mm["total"], bmt)
        for x in (inst.rule_fcfs_native(rng), inst.rule_fcfs_fallback(rng), inst.rule_greedy_density(),
                  inst.rule_worst_first()):
            assert inst.feasible(x) and inst.total(x) <= bt + 1e-9
        n_checked += 1
    am.MAX_ROUTES = 8
    return n_checked


def test_dynamic():
    """One resource, one class: the accept-all policy must reproduce the Erlang B blocking formula, and with a
    single class no policy can beat accepting everything."""
    from math import factorial
    for servers, load in [(2, 1.0), (4, 3.0), (6, 8.0)]:
        m = md.Model(classes=[dict(name="X", rate=load, value=1.0, routes=[{"r": 1}])], capacity={"r": servers})
        gain = m.evaluate(m.policy_accept_all())
        erl = (load ** servers / factorial(servers)) / sum(load ** i / factorial(i) for i in range(servers + 1))
        assert abs(gain - load * (1 - erl)) < 1e-7, (servers, load, gain, load * (1 - erl))
        opt, _ = m.optimal()
        assert abs(opt - gain) < 1e-6, (opt, gain)
    return 3


if __name__ == "__main__":
    a = test_static()
    b = test_dynamic()
    print(f"static: integer programs equal exhaustive enumeration on {a} instances (both objectives); "
          f"all rule outputs feasible and no better than the optimum")
    print(f"dynamic: accept-all equals Erlang B and the optimum on {b} single-class cases")
    sys.exit(0)
