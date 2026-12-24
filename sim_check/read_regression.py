"""Read the regression matrix of sequence step 1 for both simulator versions and print them side by side."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES = "A B C D E F G H J".split()
WHAT = {"A": "1 hop, both ends have an app", "B": "1 hop, start app only", "C": "same pair twice, no offset",
        "D": "same pair twice, offset", "E": "shared relays, 20 memories", "F": "shared relays, 15 memories",
        "G": "disjoint routes", "H": "2 hops, target 0.95 (purification)", "J": "4 hops"}


def load(folder, case, seed):
    p = HERE / folder / f"{case}_seed{seed}.json"
    return json.loads(p.read_text()) if p.exists() else None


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
