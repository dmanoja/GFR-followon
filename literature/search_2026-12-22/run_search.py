"""Follow-on study: scoping search of 22 December 2026, aimed at the follow-on question
(several customers, shared links, changing state, a plan needed faster than an optimizer).

Same two open indexes and the same method as litsearch_2026-11-28/run_search.py, with ten new strings and with
abstracts kept. OpenAlex: title and abstract search, works from 2018-01-01. arXiv: abstract search, all dates.
No account, key or personal detail is sent. Run:  python3 -I run_search.py
"""
import csv, json, re, time, urllib.parse, urllib.request, xml.etree.ElementTree as ET

ER = '("entanglement routing" OR "entanglement distribution" OR "quantum network routing")'
GF = '(GFlowNet OR GFlowNets OR "generative flow network" OR "generative flow networks")'
Q = [
 ("F1", "several requests at once", ER + ' AND (concurrent OR "multiple requests" OR "multi-request" OR "multi-user" OR multicommodity OR "multi-commodity" OR "simultaneous requests")'),
 ("F2", "learned scheduling or allocation", '("quantum network" OR "quantum internet") AND entanglement AND (scheduling OR "resource allocation") AND ("reinforcement learning" OR "graph neural" OR "deep learning")'),
 ("F3", "exact formulations", ER + ' AND ("integer programming" OR "integer program" OR "linear programming" OR "linear program" OR "multicommodity flow" OR "multi-commodity flow" OR "optimality gap")'),
 ("F4", "conditional or amortized GFlowNets", GF + ' AND (conditional OR amortized OR amortised OR generalization OR scheduling OR "graph neural")'),
 ("F5", "learned traffic engineering", '"traffic engineering" AND ("deep learning" OR "reinforcement learning" OR "graph neural" OR "neural network") AND ("linear programming" OR multicommodity OR "multi-commodity" OR "optimization solver" OR "optimality")'),
 ("F6", "learned against classical solvers", '("neural combinatorial optimization" OR "machine learning for combinatorial optimization") AND ("classical solver" OR "classical solvers" OR "classical algorithms" OR "optimality gap") AND (benchmark OR comparison OR comparing)'),
 ("F7", "GFlowNets and entropy-regularized RL", GF + ' AND ("entropy-regularized" OR "entropy regularized" OR "maximum entropy" OR "soft Q-learning" OR "soft actor-critic")'),
 ("F8", "state-dependent routing policies", ER + ' AND (dynamic OR online OR adaptive OR "real-time") AND ("reinforcement learning" OR "Markov decision" OR "learned policy" OR "graph neural")'),
 ("F9", "simulators and several requests", '("quantum network simulator" OR "quantum network simulators" OR NetSquid OR QuISP OR "simulator of quantum network communication") AND (validation OR "cross-validation" OR benchmark OR concurrent OR "multiple requests")'),
 # F9 as first run on 22 December used the bare word SeQUeNCe, which the indexes read as "sequence" (143,879 and 17,566
 # hits). Those rows were discarded and the string was rerun in this form.
 ("F10", "generative models for flow allocation", '(GFlowNet OR "generative flow network" OR "diffusion model" OR "diffusion models") AND ("traffic engineering" OR "multicommodity flow" OR "multi-commodity flow" OR "network routing" OR "flow allocation")'),
]

def arx(s):  # the same boolean string with every term limited to the abstract
    return re.sub(r'("[^"]+"|\b(?!AND\b|OR\b)[A-Za-z][\w-]*)', lambda m: "abs:" + m.group(1), s)

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "literature-search-script/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()

def unindex(inv):
    if not inv: return ""
    pos = {}
    for w, ps in inv.items():
        for p in ps: pos[p] = w
    return " ".join(pos[i] for i in sorted(pos))

import sys
ONLY = set(sys.argv[1:])
rows, log = [], []
if ONLY:   # rerun of chosen strings: keep every other string's rows and log lines
    rows = [r for r in csv.DictReader(open("records_all.csv")) if r["string"] not in ONLY]
    log = [tuple(r) for r in list(csv.reader(open("search_log.csv")))[1:] if r[0] not in ONLY]
for sid, fam, oa in Q:
    if ONLY and sid not in ONLY: continue
    ax = arx(oa)
    cursor, n, got, page = "*", None, 0, 0
    while cursor and page < 3:
        p = {"filter": f"title_and_abstract.search:{oa},from_publication_date:2018-01-01", "per-page": "200", "cursor": cursor,
             "select": "id,doi,title,publication_year,type,primary_location,authorships,abstract_inverted_index,cited_by_count"}
        try:
            raw = get("https://api.openalex.org/works?" + urllib.parse.urlencode(p))
        except Exception as e:
            log.append((sid, fam, "OpenAlex", oa, f"ERROR {e}", 0)); break
        open(f"raw/openalex_{sid}_p{page}.json", "wb").write(raw)
        d = json.loads(raw); n = d["meta"]["count"]
        for w in d["results"]:
            au = w.get("authorships") or []
            src = ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or ""
            rows.append(dict(string=sid, index="OpenAlex", key=(w.get("doi") or w["id"]).lower(), doi=(w.get("doi") or "").replace("https://doi.org/", ""),
                             title=(w.get("title") or "").strip(), year=w.get("publication_year"), venue=src, type=w.get("type"),
                             first_author=(au[0]["author"]["display_name"] if au else ""), n_authors=len(au),
                             cited=w.get("cited_by_count"), abstract=unindex(w.get("abstract_inverted_index"))))
        got += len(d["results"]); cursor = d["meta"].get("next_cursor") if d["results"] else None; page += 1
        time.sleep(1)
    if n is not None:
        log.append((sid, fam, "OpenAlex", oa, n, got)); print(sid, "OpenAlex", n, got, flush=True)
    try:
        raw = get("https://export.arxiv.org/api/query?" + urllib.parse.urlencode({"search_query": ax, "start": 0, "max_results": 300}))
        open(f"raw/arxiv_{sid}.xml", "wb").write(raw)
        ns = {"a": "http://www.w3.org/2005/Atom", "o": "http://a9.com/-/spec/opensearch/1.1/", "x": "http://arxiv.org/schemas/atom"}
        root = ET.fromstring(raw); tot = int(root.find("o:totalResults", ns).text); ents = root.findall("a:entry", ns)
        for e in ents:
            aid = re.sub(r"v\d+$", "", e.find("a:id", ns).text.rsplit("/abs/", 1)[-1])
            doi = e.find("x:doi", ns)
            rows.append(dict(string=sid, index="arXiv", key=("https://doi.org/" + doi.text.lower()) if doi is not None else "arxiv:" + aid,
                             doi=doi.text if doi is not None else "", title=" ".join(e.find("a:title", ns).text.split()),
                             year=int(e.find("a:published", ns).text[:4]), venue="arXiv:" + aid, type="preprint",
                             first_author=e.find("a:author/a:name", ns).text, n_authors=len(e.findall("a:author", ns)),
                             cited="", abstract=" ".join(e.find("a:summary", ns).text.split())))
        log.append((sid, fam, "arXiv", ax, tot, len(ents))); print(sid, "arXiv", tot, len(ents), flush=True)
    except Exception as e:
        log.append((sid, fam, "arXiv", ax, f"ERROR {e}", 0)); print(sid, "arXiv ERROR", e, flush=True)
    time.sleep(3.5)

with open("search_log.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["string", "family", "index", "query", "hits_reported", "records_retrieved"]); w.writerows(log)
with open("records_all.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print("records retrieved:", len(rows))
