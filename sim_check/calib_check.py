"""Check of the thesis's two-node link calibration (src/link_calibration.py), run in the follow-on folder.

Question (outside review of 26 Dec 2026, finding 2): the calibration counts memories left ENTANGLED at Node_B
at the end of the run. Is that the same number as the pairs the application accepted, or a leftover count?

This script rebuilds the same two-node episode (same JSON fields, same window, same parameter calls, app at
Node_A) and records, for one episode:
  - app counter at Node_A (pairs accepted by the application)
  - memories ENTANGLED at Node_B and at Node_A at the end
  - generation attempts that ended in success / failure on the primary side (wrapped at run time, nothing
    in site-packages is edited)
Options: --both puts an application at Node_B as well; --reseed N reseeds every node (routers and BSM) as
src/surrogate.py does, to get independent replicates. Without --reseed the seeding is the calibration's own
(timeline seed 42, node seeds from the JSON).
Nothing here changes a thesis file or a stored result.
"""
import argparse, itertools, json, os, sys, time

ap = argparse.ArgumentParser()
ap.add_argument("--atten", type=float, required=True)
ap.add_argument("--memo", type=int, default=50)
ap.add_argument("--both", action="store_true")
ap.add_argument("--reseed", type=int, default=None)
ap.add_argument("--out", required=True)
a = ap.parse_args()

import sequence
from sequence.topology.router_net_topo import RouterNetTopo
from sequence.app.request_app import RequestApp
from sequence.entanglement_management.generation.barret_kok import BarretKokA

counts = {"succeed_primary": 0, "fail_primary": 0, "succeed_all": 0, "fail_all": 0}
_s, _f = BarretKokA._entanglement_succeed, BarretKokA._entanglement_fail
def succ(self, *x, **k):
    counts["succeed_all"] += 1
    if getattr(self, "primary", False): counts["succeed_primary"] += 1
    return _s(self, *x, **k)
def fail(self, *x, **k):
    counts["fail_all"] += 1
    if getattr(self, "primary", False): counts["fail_primary"] += 1
    return _f(self, *x, **k)
BarretKokA._entanglement_succeed, BarretKokA._entanglement_fail = succ, fail

tag = f"a{a.atten:g}_m{a.memo}_{'both' if a.both else 'one'}_{'orig' if a.reseed is None else 'rs%d' % a.reseed}"
os.makedirs(a.out, exist_ok=True)
tj = os.path.join(a.out, f"topo_{tag}.json")
names = ["Node_A", "Node_B"]
json.dump({
    "stop_time": 2_000_000_000_000,
    "nodes": [{"name": n, "type": "QuantumRouter", "seed": i, "memo_size": a.memo} for i, n in enumerate(names)],
    "qconnections": [{"node1": "Node_A", "node2": "Node_B", "attenuation": a.atten, "distance": 10,
                      "type": "meet_in_the_middle"}],
    "cconnections": [{"node1": x, "node2": y, "delay": 1_000_000} for x, y in itertools.combinations(names, 2)],
}, open(tj, "w"))

topo = RouterNetTopo(tj)
tl = topo.get_timeline()
tl.seed(42)
if a.reseed is not None:
    n = 0
    for lst in topo.get_nodes().values():
        for nd in lst:
            if hasattr(nd, "set_seed"):
                nd.set_seed(a.reseed * 100003 + n); n += 1
routers = topo.get_nodes_by_type(RouterNetTopo.QUANTUM_ROUTER)
for r in routers:
    ma = r.get_components_by_type("MemoryArray")[0]
    ma.update_memory_params("coherence_time", -1)
    ma.update_memory_params("raw_fidelity", 0.9)
A = next(r for r in routers if r.name == "Node_A"); B = next(r for r in routers if r.name == "Node_B")
appA = RequestApp(A)
appB = RequestApp(B) if a.both else None
t0 = time.process_time()
tl.init()
appA.start("Node_B", 1_000_000_000_000, 2_000_000_000_000, a.memo, 0.5)
tl.run()
cpu = time.process_time() - t0
entB = sum(1 for i in B.resource_manager.memory_manager if i.state == "ENTANGLED")
entA = sum(1 for i in A.resource_manager.memory_manager if i.state == "ENTANGLED")
att = counts["succeed_primary"] + counts["fail_primary"]
rec = dict(tag=tag, atten=a.atten, memo=a.memo, both=a.both, reseed=a.reseed, sequence_file=sequence.__file__,
           app_counter_A=appA.memory_counter, entangled_B_end=entB, entangled_A_end=entA,
           calibration_style_rate=entB / a.memo, attempts_primary=att, **counts,
           per_attempt_success=(counts["succeed_primary"] / att if att else None), cpu_s=round(cpu, 2))
json.dump(rec, open(os.path.join(a.out, f"{tag}.json"), "w"), indent=1)
print(json.dumps(rec))
