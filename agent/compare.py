"""Compare two collections. Added 2026-12-01.

  runs    one brand, two dates: which ads kept running, started or stopped in each market,
          and how the funnel mix, landing mix and rule flags moved.
  brands  two brands, same date: the measures Part 4 of the write-up compares.

Usage:
  python3 agent/compare.py runs --brand openai --old data:full --new data/openai/2026-12-01:openai-2026-12-01 \\
      [--watch 1436579251705079]
  python3 agent/compare.py brands --a openai:data/openai/2026-12-01:openai-2026-12-01 \\
      --b anthropic:data/anthropic/2026-12-01:anthropic-2026-12-01

Each side is <data dir>:<run name>. The run is optional (<data dir>: alone): without labels the
label-based measures are left out. Writes runs/compare/<name>.json and prints a markdown summary."""
import argparse, json, pathlib, re, sys
from collections import Counter, defaultdict
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import rules
from brands import MARKETS, landing

ROOT = pathlib.Path(__file__).resolve().parent.parent
CTA = {"learn more", "sign up", "install now", "see details", "download", "shop now", "get started",
       "subscribe", "contact us", "apply now", "get quote", "book now", "watch more"}


def load(side, brand):
    data, _, run = side.partition(":")
    rows = [json.loads(l) for l in open(ROOT / data / "ads.jsonl", encoding="utf-8")]
    labels = {}
    if run:
        labels = {j["uid"]: j["labels"] for j in map(json.loads, open(ROOT / "runs" / run / "labels.jsonl", encoding="utf-8"))}
    for r in rows:
        r["labels"] = labels.get(r["uid"], {})
        r["landing"] = landing(brand, r.get("link"))
        r["flags"] = [k for k, _ in rules.checks(r, r["labels"].get("language"), brand)["flags"]]
    return {"data": data, "run": run or None, "rows": rows, "labelled": bool(labels)}


def copyless(text):
    """True when an ad has no words of its own: only a domain caption and a button."""
    parts = [p.strip() for p in text.split("|")]
    words = [p for p in parts if p and p.lower() not in CTA and not re.fullmatch(r"(HTTPS?://)?[A-Z0-9.-]+\.[A-Z]{2,}(/[A-Z0-9/_.-]*)?", p)]
    return not words


def share(n, d):
    return round(n / d, 3) if d else None


def measures(rows, labelled):
    n = len(rows)
    m = {"rows": n, "unique_ads": len({r["uid"] for r in rows}),
         "landing": dict(Counter(r["landing"] for r in rows)),
         "with_prompt_link": share(sum(r["landing"] == "product_with_prompt" for r in rows), n),
         "with_utm_campaign": share(sum(bool((r.get("link") or {}).get("camp")) for r in rows), n),
         "copyless": share(sum(copyless(r["text"]) for r in rows), n)}
    if labelled:
        lab = [r["labels"] for r in rows if r["labels"]]
        m["funnel"] = {k: share(v, len(lab)) for k, v in Counter(l["funnel"] for l in lab).items()}
        m["creative_type"] = {k: share(v, len(lab)) for k, v in Counter(l["creative_type"] for l in lab).items()}
        m["product"] = dict(Counter(l["product"] for l in lab))
        local = [r for r in rows if r["labels"] and r["market"] in ("DE", "BR", "JP")]
        m["local_language_in_DE_BR_JP"] = share(sum(r["labels"]["language"] in rules.MARKET_LANG[r["market"]] for r in local), len(local))
    return m


def by_market(rows, labelled):
    return {mk: measures([r for r in rows if r["market"] == mk], labelled) for mk in MARKETS}


def cmd_runs(a):
    old, new = load(a.old, a.brand), load(a.new, a.brand)
    out = {"brand": a.brand, "old": {k: old[k] for k in ("data", "run")}, "new": {k: new[k] for k in ("data", "run")}, "markets": {}}
    for mk in MARKETS:
        o = {r["uid"] for r in old["rows"] if r["market"] == mk}
        n = {r["uid"] for r in new["rows"] if r["market"] == mk}
        out["markets"][mk] = {"still_in_top": len(o & n), "entered_top": len(n - o), "left_top": len(o - n),
                              "old": measures([r for r in old["rows"] if r["market"] == mk], old["labelled"]),
                              "new": measures([r for r in new["rows"] if r["market"] == mk], new["labelled"])}
    out["flags"] = {"old": dict(Counter(f for r in old["rows"] for f in r["flags"])),
                    "new": dict(Counter(f for r in new["rows"] for f in r["flags"]))}
    out["watch"] = {i: {"old": [(r["market"], r["rank"], r["flags"]) for r in old["rows"] if r["uid"] == i],
                        "new": [(r["market"], r["rank"], r["flags"]) for r in new["rows"] if r["uid"] == i]} for i in a.watch}
    name = f"{a.brand}-{pathlib.Path(old['data']).name or 'data'}-vs-{pathlib.Path(new['data']).name}"
    write(name, out)
    print(f"| Market | Still in top | Entered | Left | Conversion share, old → new | Prompt links, old → new |")
    print("|---|---|---|---|---|---|")
    for mk, v in out["markets"].items():
        f = lambda s: (s.get("funnel") or {}).get("conversion")
        print(f"| {mk} | {v['still_in_top']} | {v['entered_top']} | {v['left_top']} | {f(v['old'])} → {f(v['new'])} | {v['old']['with_prompt_link']} → {v['new']['with_prompt_link']} |")
    print("\nFlags:", json.dumps(out["flags"]))
    for i, w in out["watch"].items(): print(f"Watch {i}:", json.dumps(w))


def cmd_brands(a):
    sides = {}
    for spec in (a.a, a.b):
        brand, _, rest = spec.partition(":")
        sides[brand] = load(rest, brand)
    out = {b: {"data": s["data"], "run": s["run"], "all": measures(s["rows"], s["labelled"]),
               "markets": by_market(s["rows"], s["labelled"])} for b, s in sides.items()}
    write("-vs-".join(sides) + "-" + pathlib.Path(next(iter(sides.values()))["data"]).name, out)
    keys = ["rows", "unique_ads", "with_prompt_link", "with_utm_campaign", "copyless"]
    print("| Measure | " + " | ".join(sides) + " |\n|---|" + "---|" * len(sides))
    for k in keys:
        print(f"| {k} | " + " | ".join(str(out[b]["all"].get(k)) for b in sides) + " |")
    for k in ("funnel", "creative_type", "landing"):
        print(f"| {k} | " + " | ".join(json.dumps(out[b]["all"].get(k)) for b in sides) + " |")


def write(name, obj):
    d = ROOT / "runs" / "compare"; d.mkdir(parents=True, exist_ok=True)
    (d / f"{name}.json").write_text(json.dumps(obj, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"wrote runs/compare/{name}.json\n")


ap = argparse.ArgumentParser()
sp = ap.add_subparsers(dest="cmd", required=True)
r = sp.add_parser("runs"); r.add_argument("--brand", default="openai"); r.add_argument("--old", required=True)
r.add_argument("--new", required=True); r.add_argument("--watch", nargs="*", default=[])
b = sp.add_parser("brands"); b.add_argument("--a", required=True); b.add_argument("--b", required=True)
a = ap.parse_args()
{"runs": cmd_runs, "brands": cmd_brands}[a.cmd](a)
