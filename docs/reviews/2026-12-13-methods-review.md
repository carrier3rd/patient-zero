# Patient Zero: methods review (fresh clone at 0011615, 2026-12-13)

Scope: DESIGN-DRAFT, PILOT, PREDICTIONS (+A1, A2), LOOKUPS (C1-C3), LATEST (N1), REDDIT-PLAN, CODING, constants v5,
and score.py, draw_samples.py and prefilter.py for the mechanics only. No data was opened. The outcome histories are
being pulled but nothing has been prefiltered or scored yet, so every "fix-before-data" item below can still go in as
a dated addendum A3 plus constants v6.

Tags: **[FIX]** fix before data · **[LIM]** report as a limitation · **[AMB]** ambiguity in the scoring as written.
Items are ranked by how badly they could mislead.

## A. Threats to validity

**1. For breaking stories, E measures how much more the audience cares about the topic, not what Hasan did. [FIX + LIM]**
(PREDICTIONS 1; constants `PRE_DAYS`/`POST_DAYS`; score.py `ratio`). N1, N2 and N6 broke 0-1 day before t0, and N4's
detonation itself falls on day 3 of the post window. The 14-day pre-window therefore holds almost no items, and E
reduces to roughly (1 + audience post/day) / (1 + comparison post/day): a gap in levels after the news. A left-wing
subreddit's commenters will discuss an Israel, UK-policing or French-riot story more than r/news commenters whether or
not Hasan speaks. The bias is upward, toward H2 being supported, and the 1.5 bar is easy to clear.
*Fix:* pre-register a secondary estimand that uses the hours between news onset and t0. Onset = the earliest logged
news or origin time (from the H1 lookups, recorded before any Reddit read). Compare the audience's share of on-topic
items, a/(a+c), in [onset, t0) against [t0, t0+48 h) and [t0, t0+7 d), and add an hourly plot. Where onset-to-t0 is
under 6 h, report the narrative as "not identifiable" for the effect. Keep v1 E as committed, but the write-up must
say that E ≥ 1.5 alone cannot separate his effect from his audience's interest.

**2. Add-one is applied to per-day rates, not counts, and it shrinks the two groups by different amounts. [FIX + AMB]**
(score.py `ratio`, `boot`, `pretrend`; constants comment "add-one on both counts"). The code adds 1 item/day, which
is the same as adding 14 pre and 7 post items. The group with fewer items (almost always the comparison group, for
these topics) is pulled much harder toward R = 1. Worked case: both groups roughly triple. Audience: 280 pre, 420 post
gives R = 61/21 = 2.90. Comparison: 7 pre, 11 post gives R = 2.57/1.5 = 1.71. So **E = 1.69 and "supported"**, even
though the comparison group rose slightly more. The bias is upward, and it is largest exactly where counts are low.
*Fix:* compute E on counts, since the period lengths cancel. Use a Poisson or negative-binomial model with a
group×period interaction and an offset equal to each group's **total** comments in that window (this also absorbs
activity drift and attrition), or apply a Haldane 0.5 to zero cells only. Require a minimum count in the comparison
group too (e.g. ≥10 items across pre and post); without one, E collapses to the audience's own pre/post ratio when
the comparison has 0/0. Report the unsmoothed counts next to every E. Also fix the docstring/code mismatch.

**3. Clip threads in r/Hasan_Piker are a mechanical, audience-only channel. [FIX]** Once he covers a story, his
subreddit posts the clip and the audience comments on his segment. The comparison group has, by construction, no
r/Hasan_Piker history. That inflates E and measures "discussing Hasan's segment", not the narrative spreading.
*Fix:* pre-register E **excluding r/Hasan_Piker items** for both groups as a co-primary or the stated "spread"
measure, and report the share of post-window audience items that fall inside r/Hasan_Piker.

**4. The pre-trend rule is mostly vacuous. [FIX]** (constants `PRETREND_MAX`; score.py `pretrend`). It looks at the
audience only (not the audience/comparison difference), it uses the same +1/day smoothing, and when a story did not
exist in the pre-window it returns about 1 automatically. For example, 0 items rising to 6 in the second week gives
1.86 and flags, but 0 to 3 gives 1.43 and passes. So it cannot detect the main confounder (item 1).
*Fix:* (a) compute the pre-trend on the ratio of audience to comparison; (b) apply it on counts; (c) if the pre-window
has fewer than about 10 items in total, label it "untestable" rather than "passed", and say so in H2's verdict;
(d) add the [onset, t0) check from item 1, which is the pre-trend that matters for breaking news.

