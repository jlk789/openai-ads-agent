# Collecting ads from Meta's Ad Library

How the 2026-12-01 collection was made, so the next one can be made the same way.

## The sample

For each brand, in each of six markets (US, GB, DE, BR, IN, JP), active ads only, sorted by total impressions:

| Brand | Product page | Company page | Rule |
|---|---|---|---|
| OpenAI | ChatGPT `616148004918000`, top 15 | OpenAI `434609730060978`, top 10 | Up to 25 per market |
| Anthropic | Claude `989603317562933`, top 15 | Anthropic `103368781769414`, top 10 | Up to 25 per market; where the Anthropic page has no ads in a market, take up to 25 from the Claude page |

The library's "results" count includes every version of an ad. A card can stand for several ads that share one creative ("3 ads use this creative and text"), so a page showing "~27 results" may hold only 11 cards. When the cards' counts add up to the results count, the list is complete.

## The procedure

1. Open the Ad Library logged out, in one browser tab:
   `https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=<MARKET>&search_type=page&view_all_page_id=<PAGE_ID>&sort_data[mode]=total_impressions&sort_data[direction]=desc`
2. Paste `extract.js` into the console once. It keeps its own source and the collected data in the tab's `window.name`, which survives navigation within the site. (Local storage was cleared between page loads during the first run.)
3. For each market and page: load the URL, wait for the cards, then run
   `(0, eval)(JSON.parse(window.name).src); adsagentExtract({brand: 'openai', market: 'GB', page: 'ChatGPT', pageId: '616148004918000', n: 15})`
   For Anthropic pages add `promptKeys: ['q', 'prompt']`.
4. If the result says to scroll, scroll to the bottom until no more cards load, and run it again.
5. When every page is done, run `adsagentDownload()` to save `adsagent-bundle-<date>.json`, move it into `data/`, and split it:
   `python3 collect/import_bundle.py data/adsagent-bundle-<date>.json`
   which writes `data/<brand>/<date>/raw/`. Then `python3 agent/build_dataset.py --data data/<brand>/<date>`.

## What changed from the 2026-11-23 collection

The 23 November collection used an earlier extraction that was not kept. Its records have the same fields, with three differences:

- **Ad text.** It was cut at 220 or 300 characters, inconsistently, and the cut could drop the button. From 2026-12-01 the text is capped at 300 characters, the button is always kept, and `text_truncated` records whether anything was cut. `agent/tag.py` handles both.
- **Library IDs** were stored with a stray hyphen (`1795574-645073136`). `build_dataset.py` removes it in both cases.
- **Creator ads.** The destination is the first outbound link that is not a social profile. A creator ad also links the creator's Instagram, which an earlier draft of this script picked up by mistake.

## Known limits

- **Text only.** Words that appear only inside an image or video are not captured. Ads with no copy of their own come through as a caption and a button (`CLAUDE.COM | Sign Up`); `agent/compare.py` counts them as "copyless".
- What reached a country, not spend or targeting.
- One logged-out browser session, from Canada, with the country set in the URL.
