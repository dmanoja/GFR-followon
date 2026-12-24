"""Sequence step 1, second diagnostic pass. Three arms for a case, same seed:
   plain        the installed behaviour of the imported sequence version
   emulate131   ONLY on 1.0.0: the application's get_memory is replaced at run time by the 1.3.1 logic
                (a PURIFIED memory is treated like an ENTANGLED one: counted if good enough, and released).
Records every hand-over to an application and every update a protocol sends to the resource manager, by protocol
class, node and new state. Nothing in site-packages is edited.
usage: trace_events2.py <label> <requests> <target fidelity> <seed> <out-subdir> [emulate131]"""
import collections, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import contention_check as cc
import route_capacity as rc
from sequence.app.request_app import RequestApp
from sequence.entanglement_management.entanglement_protocol import EntanglementProtocol

EMULATE = len(sys.argv) > 6 and sys.argv[6] == "emulate131"
handed, proto = [], collections.Counter()

if EMULATE:
    def get_memory_131(self, info):
        # the logic of sequence 1.3.1 app/request_app.py get_memory, without its metrics calls
        if info.state != "ENTANGLED" and info.state != "PURIFIED":
            return
        if info.index in self.memo_to_reservation:
            reservation = self.memo_to_reservation[info.index]
            valid = info.fidelity >= reservation.fidelity
            if info.remote_node == reservation.initiator and valid:
                self.node.resource_manager.update(None, info.memory, "RAW")
            elif info.remote_node == reservation.responder and valid:
                self.memory_counter += 1
                self.node.resource_manager.update(None, info.memory, "RAW")
    RequestApp.get_memory = get_memory_131

_get = cc.App.get_memory
def traced_get(self, info):
    prev, st, fid, remote = self.memory_counter, info.state, info.fidelity, info.remote_node
    _get(self, info)
    handed.append((self.node.name, int(self.node.timeline.now()), st, round(float(fid), 4), remote,
                   bool(self.memory_counter > prev)))
cc.App.get_memory = traced_get

_urm = EntanglementProtocol.update_resource_manager
def traced_urm(self, memory, state):
    role = ""
    if hasattr(self, "kept_memo"):
        role = "kept" if memory is self.kept_memo else "measured"
    proto[(type(self).__name__, self.owner.name, role, state)] += 1
    return _urm(self, memory, state)
EntanglementProtocol.update_resource_manager = traced_urm

if __name__ == "__main__":
    label, requests, fid, seed, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    reqs = [([int(x) for x in item.split(":")[0].split("-")], int(item.split(":")[1])) for item in requests.split(",")]
    arm = "emulate131" if EMULATE else "plain"
    res = rc.run(f"{label}_{arm}", reqs, 50, 3.0, seed, True, fid, True, out)
    start = f"Node_{reqs[0][0][0]}"
    c = collections.Counter((n, st, f, cnt) for n, _, st, f, _, cnt in handed)
    by_class = collections.Counter()
    for (p, n, role, state), k in proto.items():
        by_class[(p, role, state)] += k
    summary = dict(label=label, arm=arm, seed=seed, target_fidelity=fid, sequence_file=res["sequence_file"],
                   counted=[q["accepted"] for q in res["per_request"]],
                   hand_overs=[dict(node=n, state=st, fidelity=f, counted=cnt, times=k) for (n, st, f, cnt), k in sorted(c.items())],
                   protocol_updates_all_nodes=[dict(protocol=p, memory=role, new_state=s, times=k)
                                               for (p, role, s), k in sorted(by_class.items())],
                   protocol_updates_by_node=[dict(protocol=p, node=n, memory=role, new_state=s, times=k)
                                             for (p, n, role, s), k in sorted(proto.items())],
                   hand_over_times_at_start_node=[t for n, t, *_ in handed if n == start])
    (HERE / out / f"trace2_{label}_{arm}_seed{seed}.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps({k: summary[k] for k in ("label", "arm", "counted", "protocol_updates_all_nodes")}))
