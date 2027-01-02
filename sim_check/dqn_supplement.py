#!/usr/bin/env python
"""Thesis supplement: a route-level DQN comparison on the stored episodes of Experiment 3.

Implements protocol/Thesis_Supplement_DQN_Comparison_PreSpecification_2027-01-01.md
(frozen, SHA-256 539442a5...) and protocol/Thesis_Supplement_DQN_Comparison_Addendum_1_2027-01-01.md.

Nothing here simulates a network. Every measurement reveals one STORED training episode.
The thesis repository is read and not written: `src/tournament.py` is imported for the stored
pools, the key-bit formula and the `Estimates` class, and its router functions are used only by
the tests, to check that the re-stated methods below agree with them.

Commands
    python dqn_supplement.py search     # choose three DQN settings on 200 generated networks
    python dqn_supplement.py run        # the one supplementary run on stored episodes
"""
import argparse
import csv
import hashlib
import json
import math
import os
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
GI = HERE.parents[1]
sys.path.insert(0, str(GI / "src"))
import tournament as T  # noqa: E402  (thesis code, read only)

OUT = Path(os.environ.get("DQN_SUPPLEMENT_OUT", HERE / "out_dqn"))   # the variable is for dry runs of the analysis only
POOL_DIRS = {
    "WS": GI / "data" / "grid" / "ws_20n_seed42" / "5-8" / "t2_0.1_memo10_swap0.98",
    "ER": GI / "data" / "grid" / "er_20n_seed42" / "9-11" / "t2_0.1_memo10_swap0.98",
}
BUDGETS = [10, 25, 50, 100, 200]
ALGO_SEEDS = list(range(10))
GFR_DIALS = [0.1, 1.0, 3.0, 10.0]
# The eight settings of the search, in the order fixed by the protocol (section 5.2).
SETTINGS = [dict(lr=lr, gsteps=g, gamma=d)
            for lr in (0.001, 0.0003) for g in (4, 1) for d in (0.99, 0.9)]
N_GENERATED = 200
TARGET_COPY_EVERY = 20
BATCH = 32
EPS_START, EPS_END = 1.0, 0.05


# --------------------------------------------------------------------------
# Seeds: every stream comes from SHA-256 of a text label. Python's hash() is not used.
# --------------------------------------------------------------------------

def label_int(label):
    return int.from_bytes(hashlib.sha256(label.encode("utf-8")).digest()[:8], "big")


def label_rng(label):
    return random.Random(label_int(label))


# --------------------------------------------------------------------------
# Data partitions
# --------------------------------------------------------------------------

class Partition:
    """Routes of one network with their training and held-out episodes.

    It carries the attributes the thesis routers and `Estimates` read from a pool
    (eligible, keybits, fidelity, hops), so that the original functions can be run
    on it in the tests.
    """

    def __init__(self, name, routes, keybits, fidelity, hops, links, train, test,
                 train_seeds=(), test_seeds=()):
        self.name = name
        self.routes = list(routes)
        self.eligible = list(routes)
        self.keybits = {r: keybits[r] for r in routes}
        self.fidelity = {r: fidelity[r] for r in routes}
        self.hops = {r: hops[r] for r in routes}
        self.links = {r: links[r] for r in routes}
        self.train = {r: dict(train[r]) for r in routes}   # seed -> delivered
        self.test = {r: dict(test[r]) for r in routes}
        self.train_seeds = list(train_seeds)
        self.test_seeds = list(test_seeds)
        self.cap = {r: len(self.train[r]) for r in routes}
        self.train_rate = {r: _mean(self.train[r].values()) for r in routes}
        self.test_rate = {r: _mean(self.test[r].values()) for r in routes}

    def store(self):
        return sum(self.cap.values())


def _mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else float("nan")


def load_pools():
    return {k: T.Pool(str(v)) for k, v in POOL_DIRS.items()}


def make_partition(name, pool, routes, train_seeds, test_seeds):
    for r in routes:
        if r not in pool.eligible:
            raise ValueError(f"{name}: route {r} is not eligible in the stored pool")
        missing = [s for s in list(train_seeds) + list(test_seeds) if s not in pool.episodes[r]]
        if missing:
            raise ValueError(f"{name}: route {r} lacks seeds {missing}")
    train = {r: {s: pool.episodes[r][s] for s in train_seeds} for r in routes}
    test = {r: {s: pool.episodes[r][s] for s in test_seeds} for r in routes}
    return Partition(name, routes, pool.keybits, pool.fidelity, pool.hops, pool.links,
                     train, test, train_seeds, test_seeds)


