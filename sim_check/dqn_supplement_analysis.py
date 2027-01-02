#!/usr/bin/env python
"""Analysis of the DQN supplement, as fixed in sections 6 and 8 of the frozen protocol.

Written before the supplementary run. Reads out_dqn/runs.csv and the stored pools,
writes out_dqn/analysis.txt, out_dqn/means.csv and out_dqn/summary.json.

Choices that use training scores only (protocol section 6), made at budget 200 for each partition:
  - the sampler setting, among 0.1, 1, 3, 10
  - the best learned baseline, among the DQN, the per-route value learner, epsilon-greedy, UCB1, Thompson
A tie goes to the method named first. The two choices are then used at every budget of that partition.
"""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

import dqn_supplement as D

OUT = D.OUT
LEARNED = ["dqn", "qlearning", "epsilon_greedy", "ucb1", "thompson"]
SAMPLERS = ["gfr_a0.1", "gfr_a1.0", "gfr_a3.0", "gfr_a10.0"]
CLASSICAL = ["shortest_path", "exhaustive_greedy"]
N_BOOT = 10000
PRIMARY = ("WS-30", 200)


def load_runs():
    rows = list(csv.DictReader(open(OUT / "runs.csv")))
    for r in rows:
        r["algo_seed"], r["budget"] = int(r["algo_seed"]), int(r["budget"])
        for k in ("calm_heldout", "robust_heldout", "calm_train"):
            r[k] = float(r[k])
        r["alloc"] = json.loads(r["alloc"])
    return rows


def per_seed_matrix(part, alloc):
    """Value of one allocation on each held-out simulation seed, in seed order.
    The held-out score is the mean of this vector, because the score is linear in the rates."""
    return np.array([sum(w * part.keybits[r] * (1.0 if part.test[r][h] else 0.0)
                         for r, w in alloc.items()) for h in part.test_seeds])


def pick(means, names):
    best = names[0]
    for n in names[1:]:
        if means[n] > means[best]:          # strict: a tie stays with the method named first
            best = n
    return best


def gain(a, b):
    if b == 0:
        return float("nan") if a == 0 else float("inf") * (1 if a > 0 else -1)
    return (a - b) / b


def resample(Xs, Xc, rng, heldout=True, algo=True, n=N_BOOT):
    """Two-source resampling of the gain of method s over method c.
    Xs, Xc: arrays (algorithm seeds, held-out seeds). The same resampled seeds serve both."""
    A, H = Xs.shape
    out = np.empty(n)
    for i in range(n):
        hi = rng.integers(0, H, H) if heldout else np.arange(H)
        ai = rng.integers(0, A, A) if algo else np.arange(A)
        out[i] = gain(Xs[np.ix_(ai, hi)].mean(), Xc[np.ix_(ai, hi)].mean())
    return out


def interval(g):
    undefined = int(np.isnan(g).sum())
    v = np.sort(g[~np.isnan(g)])
    n = len(v)
    lo, hi = v[int(np.floor(0.025 * (n - 1)))], v[int(np.ceil(0.975 * (n - 1)))]
    p = min(1.0, 2.0 * min(float((v <= 0).mean()), float((v >= 0).mean())))
    return dict(lo=float(lo), hi=float(hi), p=p, undefined=undefined,
                infinite=int(np.isinf(v).sum()))


def cohen_d(diff):
    sd = float(np.std(diff, ddof=1))
    m = float(np.mean(diff))
    if sd == 0:
        return float("nan") if m == 0 else float("inf") * (1 if m > 0 else -1)
    return m / sd


def pct(x):
    return "undefined" if x != x else f"{100 * x:+.1f}%"


