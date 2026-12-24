"""Follow-on study, simulator check 1: can SeQUeNCe 1.0.0 run several customers at once?

Nothing in site-packages is edited. Two modes:
  inspect  run to 2 ms after the window opens and read, per node and per reservation, the memories booked and the
           memories named by the loaded rules. Costs seconds.
  full     run the whole 1 s window and count deliveries per reservation, with a mid-window engagement snapshot.
Cases:
  solo1, solo2   one customer alone
  two_ample      customers 1 and 2 together, 50 memories at every router
  two_scarce     the same, relays 2 and 3 cut to 15 memories
  same_ident     customer 1 on two link-disjoint routes, identical requests
  same_offset    the same, second request ends 1,000 ps earlier
"""
import argparse, itertools, json, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "src"))

import numpy as np
from sequence.app.request_app import RequestApp
from sequence.kernel.event import Event
from sequence.kernel.process import Process
from sequence.topology.router_net_topo import RouterNetTopo
import gfr_env_test as stage1

REQ_START, REQ_END = 1_000_000_000_000, 2_000_000_000_000
EDGES = [(0, 2), (1, 2), (2, 3), (3, 4), (3, 5), (0, 6), (6, 7), (7, 4)]
R1, R2, R1B = [0, 2, 3, 4], [1, 2, 3, 5], [0, 6, 7, 4]
CASES = {  # name -> (list of (route, end-time offset in ps), relay memories)
    "solo1": ([(R1, 0)], 50), "solo2": ([(R2, 0)], 50),
    "two_ample": ([(R1, 0), (R2, 0)], 50), "two_scarce": ([(R1, 0), (R2, 0)], 15),
    "same_ident": ([(R1, 0), (R1B, 0)], 50), "same_offset": ([(R1, 0), (R1B, -1000)], 50),
}


def write_topology(path, relay_memo, atten=5.3):
    names = [f"Node_{i}" for i in range(8)]
    topo = {"stop_time": REQ_END,
            "nodes": [{"name": n, "type": "QuantumRouter", "seed": i,
                       "memo_size": relay_memo if i in (2, 3) else 50} for i, n in enumerate(names)],
            "qconnections": [{"node1": names[a], "node2": names[b], "attenuation": atten, "distance": 10,
                              "type": "meet_in_the_middle"} for a, b in EDGES],
            "cconnections": [{"node1": a, "node2": b, "delay": 1000000} for a, b in itertools.combinations(names, 2)]}
    Path(path).write_text(json.dumps(topo))


class App(RequestApp):
    def __init__(self, node):
        super().__init__(node)
        self.by_id = {}

    def get_reservation_result(self, reservation, result):
        rec = self.by_id.get(reservation.identity)
        if rec is not None:
            rec["approved"] = bool(result)
        super().get_reservation_result(reservation, result)

    def get_memory(self, info):
        res = self.memo_to_reservation.get(info.index)
        prev, fid = self.memory_counter, info.fidelity
        super().get_memory(info)
        if self.memory_counter > prev and res is not None and res.identity in self.by_id:
            rec = self.by_id[res.identity]
            rec["accepted"] += 1
            rec["fidelities"].append(fid)
            rec["times"].append(self.node.timeline.now())


class Launcher:
    def __init__(self, routers, memo):
        self.routers, self.by_name, self.memo = routers, {r.name: r for r in routers}, memo

    def launch(self, path_names, identity, end_ps):
        stage1.apply_custom_routing(self.routers, path_names)
        self.by_name[path_names[0]].reserve_net_resource(path_names[-1], REQ_START, end_ps, self.memo, 0.85, 1, identity)


