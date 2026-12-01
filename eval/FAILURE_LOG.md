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

