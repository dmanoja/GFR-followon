"""Read step3_stochastic/out/stoch_headroom.csv and print the gate figures of sequence step 3, and the range of the
chance-blind plan P1 under tie-breaking. Written 26 Dec 2026 after the code review: the figures logged on 24 Dec had
come from unsaved inline code, and the review found that P1's value depends on which of several plans with the same
mean number of pairs is picked (stoch_model.chance_blind takes the first). Gap = 1 - method / optimum.
usage: analyse_stoch.py [ties]     ("ties" regenerates the 720 instances; about a minute)"""
import csv, itertools, statistics, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
COLS = dict(p0="p0_fcfs", p1="p1_blind", p2="p2_static", p3="p3_rolling", p4="p4_multipath")
SEED0, N_INST = 20261225, 30
SETTINGS = list(itertools.product(("hard", "medium", "easy"), ("flat", "steep"), (6, 10), (1, 2)))

if __name__ == "__main__":
    rows = list(csv.DictReader(open(HERE / "out" / "stoch_headroom.csv")))
    key = lambda r: (r["level"], r["ratio"], int(r["node_mem"]), int(r["need"]))
    g = lambda r, c: 1 - float(r[c]) / float(r["opt"])
    best = lambda r: 1 - max(float(r[c]) for c in COLS.values()) / float(r["opt"])
    cells = {}
    for r in rows:
        cells.setdefault(key(r), []).append(r)
    print("instances", len(rows), "| settings", len(cells))
    print("GATE: largest setting median, best classical per instance: %.4f%% | worst instance %.2f%%"
          % (100 * max(statistics.median(best(r) for r in v) for v in cells.values()), 100 * max(best(r) for r in rows)))
    for name, c in COLS.items():
        m = {k: statistics.median(g(r, c) for r in v) for k, v in cells.items()}
        k = max(m, key=m.get); gi = [g(r, c) for r in rows]
        print("%s largest setting median %.2f%% at %s | worst instance %.2f%% | over 1%%: %.1f%% of instances | over 5%%: %.1f%%"
              % (name, 100 * m[k], k, 100 * max(gi), 100 * statistics.mean(x > 0.01 for x in gi), 100 * statistics.mean(x > 0.05 for x in gi)))
    hard = [k for k in sorted(cells) if k[0] == "hard"]
    print("P1 medians, hard steep:", ["%.1f%%" % (100 * statistics.median(g(r, "p1_blind") for r in cells[k])) for k in hard if k[1] == "steep"])
    print("P2 medians, hard:", ["%.2f%%" % (100 * statistics.median(g(r, "p2_static") for r in cells[k])) for k in hard])
    if len(sys.argv) > 1 and sys.argv[1] == "ties":
        import numpy as np
        import stoch_model as sm
        idx = {(*key(r), int(r["instance"])): r for r in rows}
        out, tied, differ = {}, 0, 0
        for si, (level, ratio, R, need) in enumerate(SETTINGS):
            for i in range(N_INST):
                inst = sm.random_sinst("ws" if i % 2 == 0 else "er", R, 3 if i < N_INST // 2 else 4, level, ratio, need,
                                       SEED0 + 7919 * i + 104729 * si)
                opt = float(idx[(level, ratio, R, need, i)]["opt"])
                tot = np.where(inst.feasible, inst._sum_over([inst.opt_m[k] * inst.opt_p[k] for k in range(inst.K)]), -1.0)
                plans = np.argwhere(tot >= tot.max() - 1e-9)
                succ = inst._sum_over(inst.success_table((inst.need,) * inst.K, inst.T))
                vals = [float(succ[tuple(a)]) for a in plans]
                tied += len(vals) > 1; differ += max(vals) - min(vals) > 1e-9
                out.setdefault((level, ratio, R, need), []).append((1 - max(vals) / opt, 1 - min(vals) / opt))
        lo = {k: statistics.median(a for a, _ in v) for k, v in out.items()}
        hi = {k: statistics.median(b for _, b in v) for k, v in out.items()}
        print("P1 TIES: instances with more than one plan of equal mean pairs: %d of %d; with different values: %d" % (tied, len(rows), differ))
        print("P1 largest setting median: kindest tie-break %.2f%%, harshest %.2f%%" % (100 * max(lo.values()), 100 * max(hi.values())))
        k = ("medium", "steep", 6, 1)
        print("P1 at", k, ": kindest %.2f%%, harshest %.2f%%" % (100 * lo[k], 100 * hi[k]))
        print("P1 hard steep, kindest / harshest:", [("%.1f%%" % (100 * lo[k]), "%.1f%%" % (100 * hi[k])) for k in sorted(lo) if k[0] == "hard" and k[1] == "steep"])
