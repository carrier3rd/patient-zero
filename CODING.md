# Coding the outcome items: proposal (owner decision before any coding runs)

Written 2026-12-13 ~12:25 PM EST. Nothing coded yet; the outcome histories are still being pulled.

## What gets coded
`tools/prefilter.py` writes `pz_data/coding/items.jsonl` (each item that passes a narrative or placebo prefilter,
once per target) and `recall.jsonl` (400 random non-passing items from the same subreddits and days).
- Narratives: `states` / `rebuts` / `mocks` / `mentions_only` / `not` (off-topic despite the keyword), per PILOT.md 2
  and LOOKUPS.md C1 (a bare report of the event is `mentions_only`).
- Placebos: `about` / `not`.
- Recall items: which target, if any, the item is about (to measure prefilter recall against `RECALL_MIN`).
Coding is **blind**: the coder sees only the target's rule and the item text, never the date, group, author or
subreddit.

## Proposal
- **Coder:** Claude through `claude -p` on the owner's plan (no API spend), in batches of ~50 items per call, JSON out.
- **Model:** Opus 5.5 for every item. Stance is judgment work and the number of items is unknown; if it turns out
  very large (> ~30,000), drop to Sonnet 5.5 for `not`-heavy targets after the agreement check below.
- **Check:** a 200-item random subset coded a second time in a fresh call (and by the owner for 50 of them, if the owner
  wants); agreement reported (Cohen's kappa). If kappa < 0.7 on any narrative, its rule gets a dated clarification and
  the narrative is recoded, all logged.
- **Cost:** plan usage only. Estimated ~1 call per 50 items; at 10,000 items that is ~200 calls.

## Needed from the owner
1. Yes/no to `claude -p` on the plan for coding (and Opus vs Sonnet).
2. Whether to hand-code a 50-item check sample.

## Built and tested (2026-12-13 ~12:35 PM)
`tools/code_items.py`: one target's rule per call, up to 50 items, text only, JSON-schema output, resumable,
STATUS file with ETA. Tested on 6 invented items with Sonnet: 6/6 as intended (states, mentions_only, mocks, not;
placebo about/not). N3 is coded on the 3a claim only: no prediction needs 3b stance codes (H4 for N3 uses phrases).

## Owner decision (2026-12-13 ~1:25 PM EST): "yes"
Opus 5.5 via `claude -p` on the owner's plan. No owner hand-check requested (the methods review recommended one:
offered again when the agreement pass is in). Runs unattended in `chain_option_c.py` after the history pull:
prefilter -> code `items.jsonl` -> code `recall_by_target.jsonl` -> a second Opus pass on 200 random items
(seed 20261213) for agreement. Scoring is left to a Claude session that checks the coding first.
Note: an agreement threshold (the proposal's kappa 0.7) is not yet a study constant; it must be added (constants v7 +
addendum) before the agreement pass is read.
