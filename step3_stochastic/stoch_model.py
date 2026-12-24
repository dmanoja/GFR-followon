"""Sequence step 3: a small stochastic, finite-window model of several customers sharing node memories.
Everything is computed exactly (no sampling). No learning anywhere in this file.

Window of T slots. A request with m memories on a route of h hops gets Binomial(m, p_h) pairs in a slot and books
m memories at its end nodes and 2m at each relay. A request succeeds when it has collected `need` pairs by the end
of the window. Each customer uses one of its two shortest routes and 0..DEMAND memories in a slot.
Objective: expected number of successful requests.
"""
import itertools, math, string, sys
from pathlib import Path

import networkx as nx
import numpy as np
from scipy.stats import binom

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "step3"))
import alloc_model as am

T, DEMAND, MAX_HOPS, MAX_ROUTES = 5, 5, 3, 2


class SInst:
    def __init__(self, g, node_mem, customers, p_by_hop, need, horizon=T):
        self.g, self.R, self.customers, self.need, self.T = g, node_mem, customers, need, horizon
        self.K = len(customers)
        nodes = list(g.nodes()); pos = {v: i for i, v in enumerate(nodes)}
        self.routes, self.opts, self.opt_p, self.opt_m, self.use = [], [], [], [], []
        for (s, t) in customers:
            paths = sorted(nx.all_simple_paths(g, s, t, cutoff=MAX_HOPS), key=lambda p: (len(p), p))[:MAX_ROUTES]
            self.routes.append(paths)
            o = [(-1, 0)] + [(r, m) for r in range(len(paths)) for m in range(1, DEMAND + 1)]
            self.opts.append(o)
            self.opt_p.append(np.array([0.0 if r < 0 else p_by_hop[len(paths[r]) - 1] for r, m in o]))
            self.opt_m.append(np.array([m for r, m in o]))
            u = np.zeros((len(o), len(nodes)), dtype=int)
            for i, (r, m) in enumerate(o):
                if r >= 0:
                    p = paths[r]
                    u[i, pos[p[0]]] += m; u[i, pos[p[-1]]] += m
                    for v in p[1:-1]:
                        u[i, pos[v]] += 2 * m
            self.use.append(u)
        self.shape = tuple(len(o) for o in self.opts)
        # feasible[o_1, ..., o_K]: every node within its memory
        load = np.zeros(self.shape + (len(nodes),), dtype=int)
        for k in range(self.K):
            sh = [1] * self.K + [len(nodes)]; sh[k] = self.shape[k]
            load = load + self.use[k].reshape(sh)
        self.feasible = (load <= node_mem).all(axis=-1)
        # one-slot transition per customer: trans[k][option, need now, need next]
        n = need
        self.trans = []
        for k in range(self.K):
            tr = np.zeros((self.shape[k], n + 1, n + 1))
            for i in range(self.shape[k]):
                m, p = int(self.opt_m[k][i]), float(self.opt_p[k][i])
                pmf = binom.pmf(np.arange(0, n + 1), m, p) if m > 0 else np.array([1.0] + [0.0] * n)
                for s in range(n + 1):
                    for x in range(0, n + 1):
                        nxt = max(0, s - x)
                        if x < n:
                            tr[i, s, nxt] += pmf[x]
                    tr[i, s, 0 if s <= n else s - n] += 0.0
                    tail = 1.0 - pmf[:n].sum() if m > 0 else 0.0      # n or more pairs
                    tr[i, s, max(0, s - n)] += tail
            assert np.allclose(tr.sum(axis=2), 1.0)
            self.trans.append(tr)
        letters = string.ascii_lowercase
        self._act = letters[:self.K]; self._nxt = letters[self.K:2 * self.K]
        self._es_all = ",".join(a + b for a, b in zip(self._act, self._nxt)) + "," + self._nxt + "->" + self._act
        self._es_one = ",".join(self._nxt) + "," + self._nxt + "->"
        self.states = list(itertools.product(range(n + 1), repeat=self.K))
        vt = np.zeros((n + 1,) * self.K)
        for s in self.states:
            vt[s] = sum(1 for q in s if q == 0)
        self.v_end = vt

    # ---- exact dynamic programme: the best any controller can do in this model ------------------------------
    def solve_opt(self, keep_policy=False):
        v = self.v_end.copy(); pol = {}
        for t in range(self.T - 1, -1, -1):
            new = np.zeros_like(v)
            for s in self.states:
                w = np.einsum(self._es_all, *[self.trans[k][:, s[k], :] for k in range(self.K)], v, optimize=True)
                w = np.where(self.feasible, w, -1.0)
                new[s] = w.max()
                if keep_policy:
                    pol[(t, s)] = np.unravel_index(int(w.argmax()), self.shape)
            v = new
        full = (self.need,) * self.K
        return (float(v[full]), pol) if keep_policy else float(v[full])

    # ---- static plans ----------------------------------------------------------------------------------------
    def success_table(self, state, slots):
        """per customer, per option: chance of finishing within `slots` slots if the option is held (1 if done)."""
        out = []
        for k in range(self.K):
            if state[k] == 0:
                out.append(np.ones(self.shape[k]))
            else:
                out.append(binom.sf(state[k] - 1, self.opt_m[k] * slots, self.opt_p[k]))
        return out

    def _sum_over(self, tables):
        tot = np.zeros(self.shape)
        for k in range(self.K):
            sh = [1] * self.K; sh[k] = self.shape[k]
            tot = tot + tables[k].reshape(sh)
        return tot

    def static_value(self, action, state=None, slots=None):
        state = (self.need,) * self.K if state is None else state
        slots = self.T if slots is None else slots
        tb = self.success_table(state, slots)
        return float(sum(tb[k][action[k]] for k in range(self.K)))

    def best_static(self, state=None, slots=None):
        """P2: the plan held for `slots` slots with the largest expected number of successes."""
        state = (self.need,) * self.K if state is None else state
        slots = self.T if slots is None else slots
        tot = np.where(self.feasible, self._sum_over(self.success_table(state, slots)), -1.0)
        a = np.unravel_index(int(tot.argmax()), self.shape)
        return a, float(tot[a])

    def chance_blind(self):
        """P1: the plan with the largest expected number of PAIRS per slot (mean-rate objective)."""
        tot = np.where(self.feasible, self._sum_over([self.opt_m[k] * self.opt_p[k] for k in range(self.K)]), -1.0)
        return np.unravel_index(int(tot.argmax()), self.shape)

    def _fcfs_action(self, order, route_choice):
        nodes = self.use[0].shape[1]
        free = np.full(nodes, self.R); act = [0] * self.K
        for k in order:
            r = route_choice[k]
            if r >= len(self.routes[k]):
                continue
            i = self.opts[k].index((r, DEMAND))
            if (self.use[k][i] <= free).all():
                free = free - self.use[k][i]; act[k] = i
        return tuple(act)

    def fcfs(self):
        """P0: first come, first served, DEMAND memories on the shortest route, all or nothing; mean over orders."""
        vals = [self.static_value(self._fcfs_action(o, [0] * self.K)) for o in itertools.permutations(range(self.K))]
        return float(np.mean(vals))

    def random_multipath(self, betas=(0.0, 0.5, 1.0, 2.0, 4.0)):
        """P4: each request picks a route with probability proportional to exp(-beta x hops), then first come,
        first served. Returns (best value, best beta)."""
        best = (-1.0, None)
        orders = list(itertools.permutations(range(self.K)))
        for beta in betas:
            probs = []
            for k in range(self.K):
                w = np.array([math.exp(-beta * (len(p) - 1)) for p in self.routes[k]]); probs.append(w / w.sum())
            val = 0.0
            for choice in itertools.product(*[range(len(self.routes[k])) for k in range(self.K)]):
                pc = float(np.prod([probs[k][choice[k]] for k in range(self.K)]))
                val += pc * float(np.mean([self.static_value(self._fcfs_action(o, choice)) for o in orders]))
            if val > best[0]:
                best = (val, beta)
        return best

    # ---- P3: rolling re-plan (classical, state-aware, no learning) -----------------------------------------
    def rolling_policy(self):
        return {(t, s): self.best_static(s, self.T - t)[0] for t in range(self.T) for s in self.states}

    def evaluate_policy(self, pol):
        v = self.v_end.copy()
        for t in range(self.T - 1, -1, -1):
            new = np.zeros_like(v)
            for s in self.states:
                a = pol[(t, s)]
                new[s] = float(np.einsum(self._es_one, *[self.trans[k][a[k], s[k], :] for k in range(self.K)], v))
            v = new
        return float(v[(self.need,) * self.K])

    def simulate_policy(self, pol, n_runs, rng):
        tot = 0
        for _ in range(n_runs):
            s = [self.need] * self.K
            for t in range(self.T):
                a = pol[(t, tuple(s))]
                for k in range(self.K):
                    m, p = int(self.opt_m[k][a[k]]), float(self.opt_p[k][a[k]])
                    if m and s[k]:
                        s[k] = max(0, s[k] - rng.binomial(m, p))
            tot += sum(1 for q in s if q == 0)
        return tot / n_runs


LEVELS = {"hard": 0.02, "medium": 0.08, "easy": 0.32}
RATIOS = {"flat": (1.288, 1.106, 1.0), "steep": (4.0, 2.0, 1.0)}


def p_by_hop(level, ratio):
    return {h + 1: min(0.95, LEVELS[level] * RATIOS[ratio][h]) for h in range(3)}


def random_sinst(kind, node_mem, n_customers, level, ratio, need, seed, horizon=T):
    rng = np.random.default_rng(seed)
    g = am.make_graph(kind, 8, seed)
    dist = dict(nx.all_pairs_shortest_path_length(g, cutoff=MAX_HOPS))
    pairs = [(s, t) for s in g.nodes() for t in dist[s] if s < t]
    pick = rng.choice(len(pairs), size=n_customers, replace=False)
    return SInst(g, node_mem, [pairs[i] for i in pick], p_by_hop(level, ratio), need, horizon)
