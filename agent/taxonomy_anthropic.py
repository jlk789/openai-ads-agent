"""Label set for Anthropic paid-social creatives (Claude and Anthropic Meta pages).

Same structure as taxonomy.py: audience, funnel, offer, creative_type and language are the
shared definitions, copied from taxonomy.py with only the brand names in the examples changed,
so labels compare like for like with OpenAI. Only the product list is Anthropic's own.
Added 2026-12-01."""
PRODUCT = ["general", "code", "paid_plan", "team", "enterprise", "integrations", "api_models", "policy"]
AUDIENCE = ["consumer", "worker", "business_buyer", "parents", "developers", "advertisers"]
FUNNEL = ["awareness", "consideration", "conversion"]
OFFER = ["none", "free", "trial", "price", "ad_credits", "contact_sales"]
CREATIVE = ["creator_partnership", "customer_story", "product_message", "brand_campaign"]
LANG = ["en", "de", "pt", "hi", "hi-Latn", "ja", "es", "mixed"]

DEFINITIONS = """
product (what the ad sells; read copy, headline AND the landing link):
  general = Claude itself / everyday use, no single named feature or plan
  code = Claude Code / coding agent                     paid_plan = individual paid plans (Pro, Max)
  team = Claude Team plan (self-serve, for a team)      enterprise = Claude Enterprise
  integrations = Claude inside another named tool (e.g. Salesforce, Excel, Chrome, Slack)
  api_models = Claude models powering another company's product or a customer build
  policy = AI policy, safety research or public opinion; sells no product
audience (who the ad is written for):
  consumer = individuals, personal life     worker = individuals using it for their own job or solo business
  business_buyer = someone buying for a team or company      parents = parents/guardians
  developers = people who write code       advertisers = businesses that would buy ads
funnel (what the ad asks the viewer to do NOW):
  conversion = explicit ask to install, sign up, try, upgrade, buy or contact sales (CTA "Install Now"/"Sign Up", or copy "try ... free", "upgrade")
  consideration = shows a specific use case or feature, soft CTA ("Learn more"), no explicit sign-up ask
  awareness = brand platform, story or mission content with no product ask
offer (stated in the copy, not inferred from the URL):
  free = copy says free (free / kostenlos / grátis / muft / 無料 / मुफ़्त)   trial = "try <plan>" for a paid plan, no price
  price = a price is stated   ad_credits = advertising credits   contact_sales = copy asks to talk to sales   none = no offer
creative_type:
  creator_partnership = advertiser line names a creator "with Claude/Anthropic", or #ad / "Sponsored by Anthropic"
  customer_story = a named real customer or user story told by the brand
  brand_campaign = brand-platform line or cultural moment, not a feature pitch
  product_message = the brand pitching a feature, plan or product directly
language = language of the ad copy (hi-Latn = Hindi written in Latin script; mixed = two languages in one ad)
"""
