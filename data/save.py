"""Save one Ad Library extraction: python3 save.py MARKET PAGE < extraction.json"""
import json, sys
PAGES = {"ChatGPT": "616148004918000", "OpenAI": "434609730060978"}
market, page = sys.argv[1], sys.argv[2]
d = json.load(sys.stdin)
out = {"market": market, "page": page, "page_id": PAGES[page], "collected": "2026-11-23",
       "sort": "total_impressions desc", "active_count": d["cnt"].replace(" results", ""), "ads": d["ads"]}
fn = f"raw/meta_{market}_{page.lower()}.json"
json.dump(out, open(fn, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(fn, len(out["ads"]), out["active_count"])
