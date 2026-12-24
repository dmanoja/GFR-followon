"""Step 2 of the sequence, part A: confirmation of the static result on instances not seen before.
Criteria are in protocol/Step2_Confirmation_PreSpecification_2026-12-24.md. No learning."""
import csv, sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import alloc_model as am

HERE = Path(__file__).resolve().parent
CELLS = [(kind, mem, k, w) for kind in ("ws", "er") for mem in (10, 20, 50) for k in (5, 10, 20) for w in (0, 1)]
N_NODES, N_INST, N_ORDERS, SEED0 = 20, 100, 20, 20261231


def one(args):
    kind, mem, k, w, i = args
    rates = am.load_rates()
    seed = SEED0 + 7919 * i + 104729 * CELLS.index((kind, mem, k, w))
    inst = am.random_instance(kind, N_NODES, mem, k, seed, rates, weighted=bool(w))
    rng = np.random.default_rng(seed + 1)
    ex = inst.solve_total()
    nat = float(np.mean([inst.total(inst.rule_fcfs_native(rng)) for _ in range(N_ORDERS)]))
    fb = float(np.mean([inst.total(inst.rule_fcfs_fallback(rng)) for _ in range(N_ORDERS)]))
    gr = inst.total(inst.rule_greedy_density())
    xl, tl = inst.rule_lp_round()
    return dict(kind=kind, node_mem=mem, customers=k, weighted=w, instance=i, seed=seed, routes=len(inst.routes),
                opt_total=ex["value"], opt_status=ex["status"], milp_s=ex["seconds"], fcfs_native=nat,
                fcfs_fallback=fb, greedy=gr, lpround=inst.total(xl), lpround_s=tl,
                lpround_feasible=int(inst.feasible(xl)))


if __name__ == "__main__":
    jobs = [(kind, mem, k, w, i) for (kind, mem, k, w) in CELLS for i in range(N_INST)]
    with Pool(4) as pool:
        rows = pool.map(one, jobs, chunksize=20)
    out = HERE / "out" / "confirm_static.csv"
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print("wrote", out, len(rows))
