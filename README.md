# openai-ads-agent

A small agent that reads OpenAI's public paid-social ads, labels each one, checks its link and tracking, and reports gaps by market. It comes with an eval and a failure log, because an agent you can't grade isn't one you can put in front of a media budget.

Built by James Kupka, November 2026, as a proof piece for OpenAI's Head of Performance Marketing role. Public data only.

## What it does

1. **Collect.** Active ads from Meta's Ad Library for the ChatGPT page (616148004918000) and the OpenAI page (434609730060978), in six markets (US, GB, DE, BR, IN, JP), sorted by impressions: top 15 ChatGPT-page and top 10 OpenAI-page ads per market. 145 market rows, 132 unique ads, collected 23 Nov 2026 through a browser. Google Ads Transparency Center counts for chatgpt.com by market and format.
2. **Check (rules, no model).** `agent/rules.py` parses OpenAI's UTM naming convention and flags missing UTMs, campaigns named for one market delivering in another, naming breaks, malformed URL parameters, unlocalized destinations and CTA/destination mismatches.
3. **Label (model).** `agent/tag.py` sends each ad's visible copy, CTA, destination and landing-link prompt to the OpenAI Responses API with a strict JSON schema: product, audience, funnel stage, offer, creative type, language, confidence. Default model `gpt-5.4-mini-2026-03-17` (pinned), escalating to `gpt-5.5` when the input was truncated or the funnel label contradicts the campaign's own objective token (`awa`, `cns`). A 0.6 confidence threshold is also checked; it never fired (see `eval/FAILURE_LOG.md`). Ads that still contradict their campaign after escalation go to a human queue.
4. **Grade.** `eval/score.py` compares labels with a 53-ad reference set labelled by hand (`eval/reference.jsonl`) and writes every disagreement to CSV.
5. **Report.** `agent/report.py` joins labels and rule flags and summarises by market.

## Design choices

- **Rules where the answer is knowable, a model where it takes judgment.** Parsing `07323169_us_rpt_oai_awa_262h_...` is string work; deciding whether a creator video is consideration or awareness is not.
- **The model never sees UTMs.** Campaign names contain `b2b`, `youth_safety` and `awa`, which would make the labels look accurate while proving nothing about reading the creative.
- **Every label has a definition** (`agent/taxonomy.py`). Disagreements are read one by one and classed as a model error, a definition gap or a reference error. Reference errors are fixed in the open, not quietly.
- **Prompts are versioned** (`agent/prompts/v1.md`, `v2.md`) and each run keeps its prompt, model, token use and score.

## Run it

```
pip install openai
cp .env.example .env                        # then add your key; .env is gitignored
python3 agent/build_dataset.py
python3 agent/tag.py --prompt v1 --run v1 --ids eval/reference_ids.json
python3 eval/score.py v1
python3 agent/tag.py --prompt v2 --run v2 --ids eval/reference_ids.json
python3 eval/score.py v2
python3 agent/tag.py --prompt v2 --run full   # all 132 ads
python3 eval/score.py full                   # scores the 53 reference ads within the full run
python3 agent/report.py full
```

## Limits

- Meta's library shows ads that **reached** a country, sorted by impressions, with no spend. The top 25 per market is a sample, not the account.
- Google creatives render as images and iframes; only counts were collected.
- The reference labels were written by one person. Treat accuracy as agreement with a documented standard, not ground truth.
- Link checks were run logged out in one desktop browser.

## Licence

Code is MIT (see `LICENSE`). `data/` comes from Meta's Ad Library: the ad copy belongs to its advertisers and is not covered by the MIT licence.
