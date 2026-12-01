"""Deterministic checks. No model needed for these, so no model gets to guess at them."""
import re

AGE = re.compile(r"^a(\d{2})(\d{2}|pl)$")
PERIOD = re.compile(r"^(2\d{3}|\d{2}q\d|\d{2}\dh)$")   # 2026, 26q4, 262h
MARKET_LANG = {"US": {"en"}, "GB": {"en"}, "DE": {"de"}, "BR": {"pt"}, "IN": {"en", "hi", "hi-Latn"}, "JP": {"ja"}}

def parse_campaign(c):
    """07323169_us_rpt_oai_awa_262h_youth_safety_na_soc_met_reach_07338528"""
    if not c: return None
    t = c.split("_")
    out = {"campaign_id": t[0], "market": t[1], "raw": c}
    p = next((i for i, x in enumerate(t) if PERIOD.match(x)), None)
    if p:
        out["segment"] = "_".join(t[2:p - 1]); out["objective"] = t[p - 1]; out["period"] = t[p]
        s = next((i for i in range(p, len(t) - 1) if t[i] == "soc"), None)
        if s:
            out["theme"] = "_".join(t[p + 1:s]); out["channel"] = "_".join(t[s:s + 2]); out["goal"] = "_".join(t[s + 2:-1])
    out["malformed"] = [x for x in t if "/" in x]
    return out

def parse_content(c):
    """07323169_youth_safety_us_soc_met_met_cpm_auc_cpm_262h_mlti_a25pl_nu_vid_nu_reach_pr_na_07341143"""
    if not c: return None
    t = c.split("_")
    out = {"raw": c}
    try:
        s = t.index("soc")
        out["audience_tactic"] = "_".join(t[1:s]); out["publisher"] = t[s + 2]; out["buy"] = t[s + 3]
        a = t.index("auc", s); out["bid"] = t[a + 1]
        age = next((x for x in t if AGE.match(x)), None)
        out["age"] = age
        if age:
            i = t.index(age); out["placement"] = t[i - 1]; out["format"] = t[i + 2]; out["party"] = t[i + 3]
    except (ValueError, IndexError):
        out["parse_error"] = True
    out["malformed"] = [x for x in t if "/" in x]
    return out

def checks(row, lang=None, brand="openai"):
    """Flags for one market x ad row. lang comes from the tagger. Campaign-name and locale-path
    checks only run for brands whose convention is known (agent/brands.py)."""
    from brands import BRANDS
    B = BRANDS[brand]
    L, m, f = row.get("link") or {}, row["market"], []
    named = B["campaign_naming"]
    camp = parse_campaign(L.get("camp")) if named else None
    cont = parse_content(L.get("cont")) if named else None
    if not named and not L.get("camp"): f.append(("no_utm", "No utm_campaign on the destination URL"))
    keys = [k for k in (L.get("keys") or "").split(",") if k]
    if named and not camp: f.append(("no_utm", "No utm_campaign on the destination URL"))
    if camp and camp["market"] not in (m.lower(), {"GB": "uk"}.get(m, "")):
        f.append(("market_spillover", f"Campaign named for '{camp['market']}' is delivering in {m}"))
    if camp and camp["malformed"] or cont and cont.get("malformed"):
        f.append(("taxonomy_break", "Non-standard token in campaign naming (contains '/')"))
    if any(k != k.strip() for k in keys):
        f.append(("malformed_param", "A URL parameter name contains whitespace, e.g. '%20prompt'"))
    if lang and lang not in MARKET_LANG[m] and lang != "mixed":
        f.append(("not_localized", f"Copy language '{lang}' in {m}"))
    path = L.get("path", "")
    # Only pages that exist in a localized version elsewhere in this same account (business, work, contact-sales).
    lp = B["locale_paths"]
    if m in lp and re.match(r"^/(business|contact-sales|chatgpt-work|work)/", path):
        f.append(("unlocalized_destination", f"Destination {L.get('host')}{path} has no {lp[m]} path"))
    cta = row.get("text", "").rsplit("|", 1)[-1].strip().lower()
    if "contact-sales" in path and cta in ("sign up",):
        f.append(("cta_mismatch", "CTA 'Sign Up' leads to a contact-sales form"))
    return {"campaign": camp, "content": cont, "flags": f}
