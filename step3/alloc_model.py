"""Follow-on study, step 3: the multi-customer allocation problem, its exact solution and the simple rules.

Model (matches what SeQUeNCe 1.0.0 does at booking; see FollowOn_Run_Log.md, simulator check 1 and step 2):
  - a request with m memories on a route books m memories at each end node and 2m at each relay;
  - every node has a fixed number of memories;
  - routes of more than MAX_HOPS hops fall below the fidelity floor and are not candidates;
  - a route of h hops delivers RATE[h] pairs per second per memory.
Decision: whole numbers of memories per (customer, route).
No learning anywhere in this file.
Two limits on the word "exact" (review of 26 Dec 2026):
  - each customer's candidate list is cut to its MAX_ROUTES = 8 best routes, so the optimum is over that list;
  - the integer programs run at the solver's default relative gap (HiGHS, 1e-4) unless rel_gap is passed, so a
    status-0 "optimum" is proven to within 0.01%. The reviewer re-solved the 7,200 twenty-node instances at gap
    zero and reports a largest difference of 2.3e-9; at 500 nodes the difference is about 7e-5 relative.
  - solve_maxmin returns the solver's bound variable as "minshare", which can exceed the plan's own smallest
    share by up to about 1e-6.
"""
import json, time
from pathlib import Path

import networkx as nx
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix

HERE = Path(__file__).resolve().parent
MAX_HOPS = 3
MAX_ROUTES = 8
DEMAND = 5


def load_rates():
    """Pairs per second per memory by hop count, measured in step 2 (sim_check/out_step2)."""
    p = HERE / "rates_from_step2.json"
    return {int(k): float(v) for k, v in json.loads(p.read_text())["pairs_per_memory"].items()}


def make_graph(kind, n, seed):
    if kind == "ws":
        g = nx.connected_watts_strogatz_graph(n, 4, 0.3, seed=seed)
    elif kind == "er":
        p = min(1.0, 4.0 / (n - 1))          # mean degree 4, as the small-world graph
        for t in range(1000):
            g = nx.gnp_random_graph(n, p, seed=seed * 1000 + t)
            if nx.is_connected(g):
                break
        else:
            raise RuntimeError("no connected random graph found")
    else:
        raise ValueError(kind)
    return g


