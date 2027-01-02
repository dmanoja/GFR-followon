#!/usr/bin/env python
"""Tests for dqn_supplement.py. Run: python test_dqn_supplement.py

These are the tests the frozen protocol names in its stopping rules (section 11):
  rule 1  the DQN: replay buffer, target network, masking, per-step exploration, stable seeds
  rule 2  the existing methods on toy pools with known answers
  rule 3  each re-stated method returns the same allocation as its original function in
          src/tournament.py, given the same random stream, where no route can run out
No test scores any method on held-out episodes.
"""
import math
import os
import random
import subprocess
import sys
import unittest

import torch

import dqn_supplement as D

T = D.T


def toy(rates, caps, hops=None, name="toy", test=None):
    """A partition with made-up routes. `rates[i]` of route i's episodes deliver, exactly."""
    n = len(rates)
    hops = hops or [2 + (i % 3) for i in range(n)]
    routes, keybits, fidelity, hopd, links, train, tst = [], {}, {}, {}, {}, {}, {}
    for i in range(n):
        nodes = [0] + [100 * (i + 1) + j for j in range(hops[i] - 1)] + [1]
        r = "-".join(str(x) for x in nodes)
        routes.append(r)
        hopd[r] = hops[i]
        fidelity[r] = T.predicted_fidelity(hops[i], swap=0.98)
        keybits[r] = T.secret_key_bits(fidelity[r])
        links[r] = {tuple(sorted(p)) for p in zip(nodes, nodes[1:])}
        k = round(rates[i] * caps[i])
        train[r] = {s: (s < k) for s in range(caps[i])}
        tst[r] = dict(test[i]) if test else {}
    return D.Partition(name, routes, keybits, fidelity, hopd, links, train, tst)


class CountingRandom(random.Random):
    """Counts the calls a method makes, so that 'one exploration draw at each step' and
    'batches from the transitions so far' can be checked."""

    def __init__(self, seed):
        super().__init__(seed)
        self.n_random = 0          # calls made by the method itself, not those inside choices()
        self.choices_calls = []
        self._inside = False

    def random(self):
        if not self._inside:
            self.n_random += 1
        return super().random()

    def getrandbits(self, k):      # defined so that choice() keeps using getrandbits, not random()
        return super().getrandbits(k)

    def choices(self, population, weights=None, *, cum_weights=None, k=1):
        self.choices_calls.append((len(population), k))
        self._inside = True
        try:
            return super().choices(population, weights, cum_weights=cum_weights, k=k)
        finally:
            self._inside = False


def run_dqn(part, budget, seed=0, rng=None, **settings):
    stream = D.MaskedStream(part, D.label_rng(f"t|stream|{seed}"))
    est = T.Estimates(part)
    probe = {}
    s = dict(lr=0.001, gsteps=1, gamma=0.9)
    s.update(settings)
    alloc = D.m_dqn(part, stream, est, budget, rng or D.label_rng(f"t|method|{seed}"),
                    torch_seed=seed, probe=probe, **s)
    return alloc, stream, est, probe


# ---------------------------------------------------------------- rule 1: the DQN

