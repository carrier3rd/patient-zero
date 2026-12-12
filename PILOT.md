# Patient Zero: pilot narratives, verified creator events, coding rules, placebo procedure

DRAFT, 2026-12-11. Nothing frozen. **No Reddit, Bluesky or X data read.** Inputs used: Hasan transcripts only
(server hub `data\transcripts`, 244 files, Oct 2024 - Dec 10 2026; the 45 on the PC are all also on the hub) and the
hub's `public.db` `videos` table for dates. Search script: `tools/pz_search.py` (read-only, regex over every
transcript segment, all speakers, hits reviewed by hand).

## 1. Creator events: check results

Three markers per narrative:
- **First exposure:** the first time the story is mentioned on his stream at all (he reads a post, plays a clip, jokes).
  **Day 0 of the event study (owner decision, 2026-12-11).**
- **Creator event:** the first time he (or a clip he plays and endorses) states the narrative's core claim. Kept as
  a second marker, used for the wording measure (Q1c).
- **Origin (when it isn't him):** the first appearance of the narrative anywhere: a news report, an X post, a
  Bluesky post, a Reddit post or comment (owner, 2026-12-11: "if it's not him, what's the first event"). This is Q1a's
  answer, so it is **filled in only after the predictions file is committed**: news timestamps and manual X lookups
  (logged), Reddit and Bluesky from the population data. Recorded per narrative: date and time (EST), platform, kind
  of source (outlet / journalist / creator / official / ordinary account, the last never named), and the gap in hours
  to his first exposure. If the earliest appearance found is his stream, origin = him.

Markers 1 and 2 are fixed here, from transcripts only, before any platform data is read.

| # | Narrative | Draft date | First exposure (checked) | Creator event (checked) | Change? |
|---|---|---|---|---|---|
| 1 | FlyDubai "Israeli 9/11" | Sep 30 | Sep 30, ~12 min in (`v2888285047`: "Israeli 9/11, question mark") | Sep 30, ~3.5 h in (main segment); continued Oct 1 | none |
| 2 | RAF Fairford plot overblown | Sep 28 | Sep 28, ~2 h 14 min in (`v2886521089`, news clip) | Sep 28, ~2 h 18 min ("diesel thieves", "Four Lions") | none |
| 3 | France riots = immigrants (and his counter) | Oct 4 (main Oct 6) | Oct 4, ~17 min in (`v2891901655`: "something very funny is happening on the timeline" about the French protests) | Oct 6, ~3 h 16 min (`v2893589665`: "France fighting back... rioting"); the immigrant framing is a clip he plays at ~4 h 17 min, his rebuttal follows | none, but the immigrant claim itself first appears Oct 6 |
| 4 | Iowa lead azide detonation | Nov 20 | **Nov 17**, ~4 h 46 min in (`v2931601927`: reads the Army's Nov 20 detonation notice; transcribed "lead as Zyde"; "Iowa mentioned") | Nov 20, ~2 h 17 min (`v2935213810`: "no situation in which exploding 10,000 pounds of lead is a good idea") | **yes: first exposure moves 3 days earlier** |
| 5 | Asmongold's GTA VI complaints (redefined; voice-actress dispute coded inside it) | Nov 25 | **Nov 19**, ~44 min in (`v2934025082`: Asmongold says GTA 6 is "a simp simulator", "a game meant for women"; a long segment) | Nov 25, ~64 min (`v2940591649`: the voice-actress dispute itself) | **yes: redefined as a family from Nov 19 (owner, 2026-12-11)** |
| 6 (reserve) | IRGC letter urging Americans to vote | Sep 29 | Sep 29, ~6 h 46 min in (`v2887389052`: "the IRGC writes a 26-page letter to the Americans") | same | none |

Notes:
- **Narrative 5 is not clean.** He spent a long segment on Asmongold's GTA VI complaints on Nov 19, six days before
  the voice-actress dispute, and returned to Asmongold/GTA almost daily (Nov 21-28, Dec 1, Dec 5). The Nov 25 event
  sits inside his own ongoing coverage, so its pre-period is contaminated by him. **Recommendation:** redefine #5 as
  the family "Asmongold's GTA VI complaints" with first exposure Nov 19, and treat the voice-actress dispute as a
  sub-narrative coded inside it. **Owner agreed 2026-12-11.** Day 0 = Nov 19.
- **Narrative 4:** the Nov 17 mention was ~1-2 minutes, reading the notice and joking. It is exactly the "passing
  mention" the check was for. Under the draft rule ("if an earlier mention exists, that becomes the event") day 0
  moves to Nov 17.
- **Narrative 3:** Oct 4 is about the protests turning into riots, not yet the immigrant framing. Coding rule below
  separates the two.
- Earlier, unrelated hits were checked and ruled out (e.g. a Sep 12 Palestine Action interview mentioning RAF; a
  Sep 21 RAF refuelling story; 2025 Asmongold mentions unrelated to GTA).
- Exact video ids and timestamps for every hit: `data/pz_hits.json` in `patient-zero-private` (holds transcript snippets).

### Coverage gaps (checked 2026-12-11)
The hub had no transcript for Sep 13, 19, 25, Oct 2, 18, 22 and Dec 6. Checked against his YouTube VOD channel
(@HasanAbiVODs3 listing: the PC's `vod-archive\older\videos.txt` from Nov 11, plus a fresh title listing for December)
and the hub's Twitch archive inventory:
- **Sep 13, 19, 25, Oct 2, Oct 18, Dec 6: no stream** (the channel posts a 9-minute "NO STREAM TODAY" placeholder for
  each; Twitch shows no VOD on the three days still in its archive window).
- **Oct 22: real stream, ~6.9 h**; the Twitch VOD was deleted ("(Deleted Vod)"), YouTube copy `2bQMfsw_VJ4`. Searched
  now from YouTube's auto-captions (already on the PC; no speaker labels): **no mention of narratives 1-5**; one IRGC
  callback (~86 min in), after Sep 29, so nothing changes. A proper transcript is still needed (placebo screening searches
  every day): backfill queued by the Hasan-archive session (PC GPU, no paid spend; owner asked 10:05 PM Dec 11 to run it immediately; lands as
  `data\transcripts\2bQMfsw_VJ4.json`); rerun the search on it when it lands.

So every creator-event date above stands with full coverage of the window.

Also: turbo transcription mangles rare words ("lead azide" became "lead as Zyde"), so the search used broad
patterns (anchor word plus context word within 60 seconds) and every hit was read. Passing mentions shorter than a
sentence with a mangled keyword could still be missed; the gap is stated, not hidden.

## 2. Coding rules (draft, per narrative)

Common to all:
- Unit: one post or one comment (counted separately, per platform).
- **States** = asserts or approvingly repeats the core claim. **Rebuts** = denies or argues against it.
  **Mocks** = ridicules it or its believers. **Mentions only** = refers to the story without taking the claim.
  Stance is coded blind to date and to whether the account is in his audience.
- "Adoption" = an audience account's first *states* for that narrative.
- Keyword prefilter is only a filter: everything it passes is coded; recall is checked on a random sample of
  non-matching posts from the same communities and days (size fixed in the constants module).

| # | States (core claim) | Rebuts / counter-narrative | Prefilter (case-insensitive) |
|---|---|---|---|
| 1 | The FlyDubai cockpit attack was terrorism against Israel / an "Israeli 9/11" | doubts the terror framing (pilot dispute, "red flags", "people profess certainty") | flydubai, fly dubai, "israeli 9/11", "israel's 9/11", (dubai AND (pilot OR cockpit OR plane)) |
| 2 | The Fairford arrests were overblown / not a real plot (fuel theft, released men) | it was a real Iran-linked or terror plot | fairford, (raf AND (plot OR arrest OR bomber)) |
| 3a | France's riots are caused by immigrants / migrants | riots are about austerity, schools, police, or "a French tradition" | (riot* AND (france OR french OR paris OR banlieue)) |
| 3b | His counter: riots are a French protest tradition / about austerity and school funding | the immigrant framing | same prefilter; 3a and 3b coded on the same posts |
| 4 | The Army's Iowa detonation poisons people ("showering lead"); fear our own government | the detonation is safe / overblown | "lead azide", azide, (iowa AND (army OR detonat* OR ammunition OR lead)) |
| 5 | (if redefined) Asmongold's complaints about GTA VI (women, "simp simulator", the voice actress) are pathetic/wrong | sides with Asmongold | asmongold, asmon, (gta AND (actress OR lucia OR "voice act*")) |
| 6 | Iran/IRGC is meddling in the US midterms via its letter | the letter is propaganda nobody heeds / a joke | irgc, "revolutionary guard", (iran AND letter AND (vote OR midterm)) |

Open: the wording markers for Q1c (his distinctive phrases) are picked from the transcript *before* platform data,
by a fixed rule: phrases he used in the segment that do not appear in the news clips he played (candidates so far:
"Israeli 9/11 question mark", "diesel thieves", "Four Lions", "French tradition", "exploding 10,000 pounds of lead",
"simp simulator"). Their prior rarity is measured on platform data only after the predictions are committed.

## 3. Placebo procedure (draft, fixed before any selection)

Two placebos per narrative, chosen by this procedure and frozen before any platform data is read.

**Finding (2026-12-11): the archives' story lists are partly built from Reddit.** Both archives' `features.py`
build their story list from two kinds of item: stream topic labels and "top Reddit titles" (the highest-scoring
posts per subreddit and week, `story_items` / `reddit_top_titles`). A story list is therefore not platform-blind:
a story can exist in it *because* it was big on Reddit. Consequences:
- **Placebos are not drawn from any story list.** Volume-blind sources only (below).
- **No Destiny story list exists anyway:** the Destiny archive (`destiny-archive`) has episodes and transcripts but no
  `stories.json`/`themes.json` on the PC or the server.
- **Disclosure for the pilot narratives:** they were picked from the Hasan hub's story list (Reddit *counts* not
  read, but the list itself may carry Reddit-sourced items). Their creator events were then verified from transcripts
  only, so day 0 is unaffected; the write-up says the *choice* of narratives may lean toward stories that were big on
  Reddit. That bias works against H1-H3 being found by accident only if stated; it is stated here.

Procedure:
1. **Candidate pool for each narrative's week** (Mon-Sun containing its first exposure):
   (a) entries in **Wikipedia's Current Events portal** for those seven days (news, not platform data);
   (b) topics in **Destiny's own content** that week, from his episode titles and descriptions in the Destiny archive
   (`episodes.json`; transcripts only to confirm the topic). Not from any story list.
2. **Drop** any candidate Hasan ever mentioned: search all his transcripts (same script, broad patterns, Oct 22
   included once backfilled) from Sep 1 to Dec 10. Any hit, even passing, drops it.
3. **Match on kind:** geopolitics (#1, #2, #6), Europe domestic (#3), US domestic (#4), streamer/gaming drama (#5).
   Wikipedia rarely lists drama, so #5's pool is (b) only; if (b) has fewer than two, widen to +-1 week, then report
   #5 with one or zero placebos rather than reach for a Reddit-built list.
4. **Pick:** number the remaining candidates of the right kind in source order and draw two with a fixed seed (in
   the constants module). No judging which "look comparable" after the fact.
5. **No volume matching:** volume is platform data; it is reported afterwards as a check, never used to pick.
6. Placebo coding rules are written the same way as section 2, before any platform data is read.
