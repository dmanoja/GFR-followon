"""Sequence step 1, diagnostic: what happens, event by event, behind the counts of regression cases H and J.
Nothing in site-packages is edited; three methods are wrapped at run time to write down what they are given.
KNOWN FAULT (found 24 Dec, confirmed in the review of 26 Dec 2026): the two purification wrappers attach to
BBPSSW_BDS, and the class the simulator instantiates under its default formalism is BBPSSWCircuit. So the
"purification" lists this script writes are ALWAYS EMPTY and must not be read as "no rounds". Only the
application hand-over record is valid. Use trace_events2.py, which wraps the base class, for purification.
usage: trace_events.py <label> <requests> <target fidelity> <seed> <out-subdir>"""
import collections, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import contention_check as cc
import route_capacity as rc
from sequence.entanglement_management.purification.bbpssw_bds import BBPSSW_BDS

calls, pur, pur_fid = [], collections.Counter(), collections.Counter()

_get = cc.App.get_memory
def traced_get(self, info):
    prev, st, fid, remote = self.memory_counter, info.state, info.fidelity, info.remote_node
    _get(self, info)
    calls.append((self.node.name, int(self.node.timeline.now()), st, round(float(fid), 4), remote,
                  bool(self.memory_counter > prev)))
cc.App.get_memory = traced_get

_start = BBPSSW_BDS.start
def traced_start(self):
    pur[(self.owner.name, "round started", "")] += 1
    pur_fid[(self.owner.name, "kept memory fidelity when the round starts", round(float(self.kept_memo.fidelity), 4))] += 1
    return _start(self)
BBPSSW_BDS.start = traced_start

_urm = BBPSSW_BDS.update_resource_manager
def traced_urm(self, memory, state):
    which = "kept memory" if memory is self.kept_memo else "measured memory"
    pur[(self.owner.name, which, "set to " + state)] += 1
    if which == "kept memory":
        pur_fid[(self.owner.name, "kept memory fidelity when set to " + state, round(float(memory.fidelity), 4))] += 1
    return _urm(self, memory, state)
BBPSSW_BDS.update_resource_manager = traced_urm

if __name__ == "__main__":
    label, requests, fid, seed, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    reqs = [([int(x) for x in item.split(":")[0].split("-")], int(item.split(":")[1])) for item in requests.split(",")]
    res = rc.run(label, reqs, 50, 3.0, seed, True, fid, True, out)
    start_node = f"Node_{reqs[0][0][0]}"
    handed = collections.Counter((n, st, f, counted) for n, _, st, f, _, counted in calls)
    summary = dict(label=label, seed=seed, target_fidelity=fid, sequence_file=res["sequence_file"],
                   per_request=res["per_request"],
                   memories_handed_to_applications=[dict(node=n, state=st, fidelity=f, counted=c, times=k)
                                                    for (n, st, f, c), k in sorted(handed.items())],
                   purification=[dict(node=n, what=w, outcome=o, times=k) for (n, w, o), k in sorted(pur.items())],
                   purification_fidelities=[dict(node=n, what=w, fidelity=f, times=k)
                                            for (n, w, f), k in sorted(pur_fid.items())],
                   first_events_at_start_node=[c for c in calls if c[0] == start_node][:25])
    (HERE / out / f"trace_{label}_seed{seed}.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps({k: summary[k] for k in ("label", "per_request", "memories_handed_to_applications", "purification")}))
