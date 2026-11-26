"""Build the readout page from run data: python3 site/build.py -> ../openai-ads-readout.html"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "agent")); import rules
M = ["US", "GB", "DE", "BR", "IN", "JP"]
NAME = {"US": "United States", "GB": "United Kingdom", "DE": "Germany", "BR": "Brazil", "IN": "India", "JP": "Japan"}
s = json.load(open(ROOT / "runs/full/market_summary.json", encoding="utf-8"))
g = json.load(open(ROOT / "data/google_counts.json"))["counts"]
rows = [json.loads(l) for l in open(ROOT / "data/ads.jsonl", encoding="utf-8")]
act = {(r["market"], r["page"]): r["page_active_count"] for r in rows}
mk = []
for m in M:
    d, n = s[m], s["_rows"][m]
    fl = d.get("flags", {}); pr = d.get("product", {})
    mk.append({"m": m, "name": NAME[m], "n": n,
               "aw": d["funnel"].get("awareness", 0), "co": d["funnel"].get("consideration", 0), "cv": d["funnel"].get("conversion", 0),
               "creator": d["creative_type"].get("creator_partnership", 0), "app": d["dest"].get("app_store", 0),
               "b2b": pr.get("business", 0) + pr.get("enterprise", 0), "images": pr.get("images", 0),
               "utm": d["tracking"].get("utm", 0), "eng": fl.get("not_localized", 0),
               "chatgpt": act[(m, "ChatGPT")], "openai": act[(m, "OpenAI")], "google": g[m]["all"]})
score = {r: json.load(open(ROOT / f"runs/{r}/score.json")) for r in ["v1", "v2", "full"]}
meta = {r: json.load(open(ROOT / f"runs/{r}/meta.json")) for r in ["v1", "v2", "full"]}
data = {"markets": mk, "score": score, "meta": meta}
html = (ROOT / "site/template.html").read_text(encoding="utf-8").replace("/*DATA*/null", json.dumps(data))
out = ROOT.parent / "openai-ads-readout.html"
out.write_text(html, encoding="utf-8"); print(out, len(html), "bytes")
print(json.dumps([{k: x[k] for k in ("m", "n", "aw", "co", "cv", "creator", "app", "b2b", "images", "utm", "eng")} for x in mk]))