class TestDQN(unittest.TestCase):

    def setUp(self):
        self.part = toy([0.9, 0.5, 0.1, 0.5, 0.3, 0.7], [40] * 6)

    def test_replay_buffer_holds_every_transition(self):
        budget = 30
        alloc, stream, est, p = run_dqn(self.part, budget)
        routes = p["routes"]
        self.assertEqual(len(stream.log), budget)
        for t, (route, seed) in enumerate(stream.log):
            self.assertEqual(routes[int(p["A"][t])], route)
            delivered = self.part.train[route][seed]
            self.assertAlmostEqual(float(p["Rw"][t]),
                                   (1.0 if delivered else 0.0) * self.part.keybits[route], places=6)
        self.assertEqual(p["D"].tolist(), [0.0] * (budget - 1) + [1.0])
        for t in range(budget - 1):               # next state of t is the state of t + 1
            self.assertTrue(torch.equal(p["S2"][t], p["S"][t + 1]))
        self.assertAlmostEqual(float(p["S"][0][-1]), 1.0)
        self.assertAlmostEqual(float(p["S2"][budget - 1][-1]), 0.0)

    def test_batches_come_from_transitions_so_far(self):
        budget, gsteps = 12, 4
        rng = CountingRandom(5)
        run_dqn(self.part, budget, rng=rng, gsteps=gsteps)
        batch_calls = [c for c in rng.choices_calls if c[1] == D.BATCH]
        self.assertEqual(len(batch_calls), budget * gsteps)
        self.assertEqual([c[0] for c in batch_calls],
                         [t + 1 for t in range(budget) for _ in range(gsteps)])

    def test_state_contents(self):
        part = self.part
        est = T.Estimates(part)
        r0, r1 = part.routes[0], part.routes[1]
        est.record(r0, True); est.record(r0, False); est.record(r1, True)
        s = D.dqn_state(part, part.routes, est, 0.25)
        R = len(part.routes)
        self.assertEqual(s.shape[0], 4 * R + 1)
        self.assertAlmostEqual(float(s[0]), 2 / 40); self.assertAlmostEqual(float(s[1]), 1 / 40)
        self.assertAlmostEqual(float(s[R]), 1 / 40); self.assertAlmostEqual(float(s[R + 1]), 1 / 40)
        self.assertAlmostEqual(float(s[2 * R]), (1 + 0.5) / (2 + 1), places=6)
        self.assertAlmostEqual(float(s[2 * R + 1]), (1 + 0.5) / (1 + 1), places=6)
        self.assertAlmostEqual(float(s[2 * R + 2]), 0.5)            # not yet measured
        self.assertAlmostEqual(float(s[3 * R]), part.keybits[r0], places=6)
        self.assertAlmostEqual(float(s[-1]), 0.25)

    def test_target_network_is_separate_and_copied_every_20(self):
        same = lambda a, b: all(torch.equal(x, y) for x, y in
                                zip(a.state_dict().values(), b.state_dict().values()))
        _, _, _, p = run_dqn(self.part, 40)
        self.assertEqual(p["copies"], 2)
        self.assertTrue(same(p["net"], p["tgt"]))       # copied after measurement 40
        _, _, _, p = run_dqn(self.part, 30)
        self.assertEqual(p["copies"], 1)
        self.assertFalse(same(p["net"], p["tgt"]))      # 10 measurements of training since the copy
        _, _, _, p = run_dqn(self.part, 10)
        self.assertEqual(p["copies"], 0)

    def test_target_rule_uses_target_network_mask_and_last_step(self):
        R = 4
        tgt = D.make_net(4 * R + 1, R)
        with torch.no_grad():
            for prm in tgt.parameters():
                prm.zero_()
            tgt[-1].bias.copy_(torch.tensor([1.0, 5.0, 3.0, 2.0]))
        s2 = torch.zeros(3, 4 * R + 1)
        reward = torch.tensor([0.5, 0.5, 0.5])
        mask = torch.tensor([[True, True, True, True],      # all routes open: max is 5
                             [True, False, True, True],     # route 1 has run out: max is 3
                             [False, False, False, False]]) # nothing left
        done = torch.tensor([0.0, 0.0, 0.0])
        out = D.td_target(tgt, reward, s2, mask, done, 0.9)
        self.assertAlmostEqual(float(out[0]), 0.5 + 0.9 * 5.0, places=6)
        self.assertAlmostEqual(float(out[1]), 0.5 + 0.9 * 3.0, places=6)
        self.assertAlmostEqual(float(out[2]), 0.5, places=6)
        out = D.td_target(tgt, reward, s2, mask, torch.tensor([1.0, 1.0, 1.0]), 0.9)
        self.assertEqual([round(float(x), 6) for x in out], [0.5, 0.5, 0.5])   # last measurement

    def test_masking_no_route_measured_beyond_its_store(self):
        part = toy([1.0, 0.5, 0.5, 0.0], [2, 5, 5, 3])       # the best route has two episodes
        budget = part.store()                                  # 15: everything must be revealed
        for seed in range(5):
            alloc, stream, est, p = run_dqn(part, budget, seed=seed)
            self.assertEqual(stream.revealed, budget)
            self.assertEqual(len(set(stream.log)), budget)     # each episode once
            for r in part.routes:
                self.assertEqual(est.n[r], part.cap[r])
            for t in range(budget):                            # the stored mask matches the store
                left = {r: part.cap[r] for r in part.routes}
                for route, _ in stream.log[:t + 1]:
                    left[route] -= 1
                self.assertEqual(p["M2"][t].tolist(), [left[r] > 0 for r in part.routes])

    def test_exploration_is_per_step(self):
        for budget in (10, 25, 50, 100, 200):
            eps = [D.epsilon_at(t, budget) for t in range(budget)]
            self.assertAlmostEqual(eps[0], 1.0)
            self.assertTrue(all(a >= b for a, b in zip(eps, eps[1:])))
            self.assertAlmostEqual(D.epsilon_at(budget / 2, budget), 0.05)
            self.assertTrue(all(abs(e - 0.05) < 1e-12 for t, e in enumerate(eps) if t >= budget / 2))
            self.assertTrue(all(e > 0.05 for t, e in enumerate(eps) if t < budget / 2))
        budget = 200
        rng = CountingRandom(11)
        _, _, _, p = run_dqn(self.part, budget, rng=rng)
        self.assertEqual(rng.n_random, budget)                 # one exploration draw at every step
        self.assertEqual(p["eps"], [D.epsilon_at(t, budget) for t in range(budget)])
        first, last = p["explored"][:50], p["explored"][100:]
        self.assertGreater(sum(first) / 50, 0.5)
        self.assertLess(sum(last) / 100, 0.2)
        self.assertTrue(any(not e for e in p["explored"][:100]))   # greedy steps occur inside the decay

    def test_final_allocation_is_read_with_one_measurement_left_over_all_routes(self):
        part = toy([1.0, 0.5, 0.5, 0.0], [2, 5, 5, 3])
        budget = 12
        alloc, stream, est, p = run_dqn(part, budget)
        self.assertAlmostEqual(float(p["s_final"][-1]), 1.0 / budget)
        expect = D.dqn_state(part, part.routes, est, 1.0 / budget)
        self.assertTrue(torch.equal(p["s_final"], expect))
        best = part.routes[int(p["q_final"].argmax())]         # no mask: an allocation is not a measurement
        self.assertEqual(alloc, {best: 1.0})

    def test_stable_seeds(self):
        self.assertEqual(D.label_int("generated|0"),
                         int.from_bytes(__import__("hashlib").sha256(b"generated|0").digest()[:8], "big"))
        a1, s1 = D.run_one(self.part, "dqn", 3, 25, dict(lr=0.001, gsteps=4, gamma=0.99))
        a2, s2 = D.run_one(self.part, "dqn", 3, 25, dict(lr=0.001, gsteps=4, gamma=0.99))
        self.assertEqual(a1, a2); self.assertEqual(s1.log, s2.log)
        a3, s3 = D.run_one(self.part, "dqn", 4, 25, dict(lr=0.001, gsteps=4, gamma=0.99))
        self.assertNotEqual(s1.log, s3.log)

    def test_results_do_not_depend_on_python_hash_seed(self):
        code = ("import dqn_supplement as D, json, hashlib\n"
                "P = D.generated_partition(7, D.build_partitions()['WS-30'])\n"
                "out = []\n"
                "for m in D.METHODS:\n"
                "    a, s = D.run_one(P, m, 1, 25, dict(lr=0.001, gsteps=1, gamma=0.9))\n"
                "    out.append([m, sorted(a.items()), s.log])\n"
                "print(hashlib.sha256(json.dumps(out).encode()).hexdigest())\n")
        seen = set()
        for hs in ("0", "1", "12345"):
            env = dict(os.environ, PYTHONHASHSEED=hs)
            r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                               env=env, cwd=os.path.dirname(os.path.abspath(__file__)))
            self.assertEqual(r.returncode, 0, r.stderr)
            seen.add(r.stdout.strip())
        self.assertEqual(len(seen), 1)

    def test_dqn_finds_an_obvious_best_route(self):
        """Sanity only: one route always delivers, the others never do, equal key bits."""
        part = toy([0.0, 0.0, 1.0, 0.0, 0.0], [40] * 5, hops=[3] * 5)
        hits = 0
        for seed in range(10):
            alloc, _ = D.run_one(part, "dqn", seed, 100, dict(lr=0.001, gsteps=4, gamma=0.99))
            hits += alloc == {part.routes[2]: 1.0}
        self.assertGreaterEqual(hits, 8)


