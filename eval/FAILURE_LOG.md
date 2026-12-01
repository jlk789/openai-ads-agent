# Failure log

Reference set: 53 ads, 6 fields each (`eval/reference.jsonl`). Score = share of ads with all six fields matching.

| Run | Prompt | Model | All fields right | Product | Audience | Funnel | Offer | Creative | Language | Escalated | Human queue |
|---|---|---|---|---|---|---|---|---|---|---|---|
| v1 | v1 | gpt-5.4-mini | 62.3% | 96.2% | 96.2% | 81.1% | 84.9% | 92.5% | 100% | 0 | 0 |
| v2 | v2 | gpt-5.4-mini → gpt-5.5 | 90.6% | 98.1% | 96.2% | 92.5% | 100% | 96.2% | 100% | 13 | 4 |
| full (ref subset) | v2 | same | 86.8% | 98.1% | 96.2% | 90.6% | 100% | 96.2% | 100% | 28 of 132 | 11 of 132 |

v1 is scored against the corrected reference (58.5% against the original; see "Reference errors").

## Before v1: a run that never reached the model

The first v1 attempt ran with no API credits. All 53 calls returned errors, so the run scored 0% on every field and produced no labels. Its output was deleted rather than kept as a result. `agent/tag.py` now stops on billing and auth errors (`insufficient_quota`, `invalid_api_key`) instead of retrying them, because those never fix themselves on retry.

## v1: 28 disagreements, five causes

| Cause | Count | Example | Fix in v2 |
|---|---|---|---|
| Definition gap: "Try ChatGPT Business" read as a button, not a trial offer | 8 | GB, DE, BR, JP Business/Enterprise ads | Rule 1: offer comes from the words; a "Try <plan>" headline is a trial |
| Model inferred offer from the URL against the written definition | 1 | DE Enterprise → contact-sales labelled `contact_sales` | Rule 1: never infer offer from the destination |
| Definition gap: stories, safety and brand spots with "Learn more" called consideration | 9 | Teens, Two Blind Brothers, ATV Big Air, oshikatsu | Rule 3: these are awareness. OpenAI's own campaign names agree (`awa`) |
| Brand signal lives only in the campaign name the model can't see | 4 | UK "Big inflatable energy", BR "Conheça ChatGPT" | Rule 4: copy-only test for brand_campaign. Partly fixed |
| Pipeline bug: captions cut at 220 characters dropped the CTA | 1 | DE creator ad → /download read as install ask | CTA detected from a known list; `copy_truncated` flag; escalate truncated ads |
| Reference wrong, agent right | 2 | Creator using ChatGPT "in my workflow" = worker | Reference corrected and logged (`eval/reference_changes.json`) |
| Model labelled a creator's job story as product `work` | 1 | US bowling-alley creator | Rule 5: `work` only when ChatGPT Work is named or linked |
| Ambiguous from text | 2 | BR Roberta Miranda: image or general? | Left; needs the video |

**Confidence was useless as an escalation signal.** v1 mean self-reported confidence 0.96, minimum 0.72; wrong labels carried 0.86 to 0.99. A threshold of 0.6 escalated nothing. v2 escalates on evidence instead: truncated input, or a funnel label that contradicts OpenAI's own campaign objective token (`awa`, `cns`).

## v2: 9 disagreements left

- 5 field errors on 2 brand spots whose brand-ness is only in the campaign name (UK "Jurassic", BR "Conheça ChatGPT"). Not fixable from copy without leaking UTMs; accepted.
- 2 on BR Roberta Miranda: needs the video.
- 1 model error against Rule 3 (US Iceland creator with a pre-filled prompt labelled awareness).
- 1 genuine judgment call (learning-plan creator: consumer or worker).

## Variance

Same prompt and model, same 53 ads: 90.6% (v2 run) and 86.8% (full run). Two ads moved. Before calling a prompt change an improvement, run each arm at least three times and compare the spread.

## Human queue (full run)

29 unique ads carry an `awa` or `cns` objective in their campaign name. After escalation, the agent's funnel label matches 18 and disagrees on 11:
- 3 German ChatGPT Work feature demos sit in an awareness/reach campaign.
- 6 creator boosts sit in consideration campaigns but read as storytelling (DE "evergreen", GB "grannies", US "reputation").
- 1 US customer story (Fernando Mendoza) in an awareness campaign read as consideration; 1 BR creator (Roberta Miranda).
These are the rows a person should look at: either the label is wrong, or the creative isn't doing the job its campaign was bought for.