class Probe:
    def __init__(self, routers):
        self.routers, self.snaps = routers, {}

    def snap(self, label):
        out = {}
        for node in self.routers:
            rm = node.resource_manager
            booked = {}
            for card in node.network_manager.get_timecards():
                for res in card.reservations:
                    booked.setdefault(res.identity, []).append(card.memory_index)
            if not booked:
                continue
            rules, by_action = {}, {}
            for rule in rm.rule_manager.rules:
                idx = rule.condition_args.get("memory_indices") if isinstance(rule.condition_args, dict) else None
                if rule.reservation is not None and idx is not None:
                    rules.setdefault(rule.reservation.identity, set()).update(idx)
                    by_action.setdefault(f"{rule.reservation.identity}:{rule.action.__name__}", []).append(sorted(idx))
            engaged = {i: sum(1 for m in ms if rm.memory_manager[m].state != "RAW") for i, ms in booked.items()}
            out[node.name.replace("Node_", "")] = {
                "booked": {str(i): sorted(ms) for i, ms in booked.items()},
                "rule_memories": {str(i): sorted(s) for i, s in rules.items()},
                "booked_not_raw": {str(i): n for i, n in engaged.items()}, "rules_by_action": by_action}
        self.snaps[label] = out


def run(case, mode, seed, memo=5, atten=5.3):
    reqs, relay_memo = CASES[case]
    tag = "" if atten == 5.3 else f"_att{atten:g}"
    topo_path = HERE / "out" / f"topo_relay{relay_memo}{tag}_{case}_{mode}_{seed}.json"
    write_topology(topo_path, relay_memo, atten)
    topo = RouterNetTopo(str(topo_path))
    tl = topo.get_timeline()
    tl.seed(seed)
    n = 0
    for node_list in topo.get_nodes().values():      # reseed every node, midpoint stations included
        for nd in node_list:
            if hasattr(nd, "set_seed"):
                nd.set_seed(seed * 100003 + n)
                n += 1
    routers = topo.get_nodes_by_type(RouterNetTopo.QUANTUM_ROUTER)
    for r in routers:                                # same settings as the dissertation's main results
        ma = r.get_components_by_type("MemoryArray")[0]
        ma.update_memory_params("coherence_time", 0.1)
        ma.update_memory_params("raw_fidelity", 0.99)
    by_name = {r.name: r for r in routers}
    apps, launcher, probe = {}, Launcher(routers, memo), Probe(routers)
    if mode == "inspect":
        tl.stop_time = REQ_START + 2_000_000_000     # 2 ms into the window
    c0 = time.process_time()
    tl.init()
    for k, (route, off) in enumerate(reqs):
        pn = [f"Node_{i}" for i in route]
        if pn[0] not in apps:
            apps[pn[0]] = App(by_name[pn[0]])
        apps[pn[0]].by_id[k + 1] = dict(route="-".join(map(str, route)), approved=None, accepted=0, fidelities=[], times=[])
        tl.schedule(Event(k * 50_000_000_000, Process(launcher, "launch", [pn, k + 1, REQ_END + off])))
    tl.schedule(Event(REQ_START + 1_000_000_000, Process(probe, "snap", ["1 ms"])))
    if mode == "full":
        tl.schedule(Event(REQ_START + 500_000_000_000, Process(probe, "snap", ["0.5 s"])))
    tl.run()
    per = []
    for app in apps.values():
        for ident, rec in sorted(app.by_id.items()):
            per.append(dict(identity=ident, route=rec["route"], approved=rec["approved"], accepted=rec["accepted"],
                            mean_fidelity=float(np.mean(rec["fidelities"])) if rec["fidelities"] else None,
                            first_s=((min(rec["times"]) - REQ_START) / 1e12) if rec["times"] else None))
    res = dict(case=case, mode=mode, seed=seed, memo=memo, attenuation=atten, relay_memo=relay_memo, per_request=sorted(per, key=lambda r: r["identity"]),
               probe=probe.snaps, cpu_s=round(time.process_time() - c0, 1))
    (HERE / "out" / f"{case}{tag}_{mode}_seed{seed}.json").write_text(json.dumps(res, indent=1))
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("case", choices=list(CASES)); ap.add_argument("mode", choices=["inspect", "full"])
    ap.add_argument("--seed", type=int, default=42); ap.add_argument("--atten", type=float, default=5.3)
    a = ap.parse_args()
    r = run(a.case, a.mode, a.seed, atten=a.atten)
    print(json.dumps({k: r[k] for k in ("case", "mode", "seed", "per_request", "cpu_s")}))
    if a.mode == "inspect":
        for node, d in r["probe"].get("1 ms", {}).items():
            print(f"  node {node}: booked {d['booked']} | rule memories {d['rule_memories']}")
