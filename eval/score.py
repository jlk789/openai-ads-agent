"""Score a run against the hand-labelled reference set. Usage: python3 eval/score.py v1"""
import json, sys, pathlib, csv
ROOT = pathlib.Path(__file__).resolve().parent.parent
F = ["product", "audience", "funnel", "offer", "creative_type", "language"]
run = sys.argv[1]
ref = {j["uid"]: j for j in map(json.loads, open(ROOT / "eval/reference.jsonl", encoding="utf-8"))}
got = {j["uid"]: j for j in map(json.loads, open(ROOT / f"runs/{run}/labels.jsonl", encoding="utf-8"))}
cre = {j["uid"]: j for j in map(json.loads, open(ROOT / "data/creatives.jsonl", encoding="utf-8"))}
rows, acc = [], {f: 0 for f in F}; allok = 0; n = 0
for u, r in ref.items():
    if u not in got: continue
    n += 1; g = got[u]["labels"]; ok = True
    for f in F:
        if g.get(f) == r[f]: acc[f] += 1
        else:
            ok = False
            rows.append({"uid": u, "field": f, "reference": r[f], "agent": g.get(f), "confidence": g.get("confidence"),
                         "model": got[u]["model"], "rationale": g.get("rationale"), "ad": cre[u]["text"][:140], "dest": (cre[u]["link"] or {}).get("path")})
    allok += ok
res = {"run": run, "n": n, "field_accuracy": {f: round(acc[f] / n, 3) for f in F}, "all_fields_correct": round(allok / n, 3),
       "disagreements": len(rows)}
(ROOT / f"runs/{run}/score.json").write_text(json.dumps(res, indent=1))
with open(ROOT / f"runs/{run}/disagreements.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()) if rows else ["uid"]); w.writeheader(); w.writerows(rows)
print(json.dumps(res))
