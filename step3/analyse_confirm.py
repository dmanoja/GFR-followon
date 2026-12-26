"""Read step3/out/confirm_static.csv and print the six criteria K1-K6 of the step 2 pre-specification.
Written 26 Dec 2026 after the code review found that the figures logged on 24 Dec had come from inline code that
was not saved. Gap = 1 - rule / optimum, median within a setting (network kind, node memories, customers, weighted).
K4's qualifying settings are those whose DEVELOPMENT median (headroom_static.csv) was at least 15%."""
import csv, statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent


def cells(path):
    out = {}
    for r in csv.DictReader(open(path)):
        out.setdefault((r["kind"], r["node_mem"], r["customers"], r["weighted"]), []).append(r)
    return out


def gap(r, col):
    return 1 - float(r[col]) / float(r["opt_total"])


if __name__ == "__main__":
    conf, dev = cells(HERE / "out" / "confirm_static.csv"), cells(HERE / "out" / "headroom_static.csv")
    rows = [r for v in conf.values() for r in v]
    med = lambda col: {k: statistics.median(gap(r, col) for r in v) for k, v in conf.items()}
    print("instances", len(rows), "| settings", len(conf), "| rows per setting", sorted({len(v) for v in conf.values()}))
    print("K1 relax and round feasible on", sum(r["lpround_feasible"] == "1" for r in rows), "of", len(rows))
    print("K2 largest setting median, relax and round: %.2f%%" % (100 * max(med("lpround").values())))
    g = [gap(r, "lpround") for r in rows]
    print("K3 worst instance %.2f%% | mean over instances %.2f%%" % (100 * max(g), 100 * statistics.mean(g)))
    qual = [k for k, v in dev.items() if statistics.median(gap(r, "fcfs_native") for r in v) >= 0.15]
    m4 = [med("fcfs_native")[k] for k in qual]
    print("K4 first come (native): %d qualifying settings, median gap %.1f%% to %.1f%%" % (len(qual), 100 * min(m4), 100 * max(m4)))
    print("K5 largest setting median, greedy: %.2f%%" % (100 * max(med("greedy").values())))
    print("K6 optimum status 0 on", sum(r["opt_status"] == "0" for r in rows), "of", len(rows),
          "| slowest %.2f s" % max(float(r["milp_s"]) for r in rows), "(status 0 = proven to the solver's 1e-4 relative gap)")
    over = {k: statistics.median(float(r["opt_total"]) / float(r["fcfs_native"]) - 1 for r in conf[k] if float(r["fcfs_native"]) > 0) for k in qual}
    eq = [v for k, v in over.items() if k[3] == "0"]; un = [v for k, v in over.items() if k[3] != "0"]
    print("optimum above first come, median, qualifying settings: equal weights %.1f%% to %.1f%%" % (100 * min(eq), 100 * max(eq)),
          "| unequal weights up to %.1f%%" % (100 * max(un)) if un else "")
