"""Sequence step 4: the admission problem on networks too large to list every state.
Upper bounds (mean-rate linear programme; node-by-node decomposition) and classical policies scored by simulating
the chain. Design, sources and the gate are in FollowOn_Run_Log.md (24 December 2026). No learning anywhere.

Model: classes of requests arrive at random (Poisson). An accepted request holds its memories for a random time
(exponential, mean 1 s) and earns the value of its route. On arrival the controller picks a route or rejects.
"""
import itertools, sys
from pathlib import Path

import networkx as nx
import numpy as np
from scipy.optimize import linprog

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "step3"))
import alloc_model as am

MEM, MAX_HOPS, MAX_ROUTES = 5, 3, 3


class Net:
    """slots: list of (class index, {node: units}, value). cap: {node: units}. lam: arrival rate per class."""

    def __init__(self, slots, cap, lam):
        self.nodes = sorted(cap)
        pos = {v: i for i, v in enumerate(self.nodes)}
        self.cap = np.array([cap[v] for v in self.nodes], dtype=int)
        self.lam = np.array(lam, dtype=float)
        self.K, self.n_slots = len(lam), len(slots)
        self.cls = np.array([c for c, _, _ in slots], dtype=int)
        self.val = np.array([v for _, _, v in slots], dtype=float)
        self.use = np.zeros((self.n_slots, len(self.nodes)), dtype=int)
        for i, (_, u, _) in enumerate(slots):
            for v, units in u.items():
                self.use[i, pos[v]] = units
        self.by_class = [[i for i in range(self.n_slots) if self.cls[i] == c] for c in range(self.K)]
        self.slot_nodes = [[(j, int(self.use[i, j])) for j in np.nonzero(self.use[i])[0]] for i in range(self.n_slots)]
        self.relays = [[j for j, u in sn if u == max(x for _, x in sn) and len(sn) > 2] for sn in self.slot_nodes]
        self.hops = [len(sn) - 1 for sn in self.slot_nodes]
        self._build_node_models()

    # ---- per-node state spaces (counts of requests in progress by the units each holds at the node) -------
    def _build_node_models(self):
        self.nm = []
        for j in range(len(self.nodes)):
            through = [i for i in range(self.n_slots) if self.use[i, j] > 0]
            sizes = sorted({int(self.use[i, j]) for i in through})
            ranges = [range(self.cap[j] // z + 1) for z in sizes]
            states = [s for s in itertools.product(*ranges) if sum(a * z for a, z in zip(s, sizes)) <= self.cap[j]]
            index = {s: k for k, s in enumerate(states)}
            n, nz = len(states), len(sizes)
            up = np.full((n, max(nz, 1)), -1, dtype=int); down = np.full((n, max(nz, 1)), -1, dtype=int)
            for k, s in enumerate(states):
                for z in range(nz):
                    t = list(s); t[z] += 1; up[k, z] = index.get(tuple(t), -1)
                    if s[z] > 0:
                        t = list(s); t[z] -= 1; down[k, z] = index[tuple(t)]
            classes = sorted({int(self.cls[i]) for i in through})
            self.nm.append(dict(through=through, sizes=sizes, states=np.array(states, dtype=float).reshape(n, nz),
                                up=up, down=down, classes=classes, zidx={z: a for a, z in enumerate(sizes)},
                                policy=None))
        # per slot: (node, units, index of that size at the node)
        self.slot_nz = [[(j, u, self.nm[j]["zidx"][u]) for j, u in sn] for sn in self.slot_nodes]

    # ---- U1: mean-rate linear programme -----------------------------------------------------------------
    def fluid_bound(self):
        a_cls = np.zeros((self.K, self.n_slots))
        for i in range(self.n_slots):
            a_cls[self.cls[i], i] = 1.0
        a = np.vstack([self.use.T.astype(float), a_cls])
        b = np.concatenate([self.cap.astype(float), self.lam])
        res = linprog(-self.val, A_ub=a, b_ub=b, bounds=(0, None), method="highs")
        prices = -res.ineqlin.marginals[:len(self.nodes)]
        return float(-res.fun), prices, res.x

    # ---- U2: node-by-node decomposition -------------------------------------------------------------------
    def _solve_node(self, j, alpha_j):
        """Exact average-reward optimum of node j alone, where slot i earns alpha_j[i] at this node.
        Returns gain, h, acceptance rate per slot through j."""
        m = self.nm[j]
        n, nz = m["up"].shape
        if not m["through"]:
            return 0.0, np.zeros(n), {}
        cl = m["classes"]
        rew = np.full((len(cl), nz), -np.inf); arg = np.full((len(cl), nz), -1, dtype=int)
        cpos = {c: a for a, c in enumerate(cl)}
        for i in m["through"]:
            a, z = cpos[int(self.cls[i])], m["zidx"][int(self.use[i, j])]
            if alpha_j[i] > rew[a, z]:
                rew[a, z], arg[a, z] = alpha_j[i], i
        lam = self.lam[cl]
        up, down, cnt = m["up"], m["down"], m["states"]
        feas = up >= 0                                         # [state, size]
        pol = m["policy"] if m["policy"] is not None else np.full((n, len(cl)), -1, dtype=int)
        for _ in range(100):
            q = np.zeros((n, n)); r = np.zeros(n)
            for z in range(nz):
                ok = down[:, z] >= 0
                q[np.nonzero(ok)[0], down[ok, z]] += cnt[ok, z]              # departures, mu = 1
            for a in range(len(cl)):
                acc = pol[:, a] >= 0
                rows = np.nonzero(acc)[0]
                np.add.at(q, (rows, up[rows, pol[rows, a]]), lam[a])
                r[rows] += lam[a] * rew[a, pol[rows, a]]
            out = q.sum(axis=1)
            mat = -q.copy(); mat[np.arange(n), np.arange(n)] += out; mat[:, 0] = 1.0
            sol = np.linalg.solve(mat, r)
            gain = sol[0]; h = sol.copy(); h[0] = 0.0
            new = np.full((n, len(cl)), -1, dtype=int)
            hup = np.where(feas, h[np.where(feas, up, 0)], -np.inf) - h[:, None]     # [state, size]
            for a in range(len(cl)):
                adv = hup + rew[a][None, :]
                best = adv.argmax(axis=1)
                keep_old = (pol[:, a] >= 0) & (adv[np.arange(n), np.maximum(pol[:, a], 0)] >= adv.max(axis=1) - 1e-10)
                best = np.where(keep_old, pol[:, a], best)
                new[:, a] = np.where(adv[np.arange(n), best] > 1e-10, best, -1)
            if np.array_equal(new, pol):
                break
            pol = new
        m["policy"] = pol
        # stationary distribution under the optimal policy, for the subgradient
        qq = q.copy(); qq[np.arange(n), np.arange(n)] -= out
        lhs = np.vstack([qq.T, np.ones(n)]); rhs = np.zeros(n + 1); rhs[-1] = 1.0
        pi, *_ = np.linalg.lstsq(lhs, rhs, rcond=None)
        rate = {}
        for a in range(len(cl)):
            for z in range(nz):
                if arg[a, z] >= 0:
                    rate[int(arg[a, z])] = rate.get(int(arg[a, z]), 0.0) + lam[a] * float(pi[pol[:, a] == z].sum())
        return float(gain), h, rate

    def decomposition_bound(self, iters=300, step0=None, start=None):
        """Minimise the sum of the node optima over the split of each slot's value across its nodes."""
        nn = len(self.nodes)
        on = self.use > 0
        if start is None:
            alpha = np.where(on, self.use / self.use.sum(axis=1, keepdims=True) * self.val[:, None], 0.0)
        else:
            alpha = start.copy()
        step0 = step0 if step0 is not None else 0.25 * self.val.mean() / max(self.lam.max(), 1e-9)
        for m in self.nm:
            m["policy"] = None
        best = (np.inf, None, None)
        trace = []
        for k in range(1, iters + 1):
            total, hs = 0.0, []
            x = np.zeros((self.n_slots, nn))
            for j in range(nn):
                g, h, rate = self._solve_node(j, alpha[:, j])
                total += g; hs.append(h)
                for i, v in rate.items():
                    x[i, j] = v
            trace.append(total)
            if total < best[0]:
                best = (total, alpha.copy(), hs)
            mean = (x * on).sum(axis=1, keepdims=True) / on.sum(axis=1, keepdims=True)
            alpha = alpha - (step0 / np.sqrt(k)) * np.where(on, x - mean, 0.0)
        return best[0], best[1], best[2], trace

    # ---- policies: function(class, free, state index per node) -> slot or -1 ----------------------------
    def pol_first_fit(self, shortest_only=False):
        sn, by = self.slot_nodes, self.by_class
        def f(c, free, st):
            for i in (by[c][:1] if shortest_only else by[c]):
                if all(free[j] >= u for j, u in sn[i]):
                    return i
            return -1
        return f

    def pol_reserve(self, r):
        sn, by, relays, hops = self.slot_nodes, self.by_class, self.relays, self.hops
        use = self.use
        def f(c, free, st):
            for i in by[c]:
                if all(free[j] >= u for j, u in sn[i]):
                    if hops[i] == 1 or all(free[j] - use[i, j] >= r for j in relays[i]):
                        return i
            return -1
        return f

    def pol_bid_price(self, prices):
        margin = self.val - self.use @ prices
        sn, by = self.slot_nodes, self.by_class
        def f(c, free, st):
            best, bi = -1e-9, -1
            for i in by[c]:
                if margin[i] >= best and all(free[j] >= u for j, u in sn[i]):
                    if margin[i] > best or bi < 0:
                        best, bi = margin[i], i
            return bi
        return f

    def pol_decomposition(self, hs):
        by, snz, val = self.by_class, self.slot_nz, self.val
        ups = [m["up"] for m in self.nm]
        def f(c, free, st):
            best, bi = 1e-10, -1
            for i in by[c]:
                score = val[i]
                for j, u, z in snz[i]:
                    t = ups[j][st[j], z]
                    if t < 0:
                        score = -np.inf; break
                    score += hs[j][t] - hs[j][st[j]]
                if score > best:
                    best, bi = score, i
            return bi
        return f

    # ---- simulation of the chain ------------------------------------------------------------------------------
    def simulate(self, policy, n_events, seed, warm=0.1, n_batches=20):
        rng = np.random.default_rng(seed)
        u_all = rng.random((n_events, 3)).tolist()
        free = self.cap.tolist(); st = [0] * len(self.nodes)
        ups = [m["up"].tolist() for m in self.nm]; downs = [m["down"].tolist() for m in self.nm]
        snz, val = self.slot_nz, self.val.tolist()
        lam_tot = float(self.lam.sum()); cum = (np.cumsum(self.lam) / lam_tot).tolist()
        active = []; t = 0.0; earned = 0.0
        ts = np.empty(n_events); es = np.empty(n_events)
        from bisect import bisect_right
        from math import log
        acc = [0] * self.K; arr = [0] * self.K
        for e in range(n_events):
            u0, u1, u2 = u_all[e]
            n_act = len(active)
            total = lam_tot + n_act
            t += -log(1.0 - u0) / total
            x = u1 * total
            if x < lam_tot:
                c = min(bisect_right(cum, x / lam_tot), self.K - 1)
                arr[c] += 1
                i = policy(c, free, st)
                if i >= 0:
                    for j, u, z in snz[i]:
                        free[j] -= u; st[j] = ups[j][st[j]][z]
                    active.append(i); earned += val[i]; acc[c] += 1
            else:
                k = int(u2 * n_act)
                i = active[k]; active[k] = active[-1]; active.pop()
                for j, u, z in snz[i]:
                    free[j] += u; st[j] = downs[j][st[j]][z]
            ts[e] = t; es[e] = earned
        t0 = warm * t
        edges = np.linspace(t0, t, n_batches + 1)
        idx = np.searchsorted(ts, edges)
        idx[-1] = n_events - 1
        rates = np.diff(es[idx]) / np.diff(ts[idx])
        return float(rates.mean()), float(rates.std(ddof=1) / np.sqrt(n_batches)), \
            [a / max(b, 1) for a, b in zip(acc, arr)]


def random_net(kind, n_nodes, node_mem, n_classes, lam, seed, rates):
    rng = np.random.default_rng(seed)
    g = am.make_graph(kind, n_nodes, seed)
    dist = dict(nx.all_pairs_shortest_path_length(g, cutoff=MAX_HOPS))
    pairs = [(s, t) for s in g.nodes() for t in dist[s] if s < t]
    pick = rng.choice(len(pairs), size=n_classes, replace=False)
    slots = []
    for c, (s, t) in enumerate(pairs[i] for i in pick):
        paths = sorted(nx.all_simple_paths(g, s, t, cutoff=MAX_HOPS), key=lambda p: (len(p), p))[:MAX_ROUTES]
        for p in paths:
            u = {p[0]: MEM, p[-1]: MEM}
            for v in p[1:-1]:
                u[v] = 2 * MEM
            slots.append((c, u, rates[len(p) - 1] * MEM))
    return Net(slots, {v: node_mem for v in g.nodes()}, [lam] * n_classes)
