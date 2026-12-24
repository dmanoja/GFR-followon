"""Checks of dyn_model.py on the ten 8-router cases of 22 December, where the exact optimum is known."""
import csv, itertools, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "step3"))
import alloc_model as am
import dynamic_headroom as dh
import dyn_model as dm

rates = am.load_rates()
rows = []
for scale_cap, load in itertools.product((1, 2), (0.5, 1, 2, 4, 8)):
    m = dh.build(scale_cap, load, rates)
    exact, _ = m.optimal()
    exact_a1 = m.evaluate(m.policy_accept_all(order={"A": [0, 1]}))
    slots = [(c, cl["routes"][r], cl["value"]) for c, cl in enumerate(m.classes) for r in range(len(cl["routes"]))]
    net = dm.Net(slots, m.capacity, [cl["rate"] for cl in m.classes])
    u1, prices, _ = net.fluid_bound()
    u2, alpha, hs, trace = net.decomposition_bound(iters=300)
    sim_a1, se_a1, _ = net.simulate(net.pol_first_fit(), 400_000, 1)
    sim_d, se_d, _ = net.simulate(net.pol_decomposition(hs), 400_000, 2)
    assert u1 >= exact - 1e-6 and u2 >= exact - 1e-6, (u1, u2, exact)
    rows.append(dict(capacity_scale=scale_cap, load=load, states=m.n, exact=exact, u1_fluid=u1, u2_decomp=u2,
                     u1_over=u1 / exact - 1, u2_over=u2 / exact - 1, exact_a1=exact_a1, sim_a1=sim_a1, se_a1=se_a1,
                     z_a1=(sim_a1 - exact_a1) / se_a1, sim_d=sim_d, se_d=se_d, d_gap_to_exact=1 - sim_d / exact,
                     u2_first=trace[0], u2_iters_best=int(min(range(len(trace)), key=trace.__getitem__)) + 1))
    r = rows[-1]
    print(f"cap x{scale_cap} load {load:>3}: exact {exact:8.2f} | fluid +{100*r['u1_over']:5.2f}% | decomposition "
          f"+{100*r['u2_over']:5.2f}% (first split +{100*(trace[0]/exact-1):5.2f}%) | accept-all exact {exact_a1:8.2f} "
          f"simulated {sim_a1:8.2f} +- {se_a1:.2f} (z {r['z_a1']:+.2f}) | policy D simulated {sim_d:8.2f} +- {se_d:.2f} "
          f"({100*r['d_gap_to_exact']:+.2f}% below exact)", flush=True)
with open(HERE / "out" / "check_8router.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print("bounds never below the exact optimum: checked on", len(rows), "cases")