def main():
    rows = load_runs()
    parts = D.build_partitions()
    lines = []

    def say(s=""):
        lines.append(s)
        print(s)

    cell = defaultdict(list)                       # (partition, budget, method) -> rows by seed
    for r in rows:
        cell[(r["partition"], r["budget"], r["method"])].append(r)
    for k, v in cell.items():
        v.sort(key=lambda r: r["algo_seed"])
        if [r["algo_seed"] for r in v] != D.ALGO_SEEDS:
            raise SystemExit(f"{k}: algorithm seeds are not 0 to 9")
    methods = list(D.METHODS)
    expected = len(parts) * len(D.BUDGETS) * len(methods) * len(D.ALGO_SEEDS)
    if len(rows) != expected:
        raise SystemExit(f"{len(rows)} rows, expected {expected}")

    # every held-out score in the file must be reproducible from the allocation and the stored episodes
    X = {}
    worst = 0.0
    for (pname, budget, m), v in cell.items():
        mat = np.array([per_seed_matrix(parts[pname], r["alloc"]) for r in v])
        X[(pname, budget, m)] = mat
        worst = max(worst, max(abs(mat[i].mean() - v[i]["calm_heldout"]) for i in range(len(v))))
    say(f"Rows: {len(rows)}. Largest difference between a stored held-out score and the score "
        f"recomputed from its allocation: {worst:.2e}")
    settings = json.load(open(OUT / "settings_choice.json"))
    say(f"DQN settings chosen on generated networks: {settings['chosen']} "
        f"(setting {settings['chosen_index']} of 0 to 7)")
    say("Mean score of the eight settings on the 200 generated networks: "
        + ", ".join(f"{m:.4f}" for m in settings["mean_score"]))
    say()

    mean = {k: float(np.mean([r["calm_heldout"] for r in v])) for k, v in cell.items()}
    mean_train = {k: float(np.mean([r["calm_train"] for r in v])) for k, v in cell.items()}
    mean_rob = {k: float(np.mean([r["robust_heldout"] for r in v])) for k, v in cell.items()}
    with open(OUT / "means.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["partition", "budget", "method", "mean_calm_heldout", "sd_over_algo_seeds",
                    "mean_calm_train", "mean_robust_heldout", "mean_routes_used"])
        for (pname, budget, m), v in sorted(cell.items(), key=lambda kv: (kv[0][0], kv[0][1], methods.index(kv[0][2]))):
            w.writerow([pname, budget, m, f"{mean[(pname, budget, m)]:.6f}",
                        f"{np.std([r['calm_heldout'] for r in v], ddof=1):.6f}",
                        f"{mean_train[(pname, budget, m)]:.6f}", f"{mean_rob[(pname, budget, m)]:.6f}",
                        f"{np.mean([int(r['routes_used']) for r in v]):.1f}"])

    summary = dict(settings=settings["chosen"], partitions={})
    for pname, part in parts.items():
        say("=" * 100)
        say(f"{pname}: {len(part.routes)} routes, training seeds {part.train_seeds[0]} to {part.train_seeds[-1]}, "
            f"held-out seeds {part.test_seeds[0]} to {part.test_seeds[-1]}")
        ceiling = max(part.test_rate[r] * part.keybits[r] for r in part.routes)
        say(f"Highest held-out value of any single route (a ceiling, used in no choice): {ceiling:.4f}")
        tr = {m: mean_train[(pname, 200, m)] for m in methods}
        sampler = pick(tr, SAMPLERS)
        second = pick(tr, LEARNED)
        say("Training score at budget 200 (means of ten algorithm seeds):")
        say("   samplers: " + ", ".join(f"{m} {tr[m]:.4f}" for m in SAMPLERS) + f"   -> {sampler}")
        say("   learned baselines: " + ", ".join(f"{m} {tr[m]:.4f}" for m in LEARNED) + f"   -> {second}")
        say()
        say("Held-out value when nothing fails, means of ten algorithm seeds")
        say(f"{'method':<20}" + "".join(f"{b:>10}" for b in D.BUDGETS))
        for m in methods:
            say(f"{m:<20}" + "".join(f"{mean[(pname, b, m)]:>10.4f}" for b in D.BUDGETS))
        say()
        say("Held-out value under the worst single link failure (reported separately; never the endpoint)")
        say(f"{'method':<20}" + "".join(f"{b:>10}" for b in D.BUDGETS))
        for m in methods:
            say(f"{m:<20}" + "".join(f"{mean_rob[(pname, b, m)]:>10.4f}" for b in D.BUDGETS))
        say()
        psum = dict(sampler=sampler, best_learned_by_training=second, ceiling=ceiling, budgets={})
        for comp_name, comp in (("the DQN", "dqn"), (f"the best learned baseline by training score ({second})", second)):
            say(f"Gain of the sampler ({sampler}) over {comp_name}")
            for b in D.BUDGETS:
                Xs, Xc = X[(pname, b, sampler)], X[(pname, b, comp)]
                ms, mc = mean[(pname, b, sampler)], mean[(pname, b, comp)]
                g = gain(ms, mc)
                diff = Xs.mean(axis=1) - Xc.mean(axis=1)
                d = cohen_d(diff)
                rec = dict(sampler_mean=ms, comparator_mean=mc, gain=g, cohen_d=d,
                           shortest_path=mean[(pname, b, "shortest_path")],
                           exhaustive_greedy=mean[(pname, b, "exhaustive_greedy")])
                line = (f"   budget {b:>3}: sampler {ms:.4f}, comparator {mc:.4f}, gain {pct(g)}; "
                        f"shortest-path {rec['shortest_path']:.4f}, exhaustive greedy {rec['exhaustive_greedy']:.4f}")
                if pname == "ER-67":
                    loo = []
                    for h in range(Xs.shape[1]):
                        keep = [j for j in range(Xs.shape[1]) if j != h]
                        loo.append(gain(Xs[:, keep].mean(), Xc[:, keep].mean()))
                    rec["leave_one_heldout_seed_out"] = loo
                    line += "; leaving out one held-out seed: " + ", ".join(pct(x) for x in loo)
                else:
                    rng = np.random.default_rng(D.label_int(f"bootstrap|{pname}|{b}|{comp}|both"))
                    both = interval(resample(Xs, Xc, rng))
                    rng = np.random.default_rng(D.label_int(f"bootstrap|{pname}|{b}|{comp}|algo"))
                    algo = interval(resample(Xs, Xc, rng, heldout=False))
                    rec.update(both=both, algo_only=algo)
                    line += (f"\n               95% interval, both sources {pct(both['lo'])} to {pct(both['hi'])}, "
                             f"p = {both['p']:.4f}; algorithm seeds only {pct(algo['lo'])} to {pct(algo['hi'])}; "
                             f"d over algorithm seeds = {d:.2f}"
                             + (f"; resamples with an undefined or infinite gain: {both['undefined']} and {both['infinite']}"
                                if both['undefined'] or both['infinite'] else ""))
                say(line)
                psum["budgets"].setdefault(str(b), {})[comp] = rec
            say()
        summary["partitions"][pname] = psum

    # ---------------------------------------------------------------- the primary endpoint
    pname, b = PRIMARY
    ps = summary["partitions"][pname]
    say("=" * 100)
    say(f"PRIMARY ENDPOINT: {pname}, budget {b}, held-out value when nothing fails")
    verdicts = {}
    for label, comp in (("against the DQN", "dqn"),
                        (f"against the best learned baseline by training score ({ps['best_learned_by_training']})",
                         ps["best_learned_by_training"])):
        rec = ps["budgets"][str(b)][comp]
        c1 = rec["gain"] > 0.40
        c2 = rec["both"]["p"] < 0.05
        c3 = rec["cohen_d"] > 0.5
        verdicts[comp] = dict(gain_above_40=bool(c1), p_below_05=bool(c2), d_above_05=bool(c3))
        say(f"  {label}: gain {pct(rec['gain'])} (95% interval {pct(rec['both']['lo'])} to {pct(rec['both']['hi'])}), "
            f"p = {rec['both']['p']:.4f}, d = {rec['cohen_d']:.2f}")
        say(f"     gain above 40%: {'reached' if c1 else 'not reached'};  p below .05: "
            f"{'reached' if c2 else 'not reached'};  d above 0.5: {'reached' if c3 else 'not reached'}")
    say(f"  classical references in the same cell: shortest-path {mean[(pname, b, 'shortest_path')]:.4f}, "
        f"exhaustive greedy {mean[(pname, b, 'exhaustive_greedy')]:.4f}")
    summary["primary"] = verdicts

    # ---------------------------------------------------------------- the six predictions
    say()
    say("PREDICTIONS (recorded in the protocol before any code was written)")
    g200 = ps["budgets"]["200"]["dqn"]["gain"]
    say(f"  1. Primary gain over the DQN below 40%: {'held' if g200 < 0.40 else 'did NOT hold'} ({pct(g200)})")
    small = [(bb, ps["budgets"][str(bb)]["dqn"]) for bb in (10, 25, 50)]
    ok2 = all(r["gain"] > 0.40 and r["shortest_path"] > max(r["sampler_mean"], r["comparator_mean"]) for _, r in small)
    say(f"  2. Budgets 10 to 50 on WS-30, gain above 40% and shortest-path above both: "
        f"{'held' if ok2 else 'did NOT hold'} (" + "; ".join(
            f"{bb}: {pct(r['gain'])}, shortest-path {r['shortest_path']:.4f} vs {max(r['sampler_mean'], r['comparator_mean']):.4f}"
            for bb, r in small) + ")")
    dq, ql = mean[(pname, 200, "dqn")], mean[(pname, 200, "qlearning")]
    say(f"  3. DQN at or below the per-route learner at 200 on WS-30: {'held' if dq <= ql else 'did NOT hold'} "
        f"({dq:.4f} vs {ql:.4f})")
    sec = ps["best_learned_by_training"]
    gsec = ps["budgets"]["200"][sec]["gain"]
    say(f"  4. Best learned baseline by training score is not the DQN ({sec}) and the sampler's gain over it is negative: "
        f"{'held' if (sec != 'dqn' and gsec < 0) else 'did NOT hold'} ({pct(gsec)})")
    say(f"  5. Sampler setting chosen by training score is 10: {'held' if ps['sampler'] == 'gfr_a10.0' else 'did NOT hold'} "
        f"({ps['sampler']})")
    learned_all = LEARNED + SAMPLERS
    top = max(learned_all, key=lambda m: mean[(pname, 200, m)])
    cl = max(mean[(pname, 200, m)] for m in CLASSICAL)
    say(f"  6. No learned method above the better classical reference at the primary endpoint: "
        f"{'held' if mean[(pname, 200, top)] <= cl else 'did NOT hold'} "
        f"(highest learned {top} {mean[(pname, 200, top)]:.4f}; better classical {cl:.4f})")

    (OUT / "analysis.txt").write_text("\n".join(lines) + "\n")
    json.dump(summary, open(OUT / "summary.json", "w"), indent=1)


if __name__ == "__main__":
    sys.exit(main())