def build_partitions(pools=None):
    """The partitions of protocol section 3, plus the swapped halves of WS-30."""
    pools = pools or load_pools()
    ws, er = pools["WS"], pools["ER"]
    a, b = list(range(42, 52)), list(range(52, 62))
    deep = [r for r in er.eligible if er.n_seeds(r) == 20]
    if len(ws.eligible) != 30 or len(er.eligible) != 67 or len(deep) != 20:
        raise ValueError("the stored pools do not have the shape the protocol records")
    return {
        "WS-30": make_partition("WS-30", ws, list(ws.eligible), a, b),
        "ER-20": make_partition("ER-20", er, deep, a, b),
        "ER-67": make_partition("ER-67", er, list(er.eligible),
                                list(range(42, 46)), list(range(46, 50))),
        "WS-30-swapped": make_partition("WS-30-swapped", ws, list(ws.eligible), b, a),
    }


def generated_partition(k, base):
    """Generated network k: the routes and key bits of `base`, delivery rates uniform on (0, 1),
    ten episodes a route. Used only to choose three DQN settings (protocol section 5.2)."""
    rng = label_rng(f"generated|{k}")
    train, true_rate = {}, {}
    for r in base.routes:
        p = rng.random()
        true_rate[r] = p
        train[r] = {i: (rng.random() < p) for i in range(10)}
    part = Partition(f"generated|{k}", base.routes, base.keybits, base.fidelity, base.hops,
                     base.links, train, {r: {} for r in base.routes})
    part.true_rate = true_rate
    return part


# --------------------------------------------------------------------------
# Measurement: one stored training episode, without replacement, no fitted draws
# --------------------------------------------------------------------------

class MaskedStream:
    def __init__(self, part, rng):
        self.part = part
        self.unused = {}
        for r in part.routes:
            seeds = sorted(part.train[r])
            rng.shuffle(seeds)
            self.unused[r] = seeds
        self.revealed = 0
        self.log = []

    def left(self, route):
        return len(self.unused[route])

    def available(self, routes):
        return [r for r in routes if self.unused[r]]

    def draw(self, route):
        if not self.unused[route]:
            raise RuntimeError(f"route {route} has no training episodes left")
        seed = self.unused[route].pop()
        self.revealed += 1
        self.log.append((route, seed))
        return self.part.train[route][seed]


# --------------------------------------------------------------------------
# Scoring
# --------------------------------------------------------------------------

def value_calm(alloc, rate, keybits):
    return sum(w * rate[r] * keybits[r] for r, w in alloc.items())


def value_robust(alloc, rate, keybits, links):
    """Value under the worst single link failure, allocation fixed in advance
    (the definition of `value_robust` in the thesis code, on the given rates)."""
    all_links = sorted({l for r in alloc for l in links[r]})
    if not all_links:
        return 0.0
    return min(sum(w * rate[r] * keybits[r] for r, w in alloc.items() if l not in links[r])
               for l in all_links)


# --------------------------------------------------------------------------
# The ten methods of Experiment 3, re-stated. Each rule is that of src/tournament.py
# except that a measurement is chosen among routes that still have episodes.
# The final allocation is over all routes, as in the original.
# --------------------------------------------------------------------------

def m_shortest_path(part, stream, est, budget, rng, **kw):
    shortest = min(part.hops[r] for r in part.eligible)
    chosen = [r for r in part.eligible if part.hops[r] == shortest]
    return {r: 1.0 / len(chosen) for r in chosen}


def m_exhaustive_greedy(part, stream, est, budget, rng, **kw):
    routes = list(part.eligible)
    i = 0
    for _ in range(budget):
        for _skip in range(len(routes)):          # next route in the round that has episodes
            r = routes[i % len(routes)]
            i += 1
            if stream.left(r):
                break
        else:
            raise RuntimeError("no training episodes left on any route")
        est.record(r, stream.draw(r))
    return {max(routes, key=est.value): 1.0}


def m_epsilon_greedy(part, stream, est, budget, rng, epsilon=0.2, **kw):
    routes = list(part.eligible)
    for _ in range(budget):
        avail = stream.available(routes)
        if rng.random() < epsilon or not any(est.n[r] for r in routes):
            r = rng.choice(avail)
        else:
            r = max(avail, key=est.value)
        est.record(r, stream.draw(r))
    return {max(routes, key=est.value): 1.0}


