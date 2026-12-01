# Claude reference labels

Hand labels for the Anthropic ads collected 2026-12-01, used to grade the agent the same way `eval/reference.jsonl` grades it on OpenAI.

1. Open `reference_sheet.csv` in Excel. Each row is one unique ad: its copy, the words inside its image or video where it has no copy (`text_in_creative`), its destination and a link to the ad in Meta's Ad Library.
2. Fill the six label columns **before looking at any agent output**, from what a viewer of the ad sees, using the definitions in `agent/taxonomy_anthropic.py`. Leave a row blank to skip it. `notes` is for anything worth logging.
3. Save as CSV, then: `python3 eval/sheet_to_reference.py eval/anthropic/reference_sheet.csv eval/anthropic/reference.jsonl`

Allowed values:

| Field | Values |
|---|---|
| product | general, code, paid_plan, team, enterprise, integrations, api_models, policy |
| audience | consumer, worker, business_buyer, parents, developers, advertisers |
| funnel | awareness, consideration, conversion |
| offer | none, free, trial, price, ad_credits, contact_sales |
| creative_type | creator_partnership, customer_story, product_message, brand_campaign |
| language | en, de, pt, hi, hi-Latn, ja, es, mixed |

## What was actually used

The labels for the 1 December run were filled in a Claude Sheets artifact rather than this CSV and exported to `reference.jsonl`; each row's `labelled_by` says who set it. Eight product labels were corrected after the run against rule 5 of the prompt; they are listed in `reference_changes.json` and explained in `eval/FAILURE_LOG.md`.
