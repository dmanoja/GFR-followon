"""Diagnostic trace of ONE episode of the thesis's Experiment B (19 September 2026), asked for by the author on
24 December 2026. Calls the thesis function surrogate.run_episode_on with the stored arguments of
data/grid/er_20n_seed42/9-11/t2_1_memo10/9-0-16-3-11__seed42.json. Writes only into followon/sim_check/<out>.
Nothing in site-packages, src/ or data/ is edited; two base-class methods are wrapped at run time.
usage: trace_thesis_expB.py <out-subdir>"""
import collections, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GI = HERE.parent.parent
sys.path.insert(0, str(GI / "src"))

import sequence
from sequence.app.request_app import RequestApp
from sequence.entanglement_management.entanglement_protocol import EntanglementProtocol

handed, proto = [], collections.Counter()

_get = RequestApp.get_memory
def traced_get(self, info):
    prev, st, fid, remote = self.memory_counter, info.state, info.fidelity, info.remote_node
    _get(self, info)
    handed.append((self.node.name, int(self.node.timeline.now()), st, round(float(fid), 4), remote,
                   bool(self.memory_counter > prev)))
RequestApp.get_memory = traced_get

_urm = EntanglementProtocol.update_resource_manager
def traced_urm(self, memory, state):
    if hasattr(self, "kept_memo"):                      # a purification protocol
        which = "kept memory" if memory is self.kept_memo else "measured memory"
        proto[(type(self).__name__, self.owner.name, which, "set to " + state, round(float(memory.fidelity), 4))] += 1
    return _urm(self, memory, state)
EntanglementProtocol.update_resource_manager = traced_urm

import surrogate as S

if __name__ == "__main__":
    out = HERE / sys.argv[1]; out.mkdir(exist_ok=True)
    route = [9, 0, 16, 3, 11]
    topo = GI / "data" / "topologies" / "er_20n_seed42.json"
    names, adj, _ = S.load_topology(str(topo))
    r = S.run_episode_on(str(topo), [names[i] for i in route], t2=1.0, raw_fidelity=0.99, target_fidelity=0.85,
                         memo_size=10, seed=42, swap_degradation=None, window_s=None)
    c = collections.Counter((n, st, f, rem, cnt) for n, _, st, f, rem, cnt in handed)
    summary = dict(episode="thesis Experiment B: er_20n_seed42, route 9-0-16-3-11, seed 42, T2 1.0 s, 10 memories, "
                           "raw 0.99, requested 0.85, default swap quality, 1 s window",
                   sequence_file=str(sequence.__file__),
                   result={k: r[k] for k in ("kgr", "fidelity", "latency", "accepted", "cpu_s")},
                   memories_handed_to_the_application=[dict(node=n, state=st, fidelity=f, partner=rem, counted=cnt, times=k)
                                                       for (n, st, f, rem, cnt), k in sorted(c.items())],
                   purification_protocol_updates=[dict(protocol=p, node=n, memory=w, outcome=o, fidelity_at_update=f, times=k)
                                                  for (p, n, w, o, f), k in sorted(proto.items())],
                   first_hand_overs=handed[:30])
    (out / "trace_expB_9-0-16-3-11_seed42.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps({k: summary[k] for k in ("result", "memories_handed_to_the_application")}))
