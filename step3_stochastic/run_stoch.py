"""Sequence step 3: the stochastic finite-window headroom test. Design and gate in FollowOn_Run_Log.md (24 Dec 2026).
24 settings x 30 instances (instances 0-14 have 3 customers, 15-29 have 4). No learning."""
import csv, itertools
from multiprocessing import Pool
from pathlib import Path

import stoch_model as sm

HERE = Path(__file__).resolve().parent
SEED0, N_INST = 20261225, 30
SETTINGS = list(itertools.product(("hard", "medium", "easy"), ("flat", "steep"), (6, 10), (1, 2)))


def one(args):
    si, i = args
    level, ratio, R, need = SETTINGS[si]
    K = 3 if i < N_INST // 2 else 4
    seed = SEED0 + 7919 * i + 104729 * si
    kind = "ws" if i % 2 == 0 else "er"
    inst = sm.random_sinst(kind, R, K, level, ratio, need, seed)
    opt = inst.solve_opt()
    a2, p2 = inst.best_static()
    p1 = inst.static_value(inst.chance_blind())
    p0 = inst.fcfs()
    p4, beta = inst.random_multipath()
    p3 = inst.evaluate_policy(inst.rolling_policy())
    assert max(p0, p1, p2, p3, p4) <= opt + 1e-9
    return dict(level=level, ratio=ratio, node_mem=R, need=need, instance=i, kind=kind, customers=K, seed=seed,
                opt=opt, p0_fcfs=p0, p1_blind=p1, p2_static=p2, p3_rolling=p3, p4_multipath=p4, p4_beta=beta)


if __name__ == "__main__":
    jobs = [(si, i) for si in range(len(SETTINGS)) for i in range(N_INST)]
    with Pool(4) as pool:
        rows = pool.map(one, jobs, chunksize=6)
    out = HERE / "out" / "stoch_headroom.csv"
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print("wrote", out, len(rows))
