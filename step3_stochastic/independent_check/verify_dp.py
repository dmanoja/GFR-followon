#!/usr/bin/env python3
"""
Independent second implementation of the slot-by-slot allocation model.

Written from the written specification only (no other source file of the project
was opened).  Standard library only.

Modes
-----
  python verify_dp.py run [workers]      compute opt / p2_static / p3_rolling for all
                                         instances in instances.json and write
                                         independent_values.csv (+ diagnostics csv)
  python verify_dp.py one <id>           compute one instance and print it (timing probe)
  python verify_dp.py selfcheck          brute-force enumeration (a second, deliberately
                                         naive code path in this file) on a few small
                                         instances, compared with independent_values.csv
  python verify_dp.py compare            compare independent_values.csv with
                                         first_implementation_values.csv and write
                                         comparison.txt   (the ONLY mode that reads the
                                         first implementation's numbers)

Model (as specified)
--------------------
  * routes: simple paths s..t with at most 3 hops, sorted by (number of nodes, node
    sequence), first two kept;
  * options of a customer, in this order: nothing; (route 0, m=1..5); (route 1, m=1..5);
  * a customer using m memories books m at each end node of its route, 2m at each
    intermediate node; a joint choice is feasible if no node is over-booked;
  * per slot a customer with m memories on an h-hop route obtains Binomial(m, p_h) pairs;
  * objective: expected number of customers that need zero pairs after the last slot.
"""
import csv
import fractions
import itertools
import json
import math
import os
import statistics
import sys
import time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
INSTANCES = os.path.join(HERE, "instances.json")
OUT_VALUES = os.path.join(HERE, "independent_values.csv")
OUT_DIAG = os.path.join(HERE, "independent_diagnostics.csv")
OUT_SELF = os.path.join(HERE, "selfcheck_bruteforce.txt")
FIRST = os.path.join(HERE, "first_implementation_values.csv")
OUT_CMP = os.path.join(HERE, "comparison.txt")

MAX_HOPS = 3
MAX_ROUTES = 2
MAX_M = 5
TIE_TOL = 1e-12      # only used for the near-tie DIAGNOSTIC, never for the reported p3_rolling


# --------------------------------------------------------------------------------------
# building blocks
# --------------------------------------------------------------------------------------
def binom_pmf(n, k, p):
    return math.comb(n, k) * (p ** k) * ((1.0 - p) ** (n - k))


def binom_tail(n, kmin, p):
    """P(Binomial(n, p) >= kmin)."""
    if kmin <= 0:
        return 1.0
    if kmin > n:
        return 0.0
    return math.fsum(binom_pmf(n, k, p) for k in range(kmin, n + 1))


def simple_paths(adj, s, t, max_hops):
    """All simple paths from s to t with at most max_hops edges (as tuples starting at s)."""
    found = []

    def walk(path):
        last = path[-1]
        if last == t:
            found.append(tuple(path))
            return
        if len(path) - 1 == max_hops:
            return
        for nb in adj[last]:
            if nb not in path:
                path.append(nb)
                walk(path)
                path.pop()

    walk([s])
    return found


def customer_routes(inst):
    adj = {v: set() for v in inst["nodes"]}
    for u, v in inst["edges"]:
        if u == v:
            raise ValueError("self loop in %s" % inst["id"])
        adj[u].add(v)
        adj[v].add(u)
    routes = []
    for s, t in inst["customers"]:
        if s == t:
            raise ValueError("customer with s == t in %s" % inst["id"])
        paths = simple_paths(adj, s, t, MAX_HOPS)
        paths.sort(key=lambda path: (len(path), list(path)))
        routes.append(paths[:MAX_ROUTES])
    return routes


