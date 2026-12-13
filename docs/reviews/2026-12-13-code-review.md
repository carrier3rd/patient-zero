# Patient Zero: independent fresh-clone review

Clone of `carrier3rd/patient-zero` at `169b01d`, 2026-12-13. I read every doc in the order asked, the constants, all
tools and the test. I also read socialscope's `arctic.py` (the puller these tools call) and `wave_constants.py`. I did
not open pz_data or the private repo. `python -I tests/test_pipeline.py` passes. The constants hash matches the pin
(`344665652da0...`).

## Findings

**1. BLOCKER: the chain gives up after about an hour while the pull is still running.** `chain_option_c.py:117-124`.
When `wait_alive()` is true, the loop sleeps 300 s and then `continue`s, and each `continue` uses one of the 12
attempts in `range(1, 13)`. LATEST says the chain (12:17) started while pull pid 22328 (12:14) was already running.
So after 12 x 5 min it writes "pulls: gave up after 12 attempts" and `main` returns 1, before samples or histories
run. The pulls take "a few hours". **Check `pz_data\CHAIN_STATUS.txt` now.** Fix: don't count alive-waits as
attempts (a `while` loop with a separate attempt counter), then rerun the chain.

**2. BLOCKER for H2 (fix before any outcome data is read): the pre-trend test fails by construction for stories that
broke in the week before t0.** `score.py:80-83, 131-134`; `constants.py:187`. Pre-trend = the audience's own rate in
[t0-7d, t0) over [t0-14d, t0-7d). N1 broke about 13 h before t0, N2's arrests came the day before, and N4's notice
came the same day. For stories like these the earlier half is close to zero. With add-one, 4 audience items in the
last pre-week and none before give (4/7+1)/1 = 1.57 > 1.5, which flags the narrative, and H2 then can't be
"supported". The miss would come from the news cycle, not from Hasan. The design intent (DESIGN-DRAFT 4.4: "already
rising before he spoke") calls for a *differential* test. Fix (constants v6 + addendum): flag when the audience's
pre-trend ratio divided by the comparison group's is above `PRETREND_MAX`, or test parallel trends on daily E.
Also add a synthetic test where a story breaks at t0-1d in both groups.

**3. SHOULD-FIX (before the data is read): the constants don't agree on smoothing, and the choice changes E a lot.**
`constants.py:181` says "add-one on both counts before taking rates". Line 183 and `score.py:36-37,75` add 1 *per day*
to the rate. Adding 1/day pulls small counts hard toward 1. Example: audience 0 pre, 20 post gives R = 3.9 under
add-1/day and 42 under add-one-count. For low-volume narratives (N2, N4) this decides whether E ≥ 1.5. Pick one
formula, write it once in v6, and state it in the addendum.

**4. SHOULD-FIX: the 1:1 matching can't fill the low-activity audience strata, and unmatched audience accounts are
kept.** `draw_samples.py:209-225`. A pool account needs ≥3 comments in four subs on Sep 1-13, so in the index it
nearly always has v ≥ 3. An audience account only needs 3 r/Hasan_Piker comments over 8 weeks, so many will have
Sep 1-13 activity of 0-2: stratum 0, or deciles cut at 1-2. Those accounts get no match (`short[...]`) but stay in
`aud_s`. The analysed groups are then not matched on activity, contrary to A1. Fix (pre-specify it now): analyse only
matched pairs (drop each unmatched audience account from both the scoring and the history pull), or require ≥3
sitewide Sep 1-13 comments for both groups. Report the shortfall by stratum. The samples are seeded, so this can be
applied after the fact without redrawing.

**5. SHOULD-FIX: score.py doesn't implement the early-stop and recall rules, and the recall check can't be powered as
written.** PREDICTIONS 3 drops narratives with coverage gaps >24 h, and takes narratives with recall <80% out of the
H2 "x of 5". `score.py` takes no coverage or recall input (`score.py:139-142` always counts all five). The check
itself (`prefilter.py:258-272`) is one pooled reservoir of 400 non-passing items across all targets, drawn from a pool
of likely millions. Recall = found/(found + misses×pool/400), so one miss in 400 means thousands of estimated misses
and fails every narrative, while zero misses proves nothing. Fix before reading: draw a per-narrative recall sample
(e.g. post-window items in the subreddits where passing items cluster, or loosened keyword variants), fix the
estimator and its interval, and pass recall and coverage flags into `score.py`. Also state what "x of 5" means once a
narrative is dropped.

**6. SHOULD-FIX: a partial history pull can be scored without anyone noticing.** socialscope
`pull_user_histories` (arctic.py ~496-507) writes the merged `<group>_{kind}.zip` at the end of *every* run, complete
or not. `prefilter.py:209-219` reads whatever zip exists and never checks `histories/STATUS.txt`. `score.py:106-107`
counts every listed account with no items as zeros, so a failed pull looks like an inactive account. Also, an
account that keeps returning BadRequest never gets `.done`, so `pull_histories.py:52-54` never reaches "DONE all
groups" and the chain stops after 12 tries. Fix: prefilter refuses unless STATUS says DONE, or takes a list of
accounts that failed for good and drops them from *both* the samples and the denominators, reported.

**7. SHOULD-FIX: the H1 origin rule doesn't match PREDICTIONS.** `lookup_log.py:125` takes the earliest `states`
entry from any platform, including `news` and `web`. PREDICTIONS H1 defines origin as "the first platform post (X,
Bluesky, Reddit)". PILOT.md 1 says "anywhere", news included. L0016 (N2 news) is already logged. Decide which one
binds and filter the code to match before running `origins`. Also, N3 is scored "on 3a", but the log only has
`N3_france` as a target, so 3a and 3b can't be told apart. Add a `claim` field. Reddit "origin from population data"
(PILOT 1) has no tool: the histories cover only 6,000 sampled accounts.

