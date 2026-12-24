"""Step 3, dynamic problem on the 8-router network: exact optimum against simple admission rules. No learning."""
import csv, itertools
from pathlib import Path

import alloc_model as am
import mdp_dynamic as md

HERE = Path(__file__).resolve().parent
MEM = 5


def build(scale_cap, load, rates):
    cap = {"n0": 10, "n1": 10, "n4": 10, "n5": 10, "n2": 20, "n3": 20, "n6": 10, "n7": 10}
    cap = {k: v * scale_cap for k, v in cap.items()}
    three, one = rates[3] * MEM, rates[1] * MEM            # pairs delivered by one accepted request
    classes = [
        dict(name="A", rate=load, value=three, routes=[{"n0": 5, "n2": 10, "n3": 10, "n4": 5},
                                                         {"n0": 5, "n6": 10, "n7": 10, "n4": 5}]),
        dict(name="B", rate=load, value=three, routes=[{"n1": 5, "n2": 10, "n3": 10, "n5": 5}]),
        dict(name="C", rate=load, value=one, routes=[{"n2": 5, "n3": 5}]),
    ]
    return md.Model(classes, cap)


if __name__ == "__main__":
    rates = am.load_rates()
    rows = []
    for scale_cap, load in itertools.product((1, 2), (0.5, 1, 2, 4, 8)):
        m = build(scale_cap, load, rates)
        opt, pol = m.optimal()
        check = m.evaluate(pol)
        best_name, best_val, accept_best = None, -1.0, -1.0
        rec = dict(capacity_scale=scale_cap, load=load, states=m.n, optimum=opt, optimum_recheck=check)
        for first in ("shared", "disjoint"):
            order = {"A": [0, 1] if first == "shared" else [1, 0]}
            for reserve in (0, 5, 10, 15):
                v = m.evaluate(m.policy_reserve(order=order, reserve=reserve, restricted=("A", "B"),
                                                protected=("n2", "n3")))
                rec[f"{first}_reserve{reserve}"] = v
                if v > best_val:
                    best_name, best_val = f"{first}_reserve{reserve}", v
                if reserve == 0:
                    accept_best = max(accept_best, v)
        rec.update(best_rule=best_name, best_rule_value=best_val, headroom_best_rule=1 - best_val / opt,
                   accept_all_value=accept_best, loss_accept_all=1 - accept_best / opt)
        rows.append(rec)
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in rec.items()}, flush=True)
    out = HERE / "out" / "dynamic_headroom.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print("wrote", out)
