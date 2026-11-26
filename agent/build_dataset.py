"""Merge raw Ad Library extractions into data/ads.jsonl (one row per market x ad) and data/creatives.jsonl (one row per unique ad)."""
import json, glob, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
rows, creatives = [], {}
for f in sorted(glob.glob(str(ROOT / "data/raw/meta_*.json"))):
    d = json.load(open(f, encoding="utf-8"))
    for rank, a in enumerate(d["ads"], 1):
        uid = a["id"].replace("-", "")
        rows.append({"uid": uid, "market": d["market"], "page": d["page"], "rank": rank,
                     "page_active_count": d["active_count"], **{k: v for k, v in a.items() if k != "id"}})
        c = creatives.setdefault(uid, {"uid": uid, "page": d["page"], "adv": a["adv"], "text": a["text"],
                                       "video": a["video"], "imgs": a["imgs"], "link": a["link"], "markets": []})
        c["markets"].append(d["market"])
with open(ROOT / "data/ads.jsonl", "w", encoding="utf-8") as fh:
    for r in rows: fh.write(json.dumps(r, ensure_ascii=False) + "\n")
with open(ROOT / "data/creatives.jsonl", "w", encoding="utf-8") as fh:
    for c in creatives.values(): fh.write(json.dumps(c, ensure_ascii=False) + "\n")
print(len(rows), "rows;", len(creatives), "unique creatives")
