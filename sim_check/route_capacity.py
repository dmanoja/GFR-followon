"""Follow-on study, step 2: what the network delivers with NO router choosing anything.

Each run fixes the requests by hand (route, number of memories) and counts what arrives in a one-second window.
Nothing in site-packages is edited. Same 8-router network, memory settings and seeding as contention_check.py.

A request is written  route:memories  for example  0-2-3-4:5 .  Several requests are separated by commas.
Requests for the same node pair are made distinguishable by ending each later one 1,000 ps earlier
(the Reservation equality behaviour found in simulator check 1).
"""
import argparse, json, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent / "src"))

import numpy as np
from sequence.kernel.event import Event
from sequence.kernel.process import Process
from sequence.topology.router_net_topo import RouterNetTopo
import gfr_env_test as stage1
import contention_check as cc


class Launcher:
    def __init__(self, routers):
        self.routers, self.by_name = routers, {r.name: r for r in routers}

    def launch(self, path_names, identity, end_ps, memo, fidelity=0.85):
        stage1.apply_custom_routing(self.routers, path_names)
        self.by_name[path_names[0]].reserve_net_resource(path_names[-1], cc.REQ_START, end_ps, memo, fidelity, 1, identity)


def write_topology(path, relay_memo, atten):
    import itertools
    names = [f"Node_{i}" for i in range(8)]
    topo = {"stop_time": cc.REQ_END,
            "nodes": [{"name": n, "type": "QuantumRouter", "seed": i,
                       "memo_size": relay_memo if i in (2, 3) else 50} for i, n in enumerate(names)],
            "qconnections": [{"node1": names[a], "node2": names[b], "attenuation": atten, "distance": 10,
                              "type": "meet_in_the_middle"} for a, b in cc.EDGES],
            "cconnections": [{"node1": a, "node2": b, "delay": 1000000} for a, b in itertools.combinations(names, 2)]}
    Path(path).write_text(json.dumps(topo))


def run(label, requests, relay_memo, atten, seed, responder_app=False, fidelity=0.85, offset_same_pair=True,
        out="out_step2", coherence=0.1, fix_encoding=False):
    out_dir = HERE / out
    out_dir.mkdir(exist_ok=True)
    topo_path = out_dir / f"topo_{label}_seed{seed}.json"
    write_topology(topo_path, relay_memo, atten)
    topo = RouterNetTopo(str(topo_path))
    tl = topo.get_timeline()
    tl.seed(seed)
    n = 0
    for node_list in topo.get_nodes().values():
        for nd in node_list:
            if hasattr(nd, "set_seed"):
                nd.set_seed(seed * 100003 + n)
                n += 1
    routers = topo.get_nodes_by_type(RouterNetTopo.QUANTUM_ROUTER)
    for r in routers:
        ma = r.get_components_by_type("MemoryArray")[0]
        ma.update_memory_params("coherence_time", coherence)
        ma.update_memory_params("raw_fidelity", 0.99)
        if fix_encoding:
            # Review of 26 Dec 2026: update_memory_params sets memory.raw_fidelity (the tracked fidelity) but not
            # the copy in memory.encoding, from which the BSM builds the actual two-qubit state (components/
            # memory.py line 240, bsm.py lines 489-492, both versions). Off by default: the default is the
            # configuration of every earlier run, in the thesis and here.
            for m in ma.memories:
                m.encoding["raw_fidelity"] = 0.99
    by_name = {r.name: r for r in routers}
    apps, launcher = {}, Launcher(routers)
    c0 = time.process_time()
    tl.init()
    seen_pairs = {}
    for k, (route, memo) in enumerate(requests):
        pn = [f"Node_{i}" for i in route]
        if pn[0] not in apps:
            apps[pn[0]] = cc.App(by_name[pn[0]])
        pair = (route[0], route[-1])
        off = -1000 * seen_pairs.get(pair, 0) if offset_same_pair else 0
        seen_pairs[pair] = seen_pairs.get(pair, 0) + 1
        if responder_app and pn[-1] not in apps:
            apps[pn[-1]] = cc.App(by_name[pn[-1]])      # lets the destination release its memory after each pair
        apps[pn[0]].by_id[k + 1] = dict(route="-".join(map(str, route)), memo=memo, approved=None, accepted=0,
                                        fidelities=[], times=[])
        tl.schedule(Event(k * 50_000_000_000, Process(launcher, "launch", [pn, k + 1, cc.REQ_END + off, memo, fidelity])))
    tl.run()
    per = []
    for app in apps.values():
        for ident, rec in sorted(app.by_id.items()):
            per.append(dict(identity=ident, route=rec["route"], hops=rec["route"].count("-"), memo=rec["memo"],
                            approved=rec["approved"], accepted=rec["accepted"],
                            mean_fidelity=float(np.mean(rec["fidelities"])) if rec["fidelities"] else None,
                            first_s=((min(rec["times"]) - cc.REQ_START) / 1e12) if rec["times"] else None))
    import sequence as _seq
    res = dict(label=label, seed=seed, attenuation=atten, relay_memo=relay_memo, responder_app=responder_app,
               target_fidelity=fidelity, offset_same_pair=offset_same_pair, coherence_s=coherence, fix_encoding=fix_encoding,
               sequence_file=str(_seq.__file__), sequence_version=str(getattr(_seq, "__version__", "not exposed")),
               per_request=sorted(per, key=lambda r: r["identity"]), cpu_s=round(time.process_time() - c0, 1))
    (out_dir / f"{label}_seed{seed}.json").write_text(json.dumps(res, indent=1))
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("label")
    ap.add_argument("requests", help="for example 0-2-3-4:5,1-2-3-5:5")
    ap.add_argument("--relay", type=int, default=50)
    ap.add_argument("--atten", type=float, default=3.0)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--responder-app", action="store_true")
    ap.add_argument("--fidelity", type=float, default=0.85)
    ap.add_argument("--no-offset", action="store_true")
    ap.add_argument("--out", default="out_step2")
    ap.add_argument("--coherence", type=float, default=0.1)
    ap.add_argument("--fix-encoding", action="store_true")
    a = ap.parse_args()
    reqs = []
    for item in a.requests.split(","):
        route, memo = item.split(":")
        reqs.append(([int(x) for x in route.split("-")], int(memo)))
    r = run(a.label, reqs, a.relay, a.atten, a.seed, a.responder_app, a.fidelity, not a.no_offset, a.out, a.coherence, a.fix_encoding)
    print(json.dumps({k: r[k] for k in ("label", "seed", "per_request", "cpu_s")}))
