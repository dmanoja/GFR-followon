"""The portfolio sampler scored on its final draws alone (30 Dec 2026, post-submission, supplementary).

Trains the thesis sampler exactly as src/enumfree.run_gfn does and keeps the three scores that
function folds into one: the best of the final 4,096 draws, the best scored during training, and
the larger of the two (what the thesis files report). The thesis code is imported, not edited:
enumfree.train_tracking_best, then portfolio_gfn.sample_portfolios, in run_gfn's order, so the
random stream is the same. Nothing under src/ or data/ is written.

usage:  sampler_final_only.py run --ks 3,4 --seeds 0 --workers 4     (trains; skips finished runs)
        sampler_final_only.py collect                                (tables, gate, comparison)
Protocol and predictions: FollowOn_Run_Log.md, entry of 30 Dec 2026.
"""
import argparse, concurrent.futures as cf, csv, hashlib, json, platform, statistics as st, subprocess, sys, time
from pathlib import Path

GI = Path(__file__).resolve().parents[2]
SRC = GI / "src"
POOL = str(GI / "data/grid/er_20n_seed55_deg8/0-12/t2_0.1_memo10_swap0.98")
OUT = Path(__file__).resolve().parent / "out_sampler_final"
ITERS, BATCH, SAMPLES, LAM = 12000, 64, 4096, 100.0
# data/enumfree_dense_symmetric.csv: certified optimum at k = 3, 4; best value on record at 5, 6.
REFERENCE = {3: 0.2022816286349308, 4: 0.21006169127473584, 5: 0.21472972885861888, 6: 0.21395172259463835}
CERTIFIED = {3, 4}


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def one(job):
    k, seed = job
    out = OUT / f"k{k}_seed{seed}.json"
    if out.exists():
        return json.loads(out.read_text())
    sys.path.insert(0, str(SRC))
    import torch
    torch.set_num_threads(1)
    import tournament as T
    import enumfree as E
    from portfolio_gfn import PortfolioProblem, sample_portfolios
    assert (E.GFN_ITERS, E.GFN_BATCH, E.GFN_SAMPLES) == (ITERS, BATCH, SAMPLES)
    pool = T.Pool(POOL)
    prob = PortfolioProblem(pool, list(pool.eligible), LAM)
    t0 = time.time()
    model, train_best = E.train_tracking_best(prob, k, ITERS, BATCH, seed)     # as run_gfn, line 1
    counts = sample_portfolios(model, prob, k, SAMPLES)                          # as run_gfn, line 2
    vals = {c: prob.robust_value(c) for c in counts}
    best = max(vals, key=vals.get)
    rec = dict(k=k, seed=seed, routes=prob.n,
               final=vals[best], final_set="+".join(prob.routes[i] for i in best),
               draws_on_final_best=counts[best], train_best=train_best,
               larger_of_two=max(vals[best], train_best),
               distinct_final=len(vals),
               near_final=sum(1 for v in vals.values() if v >= 0.95 * vals[best]),            # run_gfn's count
               near_reference=sum(1 for v in vals.values() if v >= 0.95 * REFERENCE[k]),
               draws_at_reference=sum(n for c, n in counts.items() if vals[c] >= REFERENCE[k] - 1e-9),
               iters=ITERS, batch=BATCH, samples=SAMPLES, lam=LAM, torch_threads=1,
               seconds=round(time.time() - t0, 1), torch=torch.__version__, python=platform.python_version(),
               thesis_commit=subprocess.run(["git", "-C", str(GI), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
               sha256={f: sha(SRC / f) for f in ("enumfree.py", "portfolio_gfn.py", "tournament.py", "failover.py")},
               script_sha256=sha(__file__))
    tmp = out.with_suffix(".json.tmp"); tmp.write_text(json.dumps(rec, indent=1)); tmp.replace(out)
    return rec


def fisher(a, b, n=10):
    """Two-sided Fisher exact p for a of n against b of n (sum of tables no more likely than the observed)."""
    from math import comb
    tot = a + b; den = comb(2 * n, tot)
    p = lambda x: comb(n, x) * comb(n, tot - x) / den
    return sum(p(x) for x in range(max(0, tot - n), min(n, tot) + 1) if p(x) <= p(a) * (1 + 1e-9))


def collect():
    recs = [json.loads(f.read_text()) for f in sorted(OUT.glob("k*_seed*.json"))]
    rl = {(int(r["k"]), r["explore"], r["eval_epsilon"]): r for r in csv.DictReader(open(GI / "data/reinforce_evalprotocol_2026-12-26.csv"))}
    rows, ok_all = [], True
    for k in (3, 4, 5, 6):
        sub = sorted((r for r in recs if r["k"] == k), key=lambda r: r["seed"])
        if not sub: continue
        ref = REFERENCE[k]
        gate = [abs(r["larger_of_two"] - ref) <= 1e-12 for r in sub]; ok_all &= all(gate)
        hit = lambda v: v >= ref - 1e-9
        print(f"\nk = {k}  reference {ref:.10f} ({'certified optimum' if k in CERTIFIED else 'best on record'})  runs {len(sub)}")
        print("  seed   final        training best  larger of two  = stored?  distinct  near  draws at ref  s")
        for r, g in zip(sub, gate):
            print(f"  {r['seed']:>4}   {r['final']:.10f} {r['train_best']:.10f}   {r['larger_of_two']:.10f}   {'yes' if g else 'NO':>6}  {r['distinct_final']:>8} {r['near_final']:>5} {r['draws_at_reference']:>12}  {r['seconds']:.0f}")
        hf = sum(hit(r["final"]) for r in sub); ht = sum(hit(r["train_best"]) for r in sub)
        print(f"  final-only hits {hf}/{len(sub)}   training-best hits {ht}/{len(sub)}   larger-of-two equal to stored {sum(gate)}/{len(sub)}"
              f"   mean final {st.mean(r['final'] for r in sub):.10f}   mean near {st.mean(r['near_final'] for r in sub):.1f}")
        row = dict(k=k, runs=len(sub), reference=ref, reference_is="certified optimum" if k in CERTIFIED else "best on record",
                   sampler_final_hits=hf, sampler_training_best_hits=ht, larger_of_two_equal_stored=sum(gate),
                   mean_final=st.mean(r["final"] for r in sub), mean_near_final=st.mean(r["near_final"] for r in sub),
                   mean_distinct_final=st.mean(r["distinct_final"] for r in sub), mean_seconds=st.mean(r["seconds"] for r in sub))
        if len(sub) == 10:
            for explore in ("row", "batch"):
                for eps in ("0.0", "0.1"):
                    h = int(rl[(k, explore, eps)]["hits_final"])
                    row[f"reinforce_{explore}_eps{eps}_final_hits"] = h; row[f"fisher_p_vs_{explore}_eps{eps}"] = fisher(hf, h)
                    print(f"  REINFORCE {explore:5s} final draws at epsilon {eps}: {h}/10   Fisher exact two-sided p = {fisher(hf, h):.4f}")
        rows.append(row)
    print(f"\nGATE (larger of two equals the stored value, every run so far): {'PASS' if ok_all else 'FAIL'}   runs {len(recs)}")
    if rows:
        keys = sorted({x for r in rows for x in r}, key=lambda x: (x not in rows[0], x))
        with open(OUT / "summary.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]) + [x for x in keys if x not in rows[0]]); w.writeheader(); w.writerows(rows)
    return ok_all


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=("run", "collect"))
    ap.add_argument("--ks", default="3,4,5,6"); ap.add_argument("--seeds", default="0-9"); ap.add_argument("--workers", type=int, default=10)
    a = ap.parse_args()
    if a.cmd == "run":
        lo, _, hi = a.seeds.partition("-"); seeds = range(int(lo), int(hi or lo) + 1)
        jobs = [(int(k), s) for k in a.ks.split(",") for s in seeds]
        OUT.mkdir(parents=True, exist_ok=True)
        print(f"{len(jobs)} trainings; workers {a.workers}", flush=True)
        with cf.ProcessPoolExecutor(max_workers=a.workers) as ex:
            for r in ex.map(one, jobs):
                print(f"  k={r['k']} seed={r['seed']} final {r['final']:.10f} training best {r['train_best']:.10f} near {r['near_final']} {r['seconds']:.0f}s", flush=True)
    sys.exit(0 if collect() else 2)
