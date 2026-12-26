"""Read the regression matrix of sequence step 1 for both simulator versions and print them side by side."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES = "A B C D E F G H J K L M B2".split()
WHAT = {"A": "1 hop, both ends have an app", "B": "1 hop, start app only", "C": "same pair twice, no offset",
        "D": "same pair twice, offset", "E": "shared relays, 20 memories", "F": "shared relays, 15 memories",
        "G": "disjoint routes", "H": "2 hops, target 0.95 (purification)", "J": "4 hops",
        "K": "same PATH twice, identical requests, no offset", "L": "same path twice, offset",
        "M": "as B, coherence 0.05 s", "B2": "B re-run after the script gained --coherence"}
# Review of 26 Dec 2026: on 1.0.0, in the no-offset cases C and K, the split between the two requests is a label
# and not a route: the two reservations compare equal, so pairs are credited to whichever request the memory index
# maps to (C seed 43: the 372 pairs arrive at the picosecond of route 0-6-7-4 in case D, and are labelled 0-2-3-4).
PACKAGE = {"out_reg_v100": ".venv", "out_reg_v131": "env_sequence_1_3_1"}


def load(folder, case, seed):
    p = HERE / folder / f"{case}_seed{seed}.json"
    if not p.exists():
        return None
    r = json.loads(p.read_text())
    assert PACKAGE[folder] in r["sequence_file"], f"{p} was not produced by the simulator copy of its folder"
    return r


def cell(r):
    if r is None:
        return "not finished"
    return " + ".join((str(q["accepted"]) if q["approved"] else "rejected") for q in r["per_request"])


if __name__ == "__main__":
    for case in CASES:
        print(f"{case}  {WHAT[case]}")
        for seed in (42, 43):
            a, b = load("out_reg_v100", case, seed), load("out_reg_v131", case, seed)
            fid = lambda r: "" if r is None else " fid " + "/".join(
                f"{q['mean_fidelity']:.4f}" if q.get("mean_fidelity") else "-" for q in r["per_request"])
            print(f"   seed {seed}: 1.0.0  {cell(a):>18}{fid(a)}   |   1.3.1  {cell(b):>18}{fid(b)}")