**5. The comparison group's construction and matching. [FIX + LIM]** (A1; draw_samples.py lines 14-17 and 154-160).
- Deciles are cut on the audience's Sep 1-13 activity, but every comparison account needs ≥3 comments in four large
  subreddits. So stratum 0 (audience accounts absent from the index) and any decile whose cut is below 3 **cannot be
  matched**. The audience keeps those accounts, while the comparison group is smaller and more active. *Fix:* run the
  primary analysis on matched pairs only (drop unmatched audience accounts) and report shortfalls per stratum. Or
  match on activity outside the four subreddits.
- 2-week versus 8-week lookback: the comparison group is selected for being active right before the window and the
  audience is not. The two groups' activity drifts differently into October and November. The total-activity offset
  in item 2 absorbs most of this. Also report each group's total comments per week.
- Contamination: r/LivestreamFail regulars see Hasan clips, and people who watch Hasan without commenting in his
  subreddit sit in every pool. This biases E toward 1. *Fix:* record each comparison account's qualifying subreddit(s)
  now. Report E by stratum (politics/news/worldnews vs LSF). Add a sensitivity analysis that drops comparison accounts
  with any r/Hasan_Piker comment in [t0−14 d, t0). That cutoff is pre-treatment, so the analysis is allowed.
- Political lean differs between the groups (homophily and differential response to common shocks): this can't be
  fixed. [LIM]

**6. H1 measures news speed and search access as much as leading. [FIX + AMB]** (PREDICTIONS H1; LOOKUPS C1; LATEST
N1). N1: the incident broke about 06:30 UTC and t0 was 19:17, so "follows" needed the framing to appear within about
1 h of the news. Separately, X search is blocked for N2-N6. Under LOOKUPS's origin record, "nothing earlier found" =
`leads_or_ties`, so a failed search scores as "he leads". That biases toward leads.
*Fix:* add the verdict `undetermined` for any narrative whose decisive X query could not run; it should not count
toward either H1 cutoff. Report the gap in hours, the gap as a fraction of the onset-to-t0 interval, and the plain
indicator "any `states` post before t0". Because N1's result has been seen, keep the 12 h rule as primary and label
the new metrics "added after N1". Do not use them to rescore N1.

**7. The prefilter recall check cannot be scored as built. [FIX]** (constants `RECALL_SAMPLE_PER_PLATFORM` = 400;
prefilter.py docstring; PREDICTIONS 3 "recall ... for a narrative"). The sample is 400 random non-passing items across
**all** targets. At realistic base rates it will contain about 0 true positives per narrative, so recall comes out
0/0, and `RECALL_MIN` can never fail. The larger miss is replies inside on-topic threads that never name the story
("this is insane").
*Fix:* sample recall per narrative and group from **comments in threads whose submission passes the prefilter** (for
example 100 per narrative). Report thread-level volume (comments in on-topic threads) as a secondary outcome. Check
whether recall differs between groups.

**8. The narrative selection leans toward the result. [LIM]** (PREDICTIONS 0; PILOT 3). The stories come from a list
partly built from top Reddit titles (probably including r/Hasan_Piker), and were picked for long airtime (57-214 min).
Both select on high audience volume and on stories his chat pushed him toward, which pulls H2 upward and blurs H1.
*Mitigation, data-light:* state for each narrative whether it entered the list through a stream label or a Reddit
title. Present the results as "stories he covered at length", not "narratives he takes up".

**9. Inference, small n and multiple comparisons. [LIM + FIX]** The account bootstrap treats the story as fixed. It
ignores thread clustering (one viral thread) and the story-level variance, which is what matters for "does he
amplify". With n = 5, "3 of 5" is a description, not a test, and H3's Spearman is noise (under the null, N4 ranks
first with probability 1/5). *Fix:* add a second E on **distinct accounts mentioning** (not items), and a thread-level
bootstrap as a sensitivity analysis. Declare comments, 7-day E as the only confirmatory number; days 0-14, posts,
adoption and stance splits are exploratory. Add one sentence on power: the smallest E the CI could detect at the
observed counts.

