"""Solver evidence for two sets of linear-programming values in the thesis (30 Dec 2026).

No simulation and no training: reads stored route tables through the thesis class tournament.Pool
and the two stored Experiment 3 result files. Nothing under src/ or data/ is written.

(a) Experiment 3 reference values: the max-min allocation over routes after the worst single link
    failure, for the two conditions the stored result files were made from. The program is built
    here, not taken from tournament.robust_oracle, so that the solver status is kept.
(b) Weighted-share values on the dense table (pair 0-12): the ceiling over all routes and the exact
    best sets of three and four routes, found by the search of src/analysis_m3_weighted_support.py
    (its bound and its closed form for disjoint sets are reused as written there).

Every program is solved by two HiGHS methods (dual simplex, interior point). For each solution the
script records status, objective, largest constraint violation, and a certificate that does not
depend on the solver's success flag: from the constraint multipliers it forms a distribution y over
links and evaluates the dual bound max_i v_i * y(links not on route i). Any such y bounds the
optimum from above (weak duality), so bound == primal value proves optimality.

usage: lp_reference_check.py <out-dir>
"""
import hashlib, itertools, json, platform, subprocess, sys
from pathlib import Path
import numpy as np, scipy
from scipy.optimize import linprog

GI = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(GI / "src"))
import tournament as T                                             # noqa: E402

METHODS = ("highs-ds", "highs-ipm")


def solve(v, links, idx, method):
    """max t  s.t.  sum_{i: l not on route i} w_i v_i >= t for every link l;  sum w = 1;  w >= 0."""
    used = sorted({l for i in idx for l in links[i]}); n = len(idx)
    A = np.array([[-(v[i] if l not in links[i] else 0.0) for i in idx] + [1.0] for l in used])
    r = linprog([0.0] * n + [-1.0], A_ub=A, b_ub=np.zeros(len(used)), A_eq=[[1.0] * n + [0.0]],
                b_eq=[1.0], bounds=[(0, None)] * n + [(None, None)], method=method)
    w = np.clip(r.x[:n], 0, None); t = float(-r.fun)
    worst = min(sum(w[j] * v[i] for j, i in enumerate(idx) if l not in links[i]) for l in used)
    y = np.clip(-np.asarray(r.ineqlin.marginals, float), 0, None)
    y = y / y.sum() if y.sum() > 0 else np.full(len(used), 1.0 / len(used))
    bound = max(v[i] * sum(y[k] for k, l in enumerate(used) if l not in links[i]) for i in idx)
    return dict(method=method, status=int(r.status), success=bool(r.success), message=str(r.message),
                objective=t, worst_case_value_of_the_shares=float(worst),
                largest_constraint_violation=float(max(0.0, (A @ r.x).max())),
                shares_sum=float(r.x[:n].sum()), routes_with_a_share=int((w > 1e-9).sum()),
                dual_bound=float(bound), gap_dual_minus_primal=float(bound - t),
                routes=n, links=len(used)), w


def table(cond):
    pool = T.Pool(str(GI / "data" / "grid" / cond)); routes = sorted(pool.episodes)
    v = np.array([sum(pool.episodes[r].values()) / len(pool.episodes[r]) * pool.keybits[r] for r in routes])
    return pool, routes, v, [set(pool.links[r]) for r in routes]


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def experiment3(cond, csv):
    import csv as C
    pool, routes, v, links = table(cond)
    assert all(abs(v[i] - pool.value[r]) < 1e-15 for i, r in enumerate(routes)), "value tables differ"
    live = [i for i in range(len(routes)) if pool.value[routes[i]] > 0 and routes[i] in pool.eligible]
    sols = [solve(v, links, live, m)[0] for m in METHODS]
    exact = sols[0]["objective"]
    rows = list(C.DictReader(open(GI / "data" / csv)))
    stored = sorted({round(float(r["robust"]) / float(r["robust_frac"]), 12) for r in rows if float(r["robust_frac"]) > 0})
    cells = {}
    for r in rows: cells.setdefault((r["router"], r["budget"]), []).append(float(r["robust"]))
    old = {k: np.mean(x) / stored[0] for k, x in cells.items()}; new = {k: np.mean(x) / exact for k, x in cells.items()}
    return dict(condition=cond, result_file=csv, result_file_sha256=sha(GI / "data" / csv), solutions=sols,
                exact_value=exact, value_used_in_stored_file=stored, stored_as_share_of_exact=stored[0] / exact,
                best_single_route_value=float(max(v[i] for i in live)),
                cells=len(cells), cells_changing_as_whole_percent=int(sum(round(100 * old[k]) != round(100 * new[k]) for k in cells)),
                cells_changing_in_third_decimal=int(sum(round(old[k], 3) != round(new[k], 3) for k in cells)))


