"""Step 2 of the sequence, part B: build the plans to replay in the simulator.
Design fixed in protocol/Step2_Confirmation_PreSpecification_2026-12-24.md. No learning.
Writes out_replay/plans.json and jobs_replay.txt (label, requests, relay memories, flags)."""
import itertools, json, sys
from pathlib import Path

import networkx as nx
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "step3"))
import alloc_model as am

EDGES = [(0, 2), (1, 2), (2, 3), (3, 4), (3, 5), (0, 6), (6, 7), (7, 4)]
INSTANCES = {"I1": (20, [(0, 4), (1, 5), (1, 4)]), "I2": (15, [(0, 4), (1, 5)]),
             "I3": (20, [(0, 5), (1, 4), (2, 3)]), "I4": (10, [(0, 5), (1, 4), (1, 3), (2, 4)])}


class Inst(am.Instance):
    """The planning model with a memory count per node (routers 2 and 3 hold R, the rest 50)."""
    def __init__(self, relay, customers, rates):
        g = nx.Graph(); g.add_edges_from(EDGES)
        self.mem = {v: (relay if v in (2, 3) else 50) for v in g.nodes()}
        super().__init__(g, None, customers, rates)

    def _constraints(self, extra_var=False):
        self.node_mem = 0
        a, ub, nvar = super()._constraints(extra_var)
        nodes = list(self.g.nodes())
        ub[:len(nodes)] = [self.mem[v] for v in nodes]
        return a, ub, nvar

    def _free(self, x):
        free = dict(self.mem)
        for j, m in enumerate(x):
            if m:
                for v, c in self.usage(j).items():
                    free[v] -= c * m
        return free

    def feasible(self, x):
        return all(v >= 0 for v in self._free(x).values()) and \
            all(sum(x[j] for j in idx) <= self.demand for idx in self.by_customer)

    def fcfs(self, order):
        x = np.zeros(len(self.routes), dtype=int); free = self._free(x)
        for k in order:
            j = self.by_customer[k][0]
            if self._fits(free, j, self.demand):
                x[j] = self.demand
                for v, c in self.usage(j).items():
                    free[v] -= c * self.demand
        return x


def req_string(inst, x, order=None):
    items = []
    idx = range(len(inst.routes)) if order is None else [inst.by_customer[k][0] for k in order]
    for j in idx:
        m = int(x[j]) if order is None else inst.demand      # first come: full requests, the simulator decides
        if m > 0:
            items.append("-".join(map(str, inst.routes[j][1])) + f":{m}")
    return ",".join(items)


if __name__ == "__main__":
    rates = am.load_rates()
    out = {}; jobs = []
    for name, (relay, customers) in INSTANCES.items():
        inst = Inst(relay, customers, rates)
        plans = {}                                            # request string -> record
        def add(tag, x, order=None, weight=None):
            s = req_string(inst, x, order)
            rec = plans.setdefault(s, dict(tags=[], x=[int(v) for v in x], model_total=inst.total(x),
                                           model_minshare=float(inst.shares(x).min()), fcfs_weight=0,
                                           submit_full=order is not None))
            rec["tags"].append(tag)
            if weight:
                rec["fcfs_weight"] += weight
        groups = {}
        for order in itertools.permutations(range(len(customers))):
            x = inst.fcfs(order)
            groups.setdefault(tuple(int(v) for v in x), []).append(order)
        nperm = sum(len(v) for v in groups.values())
        for x, orders in groups.items():
            add("fcfs", np.array(x), order=orders[0], weight=len(orders) / nperm)
        ex = inst.solve_total(); mm = inst.solve_maxmin()
        add("greedy", inst.rule_greedy_density()); add("lpround", inst.rule_lp_round()[0])
        add("exact_total", ex["x"]); add("exact_minshare", mm["x"])
        for x in [np.array(p["x"]) for p in plans.values() if not p["submit_full"]]:
            assert inst.feasible(x)
        recs = []
        for i, (s, rec) in enumerate(plans.items()):
            label = f"{name}p{i}"
            rec.update(label=label, requests=s)
            recs.append(rec)
            jobs.append(f"{label} {s} {relay} --responder-app")
        out[name] = dict(relay=relay, customers=customers, routes=["-".join(map(str, p)) + f" (customer {k})" for k, p in inst.routes],
                         alone_model=[float(a) for a in inst.alone], plans=recs,
                         model_fcfs_mean=sum(r["model_total"] * r["fcfs_weight"] for r in recs),
                         model_exact=ex["value"])
        print(name, "relay", relay, "customers", customers)
        for r in recs:
            print(f"   {r['label']}: {r['requests']:40s} model total {r['model_total']:7.1f}  min share {r['model_minshare']:.2f}  {r['tags']}"
                  + (f"  fcfs weight {r['fcfs_weight']:.2f}" if r['fcfs_weight'] else ""))
    (HERE / "out_replay").mkdir(exist_ok=True)
    (HERE / "out_replay" / "plans.json").write_text(json.dumps(out, indent=1))
    (HERE / "jobs_replay.txt").write_text("\n".join(jobs) + "\n")
    print(len(jobs), "plans to replay")
