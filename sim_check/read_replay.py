"""Sequence step 2, part B: read the simulator replay of the planned allocations and set it beside the model."""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ALONE = {1: 559.5, 2: 480.5, 3: 434.5}        # one 5-memory request alone (mean of seeds 42 and 43, out_step2)
SEEDS = (44, 45)


def read(label, seed):
    p = HERE / "out_replay" / f"{label}_seed{seed}.json"
    return json.loads(p.read_text()) if p.exists() else None


if __name__ == "__main__":
    plans = json.loads((HERE / "out_replay" / "plans.json").read_text())
    small = []                                  # (memories, hops, pairs) for requests of 1 or 2 memories
    for name, inst in plans.items():
        cust = [tuple(c) for c in inst["customers"]]
        print(f"{name}: relay memories {inst['relay']}, customers {cust}")
        rows = {}
        for p in inst["plans"]:
            per_seed, approved_all = [], True
            for seed in SEEDS:
                r = read(p["label"], seed)
                if r is None:
                    per_seed.append(None); continue
                got = {c: 0 for c in cust}
                for q in r["per_request"]:
                    ends = tuple(sorted((int(q["route"].split("-")[0]), int(q["route"].split("-")[-1]))))
                    if q["approved"]:
                        got[ends] += q["accepted"]
                        if q["memo"] <= 2:
                            small.append((q["memo"], q["hops"], q["accepted"]))
                    elif not p["submit_full"]:
                        approved_all = False
                hops = {}
                for q in r["per_request"]:
                    ends = tuple(sorted((int(q["route"].split("-")[0]), int(q["route"].split("-")[-1]))))
                    hops[ends] = min(hops.get(ends, 9), q["hops"])
                # a customer with no request in the plan: share 0; hop count of its shortest route is in the model
                share = [got[c] / ALONE[hops[c]] if c in hops else 0.0 for c in cust]
                per_seed.append(dict(total=sum(got.values()), minshare=min(share), got=[got[c] for c in cust]))
            rows[p["label"]] = (p, per_seed, approved_all)
            done = [s for s in per_seed if s]
            if not done:
                print(f"   {p['label']} not finished"); continue
            tot = np.mean([s["total"] for s in done])
            print(f"   {p['label']} {'/'.join(p['tags']):38s} {p['requests']:38s} model {p['model_total']:7.1f} | simulated "
                  + " ".join(f"{s['total']:5d}" if s else "  n/a" for s in per_seed)
                  + f" mean {tot:7.1f} ({100 * (tot / p['model_total'] - 1):+5.1f}% vs model) | min share "
                  + " ".join(f"{s['minshare']:.2f}" if s else "n/a" for s in per_seed)
                  + f" (model {p['model_minshare']:.2f})" + ("" if approved_all else "  A PLANNED REQUEST WAS REJECTED")
                  + (f" | seeds differ {100 * abs(done[0]['total'] - done[-1]['total']) / tot:.1f}%" if len(done) == 2 else ""))
        def mean_total(tag, weighted=False):
            vals, w = [], []
            for p, per_seed, _ in rows.values():
                if tag in p["tags"] and all(per_seed):
                    vals.append(np.mean([s["total"] for s in per_seed])); w.append(p["fcfs_weight"] if weighted else 1)
            return float(np.average(vals, weights=w)) if vals else float("nan")
        f, e, l, g = mean_total("fcfs", True), mean_total("exact_total"), mean_total("lpround"), mean_total("greedy")
        mf, me = inst["model_fcfs_mean"], inst["model_exact"]
        print(f"   => first come mean {f:.1f} | greedy {g:.1f} | relax-and-round {l:.1f} | exact {e:.1f} || gain of exact over "
              f"first come: simulated {100 * (e / f - 1):+.1f}%, model {100 * (me / mf - 1):+.1f}% || relax-and-round vs exact "
              f"{100 * (l / e - 1):+.1f}%")
    if small:
        print("requests of 1 or 2 memories (memories, hops, pairs, pairs per memory relative to a 5-memory request):")
        for m, h, a in sorted(small):
            print(f"   {m} mem, {h} hops: {a} pairs -> {a / m:.1f} per memory, {100 * (a / m / (ALONE[h] / 5) - 1):+.1f}%")
