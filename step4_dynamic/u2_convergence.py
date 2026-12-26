"""How far the decomposition bound U2 still falls after the 300 subgradient steps used in run_dynamic.py and
midsize_exact.py. Written 26 Dec 2026 after the code review found the 300-step value not converged.
A value at any step count is a valid upper bound; a larger step count only tightens it.
Writes out/u2_convergence_20node.csv (160 instances, 300 and 1,500 steps) and out/u2_convergence_midsize.csv
(30 instances, 300 and 3,000 steps). Policy values and the exact optimum are taken from the CSVs already on disk."""
import csv, itertools, sys
from multiprocessing import Pool
from pathlib import Path

import dyn_model as dm

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "step3"))
import alloc_model as am

DEFAULT_MAX_ROUTES = dm.MAX_ROUTES

SETTINGS = list(itertools.product((10, 20), (20, 40), (0.5, 1.0, 2.0, 4.0)))


def big(a):
    si, i = a; k, mem, lam = SETTINGS[si]
    seed = 20261226 + 7919 * i + 104729 * si
    dm.MAX_ROUTES = DEFAULT_MAX_ROUTES
    net = dm.random_net("ws" if i % 2 == 0 else "er", 20, mem, k, lam, seed, am.load_rates())
    return dict(classes=k, node_mem=mem, lam=lam, instance=i, seed=seed, u2_300=net.decomposition_bound(iters=300)[0],
                u2_1500=net.decomposition_bound(iters=1500)[0])


def mid(r):
    dm.MAX_ROUTES = 2                                             # as in midsize_exact.py
    net = dm.random_net(r["kind"], 10, 20, 5, float(r["lam"]), int(r["seed"]), am.load_rates())
    return dict(lam=r["lam"], instance=r["instance"], seed=r["seed"], u2_300=net.decomposition_bound(iters=300)[0],
                u2_3000=net.decomposition_bound(iters=3000)[0])


def write(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print("wrote", path, len(rows))


if __name__ == "__main__":
    with Pool(8) as pool:
        write(HERE / "out" / "u2_convergence_20node.csv", pool.map(big, [(si, i) for si in range(16) for i in range(10)], chunksize=4))
        write(HERE / "out" / "u2_convergence_midsize.csv", pool.map(mid, list(csv.DictReader(open(HERE / "out" / "midsize_exact.csv"))), chunksize=2))
