"""Join agent labels with rule checks and summarise by market.
Usage: python3 agent/report.py <run> [--brand openai] [--data data]"""
import argparse, json, sys, pathlib
from collections import Counter, defaultdict
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import rules
from brands import landing
ROOT = pathlib.Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser(); ap.add_argument("run"); ap.add_argument("--brand", default="openai"); ap.add_argument("--data", default="data")
A = ap.parse_args(); run = A.run
lab = {j["uid"]: j["labels"] for j in map(json.loads, open(ROOT / f"runs/{run}/labels.jsonl", encoding="utf-8"))}
rows = [json.loads(l) for l in open(ROOT / A.data / "ads.jsonl", encoding="utf-8")]
M = ["US", "GB", "DE", "BR", "IN", "JP"]
by = defaultdict(lambda: defaultdict(Counter)); flags = []; joined = []
for r in rows:
    l = lab.get(r["uid"], {}); chk = rules.checks(r, l.get("language"), A.brand); m = r["market"]
    joined.append({**r, "labels": l, "flags": [k for k, _ in chk["flags"]], "campaign": chk["campaign"], "content": chk["content"]})
    for f in ["product", "audience", "funnel", "offer", "creative_type", "language"]:
        if f in l: by[m][f][l[f]] += 1
    by[m]["dest"]["app_store" if "play.google" in (r["link"] or {}).get("host", "") else "web"] += 1
    by[m]["tracking"]["utm" if (r.get("link") or {}).get("camp") else "no_utm"] += 1
    by[m]["landing"][landing(A.brand, r.get("link"))] += 1
    for k, msg in chk["flags"]: by[m]["flags"][k] += 1; flags.append({"market": m, "uid": r["uid"], "flag": k, "detail": msg})
summary = {m: {k: dict(v) for k, v in by[m].items()} for m in M}
summary["_rows"] = {m: sum(1 for r in rows if r["market"] == m) for m in M}
(ROOT / f"runs/{run}/market_summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
(ROOT / f"runs/{run}/flags.json").write_text(json.dumps(flags, indent=1, ensure_ascii=False), encoding="utf-8")
with open(ROOT / f"runs/{run}/joined.jsonl", "w", encoding="utf-8") as fh:
    for j in joined: fh.write(json.dumps(j, ensure_ascii=False) + "\n")
print(json.dumps(summary["_rows"]), len(flags), "flags")