# ---------------------------------------------------------------- rule 2: known answers

class TestKnownAnswers(unittest.TestCase):

    def setUp(self):
        self.part = toy([0.2, 0.8, 0.5, 0.6, 0.0], [10, 5, 4, 10, 6], hops=[2, 3, 3, 2, 4])

    def jeffreys_value(self, part, r):
        k = sum(part.train[r].values()); n = part.cap[r]
        return (k + 0.5) / (n + 1.0) * part.keybits[r]

    def test_shortest_path_uses_no_measurement(self):
        alloc, stream = D.run_one(self.part, "shortest_path", 0, 10)
        self.assertEqual(stream.revealed, 0)
        self.assertEqual(alloc, {self.part.routes[0]: 0.5, self.part.routes[3]: 0.5})

    def test_full_budget_reveals_every_episode_once_and_gives_the_known_allocation(self):
        part = self.part
        budget = part.store()
        best = max(part.routes, key=lambda r: self.jeffreys_value(part, r))
        for m in ("exhaustive_greedy", "epsilon_greedy", "ucb1", "thompson"):
            for seed in range(3):
                alloc, stream = D.run_one(part, m, seed, budget)
                self.assertEqual(len(set(stream.log)), budget, m)
                self.assertEqual(alloc, {best: 1.0}, m)
        for seed in range(3):
            alloc, stream = D.run_one(part, "qlearning", seed, budget)
            self.assertEqual(len(set(stream.log)), budget)
            self.assertEqual(len(alloc), 1)
        for a in D.GFR_DIALS:
            alloc, stream = D.run_one(part, f"gfr_a{a}", 0, budget)
            self.assertEqual(len(set(stream.log)), budget)
            w = {r: math.exp(a * self.jeffreys_value(part, r) + 20.0 * part.fidelity[r] - 0.1 * 0.35)
                 for r in part.routes}
            tot = sum(w.values())
            for r in part.routes:
                self.assertAlmostEqual(alloc[r], w[r] / tot, places=12)

    def test_no_method_measures_a_route_beyond_its_store(self):
        part = toy([1.0, 0.5, 0.4, 0.0], [2, 6, 5, 4], hops=[2, 3, 3, 4])
        for m in D.METHODS:
            if m in ("shortest_path", "dqn"):
                continue
            for budget in (8, 12, part.store()):
                for seed in range(4):
                    alloc, stream = D.run_one(part, m, seed, budget)   # the stream raises on a 3rd draw
                    self.assertEqual(stream.revealed, budget)
                    counts = {r: sum(1 for x, _ in stream.log if x == r) for r in part.routes}
                    self.assertTrue(all(counts[r] <= part.cap[r] for r in part.routes), (m, counts))

    def test_stream_raises_rather_than_invent_an_outcome(self):
        part = toy([1.0, 0.5], [1, 3])
        s = D.MaskedStream(part, random.Random(0))
        s.draw(part.routes[0])
        with self.assertRaises(RuntimeError):
            s.draw(part.routes[0])

    def test_ucb1_measures_each_route_once_first(self):
        alloc, stream = D.run_one(self.part, "ucb1", 0, 8)
        self.assertEqual([r for r, _ in stream.log[:5]], self.part.routes)

    def test_every_method_meets_the_same_episodes_in_the_same_order(self):
        part = self.part
        a = D.MaskedStream(part, D.label_rng("stream|toy|3|25"))
        b = D.MaskedStream(part, D.label_rng("stream|toy|3|25"))
        self.assertEqual(a.unused, b.unused)
        logs = {}
        for m in D.METHODS:
            if m == "shortest_path":
                continue
            _, stream = D.run_one(part, m, 3, 25, dict(lr=0.001, gsteps=1, gamma=0.9))
            per_route = {r: [s for x, s in stream.log if x == r] for r in part.routes}
            logs[m] = per_route
        ref = D.MaskedStream(part, D.label_rng("stream|toy|3|25")).unused
        for m, per_route in logs.items():
            for r in part.routes:                       # a prefix of the one fixed order
                order = list(reversed(ref[r]))
                self.assertEqual(per_route[r], order[:len(per_route[r])], m)

    def test_budget_beyond_the_store_is_refused(self):
        with self.assertRaises(ValueError):
            D.run_one(self.part, "thompson", 0, self.part.store() + 1)

    def test_scoring_by_hand_and_against_the_thesis_function(self):
        part = self.part
        r0, r1, r2 = part.routes[:3]
        rate = {r: 0.0 for r in part.routes}; rate.update({r0: 0.5, r1: 0.25, r2: 1.0})
        alloc = {r0: 0.5, r1: 0.3, r2: 0.2}
        want = 0.5 * 0.5 * part.keybits[r0] + 0.3 * 0.25 * part.keybits[r1] + 0.2 * 1.0 * part.keybits[r2]
        self.assertAlmostEqual(D.value_calm(alloc, rate, part.keybits), want, places=12)
        self.assertAlmostEqual(D.value_calm({r2: 1.0}, rate, part.keybits), part.keybits[r2], places=12)

        class FakePool:
            value = {r: rate[r] * part.keybits[r] for r in part.routes}
            links = part.links
        self.assertAlmostEqual(D.value_robust(alloc, rate, part.keybits, part.links),
                               T.value_robust(alloc, FakePool), places=12)
        self.assertAlmostEqual(D.value_calm(alloc, rate, part.keybits), T.value_calm(alloc, FakePool), places=12)
        self.assertEqual(D.value_robust({r2: 1.0}, rate, part.keybits, part.links), 0.0)
        # toy routes share no link, so the worst single failure removes the largest term
        terms = [0.5 * 0.5 * part.keybits[r0], 0.3 * 0.25 * part.keybits[r1], 0.2 * part.keybits[r2]]
        self.assertAlmostEqual(D.value_robust(alloc, rate, part.keybits, part.links),
                               sum(terms) - max(terms), places=12)

    def test_held_out_episodes_play_no_part_in_any_run(self):
        base = toy([0.2, 0.8, 0.5, 0.6, 0.0], [10, 5, 4, 10, 6], hops=[2, 3, 3, 2, 4],
                   test=[{0: True}] * 5)
        other = toy([0.2, 0.8, 0.5, 0.6, 0.0], [10, 5, 4, 10, 6], hops=[2, 3, 3, 2, 4],
                    test=[{0: False, 1: False}] * 5)
        for m in D.METHODS:
            a, s = D.run_one(base, m, 2, 20, dict(lr=0.001, gsteps=1, gamma=0.9))
            b, t = D.run_one(other, m, 2, 20, dict(lr=0.001, gsteps=1, gamma=0.9))
            self.assertEqual(a, b, m); self.assertEqual(s.log, t.log, m)


