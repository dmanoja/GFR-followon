"""Step 3, timing with five customers per node (post hoc addition). Gaps are against the relaxation bound."""
import csv, sys, time
from pathlib import Path

import numpy as np

import alloc_model as am

HERE = Path(__file__).resolve().parent
SIZES, N_INST, SEED0 = (20, 50, 100, 200, 500, 1000), 5, 20261224

if __name__ == "__main__":
    rates = am.load_rates()
    mult = 5                                                  # customers per node
    rows = []
    for n in SIZES:
        for i in range(N_INST):
            seed = SEED0 + 31 * n + i
            t0 = time.perf_counter()
            inst = am.random_instance("ws", n, 20, mult * n, seed, rates)
            t_build = time.perf_counter() - t0
            lp = inst.solve_total(integer=False)
            t0 = time.perf_counter(); g = inst.total(inst.rule_greedy_density()); t_g = time.perf_counter() - t0
            ex1 = inst.solve_total(time_limit=60.0, rel_gap=0.01)
            xl, t_l = inst.rule_lp_round()
            rows.append(dict(nodes=n, customers=len(inst.customers), routes=len(inst.routes), instance=i, seed=seed,
                             build_s=t_build, lp_s=lp["seconds"], lp_total=lp["value"], greedy_total=g, greedy_s=t_g,
                             milp1pct_s=ex1["seconds"], milp1pct_total=ex1["value"], milp1pct_status=ex1["status"],
                             lpround_total=inst.total(xl), lpround_s=t_l))
            print(rows[-1], flush=True)
    out = HERE / "out" / "timing_scan_dense_x5.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print("wrote", out)