def ub(vals):
    s = sorted(vals, reverse=True)
    return max((m - 1) / sum(1.0 / x for x in s[:m]) for m in range(2, len(s) + 1))


def weighted(cond):
    pool, routes, v, links = table(cond); n = len(routes)
    live = [i for i in range(n) if v[i] > 0]
    disj = lambda S: all(not (links[a] & links[b]) for a, b in itertools.combinations(S, 2))
    out = dict(condition=cond, routes=n, routes_with_value=len(live), programs=[])
    ceil = [solve(v, links, live, m) for m in METHODS]
    out["programs"].append(dict(what="all routes (ceiling)", solutions=[c[0] for c in ceil]))
    sup = sorted((i for i, x in zip(live, ceil[0][1]) if x > 1e-9), key=lambda i: -v[i])
    order = sorted(live, key=lambda i: -v[i])
    for k in (3, 4):
        L, start = max((solve(v, links, list(S), METHODS[0])[0]["objective"], S) for S in itertools.combinations(sup, min(k, len(sup))))
        keep = [i for i in order if ub([v[j] for j in order[:k - 1]] + [v[i]]) >= L - 1e-12]
        best, arg, nlp = L, start, 0
        for S in itertools.combinations(keep, k):
            u = ub([v[i] for i in S])
            if u < best - 1e-12: continue
            if disj(S): val = u
            else: val = solve(v, links, list(S), METHODS[0])[0]["objective"]; nlp += 1
            if val > best + 1e-12: best, arg = val, S
        out["programs"].append(dict(what=f"exact best set of {k} routes", set="+".join(routes[i] for i in arg),
                                    pairwise_link_disjoint=bool(disj(arg)), closed_form_value=float(ub([v[i] for i in arg])) if disj(arg) else None,
                                    routes_that_could_matter=len(keep), programs_solved_in_search=nlp,
                                    solutions=[solve(v, links, list(arg), m)[0] for m in METHODS]))
    return out


if __name__ == "__main__":
    out_dir = Path(sys.argv[1]); out_dir.mkdir(parents=True, exist_ok=True)
    head = subprocess.run(["git", "-C", str(GI), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    res = dict(made_by="followon/sim_check/lp_reference_check.py", thesis_repository_commit=head,
               python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__,
               thesis_file_sha256={f: sha(GI / "src" / f) for f in ("tournament.py", "analysis_m3_weighted_support.py")},
               experiment3=[experiment3("er_20n_seed42/9-11/t2_0.1_memo10_swap0.98", "tournament_er.csv"),
                            experiment3("ws_20n_seed42/5-8/t2_0.1_memo10_swap0.98", "tournament_ws.csv")],
               weighted=weighted("er_20n_seed55_deg8/0-12/t2_0.1_memo10_swap0.98"))
    (out_dir / "lp_reference_check.json").write_text(json.dumps(res, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    for e in res["experiment3"]:
        print(e["condition"])
        for s in e["solutions"]:
            print(f"  {s['method']:9s} status {s['status']} success {s['success']}  value {s['objective']:.9f}  dual bound {s['dual_bound']:.9f}  gap {s['gap_dual_minus_primal']:.1e}  violation {s['largest_constraint_violation']:.1e}  routes {s['routes']} links {s['links']}")
        print(f"  stored {e['value_used_in_stored_file']}  share of exact {e['stored_as_share_of_exact']:.5f}  cells {e['cells']}  whole-percent changes {e['cells_changing_as_whole_percent']}  third-decimal changes {e['cells_changing_in_third_decimal']}")
    for p in res["weighted"]["programs"]:
        print(p["what"], p.get("set", ""), "disjoint" if p.get("pairwise_link_disjoint") else "")
        for s in p["solutions"]:
            print(f"  {s['method']:9s} status {s['status']} success {s['success']}  value {s['objective']:.9f}  dual bound {s['dual_bound']:.9f}  gap {s['gap_dual_minus_primal']:.1e}  violation {s['largest_constraint_violation']:.1e}")
