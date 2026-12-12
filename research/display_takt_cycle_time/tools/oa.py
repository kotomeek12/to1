#!/usr/bin/env python3
"""OpenAlex batch search helper.

usage: oa.py OUT.jsonl "query1" "query2" ...  (env PER=25)
Appends records (dedup by id across the file) and prints compact lines.
"""
import json, os, sys, time, urllib.parse, urllib.request

out = sys.argv[1]
queries = sys.argv[2:]
per = int(os.environ.get("PER", "25"))
flt = os.environ.get("FILTER", "")

seen = set()
if os.path.exists(out):
    with open(out) as f:
        for line in f:
            try:
                seen.add(json.loads(line)["id"])
            except Exception:
                pass


def abstract(inv):
    if not inv:
        return ""
    pos = []
    for w, idx in inv.items():
        for i in idx:
            pos.append((i, w))
    return " ".join(w for _, w in sorted(pos))


sel = "id,doi,title,publication_year,authorships,primary_location,abstract_inverted_index,cited_by_count,type"
with open(out, "a") as fo:
    for q in queries:
        params = {"per-page": str(per), "select": sel}
        if q.startswith("TA:"):
            params["filter"] = "title_and_abstract.search:" + q[3:] + ("," + flt if flt else "")
        else:
            params["search"] = q
            if flt:
                params["filter"] = flt
        if os.environ.get("SORT"):
            params["sort"] = os.environ["SORT"]
        url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
        for attempt in range(3):
            try:
                with urllib.request.urlopen(url, timeout=30) as r:
                    data = json.load(r)
                break
            except Exception as e:
                print("ERR", q, e, file=sys.stderr)
                time.sleep(2)
        else:
            continue
        print(f"=== {q}  (total {data.get('meta',{}).get('count')})")
        for w in data.get("results", []):
            src = ((w.get("primary_location") or {}).get("source") or {})
            rec = {
                "id": w["id"],
                "doi": w.get("doi"),
                "title": w.get("title"),
                "year": w.get("publication_year"),
                "venue": src.get("display_name"),
                "authors": [a["author"]["display_name"] for a in (w.get("authorships") or [])[:4]],
                "inst": list({i.get("display_name") for a in (w.get("authorships") or []) for i in (a.get("institutions") or []) if i.get("display_name")})[:4],
                "cited": w.get("cited_by_count"),
                "abstract": abstract(w.get("abstract_inverted_index")),
                "query": q,
            }
            new = rec["id"] not in seen
            if new:
                seen.add(rec["id"])
                fo.write(json.dumps(rec, ensure_ascii=False) + "\n")
            flag = "*" if new else " "
            ab = "A" if rec["abstract"] else "-"
            print(f"{flag}{ab} {rec['year']} c{rec['cited']} | {(rec['title'] or '')[:110]} | {(rec['venue'] or '')[:40]} | {rec['id'].rsplit('/',1)[-1]}")
        time.sleep(0.3)
