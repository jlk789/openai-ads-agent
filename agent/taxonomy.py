"""Label set for OpenAI paid-social creatives. Kept small on purpose: every label must change a decision."""
PRODUCT = ["general", "images", "voice", "work", "business", "enterprise", "paid_plan", "codex", "ads_platform", "teens", "api_models"]
AUDIENCE = ["consumer", "worker", "business_buyer", "parents", "developers", "advertisers"]
FUNNEL = ["awareness", "consideration", "conversion"]
OFFER = ["none", "free", "trial", "price", "ad_credits", "contact_sales"]
CREATIVE = ["creator_partnership", "customer_story", "product_message", "brand_campaign"]
LANG = ["en", "de", "pt", "hi", "hi-Latn", "ja", "es", "mixed"]

DEFINITIONS = """
product (what the ad sells; read copy, headline AND the landing prompt):
  general = ChatGPT itself / everyday use, no single named feature or plan
  images = ChatGPT Images or photo/visual generation, try-on, caricature, style transfer
  voice = ChatGPT Voice is the named hook
  work = "ChatGPT Work" positioning for individual knowledge work
  business = ChatGPT Business (team plan, self-serve)        enterprise = ChatGPT Enterprise
  paid_plan = consumer paid plans (Plus, Go, Pro)             codex = Codex / coding agent
  ads_platform = advertising ON ChatGPT (ChatGPT Ads / Anúncios / 広告)
  teens = ChatGPT for Teens / parental controls               api_models = OpenAI models powering another company (e.g. Legora)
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
  creator_partnership = advertiser line names a creator "with ChatGPT/OpenAI", or #ChatGPT_Partner
  customer_story = a named real customer or user story told by the brand
  brand_campaign = brand-platform line or cultural moment (e.g. oshikatsu, super-app spots), not a feature pitch
  product_message = the brand pitching a feature, plan or product directly
language = language of the ad copy (hi-Latn = Hindi written in Latin script; mixed = two languages in one ad)
"""
