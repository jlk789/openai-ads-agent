"""Turn a filled-in labelling sheet (CSV) into a reference set for eval/score.py.
Rows with any of the six label columns blank are skipped; unknown values stop the script.
Usage: python3 eval/sheet_to_reference.py eval/anthropic/reference_sheet.csv eval/anthropic/reference.jsonl [--brand anthropic]"""
import argparse, csv, importlib, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "agent"))
from brands import BRANDS
ap = argparse.ArgumentParser(); ap.add_argument("sheet"); ap.add_argument("out"); ap.add_argument("--brand", default="anthropic")
a = ap.parse_args()
T = importlib.import_module(BRANDS[a.brand]["taxonomy"])
allowed = {"product": T.PRODUCT, "audience": T.AUDIENCE, "funnel": T.FUNNEL, "offer": T.OFFER, "creative_type": T.CREATIVE, "language": T.LANG}
rows, skipped, bad = [], 0, []
for r in csv.DictReader(open(a.sheet, encoding="utf-8-sig")):
    labels = {k: (r.get(k) or "").strip() for k in allowed}
    if not all(labels.values()): skipped += 1; continue
    bad += [f"{r['uid']} {k}={v!r}" for k, v in labels.items() if v not in allowed[k]]
    rows.append({"uid": r["uid"].strip(), **labels, **({"notes": r["notes"].strip()} if (r.get("notes") or "").strip() else {})})
if bad: sys.exit("Unknown values:\n  " + "\n  ".join(bad))
with open(a.out, "w", encoding="utf-8") as fh:
    for row in rows: fh.write(json.dumps(row, ensure_ascii=False) + "\n")
print(f"{len(rows)} labelled, {skipped} skipped -> {a.out}")
