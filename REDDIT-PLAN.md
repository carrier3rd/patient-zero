# Reddit pulls: what exists, what's missing, options (owner decision)

Written 2026-12-12 ~3:30 PM EST, during the autonomous run. **Nothing here has been pulled or read**: only file
listings of `~/socialscope_data` were checked. No Reddit text or counts were opened.

## What constants v4 needs
1. **Audience:** every account with 3+ comments in r/Hasan_Piker, Jul 20-Sep 13 (`AUDIENCE_LOOKBACK`).
2. **Comparison pool:** accounts with 3+ comments in r/politics, r/news, r/worldnews or r/LivestreamFail in the same
   weeks, none in r/Hasan_Piker. Matched on deciles of *total Reddit comments* in the lookback.
3. **Outcome:** every post and comment by the 10,000 sampled accounts, anywhere on Reddit, Sep 14-Dec 9.

## What's on the PC already (socialscope's pulls, `~/socialscope_data/reddit_pulls`)
- r/Hasan_Piker and r/LivestreamFail weekly comment pulls for Jul 15-28, Aug 18-31, Sep 8-14, Sep 22-28.
  **Missing for the lookback: Jul 29-Aug 17 and Sep 1-7** (about 3.5 of the 8 weeks).
- r/politics, r/news, r/worldnews: **none**.
- Sitewide activity index (`sitewide/acts_2026-09_full`, from the monthly dumps): **September only** (also May, June).
  That would give "total Reddit comments" for deciles, but not for Jul 20-Aug 31.

## The problem
Item 1 needs ~4 more weeks of r/Hasan_Piker (small: an Arctic Shift pull of an hour or two). Item 2 needs eight weeks
of three of Reddit's biggest subreddits (r/politics alone is millions of comments: a multi-day pull), plus
sitewide totals for July and August, which we don't have. Item 3 is 10,000 user histories (socialscope's history
puller did 2,000 accounts in 12 h, so ~2.5 days).

## Options
- **A. Keep v4 as written.** Pull the missing r/Hasan_Piker weeks, the three big subs for 8 weeks, and the July and
  August dumps for sitewide totals (download size and disk to be priced first). Days of pulling; most faithful.
- **B. Shorten the lookback to Sep 1-13 for both groups** (the sitewide September index already covers it, giving
  audience, comparison pool and activity deciles in one local pass, no pulls). A smaller, more recent audience.
  Needs constants v5 and a dated PREDICTIONS addendum. Allowed because no outcome data has been read; it changes who
  is sampled, not any prediction.
- **C. Hybrid (recommended).** Audience as v4 (pull the ~4 missing r/Hasan_Piker weeks, small). Comparison pool and
  deciles from the September index (Sep 1-13), with the audience's deciles also taken from Sep 1-13 so the matching is
  like for like. Cuts samples to 3,000 + 3,000 to bring the history pull near one day. Constants v5 + addendum.

All three keep the outcome pull (item 3) as the long job. It runs on the PC with socialscope's history puller and
needs the owner's long-job harness (launch handshake, progress file, half-run protection), per the global rules.

## Not started, on purpose
Downloads and multi-day pulls need the owner's yes (global rules), and the choice above changes study constants.
The autonomous run on 2026-12-12 did only the X origin lookups and the Bluesky check.
