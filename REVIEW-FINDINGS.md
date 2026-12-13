# Review findings, 2026-12-13: what was verified, fixed, or waits for the owner

Two independent background reviews (Opus) ran from fresh clones before any outcome data was read:
`docs/reviews/2026-12-13-code-review.md` (code vs predictions) and `docs/reviews/2026-12-13-methods-review.md`
(methods, 26 items). Each point below was checked by Claude in the code before being acted on.

## Fixed now (code only; no study rule changed)
1. **Chain retries** (code review 1, verified): waiting on the live pull used up retries, so the chain would have
   quit after ~1 h. Fixed in `chain_option_c.py`; chain restarted (pid 12020). The pull itself was not touched.
2. **Matched pairs only** (code 4 / methods 5, verified): audience accounts without a same-stratum comparison
   match were kept. "1:1 within decile" (constants) now means exactly that: unmatched audience accounts are dropped
   and counted in `samples_summary.json`.
3. **Partial history pulls** (code 6, verified): `prefilter.py` now refuses unless histories say `DONE all groups`.
4. **H1 origin platforms** (code 7, verified): `lookup_log.py origins` now takes only X/Bluesky/Reddit posts as the
   origin, as PREDICTIONS.md H1 says; news/web entries are context. N1 unchanged (its origin is an X post).
5. **History pull ON HOLD** (code 8, verified against socialscope `scripts/brigade_alarm/locks.py`): see below.
Synthetic test passes after the fixes.

## Waiting for the owner (change scoring rules: constants v6 + PREDICTIONS addendum A3, before any outcome data)
A. **Smoothing (verified, important):** constants say "add-one on both counts" but the formula and `score.py` add 1
   per day to rates. That pulls the smaller (comparison) group toward 1: audience 280->420, comparison 7->11 scores
   E = 1.69 ("supported") although the unsmoothed ratio is 0.95. Proposal: E on counts with add-one (0.5 for very
   small cells), plus a minimum comparison count; report unsmoothed E too.
B. **Pre-trend (verified):** audience-only, so for stories that broke hours before t0 it either flags almost always
   (code review) or is empty (methods review). Proposal: test the audience/comparison ratio's trend, on counts, and
   label "untestable" when the pre-window is thin.
C. **Breaking stories (methods 1):** for N1, N2, N6 the 14-day pre-window is nearly empty, so E mostly measures how much
   more his audience cares about the topic than the comparison group. Proposal: secondary measure [news onset, t0) vs
   [t0, t0 + 48 h) and hourly plots; write-up says E >= 1.5 alone can't separate his push from his audience's interest.
D. **r/Hasan_Piker inflates E (methods 3):** clip threads exist only for his audience. Proposal: co-primary E excluding
   r/Hasan_Piker for both groups.
E. **H1 "undetermined" (methods 6):** blocked X search would score "nothing found" as `leads_or_ties`. Proposal: add
   `undetermined` when the X lookups for a narrative couldn't run.
F. **Recall check can't fail (code 5 / methods 7):** 400 items pooled over all targets give ~0 positives per
   narrative. Proposal: per-narrative recall samples from comments in on-topic threads.
G. **Ambiguities (methods 8):** N3's t0 (Oct 4) precedes the immigrant claim on his stream (Oct 6); "too few to call"
   placebos pass automatically; an excluded narrative's effect on "x of 5"; H4 when the pre-window is empty.

## Cross-project: socialscope's locked windows (owner decision)
socialscope locks Reddit data in Oct 6-19 (sealed reserve, "never read"), Nov 3-9 (unscored brigade v2 test week)
and from Nov 17 on (keyword study). This study's outcome window (Sep 14-Dec 9) overlaps all three: N3's post window
runs into Oct 6-11, N4/N5 sit inside Nov 17+. **The history pull is on hold** (`pz_data\HOLD_HISTORIES.txt`) until the
owner decides, e.g.: (a) socialscope accepts that Patient Zero reads those weeks for its own outcomes, logged in both
projects; (b) drop narratives whose windows touch a lock: the primary windows [t0 - 14 d, t0 + 7 d) are N1 Sep 16-Oct 7,
N2 Sep 14-Oct 5, N3 Sep 20-Oct 11, N4 Nov 3-24, N5 Nov 5-26, N6 Sep 16-Oct 7, so only N2 is clear (and its 14-day H4
window reaches Oct 12): (b) ends the pilot; (c) wait until socialscope scores its tests.
**Already happened:** addendum A2 printed whole-subreddit r/Hasan_Piker weekly totals for Oct 13-19 (sealed), Nov 3-9
and Nov 17-30. socialscope's log should record that (its own session), so its tests can judge the exposure.