# ---------------------------------------------------------------- rule 3: agreement with the originals

ORIGINAL = dict(T.ROUTERS)


def original(method):
    if method.startswith("gfr_a"):
        return T.router_gfr, dict(alpha=float(method[5:]))
    return ORIGINAL[method], {}


class TestAgreementWithOriginals(unittest.TestCase):

    def check(self, part, budgets, seeds):
        for r in part.routes:
            self.assertGreaterEqual(part.cap[r], max(budgets))     # no route can run out
        n = 0
        for method in D.METHODS:
            if method == "dqn":
                continue
            fn_new, kw_new = D.METHODS[method]
            fn_old, kw_old = original(method)
            for budget in budgets:
                for seed in seeds:
                    def go(fn, kw):
                        stream = D.MaskedStream(part, D.label_rng(f"stream|{part.name}|{seed}|{budget}"))
                        est = T.Estimates(part)
                        rng = D.label_rng(f"method|{part.name}|{method}|{seed}|{budget}")
                        return fn(part, stream, est, budget, rng, **kw), stream.log
                    new, old = go(fn_new, kw_new), go(fn_old, kw_old)
                    self.assertEqual(new[1], old[1], (method, budget, seed))
                    self.assertEqual(new[0], old[0], (method, budget, seed))
                    n += 1
        return n

    def test_toy_pool_at_every_budget(self):
        part = toy([0.1, 0.9, 0.5, 0.6, 0.3, 0.7, 0.2, 0.45], [200] * 8,
                   hops=[2, 3, 3, 2, 4, 3, 2, 4], name="toy200")
        self.assertEqual(self.check(part, D.BUDGETS, range(5)), 10 * 5 * 5)

    def test_stored_partitions_at_budget_10(self):
        """At budget 10 no route of WS-30 or ER-20 can run out (ten training episodes each).
        Allocations are compared, not scored."""
        P = D.build_partitions()
        for name in ("WS-30", "ER-20", "WS-30-swapped"):
            self.check(P[name], [10], range(10))


