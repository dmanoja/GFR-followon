"""Read the step 4 result files and print the figures of sequence step 4 and 4b, at the 300 subgradient steps of the
original runs and at the larger step counts of u2_convergence.py. Written 26 Dec 2026 after the code review: the
figures logged on 24 Dec had come from unsaved inline code, and the 300-step bound was found not converged.
Gap = 1 - best simulated policy / U2 (20 nodes). Policy values are those of the original runs in both columns."""
import csv, statistics
from pathlib import Path

OUT = Path(__file__).resolve().parent / "out"
POL = ("a0_shortest", "a1_fallback", "reserve", "bidprice", "decomp_policy")
rd = lambda name: list(csv.DictReader(open(OUT / name)))
med = statistics.median

if __name__ == "__main__":
    rows = rd("dynamic_20node.csv")
    conv = {(r["classes"], r["node_mem"], float(r["lam"]), r["instance"]): r for r in rd("u2_convergence_20node.csv")}
    cells, bylam, drop, repro = {}, {}, [], 0
    for r in rows:
        c = conv[(r["classes"], r["node_mem"], float(r["lam"]), r["instance"])]
        best = max(float(r[p]) for p in POL)
        u300, u1500 = float(r["u2_decomp"]), float(c["u2_1500"])
        repro += abs(float(c["u2_300"]) - u300) < 1e-6 * u300
        g = (1 - best / u300, 1 - best / u1500, 1 - best / min(u300, float(r["u1_fluid"])))
        cells.setdefault((int(r["classes"]), int(r["node_mem"]), float(r["lam"])), []).append(g)
        bylam.setdefault(float(r["lam"]), []).append(g); drop.append(1 - u1500 / u300)
    print("20 NODES: instances", len(rows), "| U2 at 300 steps reproduces the stored value in", repro)
    print("policy D best of the five in", sum(float(r["decomp_policy"]) >= max(float(r[p]) for p in POL) for r in rows), "of", len(rows),
          "| reserve level 5 chosen in", sum(r["reserve_r"] == "5" for r in rows))
    print("U2 falls from 300 to 1,500 steps by: median %.2f%%, range %.2f%% to %.2f%%" % (100 * med(drop), 100 * min(drop), 100 * max(drop)))
    m = {k: tuple(100 * med(x[j] for x in v) for j in range(3)) for k, v in cells.items()}
    for k in sorted(m):
        print("   classes %2d memories %2d lambda %-4s median gap at 300: %5.2f%%   at 1,500: %5.2f%%" % (*k, m[k][0], m[k][1]))
    for j, lab in ((0, "300 steps"), (1, "1,500 steps"), (2, "300 steps, min(U1, U2)")):
        v = [x[j] for x in m.values()]
        print("%s: settings with median gap of 5%% or more: %d of 16 | largest %.2f%% | smallest %.2f%%" % (lab, sum(x >= 5 for x in v), max(v), min(v)))
    print("median gap by lambda, 300 / 1,500:", {l: ("%.2f%%" % (100 * med(x[0] for x in v)), "%.2f%%" % (100 * med(x[1] for x in v))) for l, v in sorted(bylam.items())})
    mid = rd("midsize_exact.csv"); mc = {(r["lam"], r["instance"]): r for r in rd("u2_convergence_midsize.csv")}
    print("10 NODES, exact optimum known: instances", len(mid), "| skipped", sum(r["skipped"] == "1" for r in mid))
    for lam in sorted({r["lam"] for r in mid}, key=float):
        rs = [r for r in mid if r["lam"] == lam]
        d = [1 - float(r["decomp_policy"]) / float(r["exact"]) for r in rs]
        a = [float(r["u2_decomp"]) / float(r["exact"]) - 1 for r in rs]
        b = [float(mc[(lam, r["instance"])]["u2_3000"]) / float(r["exact"]) - 1 for r in rs]
        print("   lambda %-4s policy D below exact: median %.2f%%, worst %.2f%% | U2 above exact, median: %.2f%% at 300 steps, %.2f%% at 3,000 | max %.2f%% / %.2f%% | min at 3,000 %.3f%%"
              % (lam, 100 * med(d), 100 * max(d), 100 * med(a), 100 * med(b), 100 * max(a), 100 * max(b), 100 * min(b)))
