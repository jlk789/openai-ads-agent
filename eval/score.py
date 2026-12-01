"""Score a run against a hand-labelled reference set. Only reference ads present in the run are
scored, and n says how many that was (ads stop running between collections).
Usage: python3 eval/score.py v1 [--ref eval/reference.jsonl] [--data data]"""
import argparse, json, sys, pathlib, csv
ROOT = pathlib.Path(__file__).resolve().parent.parent
F = ["product", "audience", "funnel", "offer", "creative_type", "language"]
ap = argparse.ArgumentParser(); ap.add_argument("run"); ap.add_argument("--ref", default="eval/reference.jsonl"); ap.add_argument("--data", default="data")
A = ap.parse_args(); run = A.run
ref = {j["uid"]: j for j in map(json.loads, open(ROOT / A.ref, encoding="utf-8"))}
got = {j["uid"]: j for j in map(json.loads, open(ROOT / f"runs/{run}/labels.jsonl", encoding="utf-8"))}
cre = {j["uid"]: j for j in map(json.loads, open(ROOT / A.data / "creatives.jsonl", encoding="utf-8"))}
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
res = {"run": run, "reference": A.ref, "reference_size": len(ref), "n": n, "field_accuracy": {f: round(acc[f] / n, 3) for f in F}, "all_fields_correct": round(allok / n, 3),
       "disagreements": len(rows)}
(ROOT / f"runs/{run}/score.json").write_text(json.dumps(res, indent=1))
with open(ROOT / f"runs/{run}/disagreements.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()) if rows else ["uid"]); w.writeheader(); w.writerows(rows)
print(json.dumps(res))