class Model:
    """Everything derived from one instance."""

    def __init__(self, inst):
        self.inst = inst
        self.R = inst["node_memories"]
        self.T = inst["slots"]
        self.need = inst["need"]
        self.K = len(inst["customers"])
        self.base = self.need + 1
        self.S = self.base ** self.K
        self.routes = customer_routes(inst)
        node_pos = {v: j for j, v in enumerate(inst["nodes"])}
        self.n_nodes = len(node_pos)
        p_by_hop = {int(h): float(p) for h, p in inst["p_by_hop"].items()}

        # options[i][a] = None (nothing) or (route_index, m, hops, p)
        self.options = []
        # usage[i][a] = list of (node position, memories booked)
        self.usage = []
        for i in range(self.K):
            opts = [None]
            use = [[]]
            for r, path in enumerate(self.routes[i]):
                hops = len(path) - 1
                for m in range(1, MAX_M + 1):
                    opts.append((r, m, hops, p_by_hop[hops]))
                    booked = []
                    for j, v in enumerate(path):
                        booked.append((node_pos[v], m if j in (0, len(path) - 1) else 2 * m))
                    use.append(booked)
            self.options.append(opts)
            self.usage.append(use)
        self.nopt = [len(o) for o in self.options]

        # one-slot transitions: trans[i][n][a] = [(n_next, prob), ...] with prob > 0
        self.trans = []
        for i in range(self.K):
            per_n = []
            for n in range(self.base):
                per_a = []
                for opt in self.options[i]:
                    if n == 0 or opt is None:
                        per_a.append([(n, 1.0)])
                        continue
                    _, m, _, p = opt
                    dist = []
                    p0 = binom_tail(m, n, p)             # obtains at least n -> needs 0
                    if p0 > 0.0:
                        dist.append((0, p0))
                    for nxt in range(1, n + 1):           # obtains exactly n - nxt
                        k = n - nxt
                        if k <= m:
                            pk = binom_pmf(m, k, p)
                            if pk > 0.0:
                                dist.append((nxt, pk))
                    per_a.append(dist)
                per_n.append(per_a)
            self.trans.append(per_n)

        # hold[i][L][n][a] = P(customer i is successful | needs n, holds option a for L slots)
        self.hold = []
        for i in range(self.K):
            per_L = [None]
            for L in range(1, self.T + 1):
                per_n = []
                for n in range(self.base):
                    row = []
                    for opt in self.options[i]:
                        if n == 0:
                            row.append(1.0)
                        elif opt is None:
                            row.append(0.0)
                        else:
                            _, m, _, p = opt
                            row.append(binom_tail(m * L, n, p))
                    per_n.append(row)
                per_L.append(per_n)
            self.hold.append(per_L)

        # feasible joint choices: a trie (for the DP) and a flat list in lexicographic order
        self._leaf_intern = {}
        used = [0] * self.n_nodes
        self.trie = self._build(0, used)
        self.feasible = []
        self._flatten(0, self.trie, [])
        self.cols = [[tup[i] for tup in self.feasible] for i in range(self.K)]
        self._leaf_coef_cache = {}

        self.states = list(itertools.product(range(self.base), repeat=self.K))
        self.start = tuple([self.need] * self.K)

        # exact (rational) probabilities, used only to resolve near-ties for a diagnostic
        self._p_exact = {int(h): fractions.Fraction(repr(float(p)))
                         for h, p in inst["p_by_hop"].items()}
        self._hold_exact_cache = {}

    def hold_exact(self, i, L, n, a):
        """Exact rational version of hold[i][L][n][a]."""
        if n == 0:
            return fractions.Fraction(1)
        opt = self.options[i][a]
        if opt is None:
            return fractions.Fraction(0)
        key = (i, L, n, a)
        got = self._hold_exact_cache.get(key)
        if got is None:
            _, m, hops, _ = opt
            p = self._p_exact[hops]
            N = m * L
            got = sum((math.comb(N, k) * p ** k * (1 - p) ** (N - k) for k in range(n, N + 1)),
                      fractions.Fraction(0))
            self._hold_exact_cache[key] = got
        return got

    # ---- feasibility -------------------------------------------------------------
    def _build(self, i, used):
        R = self.R
        node = []
        for a in range(self.nopt[i]):
            booked = self.usage[i][a]
            ok = True
            for v, amt in booked:
                if used[v] + amt > R:
                    ok = False
                    break
            if not ok:
                continue
            if i == self.K - 1:
                node.append(a)
            else:
                for v, amt in booked:
                    used[v] += amt
                child = self._build(i + 1, used)
                for v, amt in booked:
                    used[v] -= amt
                node.append((a, child))
        if i == self.K - 1:
            node = tuple(node)
            return self._leaf_intern.setdefault(node, node)
        return node

    def _flatten(self, i, node, prefix):
        if i == self.K - 1:
            for a in node:
                self.feasible.append(tuple(prefix) + (a,))
            return
        for a, child in node:
            prefix.append(a)
            self._flatten(i + 1, child, prefix)
            prefix.pop()

    # ---- tensor helpers ----------------------------------------------------------
    def index(self, state):
        idx = 0
        for n in state:
            idx = idx * self.base + n
        return idx

    @staticmethod
    def contract(tensor, rest, dist):
        """Sum out the leading dimension of a flat tensor against dist = [(k, prob), ...]."""
        if len(dist) == 1:
            k, p = dist[0]
            seg = tensor[k * rest:(k + 1) * rest]
            return seg if p == 1.0 else [p * x for x in seg]
        if len(dist) == 2:
            (k0, p0), (k1, p1) = dist
            return [p0 * x + p1 * y for x, y in
                    zip(tensor[k0 * rest:(k0 + 1) * rest], tensor[k1 * rest:(k1 + 1) * rest])]
        if len(dist) == 3:
            (k0, p0), (k1, p1), (k2, p2) = dist
            return [p0 * x + p1 * y + p2 * z for x, y, z in
                    zip(tensor[k0 * rest:(k0 + 1) * rest], tensor[k1 * rest:(k1 + 1) * rest],
                        tensor[k2 * rest:(k2 + 1) * rest])]
        out = [0.0] * rest
        for k, p in dist:
            seg = tensor[k * rest:(k + 1) * rest]
            out = [o + p * x for o, x in zip(out, seg)]
        return out

    def expectation(self, state, action, vnext):
        """E[vnext(next state)] when 'action' (one option per customer) is applied in 'state'."""
        tensor = vnext
        rest = self.S
        for i in range(self.K):
            rest //= self.base
            tensor = self.contract(tensor, rest, self.trans[i][state[i]][action[i]])
        return tensor[0]

    def terminal(self):
        return [float(sum(1 for n in st if n == 0)) for st in self.states]

    # ---- 1. optimum over all controllers ----------------------------------------
    def _leaf_coefs(self, leaf, n):
        key = (leaf, n)
        got = self._leaf_coef_cache.get(key)
        if got is None:
            i = self.K - 1
            got = []
            seen = set()
            for a in leaf:
                vec = [0.0] * (n + 1)
                for nxt, p in self.trans[i][n][a]:
                    vec[nxt] = p
                vec = tuple(vec)
                if vec not in seen:        # identical distributions give identical values
                    seen.add(vec)
                    got.append(vec)
            self._leaf_coef_cache[key] = got
        return got

    def best_value(self, state, vnext):
        """max over feasible joint choices of E[vnext(next state)]."""
        K, base, trans = self.K, self.base, self.trans
        contract = self.contract
        leaf_coefs = self._leaf_coefs

        def rec(i, node, tensor, rest):
            n = state[i]
            if i == K - 1:
                coefs = leaf_coefs(node, n)
                if n == 0:
                    return tensor[0]
                if n == 1:
                    t0, t1 = tensor[0], tensor[1]
                    return max([c0 * t0 + c1 * t1 for c0, c1 in coefs])
                if n == 2:
                    t0, t1, t2 = tensor[0], tensor[1], tensor[2]
                    return max([c0 * t0 + c1 * t1 + c2 * t2 for c0, c1, c2 in coefs])
                return max([sum(c * x for c, x in zip(cf, tensor)) for cf in coefs])
            best = -1.0
            tr = trans[i][n]
            nrest = rest // base
            for a, child in node:
                v = rec(i + 1, child, contract(tensor, rest, tr[a]), nrest)
                if v > best:
                    best = v
            return best

        return rec(0, self.trie, vnext, self.S // base)

    def optimum(self):
        v = self.terminal()
        for t in range(self.T, 1, -1):
            v = [self.best_value(st, v) for st in self.states]
        return self.best_value(self.start, v) if self.T >= 1 else v[self.index(self.start)]

    # ---- 2. / 3. static plan and rolling re-planner -----------------------------
    def hold_values(self, state, L):
        """Value of every feasible joint choice if held for L slots from 'state'
        (sum over customers, added in customer order), aligned with self.feasible."""
        h = self.hold[0][L][state[0]]
        vals = [h[a] for a in self.cols[0]]
        for i in range(1, self.K):
            h = self.hold[i][L][state[i]]
            vals = [v + h[a] for v, a in zip(vals, self.cols[i])]
        return vals

    def static_best(self):
        return max(self.hold_values(self.start, self.T))

    def rolling(self):
        """Exact value of the rolling controller.

        Returns (value, value_exact_ties, lo, hi, n_ambiguous).
        'value' uses the stated tie rule on the floating-point hold values exactly as
        computed here (first maximiser in lexicographic order).
        'value_exact_ties' is the same controller when, in every state where it could
        matter, the hold values of the near-tied choices are compared in exact rational
        arithmetic (so only true mathematical ties are ties) -- diagnostic only.
        lo / hi are the smallest and largest values obtainable if, in every state, ANY
        joint choice whose hold value is within TIE_TOL of the maximum could have been
        picked -- diagnostic only.
        n_ambiguous counts the (slot, state) pairs in which those near-tied choices do
        not all act identically on the customers that still need pairs."""
        u = self.terminal()
        ux = list(u)
        lo = list(u)
        hi = list(u)
        n_ambiguous = 0
        for t in range(self.T, 0, -1):
            L = self.T - t + 1
            states = self.states if t > 1 else [self.start]
            nu = [0.0] * self.S
            nux = [0.0] * self.S
            nlo = [0.0] * self.S
            nhi = [0.0] * self.S
            for st in states:
                vals = self.hold_values(st, L)
                top = max(vals)
                pick = self.feasible[vals.index(top)]      # first maximiser = lexicographically smallest
                idx = self.index(st)
                nu[idx] = self.expectation(st, pick, u)
                thr = top - TIE_TOL
                near = []          # distinct actions on the customers still needing pairs,
                seen = set()       # in lexicographic order of the first tuple that gives them
                for j, v in enumerate(vals):
                    if v >= thr:
                        tup = self.feasible[j]
                        proj = tuple(a if st[i] > 0 else 0 for i, a in enumerate(tup))
                        if proj not in seen:
                            seen.add(proj)
                            near.append(proj)
                if len(near) > 1:
                    n_ambiguous += 1
                    los = [self.expectation(st, a, lo) for a in near]
                    his = [self.expectation(st, a, hi) for a in near]
                    nlo[idx] = min(los)
                    nhi[idx] = max(his)
                    # exact comparison; a customer needing zero contributes exactly 1
                    # whatever its option, so the exact value depends on 'proj' only and
                    # the first tuple in lexicographic order attaining the exact maximum
                    # has the first such 'proj' in the order of 'near'.
                    exact = [sum((self.hold_exact(i, L, st[i], a[i]) for i in range(self.K)),
                                 fractions.Fraction(0)) for a in near]
                    pick_exact = near[exact.index(max(exact))]
                    nux[idx] = self.expectation(st, pick_exact, ux)
                else:
                    a = near[0]
                    nlo[idx] = self.expectation(st, a, lo)
                    nhi[idx] = self.expectation(st, a, hi)
                    nux[idx] = self.expectation(st, a, ux)
            u, ux, lo, hi = nu, nux, nlo, nhi
        i0 = self.index(self.start)
        return u[i0], ux[i0], lo[i0], hi[i0], n_ambiguous


def solve(inst):
    c0 = time.process_time()
    mdl = Model(inst)
    opt = mdl.optimum()
    p2 = mdl.static_best()
    p3, p3_exact, p3_lo, p3_hi, n_amb = mdl.rolling()
    cpu = time.process_time() - c0
    return {
        "id": inst["id"], "opt": opt, "p2_static": p2, "p3_rolling": p3,
        "p3_exact_ties": p3_exact, "p3_tie_lo": p3_lo, "p3_tie_hi": p3_hi, "n_ambiguous_states": n_amb,
        "n_customers": mdl.K, "need": mdl.need, "node_memories": mdl.R,
        "n_routes": "|".join(str(len(r)) for r in mdl.routes),
        "n_feasible": len(mdl.feasible), "cpu_s": cpu,
    }


# --------------------------------------------------------------------------------------
# brute force (deliberately naive, shares nothing with Model except binom_pmf)
# --------------------------------------------------------------------------------------
def brute_force(inst):
    nodes = inst["nodes"]
    edge_set = set()
    for u, v in inst["edges"]:
        edge_set.add((u, v))
        edge_set.add((v, u))
    R, T, need = inst["node_memories"], inst["slots"], inst["need"]
    K = len(inst["customers"])
    p_by_hop = {int(h): float(p) for h, p in inst["p_by_hop"].items()}

    options = []            # options[i][a] = None or (path, m)
    for s, t in inst["customers"]:
        paths = []
        others = [v for v in nodes if v not in (s, t)]
        for n_mid in range(0, MAX_HOPS):
            for mids in itertools.permutations(others, n_mid):
                path = (s,) + mids + (t,)
                if all((path[j], path[j + 1]) in edge_set for j in range(len(path) - 1)):
                    paths.append(path)
        paths.sort(key=lambda q: (len(q), list(q)))
        opts = [None]
        for path in paths[:MAX_ROUTES]:
            for m in range(1, MAX_M + 1):
                opts.append((path, m))
        options.append(opts)

    def feasible(joint):
        load = {}
        for i, a in enumerate(joint):
            o = options[i][a]
            if o is None:
                continue
            path, m = o
            for j, v in enumerate(path):
                load[v] = load.get(v, 0) + (m if j == 0 or j == len(path) - 1 else 2 * m)
        return all(x <= R for x in load.values())

    joints = [j for j in itertools.product(*[range(len(o)) for o in options]) if feasible(j)]

    def pair_pmf(i, a):
        o = options[i][a]
        if o is None:
            return [1.0]
        path, m = o
        p = p_by_hop[len(path) - 1]
        return [binom_pmf(m, k, p) for k in range(m + 1)]

    pmfs = [[pair_pmf(i, a) for a in range(len(options[i]))] for i in range(K)]
    states = list(itertools.product(range(need + 1), repeat=K))

    def expect(state, joint, vnext):
        total = 0.0
        ranges = [range(len(pmfs[i][joint[i]])) for i in range(K)]
        for ks in itertools.product(*ranges):
            pr = 1.0
            for i in range(K):
                pr *= pmfs[i][joint[i]][ks[i]]
            if pr == 0.0:
                continue
            total += pr * vnext[tuple(max(state[i] - ks[i], 0) for i in range(K))]
        return total

    terminal = {st: float(sum(1 for n in st if n == 0)) for st in states}
    start = tuple([need] * K)

    # optimum
    v = dict(terminal)
    for t in range(T, 0, -1):
        todo = states if t > 1 else [start]
        v = {st: max(expect(st, j, v) for j in joints) for st in todo}
    opt = v[start]

    # hold value of one customer by slot-by-slot recursion (not by Binomial(m*L, p))
    hold_cache = {}

    def hold(i, a, n, L):
        if n == 0:
            return 1.0
        if L == 0:
            return 0.0
        key = (i, a, n, L)
        if key not in hold_cache:
            hold_cache[key] = sum(pk * hold(i, a, max(n - k, 0), L - 1)
                                  for k, pk in enumerate(pmfs[i][a]))
        return hold_cache[key]

    def hold_joint(state, joint, L):
        tot = hold(0, joint[0], state[0], L)
        for i in range(1, K):
            tot += hold(i, joint[i], state[i], L)
        return tot

    p2 = max(hold_joint(start, j, T) for j in joints)

    # rolling controller (joints are in lexicographic order; strict '>' keeps the first)
    u = dict(terminal)
    for t in range(T, 0, -1):
        L = T - t + 1
        todo = states if t > 1 else [start]
        nu = {}
        for st in todo:
            best, pick = -1.0, None
            for j in joints:
                val = hold_joint(st, j, L)
                if val > best:
                    best, pick = val, j
            nu[st] = expect(st, pick, u)
        u = nu
    p3 = u[start]
    return opt, p2, p3, len(joints)


# --------------------------------------------------------------------------------------
# modes
# --------------------------------------------------------------------------------------
def load_instances():
    with open(INSTANCES) as fh:
        return json.load(fh)


def mode_run(workers):
    insts = load_instances()
    # heaviest first so the pool stays balanced
    order = sorted(range(len(insts)),
                   key=lambda j: -(len(insts[j]["customers"]) * 100 + insts[j]["need"] * 10
                                   + insts[j]["node_memories"]))
    t0 = time.time()
    results = {}
    with Pool(workers) as pool:
        for done, res in enumerate(pool.imap_unordered(solve, [insts[j] for j in order],
                                                       chunksize=1), 1):
            results[res["id"]] = res
            if done % 20 == 0 or done == len(insts):
                print("%4d / %d  wall %.0f s  cpu so far %.0f s" % (
                    done, len(insts), time.time() - t0,
                    sum(r["cpu_s"] for r in results.values())), flush=True)
    ids = [inst["id"] for inst in insts]
    with open(OUT_VALUES, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "opt", "p2_static", "p3_rolling"])
        for i in ids:
            r = results[i]
            w.writerow([i, repr(r["opt"]), repr(r["p2_static"]), repr(r["p3_rolling"])])
    with open(OUT_DIAG, "w", newline="") as fh:
        cols = ["id", "n_customers", "need", "node_memories", "n_routes", "n_feasible",
                "n_ambiguous_states", "p3_exact_ties", "p3_tie_lo", "p3_tie_hi", "cpu_s"]
        w = csv.writer(fh)
        w.writerow(cols)
        for i in ids:
            r = results[i]
            w.writerow([repr(r[c]) if isinstance(r[c], float) else r[c] for c in cols])
    print("total cpu %.1f s, wall %.1f s, instances %d" % (
        sum(r["cpu_s"] for r in results.values()), time.time() - t0, len(results)))


