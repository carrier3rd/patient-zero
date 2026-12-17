# Patient Zero: latest

**Shape.** New standalone study (2026-12-11), separate from socialscope (owner: "this cant be part of the socialscope
project, thats like its own study altogether"). How political narratives spread person to person (contagion), where
their markers come from (lineage), and how accounts drift between movements (trajectories). Reuses socialscope's code
and the Hasan/Destiny archives' transcripts as data; changes neither. Repos: public `carrier3rd/patient-zero` (this folder), private `carrier3rd/patient-zero-private` (sibling folder).

## Changes
(Note 2026-12-11 10:07 PM: the first six entries were timed by the Hasan-archive session and run late; the folder
files date from ~9:40 PM, so all six happened before then. Entries from here on use the machine clock.)
- 2026-12-11 ~9:35 PM EST: folder created with `DESIGN-DRAFT.md` (draft design, pilot scope, rules, open decisions).
  Written from the Hasan-archive session after a discussion of Renée DiResta's work. No data read, nothing frozen.

- 2026-12-11 ~10:00 PM EST: owner: v1 had no question. Draft rewritten (v2) around one question: does Hasan lead or
  follow the narratives he takes up on stream (timing, effect, wording, platforms)? Cross-platform: stream, Reddit,
  Bluesky, X (X access open, lawful routes only). Kept to humans (Bot Bouncer arm parked). Misinformation-vs-truth as
  the follow-up; gateway-to-campism on the back burner.

- 2026-12-11 ~10:10 PM EST: owner decision: X is small in scope, manual logged lookups for timing only, in the
  owner's browser with Claude's browser extension (owner plans Firefox). No bulk collection.

- 2026-12-11 ~10:30 PM EST: owner: "pick the pilot narratives from hasan's recent streams". Proposed 5 + 1 reserve
  (FlyDubai "Israeli 9/11", RAF Fairford plot, French riots/immigration, Iowa lead azide, GTA VI actress vs
  Asmongold; reserve IRGC letter), window Sep 14 - Dec 9 2026, from the hub's stories/timelines only (Reddit counts
  in stories.json deliberately not read). Placebo procedure and pre-freeze checks in DESIGN-DRAFT.md section 6.
  Copies of the two hub files used: scratchpad only (re-pull from hub `features\` when needed).

- 2026-12-11 ~10:40 PM EST: Windows Terminal profile "Claude · patient-zero" (starts `claude` in this folder;
  settings backup `...\LocalState\settings.json.bak-2026-12-11`); `CLAUDE.md` added (start-here + rules).

- 2026-12-11 ~10:50 PM EST: named **Patient Zero** (owner); folder renamed from `narrative-contagion` to
  `patient-zero`, terminal profile and project map updated. The name doesn't assume a single origin: finding that a
  narrative has none is a valid result.

- 2026-12-11 ~9:45 PM EST (this project's own session, from a brief sent by the Hasan-archive session): pre-freeze
  creator-event check done on all 244 hub transcripts (read-only; script `tools/pz_search.py`, run on the server from
  the user folder, output in the private repo: `patient-zero-private/data/pz_hits.json`). Results, draft coding rules and the
  placebo procedure in new `PILOT.md`. Findings: #1, #2, #3, #6 dates hold; **#4 Iowa first exposure is Nov 17**
  (passing mention), not Nov 20; **#5 is contaminated**: his Asmongold/GTA VI coverage starts Nov 19 and runs almost
  daily, so the Nov 25 voice-actress event isn't clean (recommend redefining as a family from Nov 19, or swapping in
  the reserve). No transcripts for Sep 13, 19, 25, Oct 2, 18, 22, Dec 6 (off days or missing: to check). Machines
  touched: server (two files in the user folder: `pz_search.py`, `pz_hits.json`; hub untouched). No platform data read.
- 2026-12-11 ~9:45 PM EST: owner created GitHub repos `carrier3rd/patient-zero` (public) and
  `carrier3rd/patient-zero-private` (private).
- 2026-12-11 ~9:50 PM EST: repos wired up (owner: "yes and permission to whatever repos"). This folder = public repo
  (design, PILOT.md, predictions, constants, code, results; `.gitignore` keeps any `data/` out). Sibling folder
  `C:\Users\carri\projects\patient-zero-private` = private repo (hit files with transcript snippets, later the X
  lookup log and anything about audiences). This LATEST.md is the log for both. Commits as Claude, like the other
  projects.

- 2026-12-11 ~10:00 PM EST: owner decisions: day 0 = first exposure on his stream; add an **origin** marker (first
  appearance anywhere, when it isn't him), filled only after predictions are committed; #5 redefined as "Asmongold's
  GTA VI complaints" from Nov 19. Missing transcript days checked: Sep 13, 19, 25, Oct 2, 18, Dec 6 were no-stream days
  (YouTube VOD channel placeholders, Twitch inventory); **Oct 22 was a real stream** (Twitch VOD deleted, YouTube copy
  `2bQMfsw_VJ4`). Its YouTube auto-captions (already on the PC) show no pilot mentions, so all dates stand. Read-only:
  one yt-dlp title listing of the VOD channel, the hub's inventory copied to scratchpad. PILOT.md updated.

- 2026-12-11 ~10:03 PM EST: Oct 22 backfill queued by the Hasan-archive session (one-off `OLDER_EXTRA`, PC GPU, no
  paid spend; logged in its vod-archive CHANGELOG). Was due after the 12:00 AM run; owner asked at 10:05 PM to run it now instead, request sent to the Hasan session. Lands as `data\transcripts\2bQMfsw_VJ4.json`;
  check `vod-archive\older\handoff.json` status "in_hub". Placebo procedure revised (PILOT.md 3): both archives' story
  lists are partly built from top Reddit titles, so placebos come from Wikipedia Current Events + Destiny's own episode
  titles, never a story list; the pilot narratives' selection carries that caveat (disclosed). No Destiny story list exists.

- 2026-12-11 10:10 PM EST: Oct 22 backfill started by the Hasan-archive session at 10:06 PM (`runner.py run --only older`,
  checked running). It queues behind tonight's after-stream job, which holds the GPU lock (~40 min). Expected "in_hub"
  ~11:30 PM-midnight. Log: `vod-archive\logs\older-transcribe.log`. A watcher in this session runs the pilot search on
  it when it lands. If the session has closed by then, run it by hand.

- 2026-12-11 10:50 PM EST: constants module and placebos (owner: "set up the constants module and pick the placebos").
  `patient_zero/constants.py` (v3, development, not frozen) + `constants_lock.py` (sha256 pin, checked at run start, the
  socialscope pattern). `tools/pick_placebos.py` (pools from a Wikipedia Current Events snapshot, seeded order),
  `tools/screen.py` (Hasan screen, run on the server over 94 transcripts Sep 1-Dec 10 + Oct 22 captions),
  `placebo/screen_keywords.json` (hand-written before the screen). 12 placebos picked, table in PILOT.md 3. Destiny's
  feed dropped as a source (no datable stories). Private repo: wiki snapshot, pools, screen hits. Machines: server user
  folder gained pz_screen.py, pz_screen_kw.json, pz_screen_hits.json (hub untouched). Raised: placebo salience problem
  (proposal: comparison group as primary control), #5 placebos aren't drama, portal showed pilot stories' news dates.
- 2026-12-11 11:50 PM EST: Oct 22 backfill FAILED. YouTube refused the download of `2bQMfsw_VJ4` at 10:41 PM and on
  retry ("Sign in to confirm you're not a bot"; `vod-archive\logs\older-dl.log`). The older queue finished without it
  (181 of 182). Stopped this session's watcher. Oct 22 is covered only by YouTube auto-captions (both searches ran on them).

- 2026-12-12 morning: owner decisions: accept the Oct 22 captions screen; **comparison group = primary control,
  placebos secondary** (PILOT.md 3, DESIGN-DRAFT 4 step 3). Then found the Oct 22 transcript had landed after all: the
  midnight run downloaded it at 12:05 AM and handed it off at 12:37 AM (`vod-archive\older\transcripts\yt_2bQMfsw_VJ4.json`).
  Both searches rerun on it locally (copy in scratchpad, run with `python -I`): narratives 1-5 no hits, IRGC 6 hits all
  after day 0, **no placebo hit**; all dates and picks stand, no new constants version. Hit files:
  `patient-zero-private/data/pz_hits_oct22.json`, `screen_oct22.json`. Side note: the owner signed into YouTube in
  Firefox for a cookie retry; `yt-dlp --cookies-from-browser firefox` worked (metadata only), but no download was needed.

- 2026-12-12 (owner: "go ahead constants v4 and then the predictions file"): **constants v4** (sha256 `1f56cd4a...`,
  pinned): control roles; narrative and placebo prefilters as code (AND-groups of regexes); placebo coding = one code
  ABOUT/NOT; Reddit audience (3+ comments in r/Hasan_Piker Jul 20-Sep 13, seeded 5,000) and comparison group
  (r/politics, r/news, r/worldnews, r/LivestreamFail, no r/Hasan_Piker, activity-decile matched, 5,000); event study
  (t0 = first exposure, 14 d before / 7 d after, add-one rates, E = audience ratio / comparison ratio, bootstrap 90%);
  H4 phrases; all prediction thresholds and scoring cutoffs. **`PREDICTIONS.md` v1** written: H1 follows 4+ of 5
  (N4 predicted leads/ties), H2 E >= 1.5 for 3+ of 5 (N5 predicted no), H3 N4 largest, H4 N2 yes / N3 no, placebos
  null 10+ of 12; disclosure of what was seen; early-stop rules; order of work. CLAUDE.md start-here updated.
  Design calls made by Claude in v4, open to owner change *before* platform data is read: the 3-comment audience floor,
  the comparison subreddits, sample sizes of 5,000, 7-day post window, the 1.5 effect bar, every confidence figure.

- 2026-12-12 ~1:05 AM EST: **lookup log format** fixed before any lookup (owner: "start the lookup log format now"):
  `LOOKUPS.md` (rules: human scale in the owner's Firefox, log empty searches too, ordinary accounts never named,
  paraphrase only, times as shown + UTC + Eastern, stance codes, search limits written down; field table; origin
  record) and `tools/lookup_log.py` (`add` stamps id/time and refuses rule breaks, `check`, `origins` builds
  origins.json with gap and H1 verdict; checks the constants pin). Tested in scratchpad only (refused a named
  ordinary account; gap and verdict right); the real log is empty. Private repo: `lookups/` with `shots/`.
- 2026-12-12 ~1:20 AM EST: `patient-zero-private/lookups/t0.json` written: first exposure per narrative in UTC =
  Twitch VOD start (`timestamp` in the hub's `data/audio/<vid>.info.json` on the PC; the `videos` table has dates only)
  + the offset in constants. N1 Sep 30 19:17, N2 Sep 28 20:16, N3 Oct 4 18:11, N4 Nov 17 23:38, N5 Nov 19 19:53,
  N6 Sep 30 01:13 (UTC). Assumes the VOD has no gaps before the offset.

- 2026-12-12 afternoon (owner at work, "run through everything autonomously ... till about 12"): **X origin lookups
  started** in the owner's Firefox (burner (a research burner account); Claude drove it after the stale browser-server processes
  25532 and 6560 were stopped with the owner's go, so `read_only: false` took effect). **N1 done:** earliest X post
  stating the terror claim 08:32 UTC Sep 30 (ordinary account, 10k-100k followers), 10.8 h before t0 ->
  `leads_or_ties` (a miss for the 85% "follows" prediction). Robust: the incident itself only broke ~06:30 UTC.
  Coding clarifications C1-C3 in LOOKUPS.md (C1 decided by Claude under the delegation: bare first reports =
  mentions_only). X then refused searches ("Something went wrong") from ~3:05 PM: rate limit on the new account.
  **Bluesky check:** Hasan has no Bluesky account of his own (`hasandpiker.bsky.social` has 0 posts); an automated
  mirror of his X exists (`hasanabirepeater`, ~51k followers). Per constants, Bluesky = Q1a timing only, no event
  study. Mirror feed (200 posts, `patient-zero-private/data/bluesky/`) shows no pilot-story post before any t0
  (L0010-L0015). **REDDIT-PLAN.md:** the v4 audience/comparison definitions need data we don't have locally
  (3.5 missing r/Hasan_Piker weeks, no r/politics/news/worldnews, sitewide index only for September); options A/B/C,
  C recommended; nothing pulled (downloads need the owner's yes).

- 2026-12-12 ~4:25 PM and ~6:30 PM EST: X search retried, still restricted for the burner (first an error, at 6:30 an
  empty result for a query that returned posts at 2:45 PM). X work stopped for the day so the account isn't flagged
  further. N2 news side logged (L0016: arrests Sep 27, bail and no-explosives reports Sep 28, hour unknown). Query plan
  for N2-N6 committed in LOOKUPS.md before running.

- 2026-12-13 ~12:10 PM-12:35 PM EST (owner: "option c", "agentically do whatever you have to do"): **Reddit option C
  implemented and running unattended.** Found that C needed one fix: the sitewide index holds salted hashes only, so
  comparison usernames must come from Arctic Shift pulls (Sep 1-13, authors only); the index gives activity deciles.
  **Constants v5** (sha256 `34466565...`): samples 3,000 + 3,000, comparison lookback Sep 1-13, deciles from the
  September index, seed 20261213 (v5 lines appended; v4 lines kept). **PREDICTIONS addendum A1** (who is sampled; no
  prediction changed) and **A2** (a diagnostic printed whole-subreddit weekly r/Hasan_Piker comment totals for window
  weeks: disclosed). New tools: `pull_reddit_c.py` (6 author-only comment pulls: r/Hasan_Piker Jul 29-Aug 17 and
  Sep 1-13; r/LivestreamFail, news, worldnews, politics Sep 1-13), `draw_samples.py` (audience/pool/deciles/seeded 1:1
  draw; salt from the server in memory only; dry run OK: 2,661 audience accounts from the weeks on hand before the
  gap pulls), `pull_histories.py` (outcome: every post and comment of the 6,000 accounts in the window),
  `chain_option_c.py` (runs pulls -> samples -> histories with retries and back-off; single instance).
  **Running:** pull pid 22328, chain pid 25932 (started 12:14 / 12:17). Data outside the repos in
  `C:\Users\carri\pz_data` (usernames). Status: `pz_data\CHAIN_STATUS.txt`, `pz_data\reddit\STATUS.txt`,
  `pz_data\histories\STATUS.txt`; progress bars in each folder's stderr.log. If the PC restarts: rerun
  `python -I tools\chain_option_c.py` from this folder (everything resumes). Expected: pulls a few hours (r/politics is
  the big one), samples minutes, histories ~1-2 days at socialscope's past rate. Not yet built: coding of outcome
  items (model/effort is an owner decision, DESIGN-DRAFT 9), the event-study scorer.

- 2026-12-13 ~12:20-12:40 PM EST: built and tested the rest of the pipeline on synthetic data only:
  `prefilter.py` (items to code + 400-item recall sample, two-pass reservoir), `score.py` (event study E with
  add-one rates, account-level bootstrap 90%, pre-trend flag, H2/H3/H4 and placebo verdicts straight from the
  constants), `tests/test_pipeline.py` (planted 4x jump recovered as E = 3.25, flat narratives 1.0, planted placebo
  above band: passes), `code_items.py` (blind `claude -p` coder; 6/6 invented items right with Sonnet). `CODING.md`
  = coding proposal (owner decision: model, plan usage, optional hand-check). Independent fresh-clone review of the
  repo started (background agent; report to the session scratchpad, findings to be verified before any fix).
  X search for the burner still returns nothing (checked once, ~12:15 PM).

- 2026-12-13 ~12:45 PM EST: `docs/LITERATURE.md` (background agent, Opus; 19 sources, mostly read at abstract level:
  check numbers before quoting). Closest prior work: Barbera et al. 2019 APSR "Who Leads? Who Follows?"; Reddit DiD
  template: Russo et al. 2023 ICWSM; influence vs homophily: Aral et al. 2009, Shalizi & Thomas 2011; phrase tracking:
  Leskovec et al. 2009. Design notes from it: staggered t0s -> score each narrative as its own stacked event study
  (score.py already does per narrative); report lead/follow per narrative; origins = "earliest observed". No published
  lead/follow study of a single political streamer was found.

- 2026-12-13 ~12:45-1:00 PM EST: **two independent reviews** (background Opus agents, fresh clones, no data):
  `docs/reviews/2026-12-13-code-review.md`, `docs/reviews/2026-12-13-methods-review.md`; verified and sorted in
  **`REVIEW-FINDINGS.md`**. Fixed (code only): chain retries (chain restarted, pid 12020; pull pid 22328 untouched),
  matched pairs only, prefilter refuses partial pulls, H1 origin = platform posts only. **History pull ON HOLD**
  (`pz_data\HOLD_HISTORIES.txt`): socialscope's locked windows (Oct 6-19 sealed, Nov 3-9, Nov 17 on) overlap every
  narrative's window. The chain will still finish the pulls and draw the samples, then stop. Waiting for the owner:
  scoring fixes A-G (smoothing bias verified: a 0.95 true ratio scores E = 1.69), and the socialscope lock decision.
  Addendum A2's printed weekly totals touched those locked weeks: socialscope's own log should record it.

- 2026-12-13 ~1:05-1:20 PM EST: owner "go for it for both". (1) socialscope locks: option (a); note written to
  socialscope-private LATEST.md (decision + A2 exposure + what Patient Zero read from socialscope_data);
  `HOLD_HISTORIES.txt` removed, so the chain continues to the history pull after sampling. (2) **Constants v6**
  (sha256 `55ea9e19...`) + **PREDICTIONS addendum A3**: review fixes A-G. `score.py` rewritten (E on counts +0.5,
  unsmoothed E, ratio pre-trend with "untestable", spread measure excluding r/Hasan_Piker, optional onset secondary,
  placebo/H4 untestable rules, tie-aware Spearman); `prefilter.py` per-target recall samples (thread-based);
  `lookup_log.py` H1 "undetermined" (N2-N6 now undetermined until X lookups run). Synthetic test passes (planted 4x ->
  E 3.93, unsmoothed 4.0; flat 1.0).

- 2026-12-13 ~1:25 PM EST: owner "yes" to CODING.md (Opus via `claude -p` on the plan) and "wait for them to come
  back" for X (N2-N6 lookups wait until the burner's search works; first step next session: one test search).
  Chain extended (prefilter -> code items -> code recall samples -> 200-item agreement pass, then stop for a Claude
  session to verify and score) and restarted: chain pid 13596; pull pid 22328 still on job 1.

- 2026-12-13 ~1:35 PM EST (owner: "only at 83 right now, go wild"): six background agents launched, real work only;
  every finding to be verified before it changes anything: (1) second fresh-clone review of the v6 rewrite ->
  scratchpad `pz_review2/REVIEW2.md`; (2) citation check of docs/LITERATURE.md -> `LITERATURE_verified.md`;
  (3) news-onset timeline for the six stories (web, no platforms) -> `NEWS_ONSET.md` + `news_onset.json` (feeds
  constants v6 C; to be logged with lookup_log); (4) transcript "path to stream" (what he was reading, his phrases,
  timestamp check) -> private `data/path_to_stream.md`; (5) unit tests in a git worktree, branch `tests-2026-12-13`
  (not merged); (6) coder validation on ~276 INVENTED items, Opus x2 + Sonnet via `claude -p` -> scratchpad
  `coder_validation/REPORT.md` (rule ambiguities, kappa threshold proposal for constants v7). Scratchpad files are
  temporary: copy what is kept into the repos.

- 2026-12-13 ~1:45-2:00 PM EST: three of the six agents back; each finding checked before acting.
  **Review 2** (`docs/reviews/2026-12-13-code-review-2.md`): the coder ran as a full Claude Code agent (tools, owner's
  CLAUDE.md, ~46k tokens per call) on untrusted text. **Fixed:** `code_items.py` rewritten: empty cwd, `--tools ""`,
  `--strict-mcp-config`, own system prompt, `CLAUDE_CODE_DISABLE_CLAUDE_MDS=1` (probe: no tools, no owner
  instructions, ~800 tokens overhead); seeded shuffle before batching; indexed codes; 6,000-char items; batch split
  on failure, "uncoded" as a last resort; constants pin check; `--check` mode; resolved model id recorded. 6/6 on the
  invented items. Still to do from review 2: chain DONE tests tied to input, prefilter atomic outputs / missing zip,
  score.py rule fixes (H3 ranking, H4 overall, H1 undetermined precedence) -> constants v7 + addendum A4.
  **Citations** (`docs/LITERATURE.md` replaced by the verified version: 7 full text, 9 abstract, 3 partly; one wrong
  first author, one missing year, two misattributed numbers corrected).
  **Transcript read** (private `data/path_to_stream.md`, public `docs/path-to-stream-summary.md`), verified by Claude
  in the transcripts: **first exposure is earlier than the constants for N2 (0:21:41 = 1301 s, title rundown "UK terror
  plot foiled", not 8093), N5 (1770 s, not 2696) and N6 (4438 s, not 24380: 5.5 h earlier)**; N5's voice-actress
  dispute is on stream Nov 23-24, before the Nov 25 "creator event"; **H4 phrase "French tradition" is never said by
  him** (0 uses Sep 1-Dec 10; "have you seen France" once; "most French thing" 9 times but it echoes a post he read);
  N2's phrases hold (diesel thieves x6, Four Lions x2). The Dec 11 pilot check missed these (keyword search needed
  the story's proper names). All to be corrected in constants v7 + addendum A4 (transcript facts; no outcome data
  read) and `lookups/t0.json`; N1's H1 gap is unaffected (N1's t0 holds).
  Still running: news onset, unit tests (worktree), coder validation (told to rerun on the new coder).

- 2026-12-13 ~2:00-2:50 PM EST: **coder validation** (276 invented items, `tests/coder_validation/`): found the placebo
  rule gave only the Wikipedia link title (single-item accuracy 3/8 on one placebo); fixed with one-line event
  descriptions + six rule clarifications (prompt `2026-12-13c`); re-run: on-topic/not 180/180, placebos 96/96 and
  24/24 single. **News timeline** (`docs/NEWS_ONSET.md`, private `lookups/news_onset.json`, logged L0017-L0022 as
  context; news is not an H1 origin). **Constants v7** (sha256 `60c7aeee...`) + **addendum A4**: corrected t0 for
  N2/N5/N6 (verified), N3 H4 phrase, review-2 rule fixes, agreement thresholds; `T0_UTC` now lives in constants
  (score.py and lookup_log.py read it; `lookups/t0.json` rewritten). Code: score.py (H3 callable ranking, H4 rules,
  comparison post 0), lookup_log.py (H1 precedence, `blocked` field), chain (done = `code_items.py --check`, stratified
  agreement sample, prefilter completion mark), prefilter (missing zip fails, all zip members). Chain restarted, pid
  22616; pull pid 22328 at job 1, ~68%. Unit-test agent still running (worktree branch `tests-2026-12-13`).

- 2026-12-13 ~3:00-3:40 PM EST: **unit tests** (background agent, worktree branch `tests-2026-12-13`, merged into
  main): 265 tests; found 8 code bugs + too-narrow/too-broad prefilters (`tests/FINDINGS.md`). All fixed: score.py
  (sampled accounts only everywhere, duplicates once, case-insensitive spread), prefilter (no None thread), lookup_log
  (unrounded 12 h test, ordinary never named, null time). **Constants v8** (prefilters rewritten: hyphen variants,
  word boundaries, a few on-topic terms) + **addendum A5**. Tests updated to the v7/v8 decisions; **265/265 pass**,
  pipeline test passes. Still open from the tests: overall H1, salience, recall and coverage verdicts are applied by
  hand (no tool yet); pull date edges checked: socialscope's puller uses US Eastern days, as draw_samples does. Test worktree removed.

- 2026-12-13 ~4:30-5:15 PM EST: **tools/results.py** (the rules no tool applied, test finding G1): `gates` (coverage
  gap and prefilter recall per narrative -> gates.json + exclude.json, run BEFORE score.py, whose `--exclude` takes
  exclude.json) and `verdicts` (overall H1 from origins.json with a "provisional" flag while narratives are
  undetermined, H2 with placebo withdrawal applied, salience; refuses scores from another constants version or with
  exclusions that disagree with gates). **Constants v9** (what coverage/recall/H1/salience are computed on, no
  threshold changes) + **addendum A6**. tests/test_results.py; **283/283 pass**, pipeline test passes. LOOKUPS.md query
  epochs updated to v7 t0 (N2, N5, N6) and the `"blocked": true` logging rule. X test search ("weather", Latest, 5:10
  PM) still empty: burner search still blocked; not a study lookup, not logged. Pipeline: chain pid 22616 restarted
  pulls itself after Arctic Shift stalls (pull pid 28344, job 3/6 r/LivestreamFail at 2:41 PM).
  **Scoring order once the chain stops:** check agreement pass -> `results.py gates` -> `score.py --exclude` ->
  `lookup_log.py origins` -> `results.py verdicts`.

- 2026-12-13 4:35 PM EST (status check, machine clock; the entry above is stamped later than it ran): the chain was
  restarted at 4:14 PM as pid 16592 (pull pid 15256), replacing 22616. Jobs 1-3 are done (r/Hasan_Piker x2,
  r/LivestreamFail zip 4:15 PM). **Job 4/6 r/news** has been running since 4:15 PM and its file is growing. Still to
  come: r/worldnews and r/politics (the big one), then sampling, histories and coding. No code or data changes.
  Why it restarted: the PC was rebooted at 4:07 PM for socialscope's page-file change (planned in the socialscope
  session; its step 5 was rerunning this chain by hand, done by the owner at 4:14). Checks after the reboot: page
  file 32768 MB, watchdog 0 open half runs. Owner is logging into their older X account in Firefox, since the burner's
  search is probably blocked because the account is new. Once it's in, run one test search, then the N2-N6 lookups
  per LOOKUPS.md (record which account was used).

- 2026-12-13 ~4:35-4:52 PM EST: **X lookups resumed on the owner's main account** (burner search still blocked:
  "weather" on Latest returned nothing). Browser link: the extension now lives in the owner's main Firefox profile
  (installed from the signed xpi at `~\.claudecodebrowser\claudecodebrowser.xpi`); the separate claude-automation
  profile is closed (only one profile with the extension may run at a time). **Coding rule C4** (owner: "record
  both"): a post denying the event via a different story (false flag/staged/psyop) is `mentions_only` in `stance`
  and `states` in the new optional `stance_broad`; `lookup_log.py origins` reports a `broad` verdict beside the
  primary one. Tests 286/286 (3 new). **N2 done** (L0023-L0030): strict origin Sep 28 14:44 UTC, ordinary account
  (10k-100k), right after the bail news, 3.6 h before t0 -> `leads_or_ties` (a miss for "follows"); hedged
  fuel-theft theories from 07:41 UTC. Broad: false-flag claims from Sep 27 11:59 UTC (30.4 h) -> `follows`.
  Next: N3-N6 per the query plan.

- 2026-12-13 ~4:52-5:00 PM EST (machine clock; earlier drafts said later): **X origin lookups N3-N6 done** (L0031-L0047, owner's main account). Strict
  (primary) H1 per narrative: N1 leads_or_ties (10.8 h), N2 leads_or_ties (3.6 h), **N3 follows** (141 h: "migrant
  riots" posts from Sep 28 21:13 UTC), **N4 follows** (32.6 h: "Army spraying lead haze" post Nov 16 15:01 UTC; was
  predicted leads/ties), N5 leads_or_ties (no criticism of his release-week complaints before t0), N6 (reserve)
  leads_or_ties (7.7 h, Iran International). **Overall H1 (N1-N5): 2 of 5 follow -> "against"** under
  H1_AGAINST_MAX = 2 (the prediction that he mostly follows misses). Broad (C4/C5 sensitivity): N2 and N5 flip to
  follows -> 4 of 5 -> "supported". So the H1 answer hinges on the coding rule: both are reported. New rule
  **C5** (Claude, owner to confirm): an earlier episode of the same story = broad only. One log slip fixed by
  correction entries (L0041 -> L0044 -> L0045). C5 confirmed by the owner (~5:05 PM, "keep C5 as written"). Pending: `results.py verdicts` once scores exist.

- 2026-12-15 12:20 AM EST (status check, machine clock): Reddit pulls DONE 6/6 (Dec 14 7:57 AM). Samples drawn:
  **2,832 audience + 2,832 comparison** (audience pool 4,253 accounts with 3+ comments; 168-account shortfall in
  decile 0, so not the 3,000 + 3,000 of v5: to disclose in the write-up). History pull running since Dec 14 7:58 AM
  (pid 9148, chain pid 16592): **audience 1,536 / 2,832 done** at 12:13 AM, comparison not started. It sat idle
  ~12:04-12:15 AM because the vod-archive session's GPU break suspended it; resumed 12:15 AM by that session, writing
  again by 12:16. Rough ETA at ~95 accounts/h: audience ~2 PM Dec 15, comparison ~Dec 16 evening (then prefilter and
  coding). Gap: histories STATUS.txt shows only the start line (per-account progress goes to a captured stderr);
  count done accounts by the `.done` pairs in `pz_data\histories\audience\_parts`. No code or data changes.
- 2026-12-15 12:20 AM EST (owner: "yes"): **`tools/pz_status.py`**, read-only progress: chain step, done/total per
  group, rate over the last 3 h, ETA, minutes since last write; no usernames printed. Run
  `python -I tools/pz_status.py` (forward slash: works in Bash and PowerShell) from this folder. First run: audience 1,536/2,832 at 135/h, ETA for all histories
  ~Wed Dec 16 6:50 AM.
- 2026-12-15 ~12:25 AM EST: new owner pause rule (global CLAUDE.md, 2026-12-15; relayed by the vod-archive session):
  check `C:\Users\carri\heavy_jobs\PAUSE.md` before heavy steps; pause/lift only via `gpu_break.py`, then tell every
  live session. This chain's pull and chain processes are in gpu_break.py's lists (they were suspended at 12:05 AM).
  `pz_status.py` now prints PAUSE.md's first line. No pause active at 12:25 AM.

- 2026-12-15 ~12:30 AM EST (owner, going to sleep: "continue this while i sleep ... when it does the answer is yes"):
  overnight watch from this session (a background watcher in the session scratchpad, read-only). It wakes the
  session on a stall (no write 45 min), a pause in PAUSE.md, or a chain/history step change. Plan: let the chain run;
  on a real stall (no pause active), restart the pull via the chain; follow the pause rule; log every action here.

- 2026-12-15 ~12:40 AM EST (owner: resume the paused public-transit session): sent a resume message to the cloud
  session "Bus arrival notifications with location" (Bus Home), with the pause state and rule. Delivery not
  confirmed (cloud). Noticed: the PC task "BusHome zones resume" (in gpu_break.py's TASKS, re-enabled 12:15 AM) no
  longer exists on the PC at 12:30 AM; told that session. Not this project's; nothing changed here.

- 2026-12-15 ~12:30 AM EST (owner: "open a claude session in the transit folder and continue it"): Bus Home lives in
  `C:\Users\carri\transit` (GitHub carrier3rd/transit). Found its midnight zone run dead (pdftoppm failed on 613.pdf)
  and its session (7076f4c2) closed. Reopened that session in a new Windows Terminal tab, auto permission mode, with a
  note on the state (launcher `transit\zones-work\reopen-now.ps1`; a first try failed because Windows Terminal
  splits on `;`). Confirmed running (claude pid 7716, transcript writing). The earlier message to the cloud session
  "Bus arrival notifications with location" went to the wrong session; harmless.

- 2026-12-15 6:15 AM EST: the overnight watcher was stopped by Claude Code (PC critically low on memory while the
  session was idle); not restarted (Claude Code's rule: restart only when asked). The pull itself is fine: pid 9148
  and chain 16592 alive, **audience 2,344/2,832** at 149/h, no pause, 3.3 GB RAM free. ETA all histories ~Wed Dec 16
  4:30 AM.

- 2026-12-15 ~5:55 PM EST: machine-wide pause by "Pausing sessions for gaming" (5:52 PM, until the owner says done;
  PAUSE.md). gpu_break suspended the chain (16592) and the history pull (now pid 19572, attempt 2 since 11:00 AM).
  State at pause: **audience 2,832/2,832 done**, **comparison 949/2,832**. Resumes where it left off when the pause is
  lifted with gpu_break.py; nothing for this session to stop.

- 2026-12-15 6:10 PM EST: gaming pause lifted (6:09 PM); gpu_break resumed chain 16592 and pull 19572, pull writing
  again by 6:11. Comparison 949/2,832; ETA all histories ~Wed Dec 16 10 AM (pauses push it later). A 10-minute test
  hiatus was announced at ~6:12 PM; the pull is held by gpu_break and picks up again on resume.

- 2026-12-15 7:17 PM EST (fresh session after the hiatus; pause lifted 7:16 PM per PAUSE.md): status check only.
  Pull 19572 writing again (last write 0 min ago); **comparison 966/2,832**, audience done. Rate over the last 3 h
  reads 71/h because the pauses dragged it down (unpaused it runs ~135-150/h), so the real ETA for all histories is
  roughly Wed Dec 16 morning to midday, not the 9:26 PM the script prints. No action needed; nothing changed.

- 2026-12-15 7:39 PM EST (fresh session after the 7:23 PM owner hiatus, lifted 7:37 PM per PAUSE.md): no handoff
  entry was written for that hiatus; state rebuilt from files. Chain 16592 and pull 19572 alive, pull writing (last
  write 0 min ago), **comparison 988/2,832**, audience done. Script ETA (Thu Dec 17 2:43 AM) is dragged by the
  pauses; unpaused it's ~13-14 h, so ~Wed Dec 16 morning. PC free RAM 2.2 GB (low-ish; the 6:15 AM watcher was
  killed for low memory). No action; nothing changed.

- 2026-12-15 7:50 PM EST **Hiatus handoff** (hiatus by "Greeting and check-in", owner's request). Doing: only
  watching the Reddit history pull (chain pid 16592, pull pid 19572); no code or data work open. State:
  **comparison 1,008/2,832**, audience done. gpu_break holds the pull during the hiatus; it resumes on lift.
  Next step for the fresh session: check `PAUSE.md`, run `python -I tools/pz_status.py` from this folder, confirm the
  pull is writing again (if both pids are gone and no pause is active, rerun `python -I tools\chain_option_c.py`;
  it resumes). Then log a status line here. Files to check: `C:\Users\carri\pz_data\CHAIN_STATUS.txt`,
  `pz_data\histories\STATUS.txt`, `pz_data\histories\*\stderr.log`, `pz_data\histories\comparison\_parts` (`.done`
  pairs). After histories finish: prefilter and coding, which waits on the owner's model/effort call (DESIGN-DRAFT 9).

- 2026-12-16 12:40 AM EST (fresh session after the 7:50 PM hiatus, lifted 12:38 AM per PAUSE.md): status check only.
  Chain 16592 and pull 19572 alive, pull writing again (last write 0 min ago), **comparison 1,011/2,832**, audience
  done. Script shows 0/h and no ETA because the pull was held for ~5 h; unpaused it runs ~135-150/h, so ~1,820 left is
  ~12-13 h: all histories ~Wed Dec 16 1-2 PM if nothing pauses it. No action; nothing changed.

- 2026-12-16 7:58 PM EST **Hiatus handoff** (hiatus by "Other session cleanup", owner's request). State found at
  handoff: histories DONE all groups (2:28 PM; audience and comparison 2,832/2,832), and CHAIN_STATUS says
  "3:01 PM chain finished: coded; scoring waits for a Claude session (verify, then tools/score.py)". Not yet checked:
  what "coded" ran (which model/effort, any paid spend) given coding was meant to wait on the owner's model/effort
  call (DESIGN-DRAFT 9). Next step for the fresh session: check PAUSE.md; read `C:\Users\carri\pz_data\CHAIN_STATUS.txt`
  in full and `tools\chain_option_c.py` to see what the coding step did and with what; verify its output; tell the
  owner before running `tools/score.py`. Nothing running for this project now; no work in flight.

- 2026-12-16 ~8:30 PM EST (fresh session after the 7:58 PM hiatus, lifted 8:19 PM per PAUSE.md): verified the
  chain's coding. The handoff's worry is answered: coding ran Opus via `claude -p` (subscription, no API spend), as the
  owner approved on 2026-12-13 (CODING.md "yes"). Prefilter: 2,063,612 items read, 1,849 (item, target) passes, recall
  sample 400 (965 by target). `code_items.py --check` passes on all three: coded 1,849/1,849, recall 965/965,
  agreement 238/238, 0 errors. Raw same-code agreement of the second Opus pass with the first: 218/238 (91.6%) on the
  five codes; per-narrative kappa gates not computed here (left to score.py). Nothing run or changed; `tools/score.py`
  waits for the owner's go.

- 2026-12-16 ~8:45 PM EST (owner: "run score.py"): stopped before score.py at the first step of the logged scoring order
  (agreement -> results.py gates -> score.py). Correction to the entry above: the kappa gate is NOT in score.py; no
  tool computes it. Computed it by hand per constants v7 section 4 (scratchpad `agree.py`, output
  `pz_data\coding\agreement.json`). On-topic hard gate (kappa >= 0.80 and raw >= 0.95): **N3_france FAILS** (n 40,
  raw 0.90, kappa 0.655) and **N6_irgc_letter FAILS** (n 40, raw 0.95, kappa 0.643; N6 is the reserve). N1, N2, N4, N5
  and all placebos pass. Five-code warning (kappa < 0.70): N3 0.681, N4 0.698, N6 0.643. Per constants, a failed
  gate means a dated rule clarification and a recode (N3 197 items, N6 341). results.py gates and score.py not run;
  waiting on the owner.

- 2026-12-16 ~8:30 PM EST (owner "yes 1-4"): read the 10 N3/N6 agreement disagreements; added dated clarifications
  to the N3 and N6 rules in `tools/code_items.py` (prompt version 2026-12-16a; details in CODING.md). Tests 283/286
  (3 errors = `zstandard` missing in this Python, same before the edit). Recode started 8:27 PM (Opus, `claude -p`, no
  API spend): N3/N6 rows of items (538), recall (200), fresh agreement pass (80), into `pz_data\coding\recode_*`,
  log `recode.log`. Next: agreement on the recode, then merge into coded/recall_coded (old files kept as
  .bak-2026-12-13c), results.py gates, score.py.

- 2026-12-16 8:32 PM EST: recode done (538/538, 200/200, 80/80, `--check` passes). Agreement on the recode
  (`pz_data\coding\agreement_recode.json`): **both still fail the on-topic gate.** N3: raw 0.925 (needs 0.95),
  kappa 0.839 (passes); five-code kappa 0.773 (no warning now). N6: raw 0.95, kappa 0.643, the same 2 items as
  before (pass 2 calls them mentions_only; 36 of 40 are `not`, so 2 flips cap kappa well below 0.80). N3's 3 flips are
  all generic French protest / police comments. Nothing merged; coded.jsonl still holds 2026-12-13c codes. Waiting on
  the owner: another rule round for N3 risks tuning the rule until it passes.

- 2026-12-16 ~8:40 PM EST (owner "1 and 2", decided before the next result): N3 final rule round (clarification 2,
  prompt 2026-12-16b), recode of N3 rows only (`pz_data\coding\r2_*`); if it fails again N3 is scored flagged
  "coding agreement failed" as a logged deviation, no third round. N6 marked failed, unscored (reserve), keeps
  2026-12-16a codes. CODING.md has the decision.

- 2026-12-16 ~8:37-8:55 PM EST: **N3 round 2 failed worse** (prompt 2026-12-16b; raw 0.775, kappa 0.557; pass 2
  at batch 20 called 8 items `not` that pass 1 at batch 50 kept; `agreement_r2.json`). Per the committed rule: no third
  round, N3 scored flagged "coding agreement failed" (deviation). Merged: coded.jsonl / recall_coded.jsonl = 2026-12-13c
  codes for N1, N2, N4, N5 and placebos + N6 from 2026-12-16a + N3 from 2026-12-16b (old files `.bak-2026-12-13c`;
  `--check` 1849/1849, 965/965). **Scored** (all in `C:\Users\carri\pz_data\results\`):
  - `results.py gates`: recall gate **excludes N1 (0.40), N3 (0.26), N4 (0.22), N5 (0.22)**; N2 1.0, N6 1.0. The
    recall sample is keyword-less comments in threads holding a passing item; many are really on-topic (replies
    that never name the story), some codes look generous. Coverage gaps all <= 0.03 h.
  - `score.py --exclude` (onset needed a flat {narrative: onset_utc} file, `onset_flat.json`: score.py reads a
    different shape than lookups/news_onset.json; workaround, no code change). Counts are tiny: e.g. N1 audience
    comments 1 pre / 4 post, N2 0/0, N3 0/1; only N4 (13 post) and N5 (7/46) are big enough to call; N4 E 0.51
    (90% 0.24-1.16), N5 E 0.89 (0.19-3.31).
  - `results.py verdicts`: **H1 against** (X origins: N3 and N4 follow, N1, N2, N5 lead or tie; 2 of 5 vs predicted
    4+), **H2 against** (0 supported; by rule, driven by exclusions and thin counts, not by evidence of no effect),
    H2 spread against, **H3 untestable**, **H4 untestable** (no pre items), placebos untestable (12 of 12 too few).
  Not done: RESULTS.md write-up (PREDICTIONS.md 4 step 4); owner to read first.

- 2026-12-16 ~9:00 PM EST **Hiatus handoff** (hiatus by "Other session cleanup", owner's request). Doing: scoring
  is finished (entries above); nothing running, no work in flight. Results reported to the owner in chat: H1 against
  (2 of 5 follow), H2 against by rule only (4 of 5 excluded by the recall gate, thin counts), H3/H4/placebos
  untestable. Exact next step: wait for the owner to read the results, then write `RESULTS.md` (PREDICTIONS.md 4 step
  4: every prediction scored line by line; say plainly H2 "against" rests on exclusions and empty windows; N3 flagged
  "coding agreement failed"; N6 failed agreement, unscored reserve; note the score.py onset-shape workaround and the
  batch-size difference between coding passes, 50 vs 20). Proposed to the owner (no answer yet): treat the pilot as a
  methods result; the next design needs thread-level coding or much larger samples. Files to check:
  `C:\Users\carri\pz_data\results\` (gates.json, exclude.json, results.json, verdicts.json, onset_flat.json),
  `pz_data\coding\` (agreement.json, agreement_recode.json, agreement_r2.json, recode.log, r2.log, *.bak-2026-12-13c),
  CODING.md (last two sections).

- 2026-12-17 EST (fresh session after the 9:00 PM hiatus, lifted 12:02 AM per PAUSE.md): status check only. Results
  files all present (`pz_data\results\` gates, exclude, onset_flat, results, verdicts; coding agreement files and
  .bak-2026-12-13c backups in place). Nothing running for this project, nothing changed. Still waiting on the owner
  to read the results before `RESULTS.md` is written, and on an answer to "treat the pilot as a methods result".

- 2026-12-17 ~7:50 AM EST (owner "yes and yes": write RESULTS.md; treat the pilot as a methods result):
  **`RESULTS.md` written.** Every prediction is scored line by line from `pz_data\results\` and
  `patient-zero-private/lookups/origins.json`. H1 against (2 of 5 follow, 1 of 5 per-narrative predictions hit; the
  broad C4/C5 rule would give 4 of 5 = supported, reported as sensitivity). H2 and H2-spread against, by rule only
  (4 of 5 excluded on recall, the rest too few). N4 points the other way, outside r/Hasan_Piker: E 0.40, 90%
  0.17-0.93, excluded on recall. H3, H4 and placebos untestable; salience weakness confirmed 12/12. Deviations
  listed: N3 agreement failed (scored on 2026-12-16b codes), N6 unscored, batch size 50 vs 20, onset_flat.json
  workaround, agreement gate computed by a scratch script (not in tools/). Design was never formally frozen, which
  RESULTS.md says. Also checked: constants.py matches the v9 lock (the raw-file hash differs only by CRLF).
  **`DESIGN-DRAFT.md` section 10 added:** redesign proposals 1-7 (thread as unit, whole groups, 20-30 narratives,
  "states" rule and gap bands fixed up front, coding procedure, placebos, freeze). Nothing decided, nothing run.

- 2026-12-17 ~8:10 AM EST (owner: "stop it here and keep as a methods write up"): **study closed.** RESULTS.md and
  DESIGN-DRAFT.md section 10 marked closed / not pursued. Parked options reviewed for the owner, none recommended:
  Q2 (misinformation vs true) and Q3 (gateway to campism) need the same per-account exposure/adoption measure that
  the pilot showed is too thin on Reddit, so they inherit its failure; the Bot Bouncer arm belongs to socialscope,
  not here. Nothing running, nothing pending. Pushed to origin/main 2026-12-17 (owner "yes push it"), dd93b96..e182068.

- 2026-12-17 EST (owner "commit the samples summary file"): committed and pushed `data/samples_summary.json` in
  patient-zero-private (aggregate counts, no usernames). It showed RESULTS.md had the planned sample size, not the
  drawn one: fixed to 2,832 audience + 2,832 comparison (168 unmatched audience accounts dropped) in RESULTS.md and
  DESIGN-DRAFT.md section 10. No result changes; the scores were always computed on the drawn sample.

## Open
- **Study closed 2026-12-17 (owner): stop here, keep the pilot as a methods write-up (RESULTS.md).** No round 2.
  Sections 8 (Q2, Q3, Bot Bouncer) and 10 stay parked; see the 2026-12-17 entry for why.
- X lookups: all six done 2026-12-13; C4 and C5 confirmed.
- Next (PREDICTIONS.md 4): origin lookups (X manual in Firefox, logged per LOOKUPS.md), Bluesky check,
  then samples and Reddit pulls. Freeze review (fresh clone) whenever the owner wants it.
- DESIGN-DRAFT.md section 9 leftovers.
- Pick up in its own Claude session (one session per project).
