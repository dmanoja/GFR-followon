"""Follow-on study, step 7: break-even arithmetic for a learned controller. No prices are assumed.

A learned controller can only pay for itself if the extra value it delivers exceeds its extra cost:

    gain x yearly_service_revenue  >  yearly_extra_cost_of_learner

and its gain can never exceed the headroom (the gap between the best simple rule and the best possible plan).
So a learner cannot pay unless

    yearly_extra_cost_of_learner / yearly_service_revenue  <  headroom.

This script takes the headroom measured in step 3 and prints the largest cost-to-revenue ratio at which a learner
could break even, for a perfect learner (captures all the headroom) and a learner that captures half of it.
It also prints what the plain first-come-first-served booking loses against the best plan, which is the gain a
classical planner already offers.
Revenue and cost are left as inputs for the reader: none is known to this study.

CORRECTION (review of 26 Dec 2026): the inequality above scales with the MEAN headroom over the instances a
provider meets, and the first version of this table printed the MEDIAN only, which is zero in most settings even
where some instances have room. The mean is now printed beside it in two added columns; the original columns are
unchanged. The file read is the development set (headroom_static.csv), and "best rule" is the best of three rules
taken instance by instance.
"""
import csv, statistics, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
src = HERE.parent / "step3" / "out" / "headroom_static.csv"

if __name__ == "__main__":
    rows = list(csv.DictReader(open(src)))
    cells = {}
    for r in rows:
        if r["weighted"] != "0":
            continue
        key = (r["kind"], int(r["node_mem"]), int(r["customers"]))
        opt = float(r["opt_total"])
        best_rule = max(float(r["greedy"]), float(r["fcfs_fallback"]), float(r["lpround"]))
        cells.setdefault(key, []).append((1 - best_rule / opt, 1 - float(r["fcfs_native"]) / opt) if opt > 0 else (0.0, 0.0))
    out = HERE / "break_even_table.csv"
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["network", "node_memories", "customers", "median_headroom_over_best_classical",
                    "max_cost_to_revenue_perfect_learner", "max_cost_to_revenue_half_capture",
                    "median_loss_of_first_come_first_served", "gain_of_optimum_over_first_come_first_served",
                    "mean_headroom_over_best_classical", "mean_loss_of_first_come_first_served"])
        for key in sorted(cells):
            h = statistics.median(a for a, _ in cells[key])
            n = statistics.median(b for _, b in cells[key])
            w.writerow([*key, round(h, 4), round(h, 4), round(h / 2, 4), round(n, 4), round(1 / (1 - n) - 1, 4),
                        round(statistics.mean(a for a, _ in cells[key]), 4),
                        round(statistics.mean(b for _, b in cells[key]), 4)])
            print(key, "headroom over best classical", round(h, 4), "| first come first served loses", round(n, 4),
                  "| optimum gains", round(1 / (1 - n) - 1, 4))
    print("wrote", out)