def mode_one(iid):
    for inst in load_instances():
        if inst["id"] == iid:
            res = solve(inst)
            for k, v in res.items():
                print(k, repr(v))
            return
    print("no such id")


def read_values(path):
    with open(path, newline="") as fh:
        return {row["id"]: row for row in csv.DictReader(fh)}


def mode_selfcheck():
    insts = load_instances()
    mine = read_values(OUT_VALUES)
    chosen = []
    seen = {}
    for inst in insts:                      # up to two instances per (customers, need, R)
        key = (len(inst["customers"]), inst["need"], inst["node_memories"])
        if key in ((4, 2, 10), (4, 1, 10)):
            # slow for the naive enumeration: one instance of each, picked by hand
            # (s07_i29 has the fewest feasible joint choices in its group)
            if inst["id"] in ("s02_i17", "s07_i29"):
                chosen.append(inst)
            continue
        if seen.get(key, 0) < 2 and inst["id"].endswith(("_i03", "_i17")):
            seen[key] = seen.get(key, 0) + 1
            chosen.append(inst)
    lines = ["Brute-force enumeration (naive code path in verify_dp.py, mode selfcheck) "
             "versus independent_values.csv",
             "id, n_feasible, |d opt|, |d p2_static|, |d p3_rolling|, cpu_s"]
    worst = 0.0
    for inst in chosen:
        c0 = time.process_time()
        opt, p2, p3, nj = brute_force(inst)
        cpu = time.process_time() - c0
        row = mine[inst["id"]]
        d = [abs(opt - float(row["opt"])), abs(p2 - float(row["p2_static"])),
             abs(p3 - float(row["p3_rolling"]))]
        worst = max(worst, max(d))
        line = "%s, %d, %.3e, %.3e, %.3e, %.1f" % (inst["id"], nj, d[0], d[1], d[2], cpu)
        print(line, flush=True)
        lines.append(line)
    lines.append("instances checked: %d ; largest absolute difference: %.3e" % (len(chosen), worst))
    print(lines[-1])
    with open(OUT_SELF, "w") as fh:
        fh.write("\n".join(lines) + "\n")


