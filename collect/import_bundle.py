"""Split a collection bundle (from collect/extract.js, adsagentDownload) into one raw file per
brand x market x page, in the format build_dataset.py reads.

Usage: python3 collect/import_bundle.py data/adsagent-bundle-2026-12-01.json
Writes data/<brand>/<date>/raw/meta_<MARKET>_<page>.json and prints row counts."""
import json, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
bundle = json.load(open(sys.argv[1], encoding="utf-8"))
FOOTER = " | System status"  # page footer swallowed by a lone card (fixed in extract.js on 2026-12-01)


def clean(ad):
    if FOOTER in ad["text"]:
        ad = {**ad, "text": ad["text"][:ad["text"].index(FOOTER)], "footer_removed": True}
    return ad


for key, d in sorted(bundle.items()):
    d = {**d, "ads": [clean(a) for a in d["ads"]]}
    brand, market, page = key.split("/")
    out = {"market": market, "page": page, "page_id": d["page_id"], "collected": d["collected"],
           "sort": d["sort"], "active_count": d["cnt"].replace(" results", "").replace(" result", ""),
           "url": d["url"], "cards_loaded": d["loaded"], "ads": d["ads"]}
    fn = ROOT / "data" / brand / d["collected"] / "raw" / f"meta_{market}_{page.lower()}.json"
    fn.parent.mkdir(parents=True, exist_ok=True)
    fn.write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"{fn.relative_to(ROOT)}\t{len(d['ads'])} ads\t{out['active_count']} active")
