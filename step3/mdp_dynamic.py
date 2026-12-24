"""Follow-on study, step 3: the dynamic problem solved exactly on a network small enough to list every state.

Requests of several classes arrive at random (Poisson). An accepted request holds its memories for a random time
(exponential, mean 1 s) and earns a fixed value. On each arrival the controller accepts it on one of its routes or
rejects it. This is a continuous-time Markov decision process with average reward; it is solved exactly by relative
value iteration on the uniformized chain (Puterman, Markov Decision Processes, 1994, the average-reward chapters;
cited from memory, the edition and section not re-checked). No learning anywhere.
"""
import itertools

import numpy as np


class Model:
    def __init__(self, classes, capacity, mu=1.0):
        """classes: list of dict(name, rate, value, routes=[{resource: units}, ...]); capacity: {resource: units}."""
        self.classes, self.capacity, self.mu = classes, dict(capacity), mu
        self.slots = [(c, r) for c, cl in enumerate(classes) for r in range(len(cl["routes"]))]
        self.res = sorted(capacity)
        self.use = np.array([[self.classes[c]["routes"][r].get(q, 0) for q in self.res] for c, r in self.slots])
        self.cap = np.array([capacity[q] for q in self.res])
        # list every feasible state
        zero = tuple([0] * len(self.slots))
        self.states, self.index, frontier = [zero], {zero: 0}, [zero]
        while frontier:
            nxt = []
            for s in frontier:
                for i in range(len(self.slots)):
                    t = list(s); t[i] += 1; t = tuple(t)
                    if t not in self.index and np.all(np.dot(t, self.use) <= self.cap):
                        self.index[t] = len(self.states); self.states.append(t); nxt.append(t)
            frontier = nxt
        self.n = len(self.states)
        self.S = np.array(self.states)
        self.free = self.cap[None, :] - self.S @ self.use            # free units per state and resource
        self.up = np.full((self.n, len(self.slots)), -1, dtype=int)  # state after accepting on slot i
        self.down = np.full((self.n, len(self.slots)), -1, dtype=int)
        for a, s in enumerate(self.states):
            for i in range(len(self.slots)):
                t = list(s); t[i] += 1
                self.up[a, i] = self.index.get(tuple(t), -1)
                if s[i] > 0:
                    t = list(s); t[i] -= 1
                    self.down[a, i] = self.index[tuple(t)]
        self.lam = np.array([cl["rate"] for cl in classes], dtype=float)
        self.val = np.array([cl["value"] for cl in classes], dtype=float)
        self.unif = self.lam.sum() + self.mu * self.S.sum(axis=1).max() + 1e-9

    # ---- policies: array [state, class] -> slot index, or -1 for reject ----------------------------------
    def slots_of(self, c):
        return [i for i, (cc, _) in enumerate(self.slots) if cc == c]

    def policy_accept_all(self, order=None):
        return self.policy_reserve(order=order, reserve=0, restricted=(), protected=())

    def policy_reserve(self, order=None, reserve=0, restricted=(), protected=()):
        """Accept on the first route (in 'order') that fits; a restricted class may use a route touching a
        protected resource only if at least 'reserve' units of it stay free afterwards (trunk reservation)."""
        pol = np.full((self.n, len(self.classes)), -1, dtype=int)
        prot = [self.res.index(q) for q in protected]
        for c, cl in enumerate(self.classes):
            sl = self.slots_of(c)
            if order and cl["name"] in order:
                sl = [sl[r] for r in order[cl["name"]]]
            for a in range(self.n):
                for i in sl:
                    if self.up[a, i] < 0:
                        continue
                    if cl["name"] in restricted:
                        after = self.free[a] - self.use[i]
                        if any(self.use[i][q] > 0 and after[q] < reserve for q in prot):
                            continue
                    pol[a, c] = i
                    break
        return pol

    # ---- exact evaluation of one policy ------------------------------------------------------------------
    def evaluate(self, pol):
        """Long-run value earned per second under a fixed policy (stationary distribution, linear solve)."""
        q = np.zeros((self.n, self.n))
        rew = np.zeros(self.n)
        for a in range(self.n):
            for c in range(len(self.classes)):
                i = pol[a, c]
                if i >= 0:
                    q[a, self.up[a, i]] += self.lam[c]
                    rew[a] += self.lam[c] * self.val[c]
            for i in range(len(self.slots)):
                if self.down[a, i] >= 0:
                    q[a, self.down[a, i]] += self.mu * self.S[a, i]
            q[a, a] -= q[a].sum()
        # restrict to the states reachable from empty under this policy
        reach, stack = {0}, [0]
        while stack:
            a = stack.pop()
            for b in np.nonzero(q[a] > 0)[0]:
                if b not in reach:
                    reach.add(int(b)); stack.append(int(b))
        idx = sorted(reach)
        qq = q[np.ix_(idx, idx)]
        m = np.vstack([qq.T, np.ones(len(idx))])
        rhs = np.zeros(len(idx) + 1); rhs[-1] = 1.0
        pi, *_ = np.linalg.lstsq(m, rhs, rcond=None)
        return float(pi @ rew[idx])

    # ---- exact optimum ------------------------------------------------------------------------------------
    def optimal(self, tol=1e-10, max_iter=2_000_000):
        h = np.zeros(self.n)
        lam, mu, u = self.lam, self.mu, self.unif
        dep = mu * self.S / u                                   # [state, slot]
        stay = 1.0 - lam.sum() / u - dep.sum(axis=1)
        for it in range(max_iter):
            new = stay * h
            for i in range(len(self.slots)):
                ok = self.down[:, i] >= 0
                new[ok] += dep[ok, i] * h[self.down[ok, i]]
            for c in range(len(self.classes)):
                best = h.copy()
                for i in self.slots_of(c):
                    ok = self.up[:, i] >= 0
                    cand = np.full(self.n, -np.inf)
                    cand[ok] = self.val[c] + h[self.up[ok, i]]
                    best = np.maximum(best, cand)
                new += (lam[c] / u) * best
            diff = new - h
            h = new - new[0]
            if diff.max() - diff.min() < tol:
                break
        gain = 0.5 * (diff.max() + diff.min()) * u
        pol = np.full((self.n, len(self.classes)), -1, dtype=int)
        for c in range(len(self.classes)):
            best = h.copy()
            for i in self.slots_of(c):
                ok = self.up[:, i] >= 0
                cand = np.full(self.n, -np.inf)
                cand[ok] = self.val[c] + h[self.up[ok, i]]
                better = cand > best + 1e-12
                pol[better, c] = i
                best = np.maximum(best, cand)
        return float(gain), pol
