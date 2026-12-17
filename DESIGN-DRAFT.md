# Patient Zero: does the streamer lead or follow? Design draft

DRAFT v2, 2026-12-11 (v1 was tool-first; rewritten around one question at the owner's request). Nothing here is
frozen and no data has been read. Per the owner's research rules: a predictions file is committed before any data it
predicts is read, every study constant lives in one hash-checked constants module, a freeze gets an independent
fresh-clone review, and every write-up says plainly what it counts.

## 1. The question

**When Hasan Piker takes up a narrative on stream, was it already spreading among people online (he follows), or does
it spread after he says it (he leads), and does his saying it change who picks it up and how they word it?**

This is Renée DiResta's "invisible rulers" question (do influencers shape their crowds or get captured by them?), asked
with something her field rarely had: a complete, timestamped record of what one creator said.

Sub-questions:

- **Q1a Timing:** for each narrative, where and when does it appear first: X, Bluesky, Reddit, or his stream?
- **Q1b Effect:** after he first states it, do mentions rise among his audience more than for comparable narratives
  he never mentions?
- **Q1c Wording:** do people who repeat it afterwards use his phrasing (his "DNA marker") rather than the wording that
  circulated before?
- **Q1d Platforms:** is the pattern the same on Reddit, Bluesky and X?

Every outcome is a finding: he leads, he follows, or it depends on the topic or the platform.

## 2. Candidate hypotheses (to be turned into dated predictions before any data is read)

- **H1 (follows, mostly):** for most narratives in the window, the first appearance is on X or Bluesky before his
  stream. He often reads posts on stream, so X is a likely source.
- **H2 (amplifies anyway):** even when he follows, his first mention is followed by a rise in mentions among his
  audience that the placebo narratives don't show.
- **H3 (novelty):** the rise is larger for narratives his audience hadn't seen yet (few prior exposures) than for ones
  already circulating.
- **H4 (wording):** after his mention, a measurable share of new mentions carry his distinctive phrasing.

Each prediction states the expected direction and size, and what result would count against it.

## 3. Definitions (to be fixed before freezing)

- **Narrative:** a claim or story with a stable core that can be coded (e.g. "X company is complicit in Y"), grouped
  into families when the surface form changes.
- **Creator event:** the first time Hasan states the narrative. Sources: stream transcripts in the Hasan archive (exact
  timestamps, speaker-labelled), plus his own public posts on X and Bluesky. The earliest of these counts.
- **Audience** (per platform, defined before looking):
  - Reddit: accounts that commented in r/Hasan_Piker in the 8 weeks before the window.
  - Bluesky: accounts that follow or interact with his account, if he is active there; otherwise accounts engaging
    with posts that mention him. (To be checked before freezing.)
  - X: accounts replying to or quoting his posts, if access allows (Section 5).
- **Comparison group:** accounts active in the same communities and platforms but not in his audience (matched on
  activity level).
- **Mention:** a post or comment stating the narrative. Mocking or rebutting it is coded separately (blind stance
  coding), so "mention" and "adoption" are reported apart.
- **Adoption:** an audience member states the narrative approvingly in their own words for the first time.
- **Placebo narratives:** narratives circulating in the same weeks, on the same platforms, at a similar volume, that
  he never mentions. They show what happens without him.

**What it counts:** posts and comments both, always reported separately; Bluesky posts and replies separately;
on X, posts, replies and quotes separately.

## 4. Method in plain terms

1. **Pick narratives and placebos** from the window (before looking at the outcome data), using the archive's
   transcripts for his and the platforms' volumes for the placebos.
2. **Line everything up on one clock:** each narrative's first appearance on each platform, and his creator event.
   That answers Q1a directly.
3. **Event study for Q1b:** daily mentions and adoptions among his audience, from 14 days before to 14 days after his
   creator event, compared with (a) the same narrative among the comparison group (**primary control**, owner
   2026-12-12), and (b) placebo narratives among his audience (secondary check; PILOT.md 3). His effect is the jump
   that (a) and (b) don't show.
4. **Pre-trend check:** if mentions were already rising before he spoke, the jump can't be credited to him. Reported
   whatever it shows.
5. **Wording (Q1c):** extract his distinctive phrases from the transcript (phrases rare before his event), then measure
   their share in mentions before vs after.
6. **Platform comparison (Q1d):** the same measures per platform, side by side.

**The main threat is homophily:** people who already agree cluster together and say the same things at the same time,
which can look like influence. The creator event is the defence: a timestamp the crowd didn't set, checked against
placebos and pre-trends. Remaining weak spot: he may pick topics that were about to take off anyway. H1's timing data
makes that visible instead of hiding it.

## 5. Data by platform

| Platform | Source | What we can use | Limits |
|---|---|---|---|
| Stream | Hasan archive transcripts | exact creator events, his wording, chat reaction on the same clock | turbo transcription errors; speaker labels are leads |
| Reddit | Arctic Shift via socialscope's pullers | posts, comments, thread context, full user histories (hashed) | no follower data |
| Bluesky | public AT Protocol data (socialscope has a recorder/backfill) | posts, replies, reposts, likes, follows: the full public graph | his presence there must be checked; smaller audience |
| X | **Decided 2026-12-11: manual, logged lookups for timing only**, done in the owner's browser with Claude's browser extension, at human scale. Every lookup logged (query, date and time, what was found, screenshot of key posts with timestamps). No bulk or automated collection. | Q1a timing (first appearance on X per narrative); **source accounts** (the earliest and biggest posters of each narrative: journalists, influencers, news and other creators' accounts, named as public figures); the path to his stream (the post he read on stream, who posted it, when); Hasan's own posts and replies as creator events and wording; examples for the write-up. Ordinary accounts met along the way stay unnamed ("a small account"), and their histories are not followed | small and not a sample of X: never used for population rates or effects (those come from Reddit and Bluesky). Official API only if X is later needed as a population source (priced first) |

Cross-platform here means comparing **narratives** across platforms and using **public creators'** accounts. It never
means linking an ordinary person's accounts across sites, except where the person publicly states the link.

## 6. Pilot (scope guard)

- **4-6 narratives** Hasan took up on known dates within one 8-week window, plus **2 placebos for each**.
- Platforms: Reddit and Bluesky first (lawful, free, data in hand or collectable); X added once access is decided.
- Measures: Q1a timing, Q1b event study with placebos and pre-trends, Q1c wording on one or two narratives.
- Predictions written and committed first. Results, misses included, published in a separate results file.

Grows to more narratives, creators (Destiny is the natural second, with his own archive) and longer windows only if the
pilot gives a usable signal and the pre-trend check holds.

### Proposed pilot narratives (2026-12-11, chosen from the Hasan archive only)

Chosen from the archive's story list and his transcribed positions (`features/stories.json`, `timelines.json` on the
hub). **No Reddit, Bluesky or X data was looked at to choose them**; `stories.json` also holds Reddit counts, which
were deliberately not read. Creator event = his first stream day on the story (the story's own "first" date is
sometimes the event's date, not his: e.g. the Mamdani rally was Nov 5, he covered it Dec 9).

| # | Narrative (the circulating claim) | His first day | His time | Why it's in |
|---|---|---|---|---|
| 1 | The FlyDubai cockpit attack was an "Israeli 9/11" (Netanyahu's framing) | Sep 30 2026 | 68 min, 2 streams | contested framing, likely big on X first: a probable "he follows" case |
| 2 | The RAF Fairford "terror plot" arrests were overblown (the five men were released) | Sep 28 2026 | 57 min, 2 streams | datable, contested, UK-sourced: tests reach into a non-US story |
| 3 | France's riots are about immigrants (the narrative he argues against: "a French tradition", austerity) | Oct 4 2026 (main Oct 6) | 214 min, 6 streams | lets us measure a narrative **and** his counter-narrative and wording ("austerity", "have you seen France") |
| 4 | The Army is showering lead on Iowa (lead azide detonation); "fear our own government, not foreign adversaries" | Nov 20 2026 | 84 min, 3 streams | domestic, probably new to his audience: a likely "he leads" case (H3) |
| 5 | Asmongold vs the GTA VI voice actress who came on Hasan's stream (streamer drama) | Nov 25 2026 | 30 min, 3 streams | drama spreads on Reddit (r/LivestreamFail); tests the effect outside politics |
| 6 (reserve) | Iran's IRGC letter urging Americans to vote in the midterms ("Iran meddling") | Sep 29 2026 | 13 min, 2 streams | small: a test of whether a short mention moves anything |

Window: **Sep 14 - Dec 9 2026** (14 days before the first event to 14 days after the last).

Steps before freezing (**2026-12-11: creator-event check done, see `PILOT.md`: day 0 = first exposure; #4 moves to Nov 17; #5 redefined from Nov 19; no coverage gaps**):
- **Verify each creator event** by searching all his transcripts for the earliest mention, including passing mentions
  under a minute that the story list doesn't count. If an earlier mention exists, that becomes the event.
- **Write each narrative's coding rule** (what counts as stating it, what counts as mocking/rebutting it) and its
  keyword prefilter, before reading platform data.
- **Choose placebos by a fixed procedure, also without platform data:** stories in the same weeks that Hasan never
  mentioned, taken from (a) the Destiny archive's story list (Destiny covered it, Hasan didn't) and (b) Wikipedia's
  Current Events portal; matched by week and kind (geopolitics, domestic, drama). Two per narrative.
- Check the Bluesky and Arctic Shift data cover the whole window.

## 7. Rules

Inherited from socialscope: scores are leads; usernames hashed in every output; no list of ordinary accounts is
published; community membership is never evidence; AI-written text alone means nothing; lawful data only, no scraping;
predictions before data, misses published.

New for this study:
1. **No inferred cross-site identity.** Accounts are linked across sites only when the person publicly states the link,
   never by writing style, timing or username match.
2. **Group-level results only** for audience behaviour; no output characterises an individual audience member.
3. **Creators are public figures; their audiences aren't.** Hasan's statements can be named and quoted; audience
   members never are.

## 8. Later and parked

- **Follow-up (Q2): does misinformation spread more easily than true claims?** Dose-response for rated false vs true
  claims (socialscope's claim ratings), using the exposure and adoption measures built here.
- **Back burner (Q3): a gateway path to campism?** Do accounts that end up repeating campist talking points adopt
  "bridge" narratives first? Needs long histories and careful coding; only after the method is proven.
- **Parked:** a Bot Bouncer arm. Owner decided 2026-12-11 to keep this study to humans.

## 9. Open decisions (owner)

- ~~Project name~~ Patient Zero (owner, 2026-12-11). Public or private repo; machines (heavy passes on the PC).
- ~~X data access~~ Decided 2026-12-11: X = manual, logged lookups for timing only (Section 5); a lookup-log
  format to be fixed before the pilot.
- Pilot window and the 4-6 narratives (best: clean, datable first mentions).
- Whether Hasan's own X/Bluesky posts count as creator events alongside the stream (draft says yes, earliest wins).
- Model and effort for narrative and stance coding (triage skill); coding at scale is the main usage cost.

## 10. Redesign after the pilot (DRAFT 2026-12-17, NOT PURSUED)

**Owner, 2026-12-17: study stopped here; the pilot stays a methods write-up (RESULTS.md). Kept for the record.**

Owner, 2026-12-17: the pilot is a methods result (RESULTS.md). This section proposes what changes before a second
round. Each item is a proposal for the owner. No data has been read for any of them, and any narrative or prediction
for round 2 gets its own dated PREDICTIONS file before data.

**What broke in the pilot (from RESULTS.md):** (a) per-comment keyword recall was 0.22-0.40 where talk was heaviest,
because replies don't name the story; (b) counts per narrative were single digits in 3,000 + 3,000 sampled accounts;
(c) H1 flipped between the primary and broad "states" rules; (d) the agreement gate can't be met when nearly every
item is `not` (N6), and the second pass may have been sensitive to batch size; (e) five narratives give a verdict
of 0-5 with no interval; (f) placebos were too quiet to use.

Proposals:
1. **Thread as the unit (fixes a, b).** Code the thread (title, opening post, top comments) as on-topic or not, then
   count every comment in an on-topic thread as talk about the narrative. Recall is measured on threads, not on
   keyword-less replies. Accounts' exposure and adoption are still per account, group-level only (section 7).
2. **Whole groups instead of samples (fixes b).** Compute rates over every qualifying audience account and a matched
   comparison pool, not 3,000 + 3,000. Reddit population rates are allowed (only X is barred). Costs: more
   pulls (downloads need the owner's yes) and more coding, though thread coding is far fewer calls than item coding.
3. **More narratives (fixes e).** Take 20-30 narratives by a fixed rule from the hub's story list over a longer window,
   so H1 becomes a share with an interval and H2 a distribution of E. X lookups stay manual and logged, so this
   costs the owner's browser time: about 3-10 lookups per narrative in the pilot.
4. **One "states" rule fixed before any lookup (fixes c).** Write C1/C4/C5-style rules with worked examples into the
   constants before round 2. Primary and broad both get pre-registered verdicts. Replace the single 12 h bar with
   bands (under 12 h, 12-48 h, over 48 h) so a breaking-news photo finish isn't scored as leading.
5. **Coding procedure (fixes d).** Same batch size in every pass, fixed in constants. Move the agreement script into
   `tools/` with tests. For rare-positive targets, stratify the agreement sample so on-topic items make up at least
   half, and gate on positive agreement as well as kappa.
6. **Placebos (fixes f).** Either match placebos on comparison-group volume (stories as loud elsewhere as the
   narrative, just not covered by him) or report them descriptively only. Owner's call.
7. **Freeze this time.** Owner go plus a fresh-clone freeze review before any round-2 data is read.

Open for the owner: which of 1-7 to take; the round-2 window; whether to price the extra pulls and coding first
(coding runs through `claude -p` on the plan, no API spend, but it uses the plan's limits).
