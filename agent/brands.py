"""Per-brand settings. Everything that is not listed here is shared, so labels for
different brands use the same funnel, offer, creative and audience definitions and
can be compared like for like.

Added 2026-12-01 for the Anthropic run. OpenAI keeps its original prompt (v2) and
taxonomy (taxonomy.py) unchanged, so its reruns stay comparable with 2026-11-23."""

BRANDS = {
    "openai": {
        "name": "OpenAI",
        # Meta Ad Library page IDs (view_all_page_id), product page first.
        "pages": {"ChatGPT": "616148004918000", "OpenAI": "434609730060978"},
        "taxonomy": "taxonomy",
        "prompts": "agent/prompts",
        # OpenAI names campaigns in a fixed, parseable convention (rules.parse_campaign).
        "campaign_naming": True,
        # Markets where the account already has localized business/sales pages.
        "locale_paths": {"DE": "de-DE", "BR": "pt-BR", "JP": "ja-JP"},
        # Hosts where the visitor lands inside the product itself.
        "product_hosts": {"chatgpt.com"},
        # Landing-link parameters that pre-fill a prompt.
        "prompt_keys": ["prompt"],
    },
    "anthropic": {
        "name": "Anthropic",
        "pages": {"Claude": "989603317562933", "Anthropic": "103368781769414"},
        "taxonomy": "taxonomy_anthropic",
        "prompts": "agent/prompts/anthropic",
        # No structured campaign names were seen in the 2026-12-01 collection (no utm_campaign at all).
        "campaign_naming": False,
        "locale_paths": {},
        "product_hosts": {"claude.ai"},
        # Not verified that claude.ai honours either; recorded so a prompt link would be detected.
        "prompt_keys": ["q", "prompt"],
    },
}

MARKETS = ["US", "GB", "DE", "BR", "IN", "JP"]
APP_STORES = {"play.google.com", "apps.apple.com"}


def landing(brand, link):
    """Where an ad sends the visitor, in brand-neutral terms."""
    if not link:
        return "none"
    host = link.get("host", "")
    if link.get("prompt"):
        return "product_with_prompt"
    if host in APP_STORES:
        return "app_store"
    if host in BRANDS[brand]["product_hosts"]:
        return "product"
    own = {"openai": ("openai.com", "chatgpt.com"), "anthropic": ("anthropic.com", "claude.com", "claude.ai")}[brand]
    if any(host == d or host.endswith("." + d) for d in own):
        return "brand_site"
    return "off_site"