## Rerun, 1 December 2026 (OpenAI)

New collection of the same six markets (`data/openai/2026-12-01`, procedure in `collect/README.md`), labelled with the unchanged prompt v2 and label set. 130 unique ads, 0 errors, 17 escalated, 8 to the human queue.

- **Score.** 46 of the 53 reference ads were still in the top 25 of their market and were scored: 91.3% with all six fields right (product 100%, audience 97.8%, funnel 95.7%, offer 100%, creative type 95.7%, language 100%). That sits inside the spread of the 23 November runs (90.6% and 86.8%), so the method held on new data; it is not evidence of improvement.
- **Five disagreements, all on the boundaries already logged.** Two creator workflow stories labelled awareness where the reference says consideration (rule 3's edge); two first-person creator stories labelled customer_story where the reference says creator_partnership; one small-business story labelled business_buyer where the reference says worker. No new error type.
- **The escalation model is now recorded per call.** `gpt-5.5` resolved to `gpt-5.5-2026-04-23`. The 23 November runs did not record which snapshot answered.
- **Collection change.** Ad text is capped at 300 characters with the button always kept, so the truncation escalation that fired on 23 November did not fire here. See `collect/README.md`.


## Claude, 1 December 2026 (Anthropic)

Anthropic's Claude and Anthropic pages, collected the same day by the same procedure (`data/anthropic/2026-12-01`), labelled with `agent/prompts/anthropic/v2.md`: the OpenAI v2 prompt with Claude's product list (`agent/taxonomy_anthropic.py`) and Claude examples. 49 unique ads, 0 errors, 0 escalated, 0 to the human queue: Anthropic's links carry no campaign names, so the objective check has nothing to compare against, and no ad text was truncated.

**Reference set** (`eval/anthropic/reference.jsonl`, 49 ads). Who labelled each row is in its `labelled_by` field: 4 by JK; 6 with product and audience by JK and the rest drafted by Claude; 39 drafted by Claude and not checked by JK. Claude is a different model from the one being graded, but 39 of 49 labels are one model grading another, not a person grading a model. Read the score with that in mind until JK has checked them.

**Text in the creative.** 28 of the 49 ads have no copy of their own. The words inside their image, or the first frame of their video, were transcribed by hand (`data/anthropic/2026-12-01/creative_text.json`) and given to the agent as `text_in_creative`. The agent never saw an image.

| Run | Reference | All fields right | Product | Audience | Funnel | Offer | Creative | Language |
|---|---|---|---|---|---|---|---|---|
| anthropic-2026-12-01 | as labelled | 75.5% | 83.7% | 95.9% | 98.0% | 98.0% | 95.9% | 100% |
| anthropic-2026-12-01 | corrected (below) | 89.8% | 100% | 95.9% | 98.0% | 98.0% | 95.9% | 100% |

**Reference errors: 8 product labels, agent right.** The reference said product `code` on six Stripe customer-story ads ("Stripe counts on Claude for code that’s not allowed to fail", linking to /customers) and on two "build it with Claude" ads linking to /product/overview. Rule 5, written before the run, says `code` only when the ad names Claude Code or links to a Claude Code page. None of the eight does, and the agent said `general` on all eight. JK set five of these labels and Claude's drafts copied the call on the other three. Corrected to `general` after seeing the agent's output, as the two OpenAI reference errors were; logged in `eval/anthropic/reference_changes.json`. The ambiguity is real: "what the ad sells" and "what the ad is about" give different answers on a customer story whose evidence is code. Rule 5 picks the first.

**Six disagreements left, on five ads:**
- Offer on a Team plan "Sign Up" ad: reference `trial` (JK), agent `none`. The ad's words, as transcribed, name no trial, and rule 1 says offer comes from the words. Open.
- The Tony the Rigatoni ad (built with Claude Opus 5.5 and Claude Design): audience `worker` vs `consumer`, creative `product_message` vs `brand_campaign`. A judgment call either way.
- A post explaining Claude's model classes ("What the hell are Fable, Opus, Sonnet, and Haiku?"): creative `creator_partnership` (unchecked Claude draft) vs `product_message`. Open until JK checks the reference row.
- A Claude Code ad with a "Download" button: funnel `conversion` vs `consideration`. Agent error: the funnel definition counts an explicit ask to install as conversion.
- Arkana Labs customer story: audience `business_buyer` (unchecked Claude draft) vs `worker`. The same boundary as on the OpenAI rerun.
