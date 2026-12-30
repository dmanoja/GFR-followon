"""Direct check of the states built for new link pairs in a THESIS-RUNNER episode (30 December 2026).

Re-runs one stored episode of data/grid through the thesis function surrogate.run_episode_on with the stored
arguments, in one of two variants:

  asis   exactly as the thesis runner runs it
  fixed  the same, but the link-fidelity value is also written to the copy the simulator uses to build states
         (memory.encoding["raw_fidelity"]); see chair report section 164

In both, the function that builds the state of a new link pair (components/bsm.py, _set_state_with_fidelity)
is wrapped at run time to write down the fidelity it was given and which Bell state the pair actually received.
Nothing in site-packages, src/ or data/ is edited or written. Output goes to followon/sim_check/<out>/.

usage: state_fidelity_check.py <stored-episode.json> <asis|fixed> <out-subdir>
"""
import collections, json, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
GI = HERE.parent.parent
sys.path.insert(0, str(GI / "src"))

import sequence
from sequence.components import bsm as BSM_MOD
from sequence.components.memory import MemoryArray

calls = collections.Counter()          # (fidelity argument, pair got the intended Bell state?) -> times
formalisms = collections.Counter()

_orig_set = BSM_MOD._set_state_with_fidelity
def traced_set(keys, desired_state, fidelity, rng, qm):
    _orig_set(keys, desired_state, fidelity, rng, qm)
    formalisms[str(qm.get_active_formalism())] += 1
    st = np.asarray(qm.get(keys[0]).state)
    d = np.asarray(desired_state, dtype=complex)
    if st.ndim == 1:                                   # ket: overlap is 1 or 0 for Bell states
        got = abs(np.vdot(d, st)) ** 2
    else:                                              # density matrix: <d|rho|d>
        got = float(np.real(np.vdot(d, st @ d)))
    calls[(round(float(fidelity), 6), round(float(got), 6))] += 1
BSM_MOD._set_state_with_fidelity = traced_set

VARIANT = sys.argv[2]
if VARIANT == "fixed":
    _orig_ump = MemoryArray.update_memory_params
    def fixed_ump(self, arg_name, value):
        _orig_ump(self, arg_name, value)
        if arg_name == "raw_fidelity":
            for m in self.memories:
                m.encoding["raw_fidelity"] = value
    MemoryArray.update_memory_params = fixed_ump
elif VARIANT != "asis":
    raise SystemExit("variant must be asis or fixed")

import surrogate as S
import provenance as P

if __name__ == "__main__":
    stored_path = Path(sys.argv[1]).resolve()
    out = HERE / sys.argv[3]; out.mkdir(exist_ok=True)
    rec = json.loads(stored_path.read_text())
    topo = GI / "data" / "topologies" / (rec["topology"] + ".json")
    names, adj, _ = S.load_topology(str(topo))
    route = [int(x) for x in rec["route"].split("-")]
    r = S.run_episode_on(str(topo), [names[i] for i in route], t2=rec["t2"], raw_fidelity=rec["raw_fidelity"],
                         target_fidelity=rec["accept_threshold"], memo_size=rec["memo_size"], seed=rec["seed"],
                         swap_degradation=rec.get("swap"), window_s=rec.get("window"))
    n = sum(calls.values())
    intended = sum(k for (f, got), k in calls.items() if got > 0.5)
    same = {k: (rec.get(k) == r.get(k)) for k in ("accepted", "kgr", "fidelity", "latency")}
    summary = dict(stored_file=str(stored_path.relative_to(GI)), variant=VARIANT,
                   sequence_version=P.simulator_version(), sequence_file=str(sequence.__file__),
                   runner_source=P.runner_source("surrogate.run_episode_on")["sha256"],
                   stored={k: rec.get(k) for k in ("accepted", "kgr", "fidelity", "latency", "cpu_s")},
                   rerun={k: r.get(k) for k in ("accepted", "kgr", "fidelity", "latency", "cpu_s")},
                   rerun_equals_stored=same,
                   formalism=dict(formalisms),
                   link_pair_states_built=n,
                   fidelity_argument_given={str(f): sum(k for (ff, _), k in calls.items() if ff == f)
                                            for f in sorted({f for f, _ in calls})},
                   pairs_given_the_intended_bell_state=intended,
                   share_intended=(intended / n if n else None),
                   detail=[dict(fidelity_argument=f, overlap_with_intended=got, times=k)
                           for (f, got), k in sorted(calls.items())])
    name = f"{rec['topology']}__{rec['route']}__seed{rec['seed']}__{VARIANT}.json"
    (out / name).write_text(json.dumps(summary, indent=1))
    print(json.dumps({k: summary[k] for k in ("stored_file", "variant", "rerun", "rerun_equals_stored",
                                              "link_pair_states_built", "fidelity_argument_given", "share_intended")}))
