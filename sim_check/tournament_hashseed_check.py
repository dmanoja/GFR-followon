"""Experiment 3 (src/tournament.py) under fixed Python hash seeds, against the stored result files.

tournament.py line 417 seeds each method's generator with hash((name, seed, budget)); name is a string, so the
seed differs between Python processes unless PYTHONHASHSEED is set. This script does not run the comparison. It
reads the stored files and the re-runs made with PYTHONHASHSEED = 0, 1, 2 (commands in FollowOn_Run_Log.md,
30 December 2026) and prints: rows identical to the stored file, cell means of the robust share and of the
no-failure share, and how many single runs of the sampler score above the shortest-path rule.

Run from GFR_Implementation:  .venv/bin/python followon/sim_check/tournament_hashseed_check.py
No simulation, no training: the comparison draws on stored episodes only.
"""
import csv, statistics as st
O = "followon/sim_check/out_hashseed/"
def load(f):
    return {(int(r["seed"]), int(r["budget"]), r["router"]): (float(r["calm"]), float(r["robust"]),
            float(r["calm_frac"]), float(r["robust_frac"])) for r in csv.DictReader(open(f))}
for a in ("er", "ws"):
    S = load(f"data/tournament_{a}.csv"); H = [load(f"{O}tournament_{a}_hash{h}.csv") for h in (0, 1, 2)]
    routers = sorted({k[2] for k in S}); budgets = sorted({k[1] for k in S})
    k0 = (0, 10, "shortest_path"); den_r = S[k0][1] / S[k0][3]; den_c = S[k0][0] / S[k0][2]
    print(f"\n===== {a.upper()}   stored denominators: robust {den_r:.12f}  no-failure {den_c:.12f}")
    print("rows identical to the stored file (of 50), hash 0, 1, 2 | identical between hash 0 and hash 1")
    for r in routers:
        ks = [k for k in S if k[2] == r]
        same = [sum(1 for k in ks if abs(S[k][0]-h[k][0]) < 1e-12 and abs(S[k][1]-h[k][1]) < 1e-12) for h in H]
        b01 = sum(1 for k in ks if abs(H[0][k][0]-H[1][k][0]) < 1e-12 and abs(H[0][k][1]-H[1][k][1]) < 1e-12)
        print(f"  {r:18s} {same}  | {b01}")
    for label, j, den in (("robust share", 1, den_r), ("no-failure share", 0, den_c)):
        print(f"cell means of the {label}, percent, budgets {budgets}: stored | hash0 hash1 hash2")
        for r in routers:
            line = []
            for b in budgets:
                m = lambda D: 100 * st.mean(D[(s, b, r)][j] for s in range(10)) / den
                line.append(f"{m(S):5.1f}|{m(H[0]):5.1f} {m(H[1]):5.1f} {m(H[2]):5.1f}")
            print(f"  {r:18s} " + "  ".join(line))
    print("spread over the ten runs, stored file, sampler at dial 10: budget, mean, sd, standard error")
    for b in budgets:
        v = [100 * S[(s, b, "gfr_a10.0")][1] / den_r for s in range(10)]
        print(f"  {b:4d}  {st.mean(v):5.1f}  {st.stdev(v):5.1f}  {st.stdev(v)/10**0.5:5.1f}")
    for tag, D in [("stored", S)] + [(f"hash{h}", H[h]) for h in (0, 1, 2)]:
        g = [k for k in D if k[2].startswith("gfr")]
        above = sum(1 for k in g if D[k][1] > D[(k[0], k[1], "shortest_path")][1] + 1e-12)
        print(f"  {tag}: sampler runs scoring above the shortest-path rule: {above} of {len(g)}; "
              f"largest single-run share {max(100*D[k][1]/den_r for k in g):.1f}")
