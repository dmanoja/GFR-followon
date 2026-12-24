"""Sequence step 4: upper bounds and classical policies on 20-node networks. Design and gate in FollowOn_Run_Log.md.
16 settings x 10 instances (even instances small-world, odd random). No learning."""
import csv, itertools, sys, time
from multiprocessing import Pool
from pathlib import Path

import dyn_model as dm

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "step3"))
import alloc_model as am

SEED0, N_INST, N_EVENTS, RESERVES = 20261226, 10, 300_000, (5, 10, 15, 20)
SETTINGS = list(itertools.product((10, 20), (20, 40), (0.5, 1.0, 2.0, 4.0)))      # classes, memories, lambda


def one(args):
    si, i = args
    k, mem, lam = SETTINGS[si]
    seed = SEED0 + 7919 * i + 104729 * si
    kind = "ws" if i % 2 == 0 else "er"
    net = dm.random_net(kind, 20, mem, k, lam, seed, am.load_rates())
    t0 = time.perf_counter()
    u1, prices, _ = net.fluid_bound()
    u2, alpha, hs, trace = net.decomposition_bound(iters=300)
    t_bound = time.perf_counter() - t0
    tune, score = seed + 11, seed + 23
    a0, se_a0, _ = net.simulate(net.pol_first_fit(shortest_only=True), N_EVENTS, score)
    a1, se_a1, _ = net.simulate(net.pol_first_fit(), N_EVENTS, score)
    tuned = {r: net.simulate(net.pol_reserve(r), N_EVENTS, tune)[0] for r in RESERVES}
    r_best = max(tuned, key=tuned.get)
    rr, se_rr, _ = net.simulate(net.pol_reserve(r_best), N_EVENTS, score)
    b, se_b, _ = net.simulate(net.pol_bid_price(prices), N_EVENTS, score)
    d, se_d, _ = net.simulate(net.pol_decomposition(hs), N_EVENTS, score)
    return dict(classes=k, node_mem=mem, lam=lam, instance=i, kind=kind, seed=seed, slots=net.n_slots,
                u1_fluid=u1, u2_decomp=u2, u2_first_split=trace[0], bound_s=t_bound,
                a0_shortest=a0, se_a0=se_a0, a1_fallback=a1, se_a1=se_a1, reserve=rr, se_reserve=se_rr,
                reserve_r=r_best, bidprice=b, se_bidprice=se_b, decomp_policy=d, se_decomp=se_d)


if __name__ == "__main__":
    jobs = [(si, i) for si in range(len(SETTINGS)) for i in range(N_INST)]
    with Pool(5) as pool:
        rows = pool.map(one, jobs, chunksize=2)
    out = HERE / "out" / "dynamic_20node.csv"
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print("wrote", out, len(rows))
