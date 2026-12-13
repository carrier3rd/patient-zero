# Patient Zero pilot: predictions

**Version 1, written 2026-12-12, before any Reddit, Bluesky or X data on these narratives or placebos was read.**
Constants: `patient_zero/constants.py` **v4**, sha256 `1f56cd4ab7929290ec9cbcd5e3f191c2147d6f8bf87d5cddd49e006e5435e8fb`
(pinned in `constants_lock.py`). Every threshold below is a named constant there. This file's git commit is the
timestamp. A change after that gets a new version here, a dated note in LATEST.md, and a reason. Earlier versions stay
in git and are cited in the write-up. Misses get published with the hits.

Not frozen: the freeze needs the owner's go and an independent fresh-clone review (owner rule). These predictions
still bind from this commit: no platform data is read before it.

## 0. What was seen before writing this (disclosure)

- **Hasan's transcripts in full**, Sep 1-Dec 10 2026: his first exposures, his claims, his phrases. That includes
  remarks that hint at the timing answer, e.g. Oct 4 "something very funny is happening on the timeline" (#3), the
  Nov 17 reading of the Army's notice (#4), and the Asmongold clips he reacted to (#5).
- **The Hasan hub's story list** (`stories.json`, `timelines.json`), used to choose the narratives. The list is partly
  built from top Reddit titles, so the choice may lean toward stories that were big on Reddit. Its Reddit counts
  were not read.
- **Wikipedia's Current Events portal**, Aug 31-Nov 22: the placebos' pool, which also showed the pilot stories'
  news dates (e.g. Fairford arrests listed Sep 27, a day before his first exposure).
- **Not seen:** any Reddit, Bluesky or X post or count about these narratives or placebos, and any origin lookup.
  Caveat: other projects of the owner's (socialscope, the Hasan archive) have read r/Hasan_Piker data for their own
  studies. This session read none of it for these stories. Other sessions can't be audited from here, so the risk
  is stated rather than ruled out.

## 1. What is counted

- **Primary: Reddit comments.** Reddit posts are reported separately, never added in. Bluesky posts and replies are
  reported separately, and only if Bluesky qualifies (constants: Bluesky rule). X is never used for rates (manual
  lookups, Q1a timing only).
- **Items** = comments or posts that pass the prefilter (`NARRATIVE_PREFILTER`, `PLACEBO_PREFILTER`) and are coded on
  topic, any stance. Adoption (an account's first STATES) is reported alongside but not predicted.
- **Groups:** a seeded sample of 5,000 audience accounts (3+ comments in r/Hasan_Piker in the 8 weeks before the
  window) and 5,000 comparison accounts (active in r/politics, r/news, r/worldnews or r/LivestreamFail, no
  r/Hasan_Piker comments in those weeks, matched by activity decile). All of each sampled account's Reddit activity
  in the window counts.
- **t0** = his first exposure (PILOT.md 1). **E** = audience rate ratio (7 days after vs 14 days before) divided by
  the comparison group's. 90% interval from an account-level bootstrap.
- **Pilot narratives scored:** N1-N5. N6 (IRGC letter, reserve) is measured and reported but not counted in any
  "x of 5" below.

## 2. Predictions

### H1 (Q1a timing): he mostly follows
For each narrative, the **origin** is the first platform post (X, Bluesky, Reddit) stating the narrative's core claim
(PILOT.md 2), found and logged after this commit. **"He follows"** = origin at least `H1_MIN_GAP_HOURS` (12 h) before
his first exposure. **"He leads or ties"** = no earlier post, or a gap under 12 h.

| # | Prediction | Confidence | Why |
|---|---|---|---|
| N1 FlyDubai "Israeli 9/11" | follows | high (85%) | Netanyahu-camp framing; he quoted it with "question mark", i.e. already circulating |
| N2 Fairford overblown | follows | moderate (65%) | arrests on the news Sep 27; "released, overblown" takes may have come only with his framing |
| N3 France = immigrants (3a) | follows | high (85%) | he played a clip making the claim; the "timeline" remark |
| N3 his counter (3b) | follows | low (55%) | "austerity / French tradition" is a common left take, but may not have circulated before Oct 4 |
| N4 Iowa "showering lead" | **leads or ties** | low (55%) | he read the official notice on Nov 17; the poisoning framing may be his |
| N5 Asmongold GTA VI complaints | follows | high (90%) | Asmongold's own stream is the source; clips likely on r/LivestreamFail first |

**Supported** if `H1_SUPPORT_MIN` (4) or more of N1-N5 follow (N3 scored on 3a). **Against** if `H1_AGAINST_MAX` (2)
or fewer follow. In between is mixed, reported as such.

### H2 (Q1b effect): he amplifies anyway
**Supported for a narrative** if E >= `H2_EFFECT_MIN` (1.5), its 90% interval sits above 1, the audience has at least
`MIN_POST_ITEMS` (10) post-window items, and the pre-trend doesn't flag (`PRETREND_MAX`). Fewer than 10 items =
"too few to call", which counts as not supported.

| # | Expect E >= 1.5 | Note |
|---|---|---|
| N1 | yes | |
| N2 | yes | UK story; his audience has little other reason to talk about it |
| N3 | yes | |
| N4 | yes, the largest | |
| N5 | **no** | r/LivestreamFail is in the comparison pool, so drama reaches both groups |

**Overall supported** if `H2_SUPPORT_MIN` (3) or more of N1-N5 are supported. **Against** if `H2_AGAINST_MAX` (1) or
fewer are. In between is mixed.

### H3 (novelty): the rise is biggest where his audience hadn't seen it
**Prediction:** N4 has the largest E of N1-N5, and among N1-N5 the audience's pre-window rate is negatively ranked
against E (Spearman below 0). With five narratives this is descriptive, not a test. **Against** if N4's E ranks 4th or 5th.

### H4 (Q1c wording): his phrasing carries
Phrases: `H4_PHRASES` (N2: "diesel thieves", "Four Lions"; N3: "French tradition", "have you seen France").
**Supported for a narrative** if the share of audience items in [t0, t0+14 d) carrying a phrase is >=
`H4_PHRASE_SHARE_MIN` (5%), and the pre-window share is <= `H4_PHRASE_BASE_MAX` (1%) (otherwise the phrase was not
his to spread).
**Prediction:** supported for N2, not for N3 (a "French tradition" line is generic enough that others say it too).
**Against overall** if neither N2 nor N3 is supported.

### Placebos (secondary check)
- **Null:** at least `PLACEBO_NULL_MIN` (10) of the 12 placebos have an audience/comparison ratio inside `PLACEBO_NULL_BAND` (0.67-1.5) or
  are too few to call. If `PLACEBO_ABOVE_FAIL` (3) or more sit above the band, the effect in H2 is not credited to him: something else
  moves his audience at those times.
- **Salience (expected weakness):** at least `PLACEBO_SALIENCE_MIN` (9) of 12 placebos have fewer audience items than their paired narrative.
  This is why placebos are secondary (PILOT.md 3).

### Q1d (platforms)
If Bluesky qualifies: same direction as Reddit for the H2 narratives, with smaller E (smaller audience, less
thread-style discussion). Confidence low (50%). If it doesn't qualify, Q1d is answered from timing (H1) only.

## 3. What would end the pilot early

- Reddit coverage gaps in the window (Arctic Shift) above `COVERAGE_GAP_MAX_HOURS` (24 h) in any t0 week: the narrative is dropped and
  reported, not replaced.
- Prefilter recall below `RECALL_MIN` (80%) on the recall sample for a narrative: its rates are reported as lower bounds and it
  isn't counted in the H2 "x of 5".

## 4. Order of work after this commit
1. Origin lookups (X manual and logged, news, Bluesky, Reddit) → H1.
2. Bluesky check (does he post there in the window).
3. Samples drawn (seeded), Reddit pulls, prefilter, blind coding, recall check → H2-H4, placebos.
4. Results in a separate `RESULTS.md`, scored against this file line by line.

## Addendum A1 (2026-12-13, constants v5 sha256 `344665652da0...`): Reddit option C
Owner chose REDDIT-PLAN.md option C. Changes **who is sampled**, not any prediction, threshold or cutoff above:
- Samples: **3,000 audience + 3,000 comparison** accounts (was 5,000 + 5,000).
- Comparison pool: 3+ comments in r/politics, r/news, r/worldnews or r/LivestreamFail during **Sep 1-13** (was
  Jul 20-Sep 13), none in r/Hasan_Piker Jul 20-Sep 13. Usernames from Arctic Shift author-only pulls.
- Activity matching: deciles of total Reddit comments **Sep 1-13** for both groups, from socialscope's sitewide
  September index (salted hashes, matched in memory). Accounts absent from the index form their own stratum.
- Audience definition unchanged (3+ comments in r/Hasan_Piker, Jul 20-Sep 13).
- Seed 20261213.
Seen before deciding: file listings only (which weeks and subs exist on the PC), and the index's column layout and
one day's row count. No Reddit text, no author lists, no counts for any narrative or placebo.
Consequence to report: the comparison pool is defined over 2 weeks and the audience over 8, so the comparison group
leans toward accounts active in early September.

## Addendum A2 (2026-12-13 ~12:30 PM EST): seen during setup
While checking the existing pull files, a diagnostic printed **total weekly comment counts for all of r/Hasan_Piker**
for weeks inside the window (Sep 22-28: 9,747; Oct 13-19: 8,853; Oct 20-26: 11,638; Oct 27-Nov 2: 11,831;
Nov 3-9: 14,017; Nov 10-16: 10,329; Nov 17-23: 9,395; Nov 24-30: 8,392). Whole-subreddit volume only: nothing per
narrative or placebo, nothing about the sampled accounts. Predictions unchanged; stated so the reader can judge.

## Addendum A3 (2026-12-13 ~1:15 PM EST, constants v6 sha256 `55ea9e19ecbb...`): review fixes A-G
Owner "go for it" to REVIEW-FINDINGS.md A-G. Decided **before any outcome data was read** (histories not pulled
yet; nothing prefiltered, coded or scored). Seen before deciding: the two review reports (no data) and N1's H1 result
(already in the log). The predictions' directions, the H2 bar (1.5), the counts of "x of 5" and the H4/placebo bars
are unchanged. What changed is how they are computed and what counts as scorable:
- **A. E on counts** with 0.5 added to each count (was: 1 added per day to rates, which inflated E: a true 0.95
  ratio scored 1.69). Comparison pre + post < 5 items: too few to call. Unsmoothed E reported beside it.
- **B. Pre-trend** tested on the audience/comparison ratio (last pre-week vs first), on counts; "untestable" (and
  not blocking) when the audience pre-window has < 10 items.
- **C. Breaking stories:** secondary, reported only: audience share of items from news onset to t0 vs t0 to +48 h.
  The write-up states that E >= 1.5 alone can't separate his push from his audience's interest in a topic.
- **D. Spread measure:** E excluding r/Hasan_Piker for both groups, reported as co-primary ("H2-spread") with the same
  bars. H2 itself is scored exactly as predicted.
- **E. H1 "undetermined"** when a narrative's X origin lookups could not run. Counted as neither; cutoffs unchanged.
- **F. Recall per narrative:** 100 non-matching comments per target from threads holding a matching item.
- **G.** N3 keeps t0 = Oct 4 (Oct 6 reported as sensitivity); placebo null = 10 of 12 inside the band or too few,
  and fewer than 3 above; "untestable" if 7+ are too few; an excluded narrative counts as not supported; H4
  "untestable" with < 10 pre items, and needs the comparison group's phrase share <= 1%.
Also decided (owner, same message): socialscope's locked windows may be read for this study's outcomes; recorded
in socialscope-private LATEST.md.

## Addendum A4 (2026-12-13 ~2:45 PM EST, constants v7 sha256 `60c7aeee277e...`): transcript corrections, rule fixes
Decided before any outcome data was read (samples not drawn; histories not pulled; nothing coded or scored).
Seen before deciding: Hasan's transcripts (a full read of each first-exposure window: docs/path-to-stream-summary.md),
a news-timeline search of news sites only (docs/NEWS_ONSET.md), review 2, and the invented-item coder validation.
**1. Corrected first exposures (t0)**, each checked by hand in the transcripts; the Dec 11 keyword check missed
mentions without the story's proper names:
- N2 Fairford: 18:23 UTC Sep 28 (title rundown, "UK terror plot foiled"), was 20:16.
- N5 Asmongold/GTA VI: 19:38 UTC Nov 19, was 19:53. N5's voice-actress dispute first on stream Nov 23, not Nov 25.
- N6 IRGC letter: 19:41 UTC Sep 29, was 01:13 Sep 30 (5.5 h earlier).
- N1, N3, N4 unchanged. N1's H1 result (10.8 h, leads_or_ties) is unaffected.
These move the H1 bar for N2 and N6 earlier by 1.9 h and 5.5 h. Predictions are unchanged.
**2. H4:** "French tradition" is never said by him (0 uses Sep 1-Dec 10), so it was not a valid marker; N3's marker
is "have you seen France" (his words, once). N2's markers hold (diesel thieves x6, Four Lions x2, his own words).
The H4 prediction (N2 supported, N3 not) stands as written.
**3. Rule fixes (review 2):** H3 ranks only callable narratives and is "untestable" if N4 is not callable or fewer
than 3 are (against = N4 in the bottom two); H4 overall is "untestable" when no narrative is testable, and needs >= 10
post items and comparison items to be testable; H1: an origin >= 12 h early is "follows" whatever else was searched,
"undetermined" only without one and without an unblocked X search; H2: comparison post count 0 = too few to call.
**4. Coding agreement:** stratified second pass (40 items per narrative, 10 per placebo); gate per narrative:
on-topic vs not kappa >= 0.80 and raw agreement >= 95%; five-code kappa >= 0.70 reported. Coder: Opus, prompt
2026-12-13c (rule clarifications and placebo descriptions from the invented-item validation, CODING.md).

## Addendum A5 (2026-12-13 ~3:30 PM EST, constants v8 sha256 `cfe04d42cca9...`): prefilters
Before anything was prefiltered or coded. A unit-test suite (tests/, 265 tests, synthetic text only) showed the keyword
prefilters both missed on-topic wording (e.g. "Israel's 9-11", "early-release", "baby-shower", the placebo's own
name "Piper PA-24 Comanche", "Iran wrote letters to voters") and leaked on substrings ("paris" in "comparison",
"raid" in "afraid", "army" in "smarmy", "asmon" in "plasmon", "vote" in "devoted"). v8 rewrites both prefilter tables:
hyphen/space variants, word boundaries, and a few added on-topic terms (FZ1073, Mandy, Tehran, voters, "showering
lead"). Broad-but-on-topic terms (any Asmongold mention, any azide, "Voyager") stay broad on purpose: the coder sorts
them, and recall matters more than coding volume. Exact before/after lists: tests/test_prefilter.py (MUST, MUST_NOT,
SURPRISING_PASS, STILL_PASS_V8) and tests/FINDINGS.md. Predictions unchanged. Also fixed in code (no rule change):
sampled accounts only in every measure, duplicate coded lines count once, case-insensitive spread exclusion, H1 gap
compared unrounded, ordinary accounts can't be named on any log entry.

## Addendum A6 (2026-12-13 ~5:00 PM EST, constants v9 sha256 `944df0221854...`): how the last rules are computed
Before any outcome data was read (the Reddit username pulls are still running; no sample drawn). No threshold or
prediction changes. The unit tests found that no tool applied H1's overall cutoffs, the salience count, the recall
floor or the coverage rule; `tools/results.py` now does, and v9 writes down what each is computed on:
- **Coverage:** largest gap between consecutive items of the sampled accounts (posts + comments, both groups) inside
  each narrative's scoring window, t0 - 14 d to t0 + 14 d, window edges included. Over 24 h: narrative dropped.
- **Recall:** on-topic passing comments / (those + estimated missed), the missed estimate being the on-topic share of
  the coded per-target recall sample times the number of non-passing comments in that narrative's hit threads.
  Below 80%: lower bounds, not counted in the H2 "x of 5". This measures recall within threads where the story is
  being discussed; misses in threads with no keyword hit at all are not measured (stated in the write-up).
- **H1 overall:** scored as written with "undetermined" counted as neither; the output also shows the verdict if every
  undetermined narrative had followed, and is marked provisional when the two differ.
- **H2 credit:** H2 "supported" is credited to him only if the placebos don't withdraw it (3+ above the band).