def m_ucb1(part, stream, est, budget, rng, c=1.4, **kw):
    routes = list(part.eligible)
    for t in range(budget):
        avail = stream.available(routes)
        unseen = [r for r in avail if est.n[r] == 0]
        if unseen:
            r = unseen[0]
        else:
            r = max(avail, key=lambda r: est.value(r)
                    + c * math.sqrt(math.log(t + 1) / est.n[r]) * part.keybits[r])
        est.record(r, stream.draw(r))
    return {max(routes, key=est.value): 1.0}


def m_thompson(part, stream, est, budget, rng, **kw):
    routes = list(part.eligible)
    for _ in range(budget):
        avail = stream.available(routes)
        r = max(avail, key=lambda r: rng.betavariate(est.k[r] + 0.5,
                                                     est.n[r] - est.k[r] + 0.5)
                * part.keybits[r])
        est.record(r, stream.draw(r))
    return {max(routes, key=est.value): 1.0}


def m_qlearning(part, stream, est, budget, rng, epsilon=0.2, lr=0.3, **kw):
    """The per-route value learner that the thesis calls Q-learning."""
    routes = list(part.eligible)
    q = {r: 0.0 for r in routes}
    for _ in range(budget):
        avail = stream.available(routes)
        if rng.random() < epsilon:
            r = rng.choice(avail)
        else:
            r = max(avail, key=lambda x: q[x])
        delivered = stream.draw(r)
        est.record(r, delivered)
        reward = (1.0 if delivered else 0.0) * part.keybits[r]
        q[r] += lr * (reward - q[r])
    return {max(routes, key=lambda x: q[x]): 1.0}


def m_gfr(part, stream, est, budget, rng, alpha=1.0, beta=20.0, gamma=0.1, **kw):
    """The per-route sampler: measures in proportion to current value and returns
    the reward-proportional allocation."""
    routes = list(part.eligible)
    for _ in range(budget):
        avail = stream.available(routes)
        top = max(est.log_reward(x, alpha, beta, gamma) for x in avail)
        weights = [math.exp(est.log_reward(r, alpha, beta, gamma) - top) for r in avail]
        pick = rng.choices(avail, weights=weights, k=1)[0]
        est.record(pick, stream.draw(pick))
    top = max(est.log_reward(r, alpha, beta, gamma) for r in routes)
    return T.normalise({r: math.exp(est.log_reward(r, alpha, beta, gamma) - top)
                        for r in routes})


# --------------------------------------------------------------------------
# The DQN (protocol sections 5.1 to 5.3)
# --------------------------------------------------------------------------

def epsilon_at(t, budget):
    """Exploration rate before measurement t (t = 0 .. budget-1): from 1.0 to 0.05,
    linearly over the first half of the budget, then 0.05."""
    frac = min(1.0, t / (budget / 2.0))
    return EPS_START + (EPS_END - EPS_START) * frac


def make_net(dim, n_actions):
    import torch.nn as nn
    return nn.Sequential(nn.Linear(dim, 64), nn.ReLU(), nn.Linear(64, 64), nn.ReLU(),
                         nn.Linear(64, n_actions))


def dqn_state(part, routes, est, share):
    """For each route: measurements / store, deliveries / store, rate estimate, key bits.
    Plus the share of the budget left."""
    import torch
    n = [est.n[r] / part.cap[r] for r in routes]
    k = [est.k[r] / part.cap[r] for r in routes]
    rate = [est.rate(r) for r in routes]
    kb = [part.keybits[r] for r in routes]
    return torch.tensor(n + k + rate + kb + [share], dtype=torch.float32)


def td_target(tgt, reward, s2, mask2, done, gamma):
    """reward + gamma * (largest target-network Q over routes that still have episodes
    in the next state); reward alone for the last measurement."""
    import torch
    with torch.no_grad():
        q2 = tgt(s2).masked_fill(~mask2, float("-inf"))
        best = q2.max(dim=1).values
        best = torch.where(torch.isfinite(best), best, torch.zeros_like(best))
        return reward + gamma * (1.0 - done) * best


