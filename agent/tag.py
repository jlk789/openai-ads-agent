"""Tag unique creatives with the OpenAI Responses API (Structured Outputs).
Usage: python3 agent/tag.py --prompt v1 --run v1 [--brand openai] [--data data] [--model gpt-5.4-mini-2026-03-17]
       [--escalate gpt-5.5] [--ids eval/reference_ids.json]
--brand picks the label set and prompt folder (agent/brands.py); --data the collection to label.
"""
import argparse, importlib, json, pathlib, time, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from env import load_env
from brands import BRANDS
import rules
OBJ = {"awa": "awareness", "cns": "consideration"}   # OpenAI's own objective tokens we can map with confidence

ROOT = pathlib.Path(__file__).resolve().parent.parent
def schema(T):
    return {"type": "object", "additionalProperties": False,
            "required": ["product", "audience", "funnel", "offer", "creative_type", "language", "confidence", "rationale"],
            "properties": {"product": {"type": "string", "enum": T.PRODUCT}, "audience": {"type": "string", "enum": T.AUDIENCE},
                           "funnel": {"type": "string", "enum": T.FUNNEL}, "offer": {"type": "string", "enum": T.OFFER},
                           "creative_type": {"type": "string", "enum": T.CREATIVE}, "language": {"type": "string", "enum": T.LANG},
                           "confidence": {"type": "number"}, "rationale": {"type": "string"}}}
SCHEMA = None  # set in main() from the brand's taxonomy

CTAS = {"learn more", "sign up", "install now", "see details", "download", "shop now", "get started", "subscribe", "contact us", "apply now"}

def ad_input(c):
    """What the model sees. UTMs are withheld on purpose: they would leak the answer (b2b, youth_safety...)."""
    L = c.get("link") or {}
    parts = [p.strip() for p in c["text"].split("|") if p.strip()]
    has_cta = bool(parts) and parts[-1].lower() in CTAS
    # 2026-11-23 text could be cut before the button; from 2026-12-01 extract.js keeps the button and
    # records text_truncated. Either way the flag means "copy was cut and no button survived".
    cut = c["text_truncated"] if "text_truncated" in c else len(c["text"]) >= 215
    d = {"advertiser_line": c["adv"], "copy_and_headline": parts[:-1] if has_cta else parts, "cta_button": parts[-1] if has_cta else None,
                       "copy_truncated": not has_cta and bool(cut),
                       "destination": f"{L.get('host', '')}{L.get('path', '')}", "prefilled_prompt": L.get("prompt"),
                       "format": f"video {c['video']}" if c.get("video") else ("carousel" if c.get("imgs", 0) > 2 else "image")}
    if c.get("text_in_creative"):  # hand transcription of words inside the image/video (data/<brand>/<date>/creative_text.json)
        d["text_in_creative"] = c["text_in_creative"]
    return json.dumps(d, ensure_ascii=False)

def call(client, model, instructions, c, tries=4):
    for k in range(tries):
        try:
            kw = dict(model=model, instructions=instructions, input=ad_input(c),
                      text={"format": {"type": "json_schema", "name": "ad_labels", "schema": SCHEMA, "strict": True}})
            if model.startswith(("gpt-5", "o")): kw["reasoning"] = {"effort": "low"}
            r = client.responses.create(**kw)
            u = r.usage
            # Record the model that actually answered: an unpinned alias such as gpt-5.5 can move.
            return json.loads(r.output_text), {"in": u.input_tokens, "out": u.output_tokens, "model": getattr(r, "model", None)}
        except Exception as e:
            msg = repr(e)
            if "no credits" in msg or "insufficient_quota" in msg or "invalid_api_key" in msg:
                raise SystemExit("Stopping: " + msg[:200])   # billing/auth problems never fix themselves on retry
            if k == tries - 1: return {"error": msg[:300]}, {"in": 0, "out": 0}
            time.sleep(2 ** k)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", default="v1"); ap.add_argument("--run", required=True)
    ap.add_argument("--model", default="gpt-5.4-mini-2026-03-17"); ap.add_argument("--escalate", default="gpt-5.5")
    ap.add_argument("--threshold", type=float, default=0.6); ap.add_argument("--ids")
    ap.add_argument("--brand", default="openai", choices=sorted(BRANDS)); ap.add_argument("--data", default="data")
    a = ap.parse_args()
    B = BRANDS[a.brand]; T = importlib.import_module(B["taxonomy"])
    global SCHEMA; SCHEMA = schema(T)
    load_env(); from openai import OpenAI; client = OpenAI()
    instructions = (ROOT / B["prompts"] / f"{a.prompt}.md").read_text(encoding="utf-8").replace("{definitions}", T.DEFINITIONS)
    cre = [json.loads(l) for l in open(ROOT / a.data / "creatives.jsonl", encoding="utf-8")]
    ct = ROOT / a.data / "creative_text.json"
    if ct.exists():
        extra = json.load(open(ct, encoding="utf-8"))["ads"]
        for c in cre:
            if c["uid"] in extra: c["text_in_creative"] = extra[c["uid"]]["text_in_creative"]
    if a.ids: keep = set(json.load(open(ROOT / a.ids))); cre = [c for c in cre if c["uid"] in keep]
    out = ROOT / "runs" / a.run; out.mkdir(parents=True, exist_ok=True)
    objective = {}
    for r in map(json.loads, open(ROOT / a.data / "ads.jsonl", encoding="utf-8")):
        if not B["campaign_naming"]: break  # no campaign objective to check labels against
        camp = rules.parse_campaign((r.get("link") or {}).get("camp"))
        if camp and camp.get("objective") in OBJ: objective[r["uid"]] = OBJ[camp["objective"]]
    def why_escalate(c, lab):
        if lab.get("confidence", 1) < a.threshold: return "low_confidence"
        if json.loads(ad_input(c))["copy_truncated"]: return "truncated_input"
        if c["uid"] in objective and lab.get("funnel") != objective[c["uid"]]: return "conflicts_with_campaign_objective"
        return None
    def work(c):
        lab, use = call(client, a.model, instructions, c); rec = {"uid": c["uid"], "model": a.model, "labels": lab, "usage": [use]}
        reason = a.escalate and "error" not in lab and why_escalate(c, lab)
        if reason:
            lab2, use2 = call(client, a.escalate, instructions, c)
            rec.update({"escalated_from": lab, "escalation_reason": reason, "model": a.escalate, "labels": lab2}); rec["usage"].append(use2)
            if c["uid"] in objective and lab2.get("funnel") != objective[c["uid"]]: rec["needs_human"] = "still conflicts with campaign objective"
        return rec
    t0 = time.time()
    with ThreadPoolExecutor(8) as ex: recs = list(ex.map(work, cre))
    with open(out / "labels.jsonl", "w", encoding="utf-8") as fh:
        for r in recs: fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    meta = {"run": a.run, "brand": a.brand, "data": a.data, "prompt": a.prompt, "model": a.model, "escalate": a.escalate, "threshold": a.threshold, "n": len(recs),
            "errors": sum("error" in r["labels"] for r in recs), "escalated": sum("escalated_from" in r for r in recs), "needs_human": sum("needs_human" in r for r in recs),
            "tokens_in": sum(u["in"] for r in recs for u in r["usage"]), "tokens_out": sum(u["out"] for r in recs for u in r["usage"]),
            "seconds": round(time.time() - t0, 1)}
    json.dump(meta, open(out / "meta.json", "w"), indent=1); print(json.dumps(meta))

if __name__ == "__main__": main()
