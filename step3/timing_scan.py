"""Step 3, timing: how long does the exact method take as the network grows? No learning."""
import csv, sys, time
from pathlib import Path

import numpy as np

import alloc_model as am

HERE = Path(__file__).resolve().parent
SIZES, N_INST, SEED0 = (20, 50, 100, 200, 500, 1000), 5, 20261223

if __name__ == "__main__":
    rates = am.load_rates()
    mult = int(sys.argv[1]) if len(sys.argv) > 1 else 1        # customers per node
    rows = []
    for n in SIZES:
        for i in range(N_INST):
            seed = SEED0 + 31 * n + i
            t0 = time.perf_counter()
            inst = am.random_instance("ws", n, 20, mult * n, seed, rates)
            t_build = time.perf_counter() - t0
            lp = inst.solve_total(integer=False)
            ex = inst.solve_total(time_limit=60.0)
            t0 = time.perf_counter(); g = inst.total(inst.rule_greedy_density()); t_g = time.perf_counter() - t0
            ex1 = inst.solve_total(time_limit=60.0, rel_gap=0.01)
            xl, t_l = inst.rule_lp_round()
            mm = inst.solve_maxmin(time_limit=60.0, first_only=True)
            mm1 = inst.solve_maxmin(time_limit=60.0, rel_gap=0.01, first_only=True)
            xm, t_m = inst.rule_lp_round_maxmin()
            xw = inst.rule_worst_first()
            rows.append(dict(nodes=n, customers=len(inst.customers), routes=len(inst.routes), instance=i, seed=seed,
                             build_s=t_build, lp_s=lp["seconds"], milp_s=ex["seconds"], milp_status=ex["status"],
                             opt_total=ex["value"], lp_total=lp["value"], greedy_total=g, greedy_s=t_g,
                             milp1pct_s=ex1["seconds"], milp1pct_total=ex1["value"], milp1pct_status=ex1["status"],
                             lpround_total=inst.total(xl), lpround_s=t_l,
                             maxmin_s=mm["seconds"], maxmin_status=mm["status"], maxmin_minshare=mm["minshare"],
                             maxmin1pct_s=mm1["seconds"], maxmin1pct_status=mm1["status"],
                             maxmin1pct_minshare=mm1["minshare"],
                             lpround_minshare=float(inst.shares(xm).min()), lpround_maxmin_s=t_m,
                             worstfirst_minshare=float(inst.shares(xw).min())))
            print(rows[-1], flush=True)
    out = HERE / "out" / f"timing_scan_x{mult}.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print("wrote", out)