def m_dqn(part, stream, est, budget, rng, lr=0.001, gsteps=4, gamma=0.99, torch_seed=0,
          probe=None, **kw):
    import torch
    import torch.nn.functional as Fn
    torch.set_num_threads(1)
    torch.manual_seed(torch_seed % (2 ** 63))
    routes = list(part.eligible)
    R = len(routes)
    dim = 4 * R + 1
    net = make_net(dim, R)
    tgt = make_net(dim, R)
    tgt.load_state_dict(net.state_dict())
    opt = torch.optim.Adam(net.parameters(), lr=lr)
    S = torch.zeros(budget, dim)
    S2 = torch.zeros(budget, dim)
    A = torch.zeros(budget, dtype=torch.long)
    Rw = torch.zeros(budget)
    D = torch.zeros(budget)
    M2 = torch.zeros(budget, R, dtype=torch.bool)
    copies = 0
    for t in range(budget):
        s = dqn_state(part, routes, est, (budget - t) / budget)
        avail = [i for i, r in enumerate(routes) if stream.left(r)]
        eps = epsilon_at(t, budget)
        if rng.random() < eps:                       # one draw at every step
            a = rng.choice(avail)
            explored = True
        else:
            with torch.no_grad():
                q = net(s)
            mask = torch.zeros(R, dtype=torch.bool)
            mask[avail] = True
            a = int(q.masked_fill(~mask, float("-inf")).argmax())
            explored = False
        r = routes[a]
        delivered = stream.draw(r)
        est.record(r, delivered)
        S[t] = s
        A[t] = a
        Rw[t] = (1.0 if delivered else 0.0) * part.keybits[r]
        D[t] = 1.0 if t == budget - 1 else 0.0
        S2[t] = dqn_state(part, routes, est, (budget - t - 1) / budget)
        M2[t] = torch.tensor([stream.left(x) > 0 for x in routes])
        for _ in range(gsteps):
            bi = torch.tensor(rng.choices(range(t + 1), k=BATCH))
            qa = net(S[bi]).gather(1, A[bi].unsqueeze(1)).squeeze(1)
            target = td_target(tgt, Rw[bi], S2[bi], M2[bi], D[bi], gamma)
            loss = Fn.huber_loss(qa, target)
            opt.zero_grad()
            loss.backward()
            opt.step()
        if (t + 1) % TARGET_COPY_EVERY == 0:
            tgt.load_state_dict(net.state_dict())
            copies += 1
        if probe is not None:
            probe.setdefault("eps", []).append(eps)
            probe.setdefault("explored", []).append(explored)
            probe.setdefault("action", []).append(r)
    # Final allocation: the Q-values with one measurement notionally left, over all routes.
    s_final = dqn_state(part, routes, est, 1.0 / budget)
    with torch.no_grad():
        q_final = net(s_final)
    best = routes[int(q_final.argmax())]
    if probe is not None:
        probe.update(S=S, S2=S2, A=A, Rw=Rw, D=D, M2=M2, copies=copies, net=net, tgt=tgt,
                     q_final=q_final, s_final=s_final, routes=routes)
    return {best: 1.0}


METHODS = {
    "shortest_path": (m_shortest_path, {}),
    "exhaustive_greedy": (m_exhaustive_greedy, {}),
    "epsilon_greedy": (m_epsilon_greedy, {}),
    "ucb1": (m_ucb1, {}),
    "thompson": (m_thompson, {}),
    "qlearning": (m_qlearning, {}),
}
for _a in GFR_DIALS:
    METHODS[f"gfr_a{_a}"] = (m_gfr, dict(alpha=_a))
METHODS["dqn"] = (m_dqn, {})


def run_one(part, method, seed, budget, dqn_settings=None):
    """One run of one method. Returns (allocation, stream)."""
    if budget > part.store():
        raise ValueError(f"budget {budget} exceeds the training store of {part.name}")
    fn, kw = METHODS[method]
    kw = dict(kw)
    if method == "dqn":
        kw.update(dqn_settings or {})
        kw["torch_seed"] = label_int(f"torch|{part.name}|{method}|{seed}|{budget}")
    rng = label_rng(f"method|{part.name}|{method}|{seed}|{budget}")
    stream = MaskedStream(part, label_rng(f"stream|{part.name}|{seed}|{budget}"))
    est = T.Estimates(part)
    alloc = fn(part, stream, est, budget, rng, **kw)
    expected = 0 if method == "shortest_path" else budget
    if stream.revealed != expected:
        raise RuntimeError(f"{method} revealed {stream.revealed} episodes, not {expected}")
    if abs(sum(alloc.values()) - 1.0) > 1e-9:
        raise RuntimeError(f"{method} returned shares that do not sum to 1")
    return alloc, stream


# --------------------------------------------------------------------------
# The settings search on generated networks
# --------------------------------------------------------------------------

_BASE = None


