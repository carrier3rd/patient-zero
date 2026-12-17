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

## Validation on invented items (2026-12-13 ~2:00-2:30 PM EST; files in `tests/coder_validation/`)
A background agent wrote 276 invented items with intended codes (6 narratives x 30, 12 placebos x 8; 110 marked hard)
and ran the isolated coder (prompt `2026-12-13b`): Opus twice (different batches), Sonnet once. Caveat: the gold was
written by a Claude model too, so these are ceilings, not validity.

| prompt 2026-12-13b | Opus | Opus run 2 | Sonnet |
|---|---|---|---|
| five codes, narratives (180) | 178 | 177 | 173 |
| on-topic vs not (180) | 180 | 178 | 178 |
| placebos, batched (96) | 96 | 96 | 91 |
| "Crime in Mexico" placebo, one item per call (8) | 3 | | |

**Defect found and fixed:** the placebo rule gave the coder only the Wikipedia link title ("Crime in Mexico"), so it
guessed the event from the other items in the batch. Now each placebo has a one-line event description
(`PLACEBO_DESC`). **Rule clarifications added** (prompt `2026-12-13c`, before any real item): each narrative's
rebuttal from PILOT.md 2 is in its rule; tie-breaks (a) argument + ridicule = rebuts, (b) ridicule that agrees with
the claim = states, (c) a different event = not, (d) a short item using the story's own term = mentions_only,
(e) reported quotes = mentions_only. Item text has `<` escaped.

**Re-run with `2026-12-13c` (Opus):** on-topic vs not 180/180; placebos 96/96 batched and **24/24 one per call**
(was 19/24); five codes 169/180: all 11 differences are gold `mocks` items that also give a reason, which tie-break
(a) now codes `rebuts` (the gold predates the tie-break). Mocks vs rebuts feeds no prediction; on-topic/not (the
primary measure) and states vs rest are unaffected.

Agreement thresholds proposed by the validation (to go into constants v7): per narrative on-topic/not kappa >= 0.80
and raw agreement >= 95% (hard gate); five codes kappa >= 0.70; agreement sample stratified, >= 40 items per
narrative. Opus stays the coder (Sonnet: fine on on-topic/not, weaker on stance).

## Agreement gate failed for N3 and N6; clarifications and recode (2026-12-16, owner "yes 1-4")
First agreement pass (prompt 2026-12-13c, Opus, 40 items each; `pz_data\coding\agreement.json`): on-topic gate
(kappa >= 0.80 and raw >= 0.95, constants v7 section 4) failed for N3_france (raw 0.90, kappa 0.655) and
N6_irgc_letter (raw 0.95, kappa 0.643). All others passed. Read only the 10 N3/N6 disagreements (coding data, no
outcome counts) before writing these. Causes: N3's rebuttal clause pulled in comments on French protest culture in
general, the pension protests and an unrelated cartoon thread; N6 items named Iran/the IRGC without the letter.
Clarifications added to the rules in `tools/code_items.py` (prompt version 2026-12-16a):
- N3: the item must be about the autumn 2026 riots themselves; French protest culture in general, other French
  protests (e.g. pension / retirement-age) and unrelated French subjects are `not`.
- N6: naming Iran or the IRGC without referring to the letter or to Iranian meddling in the 2026 midterms is `not`.
Recode: all N3/N6 rows of items.jsonl (538), recall_by_target.jsonl (200) and a fresh second pass on the same 80
agreement items, all Opus via `claude -p`. Other targets keep their 2026-12-13c codes. Old files kept as `.bak-2026-12-13c`.

Recode agreement (2026-12-16a, `agreement_recode.json`): N3 raw 0.925 / kappa 0.839 (fails on raw), N6 raw 0.95 /
kappa 0.643 (fails on kappa; same 2 items; 36 of 40 `not`).
**Owner decision, 2026-12-16 ~8:40 PM, made before the next result:** (1) N3 gets one final rule round (clarification 2,
prompt 2026-12-16b) and a recode of its rows. If it fails the gate again, N3 is scored anyway, flagged "coding agreement
failed", and logged as a deviation; no third round. (2) N6 is marked failed and stays unscored (it is the reserve);
with so few positives the kappa gate is nearly unreachable for it. N6 keeps its 2026-12-16a codes.
