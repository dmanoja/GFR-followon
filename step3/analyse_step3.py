"""Step 3: tables from the three result files. Medians and quartiles per cell; nothing is fitted."""
import csv, statistics as st, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent / "out"

def q(v, p):
    v = sorted(v); i = p * (len(v) - 1); lo = int(i); hi = min(lo + 1, len(v) - 1)
    return v[lo] + (v[hi] - v[lo]) * (i - lo)

rows = list(csv.DictReader(open(HERE / "headroom_static.csv")))
print("STATIC, objective O1 (total). Gap = 1 - rule/optimum. median [lower quartile, upper quartile], max")
print("net mem cust wt | n | routes | native FCFS | FCFS fallback | greedy density | LP bound over opt | milp s med/max | not optimal")
cells = {}
for r in rows:
    cells.setdefault((r["kind"], int(r["node_mem"]), int(r["customers"]), int(r["weighted"])), []).append(r)
summary = []
for key in sorted(cells):
    rs = cells[key]
    opt = [float(r["opt_total"]) for r in rs]
    def gap(col):
        g = [1 - float(r[col]) / o for r, o in zip(rs, opt) if o > 0]
        return st.median(g), q(g, .25), q(g, .75), max(g)
    gn, gf, gg = gap("fcfs_native"), gap("fcfs_fallback"), gap("greedy")
    lp = st.median([float(r["lp_total"]) / o - 1 for r, o in zip(rs, opt) if o > 0])
    ms = [float(r["milp_s"]) for r in rs]
    bad = sum(1 for r in rs if r["opt_status"] != "0")
    best = [1 - max(float(r["greedy"]), float(r["fcfs_fallback"])) / o for r, o in zip(rs, opt) if o > 0]
    summary.append((key, st.median(best), gn[0], gf[0], gg[0]))
    f = lambda t: f"{100*t[0]:5.1f}% [{100*t[1]:4.1f},{100*t[2]:4.1f}] max {100*t[3]:4.1f}"
    print(f"{key[0]} {key[1]:2d} {key[2]:2d} {key[3]} | {len(rs)} | {st.mean(int(r['routes']) for r in rs):5.1f} | {f(gn)} | {f(gf)} | {f(gg)} | {100*lp:4.2f}% | {st.median(ms):.4f}/{max(ms):.3f} | {bad}")
print()
print("Best simple rule (better of greedy and FCFS fallback, per instance): median gap by cell")
for key, b, *_ in summary:
    print(key, f"{100*b:.2f}%")
print("cells with best-rule median gap >= 10%:", [k for k, b, *_ in summary if b >= 0.10])
print("cells with best-rule median gap >= 5%:", [k for k, b, *_ in summary if b >= 0.05])
print()
print("STATIC, objective O2 (largest minimum share). worst-first rule against the exact optimum")
print("net mem cust wt | opt minshare median | rule minshare median | median gap (where opt>0) | instances with opt = 0 | rule = opt | maxmin s med/max")
for key in sorted(cells):
    rs = cells[key]
    o = [float(r["opt_minshare"]) for r in rs]; w = [float(r["worstfirst_minshare"]) for r in rs]
    g = [1 - b / a for a, b in zip(o, w) if a > 1e-9]
    eq = sum(1 for a, b in zip(o, w) if abs(a - b) < 1e-9)
    ms = [float(r["maxmin_s"]) for r in rs]
    print(f"{key[0]} {key[1]:2d} {key[2]:2d} {key[3]} | {st.median(o):.3f} | {st.median(w):.3f} | {('%.1f%%' % (100*st.median(g))) if g else 'n/a'} | {sum(1 for a in o if a <= 1e-9)} | {eq}/{len(rs)} | {st.median(ms):.4f}/{max(ms):.3f}")
print()
for name in sorted(HERE.glob("timing_scan_x*.csv")):
    print("TIMING", name.name, "(seconds; median and max over 5 instances)")
    t = list(csv.DictReader(open(name)))
    for n in sorted({int(r["nodes"]) for r in t}):
        rs = [r for r in t if int(r["nodes"]) == n]
        g = lambda c: [float(r[c]) for r in rs]
        gapg = [1 - float(r["greedy_total"]) / float(r["opt_total"]) for r in rs]
        print(f"  nodes {n:5d} customers {rs[0]['customers']:>5} routes {st.mean(int(r['routes']) for r in rs):7.0f} | list routes {st.median(g('build_s')):.3f}/{max(g('build_s')):.3f}"
              f" | LP {st.median(g('lp_s')):.4f}/{max(g('lp_s')):.4f} | exact {st.median(g('milp_s')):.3f}/{max(g('milp_s')):.3f}"
              f" | greedy {st.median(g('greedy_s')):.4f} | greedy gap median {100*st.median(gapg):.1f}% | status not 0: {sum(1 for r in rs if r['milp_status']!='0')}")
print()
print("DYNAMIC (8-router network). value per second")
for r in csv.DictReader(open(HERE / "dynamic_headroom.csv")):
    print(f"  capacity x{r['capacity_scale']} load {r['load']:>3} states {r['states']:>4} | optimum {float(r['optimum']):9.2f} (recheck {float(r['optimum_recheck']):9.2f})"
          f" | best rule {r['best_rule']:<18} {float(r['best_rule_value']):9.2f} gap {100*float(r['headroom_best_rule']):5.2f}% | accept-all gap {100*float(r['loss_accept_all']):5.2f}%")