class Instance:
    def __init__(self, g, node_mem, customers, rates, weights=None, demand=DEMAND):
        self.g, self.node_mem, self.rates, self.demand = g, node_mem, rates, demand
        self.customers = customers
        self.weights = weights or [1.0] * len(customers)
        self.routes = []                       # list of (customer index, path tuple)
        self.by_customer = []
        for k, (s, t) in enumerate(customers):
            paths = sorted(nx.all_simple_paths(g, s, t, cutoff=MAX_HOPS), key=lambda p: (len(p), p))[:MAX_ROUTES]
            idx = []
            for p in paths:
                idx.append(len(self.routes))
                self.routes.append((k, tuple(p)))
            self.by_customer.append(idx)
        self.value = np.array([self.weights[k] * rates[len(p) - 1] for k, p in self.routes])
        self.alone = np.array([max(rates[len(self.routes[j][1]) - 1] for j in idx) * demand
                               for idx in self.by_customer])   # rate a customer gets alone on its best route

    def usage(self, j):
        """Memories booked per unit of m on route j: {node: 1 at ends, 2 at relays}."""
        _, p = self.routes[j]
        u = {p[0]: 1, p[-1]: 1}
        for v in p[1:-1]:
            u[v] = 2
        return u

    # ---- exact -------------------------------------------------------------------------------------
    def _constraints(self, extra_var=False):
        nvar = len(self.routes) + (1 if extra_var else 0)
        rows, cols, vals, ub = [], [], [], []
        nodes = list(self.g.nodes())
        pos = {v: i for i, v in enumerate(nodes)}
        for j in range(len(self.routes)):
            for v, c in self.usage(j).items():
                rows.append(pos[v]); cols.append(j); vals.append(c)
        ub += [self.node_mem] * len(nodes)
        r0 = len(nodes)
        for k, idx in enumerate(self.by_customer):
            for j in idx:
                rows.append(r0 + k); cols.append(j); vals.append(1)
        ub += [self.demand] * len(self.customers)
        a = coo_matrix((vals, (rows, cols)), shape=(len(ub), nvar)).tocsr()
        return a, np.array(ub, dtype=float), nvar

    def solve_total(self, integer=True, time_limit=60.0, rel_gap=None):
        """Objective O1: maximum total (weighted) pairs per second."""
        a, ub, nvar = self._constraints()
        c = -self.value
        t0 = time.perf_counter()
        if integer:
            opts = {"time_limit": time_limit, "disp": False}
            if rel_gap is not None:
                opts["mip_rel_gap"] = rel_gap
            res = milp(c, constraints=LinearConstraint(a, -np.inf, ub), integrality=np.ones(nvar),
                       bounds=Bounds(0, self.demand), options=opts)
        else:
            res = linprog(c, A_ub=a, b_ub=ub, bounds=(0, self.demand), method="highs")
        dt = time.perf_counter() - t0
        x = None if res.x is None else np.round(res.x).astype(int) if integer else res.x
        return dict(value=None if res.x is None else float(-res.fun), x=x, seconds=dt, status=int(res.status),
                    message=str(res.message))

    def solve_maxmin(self, time_limit=60.0, rel_gap=None, first_only=False):
        """Objective O2: largest minimum share, then largest total. Two integer programs."""
        opts = {"time_limit": time_limit, "disp": False}
        if rel_gap is not None:
            opts["mip_rel_gap"] = rel_gap
        a, ub, nvar = self._constraints(extra_var=True)
        nr = len(self.routes)
        rows, cols, vals = [], [], []
        for k, idx in enumerate(self.by_customer):
            for j in idx:
                rows.append(k); cols.append(j); vals.append(-self.rates[len(self.routes[j][1]) - 1] / self.alone[k])
            rows.append(k); cols.append(nr); vals.append(1.0)
        share = coo_matrix((vals, (rows, cols)), shape=(len(self.customers), nvar)).tocsr()   # t - share_k <= 0
        c = np.zeros(nvar); c[nr] = -1.0
        integ = np.ones(nvar); integ[nr] = 0
        lb = np.zeros(nvar); hi = np.full(nvar, float(self.demand)); hi[nr] = 1.0
        t0 = time.perf_counter()
        cons = [LinearConstraint(a, -np.inf, ub), LinearConstraint(share, -np.inf, 0.0)]
        r1 = milp(c, constraints=cons, integrality=integ, bounds=Bounds(lb, hi), options=opts)
        if r1.x is None:
            return dict(minshare=None, total=None, seconds=time.perf_counter() - t0, status=int(r1.status))
        if first_only:
            x = np.round(r1.x[:nr]).astype(int)
            return dict(minshare=float(self.shares(x).min()), total=self.total(x), x=x,
                        seconds=time.perf_counter() - t0, status=int(r1.status))
        tstar = float(r1.x[nr])
        lb2 = lb.copy(); lb2[nr] = max(0.0, tstar - 1e-9)
        c2 = np.zeros(nvar); c2[:nr] = -self.value
        r2 = milp(c2, constraints=cons, integrality=integ, bounds=Bounds(lb2, hi), options=opts)
        dt = time.perf_counter() - t0
        x = np.round((r2.x if r2.x is not None else r1.x)[:nr]).astype(int)
        return dict(minshare=tstar, total=self.total(x), x=x, seconds=dt, status=int(r1.status))

    # ---- scoring -----------------------------------------------------------------------------------
    def feasible(self, x):
        load = {v: 0 for v in self.g.nodes()}
        for j, m in enumerate(x):
            if m:
                for v, c in self.usage(j).items():
                    load[v] += c * m
        if any(load[v] > self.node_mem for v in load):
            return False
        return all(sum(x[j] for j in idx) <= self.demand for idx in self.by_customer)

    def total(self, x):
        return float(np.dot(self.value, x))

    def shares(self, x):
        return np.array([sum(self.rates[len(self.routes[j][1]) - 1] * x[j] for j in idx) / self.alone[k]
                         for k, idx in enumerate(self.by_customer)])

    # ---- simple rules, no solver ---------------------------------------------------------------------
    def _free(self, x):
        free = {v: self.node_mem for v in self.g.nodes()}
        for j, m in enumerate(x):
            if m:
                for v, c in self.usage(j).items():
                    free[v] -= c * m
        return free

    def _fits(self, free, j, m):
        return all(free[v] >= c * m for v, c in self.usage(j).items())

    def rule_fcfs_native(self, rng):
        """SeQUeNCe as it is: random arrival order, shortest route, the whole request or nothing."""
        x = np.zeros(len(self.routes), dtype=int)
        free = self._free(x)
        for k in rng.permutation(len(self.customers)):
            if not self.by_customer[k]:
                continue
            j = self.by_customer[k][0]
            if self._fits(free, j, self.demand):
                x[j] = self.demand
                for v, c in self.usage(j).items():
                    free[v] -= c * self.demand
        return x

    def rule_fcfs_fallback(self, rng):
        """First come, first served, trying the next route and then a smaller request."""
        x = np.zeros(len(self.routes), dtype=int)
        free = self._free(x)
        for k in rng.permutation(len(self.customers)):
            done = False
            for m in range(self.demand, 0, -1):
                for j in self.by_customer[k]:
                    if self._fits(free, j, m):
                        x[j] = m
                        for v, c in self.usage(j).items():
                            free[v] -= c * m
                        done = True
                        break
                if done:
                    break
        return x

    def rule_greedy_density(self, start=None):
        """One memory at a time to the route with the highest value per memory booked."""
        x = np.zeros(len(self.routes), dtype=int) if start is None else np.array(start, dtype=int)
        free = self._free(x)
        given = [int(sum(x[j] for j in idx)) for idx in self.by_customer]
        dens = np.array([self.value[j] / sum(self.usage(j).values()) for j in range(len(self.routes))])
        order = np.argsort(-dens, kind="stable")
        # Feasibility only ever shrinks, so filling each route as far as it goes, in density order, gives the same
        # result as adding one memory at a time to the best route that still fits.
        for j in order:
            k = self.routes[j][0]
            m = self.demand - given[k]
            for v, c in self.usage(j).items():
                m = min(m, free[v] // c)
            if m > 0:
                x[j] += m; given[k] += m
                for v, c in self.usage(j).items():
                    free[v] -= c * m
        return x

    def rule_worst_first(self, start=None):
        """For the fairness objective: the next memory goes to the worst-served customer that can still take one."""
        x = np.zeros(len(self.routes), dtype=int) if start is None else np.array(start, dtype=int)
        free = self._free(x)
        given = [int(sum(x[j] for j in idx)) for idx in self.by_customer]
        got = self.shares(x) * self.alone
        blocked = set()
        while True:
            cand = [k for k in range(len(self.customers)) if k not in blocked and given[k] < self.demand]
            if not cand:
                break
            k = min(cand, key=lambda q: (got[q] / self.alone[q], q))
            for j in self.by_customer[k]:            # shortest first
                if self._fits(free, j, 1):
                    x[j] += 1; given[k] += 1
                    got[k] += self.rates[len(self.routes[j][1]) - 1]
                    for v, c in self.usage(j).items():
                        free[v] -= c
                    break
            else:
                blocked.add(k)
        return x


def _rule_lp_round(self):
    """Solve the relaxation (fractions of a memory allowed), round every route down, then fill greedily."""
    t0 = time.perf_counter()
    lp = self.solve_total(integer=False)
    x = self.rule_greedy_density(start=np.floor(lp["x"] + 1e-9).astype(int))
    return x, time.perf_counter() - t0


def _rule_lp_round_maxmin(self):
    """The same for the fairness objective: relaxation of the largest-minimum-share programme, round down, then
    give each further memory to the worst-served customer."""
    t0 = time.perf_counter()
    a, ub, nvar = self._constraints(extra_var=True)
    nr = len(self.routes)
    rows, cols, vals = [], [], []
    for k, idx in enumerate(self.by_customer):
        for j in idx:
            rows.append(k); cols.append(j); vals.append(-self.rates[len(self.routes[j][1]) - 1] / self.alone[k])
        rows.append(k); cols.append(nr); vals.append(1.0)
    share = coo_matrix((vals, (rows, cols)), shape=(len(self.customers), nvar)).tocsr()
    from scipy.sparse import vstack
    c = np.zeros(nvar); c[nr] = -1.0
    bounds = [(0, self.demand)] * nr + [(0, 1.0)]
    r1 = linprog(c, A_ub=vstack([a, share]).tocsr(), b_ub=np.concatenate([ub, np.zeros(len(self.customers))]),
                 bounds=bounds, method="highs")
    x = self.rule_worst_first(start=np.floor(r1.x[:nr] + 1e-9).astype(int))
    return x, time.perf_counter() - t0


Instance.rule_lp_round = _rule_lp_round
Instance.rule_lp_round_maxmin = _rule_lp_round_maxmin


def random_instance(kind, n, node_mem, n_customers, seed, rates, weighted=False):
    rng = np.random.default_rng(seed)
    g = make_graph(kind, n, seed)
    dist = dict(nx.all_pairs_shortest_path_length(g, cutoff=MAX_HOPS))
    pairs = [(s, t) for s in g.nodes() for t in dist[s] if s < t]
    pick = rng.choice(len(pairs), size=min(n_customers, len(pairs)), replace=False)
    customers = [pairs[i] for i in pick]
    weights = [float(rng.integers(1, 4)) for _ in customers] if weighted else None
    return Instance(g, node_mem, customers, rates, weights)