ASSUMPTIONS = """\
Places where the specification left a choice open, and what was assumed
------------------------------------------------------------------------
 1. Orientation of a route. A path is written as a node sequence starting at the
    customer's first node s and ending at its second node t; "node sequence compared
    lexicographically" is applied to that s-to-t sequence.
 2. "At most 3 hops" means at most 3 edges, i.e. at most 4 nodes. A customer with only
    one such path has 6 options (nothing; route 0 with m = 1..5), with no route at all
    1 option. (No customer in the file has zero routes; see the route counts above.)
 3. The options m = 1..5 are offered whatever the value of R; infeasible ones are removed
    only by the node-capacity test on the joint choice.
 4. Capacity is tested on booked memories only: m at each end node, 2m at each
    intermediate node, summed over customers, at most R at every node. A customer on
    "nothing" books nothing. No other constraint (for instance on edges) is applied.
 5. A customer that already needs zero pairs may still be given any option. This cannot
    change `opt` or `p2_static`. For `p3_rolling` such a customer adds exactly 1 to the
    held-fixed value whatever its option, so under the tie rule it ends up on the
    smallest option index that the rest of the tuple allows.
 6. p_by_hop is looked up by the number of edges of the route actually used.
 7. P(Binomial(n, p) >= k) is computed as the correctly rounded sum (math.fsum) of
    math.comb(n, j) * p**j * (1-p)**(n-j) for j = k..n.
 8. Tie rule of the rolling controller. The held-fixed value of a joint choice is the
    sum of the customers' success probabilities, added in customer order in double
    precision; "maximising" means the largest such double, and the first maximiser in
    lexicographic order is taken (strict '>' comparisons only, no tolerance). This is the
    reading used for the reported `p3_rolling`. The specification does not say whether
    ties are to be judged in floating point or in exact arithmetic, and the two readings
    do NOT give the same controller on every instance: see the tie diagnostics above.
 9. `p2_static`: the single joint choice may leave some customers on "nothing"; the value
    is the maximum over all feasible joint choices of the sum of P(Binomial(m*T, p_h) >=
    need) (0 for "nothing").
10. In the first slot only the initial state (every customer needs `need`) is evaluated;
    in later slots all states are evaluated.
11. "Median within each block of 30 consecutive ids" is taken over the 30 instances
    sharing the prefix sXX (i00..i29); with 30 values the median is the mean of the 15th
    and 16th ordered values (statistics.median).
"""