# ---------------------------------------------------------------- partitions and generated networks

class TestPartitions(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.pools = D.load_pools()
        cls.P = D.build_partitions(cls.pools)

    def test_shapes_and_seeds(self):
        P = self.P
        a, b = list(range(42, 52)), list(range(52, 62))
        self.assertEqual((len(P["WS-30"].routes), P["WS-30"].train_seeds, P["WS-30"].test_seeds), (30, a, b))
        self.assertEqual((len(P["ER-20"].routes), P["ER-20"].train_seeds, P["ER-20"].test_seeds), (20, a, b))
        self.assertEqual((len(P["ER-67"].routes), P["ER-67"].train_seeds, P["ER-67"].test_seeds),
                         (67, [42, 43, 44, 45], [46, 47, 48, 49]))
        self.assertEqual((P["WS-30-swapped"].train_seeds, P["WS-30-swapped"].test_seeds), (b, a))
        self.assertEqual([P[n].store() for n in ("WS-30", "ER-20", "ER-67")], [300, 200, 268])
        for p in P.values():
            for r in p.routes:
                self.assertEqual(sorted(p.train[r]), p.train_seeds)
                self.assertEqual(sorted(p.test[r]), p.test_seeds)
                self.assertFalse(set(p.train[r]) & set(p.test[r]))

    def test_episodes_are_the_stored_ones(self):
        for name, key in (("WS-30", "WS"), ("ER-20", "ER"), ("ER-67", "ER")):
            p, pool = self.P[name], self.pools[key]
            for r in p.routes:
                for s, v in list(p.train[r].items()) + list(p.test[r].items()):
                    self.assertIs(v, pool.episodes[r][s])
                self.assertEqual(p.keybits[r], pool.keybits[r])
        self.assertEqual(set(self.P["ER-67"].routes), set(self.pools["ER"].eligible))

    def test_generated_networks(self):
        base = self.P["WS-30"]
        g1, g1b, g2 = D.generated_partition(1, base), D.generated_partition(1, base), D.generated_partition(2, base)
        self.assertEqual(g1.true_rate, g1b.true_rate); self.assertEqual(g1.train, g1b.train)
        self.assertNotEqual(g1.true_rate, g2.true_rate)
        self.assertEqual(g1.routes, base.routes); self.assertEqual(g1.keybits, base.keybits)
        self.assertTrue(all(0.0 <= v < 1.0 for v in g1.true_rate.values()))
        self.assertTrue(all(len(g1.train[r]) == 10 for r in g1.routes))
        self.assertTrue(all(not g1.test[r] for r in g1.routes))        # no stored episode inside
        rates = [v for k in range(50) for v in D.generated_partition(k, base).true_rate.values()]
        self.assertAlmostEqual(sum(rates) / len(rates), 0.5, delta=0.03)

    def test_search_order_is_the_protocol_order(self):
        self.assertEqual(D.SETTINGS[0], dict(lr=0.001, gsteps=4, gamma=0.99))
        self.assertEqual(D.SETTINGS[1], dict(lr=0.001, gsteps=4, gamma=0.9))
        self.assertEqual(D.SETTINGS[2], dict(lr=0.001, gsteps=1, gamma=0.99))
        self.assertEqual(D.SETTINGS[4], dict(lr=0.0003, gsteps=4, gamma=0.99))
        self.assertEqual(D.SETTINGS[7], dict(lr=0.0003, gsteps=1, gamma=0.9))
        self.assertEqual(len(D.SETTINGS), 8)


# ---------------------------------------------------------------- the analysis functions

class TestAnalysis(unittest.TestCase):

    def setUp(self):
        import numpy as np
        import dqn_supplement_analysis as A
        self.np, self.A = np, A

    def test_gain_and_tie_rule(self):
        A = self.A
        self.assertAlmostEqual(A.gain(0.6, 0.4), 0.5)
        self.assertAlmostEqual(A.gain(0.3, 0.4), -0.25)
        self.assertEqual(A.gain(0.1, 0.0), float("inf"))
        self.assertTrue(A.gain(0.0, 0.0) != A.gain(0.0, 0.0))
        self.assertEqual(A.pick(dict(a=1.0, b=1.0, c=0.5), ["a", "b", "c"]), "a")    # tie: first named
        self.assertEqual(A.pick(dict(a=1.0, b=1.1, c=0.5), ["a", "b", "c"]), "b")

    def test_resampling_and_interval(self):
        np, A = self.np, self.A
        rng = np.random.default_rng(0)
        Xc = rng.random((10, 10)) + 0.5
        same = A.interval(A.resample(Xc, Xc, np.random.default_rng(1), n=500))
        self.assertEqual((same["lo"], same["hi"], same["p"]), (0.0, 0.0, 1.0))
        up = A.interval(A.resample(1.5 * Xc, Xc, np.random.default_rng(1), n=500))
        self.assertAlmostEqual(up["lo"], 0.5); self.assertAlmostEqual(up["hi"], 0.5); self.assertEqual(up["p"], 0.0)
        Xs = Xc + rng.normal(0, 0.3, (10, 10))
        both = A.interval(A.resample(Xs, Xc, np.random.default_rng(2), n=2000))
        algo = A.interval(A.resample(Xs, Xc, np.random.default_rng(2), heldout=False, n=2000))
        self.assertLess(both["lo"], both["hi"]); self.assertLess(algo["lo"], algo["hi"])
        point = A.gain(Xs.mean(), Xc.mean())
        self.assertTrue(both["lo"] <= point <= both["hi"])
        v = np.arange(1001, dtype=float) - 100.0               # order statistics at 2.5% and 97.5%
        iv = A.interval(v)
        self.assertEqual((iv["lo"], iv["hi"]), (-75.0, 875.0))
        self.assertAlmostEqual(iv["p"], 2 * 101 / 1001)        # twice the smaller tail share
        self.assertEqual(A.interval(np.arange(1001, dtype=float) - 500.0)["p"], 1.0)   # never above 1

    def test_cohen_d(self):
        np, A = self.np, self.A
        d = np.array([1.0, 2.0, 3.0, 4.0])
        self.assertAlmostEqual(A.cohen_d(d), 2.5 / np.std(d, ddof=1))
        self.assertEqual(A.cohen_d(np.array([1.0, 1.0, 1.0])), float("inf"))

    def test_per_seed_values_average_to_the_score(self):
        part = toy([0.5, 0.5, 0.5], [4, 4, 4], hops=[2, 3, 3],
                   test=[{0: True, 1: False, 2: True}, {0: False, 1: False, 2: True}, {0: True, 1: True, 2: True}])
        part.test_seeds = [0, 1, 2]
        alloc = {part.routes[0]: 0.5, part.routes[1]: 0.25, part.routes[2]: 0.25}
        m = self.A.per_seed_matrix(part, alloc)
        self.assertEqual(len(m), 3)
        self.assertAlmostEqual(float(m.mean()), D.value_calm(alloc, part.test_rate, part.keybits), places=12)


if __name__ == "__main__":
    unittest.main(verbosity=1)