**10. H4 has no control, and its base-rate check is vacuous. [FIX]** (PREDICTIONS H4; score.py H4 block).
`pre_share is None` passes, and for N2 the pre-window has about 0 items. Phrases are matched only inside
prefilter-passing items, so "diesel thieves" without "Fairford" or "RAF" is invisible, and "Four Lions" (a film)
never gets a real base rate. "Diesel/fuel" also seems to have been in the news coverage (LOOKUPS N2 query), so it may
not be his phrase. *Fix:* (a) measure each phrase across **all** sampled comments, unfiltered, pre and post; (b)
require the audience's post share to beat the comparison group's post share (if r/news users say it too, it came from
the news); (c) treat an empty pre-window as "base rate unknown", not as a pass.

**11. Coder blindness and reliability. [FIX + LIM]** (CODING.md). The item text itself often gives away the group
("Hasan said", "chat"). Coding happens without thread context, so stance is guessed for short replies. A second pass
by the same model in a fresh call shares that model's biases, so kappa will look better than it is. *Fix:* make the
owner's 50-item hand check mandatory as the gold standard; report kappa by group; freeze any rule clarification
before score.py runs, made without seeing group or date. Because H2 counts any on-topic code, stance errors matter
less than errors in the topic/not call. Check that call separately.

**12. Smaller points. [LIM]** Report deleted-account and comment attrition by group; pin the bot list's version;
the "audience" is subreddit commenters (critics included), not viewers.

## B. Not scorable as written, or ambiguous

13. **N3 timing [AMB].** t0 = Oct 4, but the immigrant claim (3a) first reaches his stream on Oct 6 (PILOT 1). If the
    claim first circulates Oct 5, H1 says "leads or ties" even though he played someone else's clip. And the event
    study's post window starts before he says anything about the claim. Decide: score 3a against the Oct 6 creator
    event, or drop N3 from H1.
14. **Is a news article an origin? [AMB]** PREDICTIONS H1 says "first platform post (X, Bluesky, Reddit)". PILOT 1
    and LOOKUPS allow news reports. Pick one.
15. **How hedged can a `states` post be?** Hasan's own N1 line ("Israeli 9/11, question mark") would be hedged.
    Write one sentence on hedged or interrogative posts.
16. **Recall exclusion denominator [AMB].** A narrative "isn't counted in the H2 x of 5": does the denominator become
    4, or does that narrative count as not supported (as score.py would treat it)? The same question applies to
    `COVERAGE_GAP` drops.
17. **"Too few to call" counts as a placebo null pass [AMB].** The placebo null of 10/12 can be met purely by
    scarcity, and the salience prediction says it will be. Report how many placebos could actually be called, and
    state that the null is uninformative if fewer than about 6 are.
18. **H4 denominator.** The text says "audience items"; the code uses coded comments only. 3b is not coded, yet N3's
    phrases are 3b phrases: confirm the denominator is all N3 on-topic comments.
19. **H3.** "Mixed" (N4 ranked 2nd or 3rd) is defined only in the code, and the Spearman ignores ties (several pre
    counts will be 0). Specify average ranks.
20. Minor: "t0 week" for coverage gaps (Mon-Sun or [t0−14 d, t0+7 d)?); whether N6's two placebos stay in the 12;
    "interval above 1" = lower 5% percentile > 1 (score.py), written down.

## C. What a reader will want in the write-up

21. Hourly (±72 h) and daily (±14 d) counts per narrative for both groups, raw. Unsmoothed E and the model-based E
    next to the committed E.
22. A sample flow table: pool sizes, matched and unmatched by stratum, pull failures and deleted accounts per group,
    each group's total weekly comments.
23. Venue split (inside vs outside r/Hasan_Piker), and distinct accounts vs items.
24. For H1: the onset, origin and t0 timeline per narrative, what each search could and could not see, and
    `undetermined` where X was blocked.
25. A predictions-vs-results table line by line, with misses (N1 already) and every deviation and addendum, dated.
26. A plain paragraph on what E ≥ 1.5 can and cannot mean (item 1), and on the selection of stories (item 8).