def mode_compare():
    insts = load_instances()
    ids_all = [inst["id"] for inst in insts]
    mine = read_values(OUT_VALUES)
    diag = read_values(OUT_DIAG)
    first = read_values(FIRST)
    with open(FIRST, newline="") as fh:
        first_header = next(csv.reader(fh))
    metrics = ["opt", "p2_static", "p3_rolling"]
    out = []
    w = out.append
    w("Independent check of the dynamic-programme values")
    w("=================================================")
    w("written by verify_dp.py (mode compare) on %s" % time.strftime("%Y-%m-%d %H:%M:%S"))
    w("")
    w("Source files")
    w("  mine  : independent_values.csv (from verify_dp.py, written before the first")
    w("          implementation's file was opened), independent_diagnostics.csv")
    w("  first : first_implementation_values.csv, header = %s, %d rows" % (first_header, len(first)))
    w("")
    w("Coverage")
    w("  instances in instances.json                 : %d" % len(ids_all))
    w("  instances computed independently            : %d" % len(mine))
    by_group = {}
    for i in ids_all:
        if i in mine:
            k = (int(diag[i]["n_customers"]), int(diag[i]["need"]))
            by_group[k] = by_group.get(k, 0) + 1
    for k in sorted(by_group):
        w("    %d customers, need %d                      : %d" % (k[0], k[1], by_group[k]))
    w("  processor time of the independent run       : %.1f s (sum of per-instance CPU time,"
      % sum(float(diag[i]["cpu_s"]) for i in diag))
    w("                                                4 worker processes)")

    missing_cols = [m for m in metrics if m not in first_header]
    if "id" not in first_header or missing_cols:
        w("")
        w("CANNOT COMPARE: first file lacks expected columns %s" % (missing_cols or ["id"]))
        with open(OUT_CMP, "w") as fh:
            fh.write("\n".join(out) + "\n")
        print("\n".join(out))
        return

    def num(row, col):
        try:
            x = float(row[col])
        except (TypeError, ValueError):
            return None
        return x if math.isfinite(x) else None

    compared = [i for i in ids_all if i in mine and i in first
                and all(num(first[i], m) is not None for m in metrics)]
    only_mine = [i for i in ids_all if i in mine and i not in compared]
    only_first = [i for i in first if i not in mine]
    w("  instances compared (in both files, numeric) : %d" % len(compared))
    w("  in mine but not comparable in first         : %d %s" % (len(only_mine), only_mine[:20]))
    w("  in first but not in mine                    : %d %s" % (len(only_first), only_first[:20]))
    w("")
    w("Comparison, first implementation versus independent implementation")
    w("  metric       largest |difference|   instances > 1e-9   instances > 1e-12")
    disagree = {}
    for m in metrics:
        diffs = [(abs(float(mine[i][m]) - num(first[i], m)), i) for i in compared]
        big = [i for d, i in diffs if d > 1e-9]
        small = [i for d, i in diffs if d > 1e-12]
        disagree[m] = (big, small)
        dmax, imax = max(diffs)
        w("  %-11s  %.3e (%s)     %4d               %4d" % (m, dmax, imax, len(big), len(small)))
    w("")
    any_big = [m for m in metrics if disagree[m][0]]
    if any_big:
        w("  VERDICT: DISAGREEMENT on %s (%s instances beyond 1e-9); agreement on %s."
          % (", ".join(any_big), ", ".join(str(len(disagree[m][0])) for m in any_big),
             ", ".join(m for m in metrics if m not in any_big) or "nothing"))
    else:
        w("  VERDICT: all three quantities agree within 1e-9 on every compared instance.")
    w("")
    for m in metrics:
        big, small = disagree[m]
        if not big:
            w("  %s: no instance differs by more than 1e-9." % m)
        else:
            w("  %s: instances differing by more than 1e-9 (id, mine, first, mine - first):" % m)
            for i in big:
                a, b = float(mine[i][m]), num(first[i], m)
                w("    %s  mine %.17g  first %.17g  diff %+.3e" % (i, a, b, a - b))
        between = [i for i in small if i not in big]
        if between:
            w("  %s: instances differing by more than 1e-12 but not more than 1e-9:" % m)
            for i in between:
                a, b = float(mine[i][m]), num(first[i], m)
                w("    %s  mine %.17g  first %.17g  diff %+.3e" % (i, a, b, a - b))
    w("")

    # ---- tie diagnostics for the rolling controller (my own numbers) ---------------
    w("Tie diagnostics for p3_rolling (independent implementation only)")
    w("  For every (slot, state) the joint choices whose held-fixed value is within %g of"
      % TIE_TOL)
    w("  the maximum were collected. Three extra numbers per instance are in")
    w("  independent_diagnostics.csv: p3_exact_ties (ties among those choices judged in")
    w("  exact rational arithmetic, then lexicographically smallest), and p3_tie_lo /")
    w("  p3_tie_hi (smallest / largest value if ANY of those near-tied choices is taken).")
    n_amb = sum(1 for i in mine if int(diag[i]["n_ambiguous_states"]) > 0)
    wide = [i for i in ids_all if i in mine
            and float(diag[i]["p3_tie_hi"]) - float(diag[i]["p3_tie_lo"]) > 1e-9]
    exd = [i for i in ids_all if i in mine
           and abs(float(diag[i]["p3_exact_ties"]) - float(mine[i]["p3_rolling"])) > 1e-9]
    w("  instances with at least one state where near-tied choices act differently : %d" % n_amb)
    w("  instances where p3_tie_hi - p3_tie_lo > 1e-9                               : %d" % len(wide))
    if wide:
        w("    largest such width: %.3e" % max(
            float(diag[i]["p3_tie_hi"]) - float(diag[i]["p3_tie_lo"]) for i in wide))
    w("  instances where floating-point ties and exact ties give p3 differing > 1e-9: %d" % len(exd))
    if exd:
        w("    largest |p3_rolling - p3_exact_ties|: %.3e" % max(
            abs(float(diag[i]["p3_exact_ties"]) - float(mine[i]["p3_rolling"])) for i in exd))
        w("    id, p3_rolling (float ties, reported), p3_exact_ties, first implementation:")
        for i in exd:
            fv = num(first[i], "p3_rolling") if i in first else None
            w("    %s  %.17g  %.17g  %s" % (i, float(mine[i]["p3_rolling"]),
                                           float(diag[i]["p3_exact_ties"]),
                                           "%.17g" % fv if fv is not None else "n/a"))
    narrow = [i for i in compared if i not in wide]
    wide_c = [i for i in compared if i in wide]
    w("  p3_rolling against the first implementation, split by that width (the width was")
    w("  computed and written to disk before the first implementation's file was opened):")
    w("    width <= 1e-9: %d instances, largest |difference| %.3e, differing > 1e-9: %d" % (
        len(narrow),
        max(abs(float(mine[i]["p3_rolling"]) - num(first[i], "p3_rolling")) for i in narrow),
        sum(1 for i in narrow
            if abs(float(mine[i]["p3_rolling"]) - num(first[i], "p3_rolling")) > 1e-9)))
    if wide_c:
        w("    width >  1e-9: %d instances, largest |difference| %.3e, differing > 1e-9: %d" % (
            len(wide_c),
            max(abs(float(mine[i]["p3_rolling"]) - num(first[i], "p3_rolling")) for i in wide_c),
            sum(1 for i in wide_c
                if abs(float(mine[i]["p3_rolling"]) - num(first[i], "p3_rolling")) > 1e-9)))
    big3 = disagree["p3_rolling"][0]
    if big3:
        w("  For the p3_rolling instances that differ from the first implementation by > 1e-9:")
        w("    id, first, mine, p3_exact_ties, p3_tie_lo, p3_tie_hi, first within [lo, hi] "
          "(+-1e-9)?, first == p3_exact_ties (+-1e-9)?")
        for i in big3:
            fv = num(first[i], "p3_rolling")
            lo_, hi_ = float(diag[i]["p3_tie_lo"]), float(diag[i]["p3_tie_hi"])
            ex = float(diag[i]["p3_exact_ties"])
            w("    %s  %.17g  %.17g  %.17g  %.17g  %.17g  %s  %s" % (
                i, fv, float(mine[i]["p3_rolling"]), ex, lo_, hi_,
                "yes" if lo_ - 1e-9 <= fv <= hi_ + 1e-9 else "NO",
                "yes" if abs(fv - ex) <= 1e-9 else "no"))
    w("")

    # ---- gap of the rolling controller to the optimum (my own numbers) -------------
    def gap_stats(get_p3, ids):
        gaps = {i: (float(mine[i]["opt"]) - get_p3(i)) / float(mine[i]["opt"]) for i in ids}
        worst = max(gaps, key=gaps.get)
        blocks = {}
        for i in ids:
            blocks.setdefault(i.split("_")[0], []).append(gaps[i])
        med = {b: statistics.median(v) for b, v in blocks.items()}
        return gaps, worst, blocks, med

    w("Gap (opt - p3_rolling) / opt in the independent numbers, over the %d compared instances"
      % len(compared))
    gaps, worst, blocks, med = gap_stats(lambda i: float(mine[i]["p3_rolling"]), compared)
    w("  smallest opt over these instances                : %.6g" % min(
        float(mine[i]["opt"]) for i in compared))
    w("  largest gap                                      : %.6f %%  (%s: opt %.12g, p3 %.12g)"
      % (100 * gaps[worst], worst, float(mine[worst]["opt"]), float(mine[worst]["p3_rolling"])))
    bmax = max(med, key=med.get)
    w("  blocks: %d, sizes %s" % (len(blocks), sorted(set(len(v) for v in blocks.values()))))
    w("  largest of the block medians                     : %.6f %%  (block %s)"
      % (100 * med[bmax], bmax))
    w("  median gap per block (%):")
    names = sorted(med)
    for j in range(0, len(names), 6):
        w("    " + "   ".join("%s %.4f" % (b, 100 * med[b]) for b in names[j:j + 6]))
    w("  smallest gap                                     : %.3e (negative would mean p3 > opt)"
      % min(gaps.values()))
    # the same statistics from the first implementation's own opt and p3_rolling
    fg = {i: (num(first[i], "opt") - num(first[i], "p3_rolling")) / num(first[i], "opt")
          for i in compared}
    fworst = max(fg, key=fg.get)
    fblocks = {}
    for i in compared:
        fblocks.setdefault(i.split("_")[0], []).append(fg[i])
    fmed = {b: statistics.median(v) for b, v in fblocks.items()}
    fb = max(fmed, key=fmed.get)
    w("  same two figures from the FIRST implementation's : largest gap %.6f %% (%s), largest "
      "block median %.6f %% (block %s)" % (100 * fg[fworst], fworst, 100 * fmed[fb], fb))
    w("  largest |block median (mine) - block median (first)| over the 24 blocks: %.3e "
      "(as a fraction, not %%)" % max(abs(med[b] - fmed[b]) for b in med))
    gx, wx, _, mx = gap_stats(lambda i: float(diag[i]["p3_exact_ties"]), compared)
    bx = max(mx, key=mx.get)
    w("  same two figures with p3_exact_ties instead      : largest gap %.6f %% (%s), largest "
      "block median %.6f %% (block %s)" % (100 * gx[wx], wx, 100 * mx[bx], bx))
    w("")

    # ---- internal checks of the independent implementation -------------------------
    w("Internal checks of the independent implementation")
    viol = [i for i in mine if not (float(mine[i]["p2_static"]) <= float(mine[i]["p3_rolling"]) + 1e-12
                                    and float(mine[i]["p3_rolling"]) <= float(mine[i]["opt"]) + 1e-12
                                    and float(mine[i]["opt"]) <= int(diag[i]["n_customers"]) + 1e-12)]
    w("  p2_static <= p3_rolling <= opt <= number of customers violated in : %d instances" % len(viol))
    rc = {}
    for i in mine:
        for c in diag[i]["n_routes"].split("|"):
            rc[c] = rc.get(c, 0) + 1
    w("  customers by number of routes found: %s" % ", ".join(
        "%s route(s): %d" % (k, rc[k]) for k in sorted(rc)))
    w("  feasible joint choices per instance: min %d, max %d" % (
        min(int(diag[i]["n_feasible"]) for i in mine), max(int(diag[i]["n_feasible"]) for i in mine)))
    if os.path.exists(OUT_SELF):
        with open(OUT_SELF) as fh:
            last = fh.read().strip().splitlines()[-1]
        w("  brute-force enumeration (second, naive code path; selfcheck_bruteforce.txt): %s" % last)
    w("")
    w(ASSUMPTIONS)
    with open(OUT_CMP, "w") as fh:
        fh.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "run":
        mode_run(min(4, int(sys.argv[2])) if len(sys.argv) > 2 else 4)
    elif mode == "one":
        mode_one(sys.argv[2])
    elif mode == "selfcheck":
        mode_selfcheck()
    elif mode == "compare":
        mode_compare()
    else:
        print(__doc__)
