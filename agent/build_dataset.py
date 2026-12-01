"""Merge raw Ad Library extractions into <data>/ads.jsonl (one row per market x ad) and
<data>/creatives.jsonl (one row per unique ad).

Usage: python3 agent/build_dataset.py [--data data/openai/2026-12-01]
Default --data is data/ (the 2026-11-23 OpenAI collection)."""
import argparse, json, glob, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser(); ap.add_argument("--data", default="data"); a = ap.parse_args()
D = ROOT / a.data
rows, creatives = [], {}
for f in sorted(glob.glob(str(D / "raw/meta_*.json"))):
    d = json.load(open(f, encoding="utf-8"))
    for rank, ad in enumerate(d["ads"], 1):
        uid = ad["id"].replace("-", "")
        rows.append({"uid": uid, "market": d["market"], "page": d["page"], "rank": rank,
                     "page_active_count": d["active_count"], **{k: v for k, v in ad.items() if k != "id"}})
        c = creatives.setdefault(uid, {"uid": uid, "page": d["page"], "adv": ad["adv"], "text": ad["text"],
                                       "video": ad["video"], "imgs": ad["imgs"], "link": ad["link"], "markets": []})
        if "text_truncated" in ad:  # recorded by collect/extract.js from 2026-12-01
            c["text_truncated"] = ad["text_truncated"]
        c["markets"].append(d["market"])
with open(D / "ads.jsonl", "w", encoding="utf-8") as fh:
    for r in rows: fh.write(json.dumps(r, ensure_ascii=False) + "\n")
with open(D / "creatives.jsonl", "w", encoding="utf-8") as fh:
    for c in creatives.values(): fh.write(json.dumps(c, ensure_ascii=False) + "\n")
print(len(rows), "rows;", len(creatives), "unique creatives")