**8. SHOULD-FIX (cross-project integrity): the outcome window overlaps socialscope's sealed and locked windows.**
socialscope `scripts/kwstudy/waves/wave_constants.py:29-36` seals Oct 6-19 and locks Nov 3-9 and "Nov 17 onward
until scored". Addendum A2 already printed whole r/Hasan_Piker weekly totals for Oct 13-19, Nov 3-9, Nov 17-23 and
Nov 24-30. The history pull reads these periods for 6,000 accounts. This doesn't affect Patient Zero's own validity,
but it may count as a breach for socialscope. Log A2 in socialscope's LATEST, and keep pz counts away from socialscope
sessions until its windows are scored.

**9. NOTE: the sampling step reads outcome-period rows.** `draw_samples.py:132-139` globs *every*
`r_Hasan_Piker_comments_*` file, window weeks included, and filters by time only after reading (author and time, no
text). Restrict the glob to the lookback files.

**10. NOTE: the activity-index path is untested, and its hash isn't checked.** `--dry` returns before `activity()`
(`draw_samples.py:205-208`), so the chain will run this code for the first time unattended. Constants pin
`DECILE_SOURCE_SHA256SUMS`, but no tool checks it. Check also whether the acts rows include posts (constants say
"comments") and that the days are UTC, not ET (documented). Minor: `n in set(audience)` on line 209 rebuilds the set
for every item. `COMPARISON_SAMPLE` is unused.

**11. NOTE: smaller code/doc mismatches.**
- `score.py:127` `aud_items_28d` counts the whole Sep 14-Dec 9 window, not 28 days. That is what the salience check
  uses, and N5's `asmon` filter will match Asmongold all quarter. Use the 21-day event window.
- Placebos use their paired narrative's t0 (`score.py:10,118`). PREDICTIONS doesn't say this, so add it to the
  addendum. Several placebo events fall *before* that t0 (Grand Canyon, Voyager, Skopje).
- H4 uses t0 = first exposure (matches PREDICTIONS). PILOT 1 says the creator event drives wording; for N3 that is
  Oct 6, not Oct 4. Note it in the write-up.
- H4 counts phrase items only when they also pass the narrative prefilter ("diesel thieves" alone is missed). The
  share is among on-topic items. Say so.
- `spearman` breaks ties by order (`score.py:86-92`); zero pre-counts will tie. Use average ranks.
- `items.jsonl` holds `group`, `author` and `created_utc` (`prefilter.py:252`). The coding tool isn't built yet and
  must hide these to keep coding blind (PILOT 2). Raw usernames sit in pz_data; DESIGN-DRAFT:134 says "usernames
  hashed in every output". Fine if intermediates don't count as outputs, but say so.
- The bootstrap reuses one seed for every target (common random numbers): fine, just disclose.

**12. Design weaknesses to state in the write-up.** Five narratives, so H3 is descriptive only. E is a ratio of
totals, so heavy posters dominate it (the account-level bootstrap covers the interval, not the estimate). The
comparison pool is defined over 2 weeks and the audience over 8 (A1). The narratives were picked from a story list
partly built from Reddit. H1 timing uses "earliest found" from a rate-limited X burner. Comparison accounts who join
r/Hasan_Piker during the window are "reported" per constants:170, but no tool computes this yet.

## Checked and fine
- **Time zones:** socialscope `to_ts` is US Eastern (arctic.py:30-32). The pulls Sep 1-14 (end exclusive) cover
  Sep 1-13 ET exactly, and the histories Sep 14-Dec 10 (end exclusive) cover WINDOW inclusive. The fixed EDT offset in
  `draw_samples.et_range` is right for Jul 20-Sep 13. The lookup tool's DST switch (Nov 1 06:00 UTC) is right.
- **Window coverage:** every pre window (earliest Sep 14 20:16 UTC for N2), post window, and H4 14-day window
  (latest Dec 3) falls inside the pulled window.
- **Lookback coverage:** socialscope's weeks plus the two gap pulls cover Jul 20-Sep 13. Dedup is by id. The
  comparison exclusion drops anyone with *any* r/Hasan_Piker comment in the lookback (`a not in hp`).
- **Seeded draw:** deterministic (sorted inputs, a single `Random`). Outputs go through temp file + rename.
- **Scoring:** event windows are end-exclusive and correct. The bootstrap resamples accounts in both groups, with
  the percentiles at the 101st/1900th of 2000. The H2 conditions (E, CI above 1, MIN_POST_ITEMS, pre-trend), the H2/H3
  cutoffs, the placebo band and too-few handling, and the N6 exclusion all match PREDICTIONS and the constants.
  Comments are primary and posts are kept separate.
- **DONE detection:** the pulls' and histories' status strings can't be mistaken for each other ("DONE all groups"
  vs "DONE audience").
- **Repo leakage:** no usernames anywhere in tracked files. Outputs go to pz_data or the private repo.
  `.gitignore` covers `data/`.