def _search_job(job):
    global _BASE
    k, idx = job
    if _BASE is None:
        _BASE = build_partitions()["WS-30"]
    part = generated_partition(k, _BASE)
    label = f"generated|{k}|{idx}"
    t0 = time.time()
    stream = MaskedStream(part, label_rng(label + "|stream"))
    est = T.Estimates(part)
    alloc = m_dqn(part, stream, est, 200, label_rng(label + "|method"),
                  torch_seed=label_int(label + "|torch"), **SETTINGS[idx])
    (route, share), = alloc.items()
    assert stream.revealed == 200 and share == 1.0
    best = max(part.true_rate[r] * part.keybits[r] for r in part.routes)
    return dict(network=k, setting=idx, **SETTINGS[idx], route=route,
                true_rate=part.true_rate[route],
                score=part.true_rate[route] * part.keybits[route],
                best_possible=best, wall_s=round(time.time() - t0, 3))


def cmd_search(args):
    import multiprocessing as mp
    OUT.mkdir(exist_ok=True)
    out_csv, out_json = OUT / "settings_search.csv", OUT / "settings_choice.json"
    if out_csv.exists() or out_json.exists():
        raise SystemExit("the settings search has already been run; its files are kept")
    jobs = [(k, i) for k in range(N_GENERATED) for i in range(len(SETTINGS))]
    t0 = time.time()
    with mp.get_context("spawn").Pool(args.procs) as pool:
        rows = pool.map(_search_job, jobs, chunksize=8)
    rows.sort(key=lambda d: (d["network"], d["setting"]))
    with open(out_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    means = []
    for i in range(len(SETTINGS)):
        xs = [d["score"] for d in rows if d["setting"] == i]
        means.append(sum(xs) / len(xs))
    chosen = max(range(len(SETTINGS)), key=lambda i: (means[i], -i))   # tie: earlier setting
    json.dump(dict(settings=SETTINGS, mean_score=means, chosen_index=chosen,
                   chosen=SETTINGS[chosen], networks=N_GENERATED, budget=200,
                   mean_best_possible=sum(d["best_possible"] for d in rows) / len(rows),
                   wall_s=round(time.time() - t0, 1)),
              open(out_json, "w"), indent=1)
    for i, m in enumerate(means):
        print(f"  setting {i} {SETTINGS[i]}  mean score {m:.4f}" + ("   <- chosen" if i == chosen else ""))
    print(f"search wall time {time.time() - t0:.0f} s")


# --------------------------------------------------------------------------
# The one supplementary run
# --------------------------------------------------------------------------

def cmd_run(args):
    out_csv = OUT / "runs.csv"
    if out_csv.exists():
        raise SystemExit("the supplementary run has already been made; its file is kept")
    choice = json.load(open(OUT / "settings_choice.json"))
    settings = choice["chosen"]
    parts = build_partitions()
    fields = ["partition", "method", "algo_seed", "budget", "train_seeds", "test_seeds",
              "calm_heldout", "robust_heldout", "calm_train", "routes_used", "revealed",
              "wall_s", "alloc"]
    t_all = time.time()
    with open(out_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for pname, part in parts.items():
            for budget in BUDGETS:
                for seed in ALGO_SEEDS:
                    for method in METHODS:
                        t0 = time.time()
                        alloc, stream = run_one(part, method, seed, budget, settings)
                        w.writerow(dict(
                            partition=pname, method=method, algo_seed=seed, budget=budget,
                            train_seeds=f"{part.train_seeds[0]}-{part.train_seeds[-1]}",
                            test_seeds=f"{part.test_seeds[0]}-{part.test_seeds[-1]}",
                            calm_heldout=value_calm(alloc, part.test_rate, part.keybits),
                            robust_heldout=value_robust(alloc, part.test_rate, part.keybits, part.links),
                            calm_train=value_calm(alloc, part.train_rate, part.keybits),
                            routes_used=sum(1 for v in alloc.values() if v > 1e-3),
                            revealed=stream.revealed, wall_s=round(time.time() - t0, 4),
                            alloc=json.dumps(alloc, sort_keys=True)))
                print(f"  {pname} budget {budget} done  ({time.time() - t_all:.0f} s)", flush=True)
    print(f"run wall time {time.time() - t_all:.0f} s; DQN settings {settings}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("--procs", type=int, default=6)
    sub.add_parser("run")
    args = ap.parse_args()
    {"search": cmd_search, "run": cmd_run}[args.cmd](args)


if __name__ == "__main__":
    main()
