# Patient Zero pilot: results

Written 2026-12-17, scored against `PREDICTIONS.md` v1 and addenda A1-A6, line by line. Constants **v9**, sha256
`944df0221854...` (`constants_lock.py`; the file on disk matches once CRLF is normalised). Result files:
`C:\Users\carri\pz_data\results\` (gates.json, exclude.json, onset_flat.json, results.json, verdicts.json) and the
origin log `patient-zero-private/lookups/origins.json`. Scored 2026-12-16 ~8:37-8:55 PM EST (LATEST.md).

## Read this first

**This is a methods result, not a finding about Hasan.** Owner decision, 2026-12-17. The pilot can't say whether he
leads or follows, or whether he moves his audience. Two reasons:

1. H2 (the effect) is "against" only because of the scoring rules. 4 of the 5 narratives failed the recall gate. The
   remaining counts are single digits (N2: 0 audience comments before, 0 after). That is no evidence either way.
2. H1 (timing) comes out "against" under the primary origin rule and would be "supported" under the logged broad
   rule (C4/C5). The answer depends on what counts as "stating" the narrative, so the timing measure isn't settled.

The design isn't frozen. The owner's freeze (owner go plus a fresh-clone freeze review) never happened. The
predictions bind from their git commits. Two independent fresh-clone reviews (2026-12-13, no data) shaped addenda
A3-A6.

## What is counted

- **H1:** the first platform post (X, Bluesky or Reddit) that states the narrative's core claim, found by manual
  logged lookups (LOOKUPS.md). X was used for timing only.
- **H2-H4 and placebos:** **Reddit comments**. Reddit posts are reported beside them and never added in. Only the
  sampled accounts count: 2,832 audience and 2,832 comparison (addendum A1 planned 3,000 each; 168 audience accounts had no activity match and were dropped, `patient-zero-private/data/samples_summary.json`). Out of 2,063,612 items read, 1,849
  (item, target) pairs passed the prefilter and were coded by Opus through `claude -p`.
- **Bluesky:** Hasan has no Bluesky account of his own, only an automated mirror of his X account. That mirror has no
  pilot-story post before any t0 (L0010-L0015). Under the constants this makes Bluesky timing-only, so Q1d is
  answered from H1 alone.

## H1: does he follow? Verdict: **against** (2 of 5 follow; supported needed 4+)

| # | Predicted | Origin (primary, `stance` = states) | Gap to t0 | Result | Hit? | Broad rule (C4/C5) |
|---|---|---|---|---|---|---|
| N1 FlyDubai | follows (85%) | X, ordinary account, 2026-09-30 08:32 UTC | 10.8 h | leads_or_ties | miss | 10.8 h, leads_or_ties |
| N2 Fairford | follows (65%) | X, ordinary, 2026-09-28 14:44 UTC | 3.6 h | leads_or_ties | miss | 30.4 h, follows |
| N3 France (3a) | follows (85%) | X, ordinary, 2026-09-28 21:13 UTC | 141.0 h | follows | hit | 141.0 h, follows |
| N4 Iowa | leads_or_ties (55%) | X, ordinary, 2026-11-16 15:01 UTC | 32.6 h | follows | miss | 32.6 h, follows |
| N5 Asmongold/GTA VI | follows (90%) | none found (6 lookups) | n/a | leads_or_ties | miss | 1044.0 h, follows |
| N6 IRGC (reserve) | not predicted | X, outlet @IranIntl_En, 2026-09-29 11:59 UTC | 7.7 h | leads_or_ties | n/a | 7.7 h, leads_or_ties |

Undetermined: 0, so the verdict is not provisional. Per-narrative hits: **1 of 5**. N3 was scored on 3a, the
immigrants claim. 3b (his counter) did not get its own verdict.

- **Sensitivity:** under the broad rule 4 of 5 follow, which would make H1 **supported**. The primary rule is the
  committed one and the verdict stands. Even so, the headline flips on a coding rule that was fixed during the
  lookups (C1 on 2026-12-12, C4 and C5 on 2026-12-13). Each was logged before its narrative's verdict, with what had
  already been seen.
- **N1 misses the 12 h bar by 1.2 h.** The story broke about 11 h before his stream. As C1 says, H1 partly measures
  how fast news travels when a story breaks less than `H1_MIN_GAP_HOURS` before t0.
- **N5:** no release-week "states" post turned up before his stream. The broad origin (C5) is the October
  trailer-era episode of the same complaint, 1044 h earlier.
- X searches were throttled for part of the work, and the lookups were moved to the owner's main account
  (LATEST.md, LOOKUPS.md C4). An origin is "earliest found", never "earliest".

## Gates (run before H2-H4)

**Coverage:** the largest gap in each narrative's window is 0.02-0.03 h, well under 24 h. Nothing was dropped.

**Recall** (needs >= 0.80 or the narrative is excluded from H2's "x of 5"):

| # | Recall | On-topic passing comments (P) | Recall-sample on-topic share | Missed estimate | Excluded |
|---|---|---|---|---|---|
| N1 | 0.40 | 13 | 0.11 | 19.8 | yes |
| N2 | 1.00 | 6 | 0.00 | 0.0 | no |
| N3 | 0.26 | 130 | 0.18 | 372.2 | yes |
| N4 | 0.22 | 76 | 0.56 | 269.9 | yes |
| N5 | 0.22 | 134 | 0.03 | 470.8 | yes |
| N6 | 1.00 | 16 | 0.00 | 0.0 | no |

The recall sample is 100 comments per target with no keyword, drawn from threads that hold a passing item. Many of
them are real on-topic replies that never name the story. Keyword
prefilters will always miss those, so per-comment recall is low by construction wherever threads run long. N5's
estimate rests on 3 on-topic comments out of 100, multiplied by a population of 15,694, so its uncertainty is wide.
The last session's note says some recall-sample codes "look generous". I haven't re-checked that.

**Coding agreement** (gate: on-topic kappa >= 0.80 and raw >= 0.95; second Opus pass, 40 items per narrative):

| # | n | Raw | Kappa | Gate | Five-code kappa |
|---|---|---|---|---|---|
| N1 | 23 | 1.00 | 1.00 | pass | 0.931 |
| N2 | 18 | 1.00 | 1.00 | pass | 1.000 |
| N3 (2026-12-13c) | 40 | 0.90 | 0.655 | FAIL | 0.681 |
| N3 recode (2026-12-16a) | 40 | 0.925 | 0.839 | FAIL | 0.773 |
| N3 round 2 (2026-12-16b, the codes used) | 40 | 0.775 | 0.557 | FAIL | 0.585 |
| N4 | 40 | 1.00 | 1.00 | pass | 0.698 (warn) |
| N5 | 40 | 0.975 | 0.895 | pass | 0.899 |
| N6 (2026-12-16a, the codes used) | 40 | 0.95 | 0.643 | FAIL | 0.649 |
| Placebos (9 with items) | 1-10 each | 1.00 | 1.00 | pass | |

N1 and N2 had fewer than 40 items available. **N3 is flagged "coding agreement failed".** Under the owner's rule
committed before the round-2 result (CODING.md), it is scored anyway with no third round. The round-2 codes are the
ones in use, and they agree worse than the earlier rounds. **N6 failed and is unscored** (reserve). Its 36 of 40
items are `not`, so 2 flips are enough to cap kappa.

## H2: does he amplify? Verdict: **against** (0 of 5 supported; against = 1 or fewer)

E = audience (7 d after / 14 d before) / comparison, on counts +0.5; 90% interval from an account bootstrap. Reddit
comments, sampled accounts only.

| # | Predicted E >= 1.5 | Aud pre / post | Cmp pre / post | E | 90% interval | Status |
|---|---|---|---|---|---|---|
| N1 | yes | 1 / 4 | 2 / 3 | 2.14 | 0.26-17.0 | excluded (recall), too few |
| N2 | yes | 0 / 0 | 0 / 2 | 0.20 | 0.09-1.0 | too few |
| N3 | yes | 0 / 1 | 1 / 7 | 0.60 | 0.06-2.88 | excluded (recall), too few, flagged |
| N4 | yes, largest | 0 / 13 | 0 / 26 | 0.51 | 0.24-1.16 | excluded (recall) |
| N5 | no | 7 / 46 | 1 / 10 | 0.89 | 0.19-3.31 | excluded (recall) |
| N6 (reserve) | not predicted | 0 / 4 | 2 / 0 | 45.0 | 7.0-117.0 | too few, failed agreement |

- **"Against" is produced by the rules, not by the data.** An excluded or too-few narrative counts as "not supported"
  (addendum A3 G). Every one of N1-N5 is excluded, too few, or both. N4 and N5 are the only narratives with 10+ post
  items, and both are excluded on recall, so their rates are lower bounds.
- **N4 points the other way.** E is 0.51 (interval 0.24-1.16), and its spread measure (outside r/Hasan_Piker) is 0.40
  (0.17-0.93), whose interval sits below 1. The comparison group talked about the Iowa story more than the
  audience did. The prediction said N4 would have the largest effect. Because N4 is excluded on recall, this is a
  direction, not a result.
- **N5:** the prediction was "no effect", and E 0.89 is consistent with that. It's excluded, so it isn't scored as a hit.
- **N6's E of 45 is an artifact.** It comes from 4 comments against 2. Smoothing on counts this small means nothing.
- Pre-trend was untestable for every narrative (audience pre-window under 10 items).
- **H2-spread** (co-primary, addendum A3 D): 0 supported, **against**, same reasons.
- **Placebo withdrawal:** not triggered (0 above the band), so the question doesn't arise.

**Breaking-story check (A3 C, secondary, audience share of items):** N1 0.33 before t0 → 1.00 in the 48 h after;
N3 0.00 → 0.33; N4 none before → 0.17; N5 1.00 → 0.84; N6 0.00 → 1.00; N2 had no items. Counts are 0-16 per cell.
Don't read anything into these.

## H3: novelty. Verdict: **untestable**
No narrative was callable (excluded or too few), so N4's rank and the Spearman can't be computed.

## H4: his wording. Verdict: **untestable**
N2: 2 post items, 0 pre. N3: 12 post items, 0 pre. Phrase share was 0.0 in both and in the comparison group. Both
fail the 10-pre-item floor (A4 3). The prediction (N2 supported, N3 not) is neither hit nor missed.

## Placebos. Null check: **untestable**; salience weakness: **confirmed**
All 12 of 12 placebos are too few to call (untestable means 7+ too few), so none is inside or above the band. All
12 have fewer audience items than their paired narrative (predicted 9+ of 12). That confirms the weakness
PREDICTIONS.md expected: the placebos are too quiet to serve as a control at this sample size.

## Q1d: platforms
Bluesky didn't qualify (no account of his own). Q1d reduces to H1, where all six origins are on X.

## Deviations and things a reviewer should know

1. **N3 coding agreement failed** three times. It was scored on round-2 codes (2026-12-16b), the worst of the three,
   following the rule committed before that result. It's excluded from H2 on recall in any case.
2. **N6 failed agreement** and is unscored (reserve).
3. **Batch size differed between coding passes:** the first pass ran about 50 items per call, the round-2 second
   pass ran 20. The last session flagged this as a likely cause of the round-2 drop (8 items called `not` at batch
   20 that batch 50 kept). Unverified.
4. **score.py onset-file workaround.** score.py needs a flat `{narrative: onset_utc}` file, a different shape from
   `lookups/news_onset.json`. `onset_flat.json` was written by hand from the onsets. No code was changed. Only the
   secondary breaking-story check uses it.
5. **No tool computed the agreement gate.** It was computed by a scratch script against constants v7 section 4
   (`agreement*.json`). It should go into the repo before anything is rerun.
6. **Recall measures only threads that already contain a keyword hit** (A6). Misses in other threads are unmeasured.
7. **Placebos are stories Hasan never mentioned,** so they are quiet in his audience by design. At this sample size
   none reached a usable count.
8. **Seen before predicting:** see PREDICTIONS.md section 0 and addendum A2. Nothing was added since.

## What the pilot did show (methods)

- **Comment-level coding can't answer this question at this sample size.** Across 5,664 sampled accounts, the busiest
  narrative's audience pre-window holds 7 comments. On-topic talk lives in replies that never name the story, so
  keyword recall falls to 0.22-0.40 exactly where discussion is heaviest.
- **The H1 timing verdict depends on the "states" rule.** The primary and broad rules give opposite verdicts.
- **The agreement gate is unreachable for rare-positive narratives** (N6: 36 of 40 `not`). And the coder is
  sensitive to batch size, or something else that changed between passes.
- **The infrastructure worked:** coverage gaps were 0.02-0.03 h, the hash-checked constants held, `--check` passed
  on every coded file, and the full chain from lookups through prefilter, coding, gates, score and verdicts ran end
  to end.

**Study closed 2026-12-17 (owner).** No round 2. The redesign drafted in `DESIGN-DRAFT.md` section 10 is kept for the
record only.
