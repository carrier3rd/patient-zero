# Patient Zero: origin lookup log (format and rules)

Fixed 2026-12-12, before the first lookup. Covers every manual lookup for Q1a: X, Bluesky's web search, Reddit's
web search, news sites. The population data (Reddit via Arctic Shift, the Bluesky recorder) isn't logged here: it
has its own pipeline.

## Where things live
- Log: `patient-zero-private/lookups/log.jsonl`, one JSON object per line, append only. A wrong entry is never
  edited or deleted: add a new entry with `"corrects": "<id>"`.
- Screenshots: `patient-zero-private/lookups/shots/<id>[-n].png`.
- Origins (the answer per narrative, PILOT.md 1): `patient-zero-private/lookups/origins.json`, built by the tool
  from the log. Only the public-safe fields are copied into the results.
- Tool: `tools/lookup_log.py` (`add`, `check`, `origins`). It stamps the time and the next id, and refuses an entry
  that breaks the rules below.

## Rules
1. **Human scale, in the owner's Firefox.** Claude drives the browser extension, or the owner searches by hand.
   No scripts against X, no scrolling harvests, no saving result pages wholesale. A lookup = one search or one
   profile/post visit, logged.
2. **Log every lookup, including empty ones.** "Nothing before Sep 30" is a result.
3. **Ordinary accounts are never named in public outputs.** In the private log, `account` holds a handle only for
   public figures (`account_kind` other than `ordinary`). For ordinary accounts it stays null and the entry gives
   `followers_bucket` instead. The post URL and screenshot are private evidence. Their histories are not followed.
4. **No verbatim quotes from ordinary accounts** in `summary`: paraphrase, 25 words at most.
5. **Times:** `post_time_shown` exactly as the site shows it (hover the timestamp on X for the full time).
   `post_time_utc` converted. The tool adds US Eastern (EDT until 2026-11-01 06:00 UTC, EST after).
6. **Stance** is coded with PILOT.md 2's codes: `states`, `rebuts`, `mocks`, `mentions_only`. Only `states` can be
   an origin. Placebos: `about` / `not` (constants v4).
7. **Search limits get written down,** e.g. X's search drops some posts, deleted posts are gone, "Latest" tab with
   `until:`. An origin is "earliest found", never "earliest".

## Entry fields

| field | required | meaning |
|---|---|---|
| `id` | auto | `L0001`, `L0002`, ... |
| `logged_at` | auto | machine clock, local time with offset |
| `who` | yes | `claude-firefox` or `owner` |
| `platform` | yes | `x`, `bluesky`, `reddit`, `news`, `web` |
| `target` | yes | narrative key (`N1_flydubai` ...) or placebo id |
| `purpose` | yes | `origin`, `source_accounts`, `path_to_stream`, `hasan_post`, `example` |
| `query` | yes | the exact search string or URL visited |
| `filters` | no | e.g. `Latest; until:2026-09-30` |
| `found` | yes | true / false |
| `post_time_shown` | if found | as displayed |
| `post_time_utc` | if found | `YYYY-MM-DDTHH:MM` |
| `account_kind` | if found | `outlet`, `journalist`, `creator`, `official`, `politician`, `ordinary` |
| `account` | if found and not ordinary | handle |
| `followers_bucket` | if ordinary | `<1k`, `1k-10k`, `10k-100k`, `100k+` |
| `post_url` | if found | private evidence |
| `stance` | if found | see rule 6 |
| `summary` | yes | what was found, paraphrased |
| `screenshot` | if found | file name in `shots/` |
| `limits` | no | what the search could have missed |
| `corrects` | no | id of an entry this one corrects |

## Origin record (per narrative, from the log)
`target`, `origin_lookup` (entry id), `origin_time_utc`, `origin_time_et`, `platform`, `account_kind`, `account`
(public figures only), `first_exposure_utc` (t0), `gap_hours` (t0 minus origin; negative = he was first),
`verdict` (`follows` if gap >= `H1_MIN_GAP_HOURS`, else `leads_or_ties`), `searched` (entry ids that found nothing
earlier). If nothing earlier than his stream is found, origin = him and `verdict` = `leads_or_ties`.

## Clarifications made during lookups (each dated, with what had been seen)
- **2026-12-12 ~2:40 PM EST, C1 (Claude; owner delegated: "run through everything autonomously ... without asking for
  my input"):** a bare first report of the event ("the plane was hijacked", "possible hijacking", "emergency code") is
  `mentions_only`, not `states`. `states` needs the narrative's framing (for N1: terrorism or an attack aimed at
  Israel/Israelis, "Israeli 9/11"). Applies to every narrative. **Seen before deciding:** N1 posts 06:40-07:17 UTC Sep 30
  (L0001-L0003 plus one screen of 07:13-07:17 posts), including one unhedged "got hijacked ... carrying 180 Israelis"
  at 07:13 UTC, which this rule codes `mentions_only`. Under this rule N1 is likely `leads_or_ties`, against the
  committed prediction; the rule was chosen anyway because it matches PILOT.md 2's core claim. Weakness to report: when
  a story breaks under `H1_MIN_GAP_HOURS` before t0, H1 partly measures news speed.
- **C2 (same time):** `found` = a post serving the lookup's purpose was found (for `origin`: a `states` post). Lookups
  that saw only off-target or `mentions_only` posts log `found: false` and describe them in `summary`.
- **C3 (2026-12-12 ~3:20 PM EST):** L0010-L0015 were read through Bluesky's public API (the mirror's feed, filtered
  locally), not in the browser; `who` says `claude-firefox` only because the tool allows no other value for Claude.
  Read them as "Claude, public API". Also: `ordinary` is used whenever an account isn't plainly a known outlet,
  journalist, creator, official or politician (L0009: a self-described policy group).
- **C4 (2026-12-13 ~4:48 PM EST, owner: "record both"):** a post that denies the event was what it was reported to be
  by a *different* story from the narrative's (N2: "false flag", "staged", "psyop", "hoax" by the government or
  CIA/Mossad, versus the narrative's "overblown, petty crime, men released") is coded `mentions_only` in `stance`
  (primary, as C1) and `states` in the new optional field `stance_broad` (sensitivity). Such posts are logged with
  `found: true` so their time is kept; `origins` gives the primary verdict from `stance` only and a `broad` verdict
  from either field, reported side by side. Applies to every narrative. **Seen before deciding:** N2 lookups L0023-L0025
  and one more search (`fairford (hoax OR "false flag" OR psyop ...) until_time:<t0-12h>`, first screen, logged next):
  ordinary accounts calling it a false flag on Sep 28 before 06:23 UTC; no "overblown / diesel thieves" post yet.
  Also from that search session: X now searched from the owner's main account (burner search still blocked);
  the log's `limits` field says so on each entry from L0023.
- **C5 (2026-12-13 ~4:58 PM EST, Claude, under C4's "record both"; confirmed by the owner ~5:05 PM: "keep C5 as written"):** a post making the
  narrative's claim about an *earlier episode* of the same story (N5: criticism of Asmongold's GTA VI trailer-era
  complaints about the female protagonist, Oct 7, versus the release-week "simp simulator" complaints from Nov 18) is
  coded `mentions_only` in `stance` and `states` in `stance_broad`, like C4. **Seen before deciding:** N5 lookups
  L0039-L0040 (no criticism of the release-week complaints before t0 - 12 h; one Oct 7 reply about the trailer era).
  Effect: N5 strict = leads_or_ties, broad = follows.
- Log notes: L0041 (time wrong, follower count unchecked) is corrected by L0044, itself corrected by L0045 (time
  07:37 UTC); L0041.png is a copy of the same screenshot. L0023 (post visit) was logged before L0024-L0025 (the
  searches that led to it).


## Query plan for the remaining narratives (written 2026-12-12 ~4:30 PM EST, before running them)
Method as N1: first the decisive question (any `states` post before t0 - 12 h?), using `until_time:<t0-12h>` on the
Latest tab; then, if needed, narrowing windows (`since_time`/`until_time`) to date the earliest `states` post.
Exact times from the post id (snowflake: ms = (id >> 22) + 1288834974657). Epochs (UTC seconds):

| # | t0 | t0 - 12 h | Decisive queries (until_time = t0 - 12 h) |
|---|---|---|---|
| N2 | 1790619780 | 1790576580 | `fairford (overblown OR hoax OR "not a plot" OR "no plot" OR diesel OR fuel OR released OR bail OR "no explosives")`; `fairford` |
| N3 (3a) | 1791137460 | 1791094260 | `(france OR french OR paris) (riot OR riots) (immigrant OR immigrants OR migrant OR migrants OR muslim OR muslims)` |
| N3 (3b) | same | same | `(france OR french) (riot OR riots) ("french tradition" OR austerity OR "national sport")` |
| N4 | 1794958680 | 1794915480 | `iowa (army OR detonation OR detonate) lead`; `"lead azide"` |
| N5 | 1795117080 | 1795073880 | `asmongold (gta OR "gta 6" OR "gta vi") (women OR simp OR "simp simulator")` |
| N6 | 1790710860 | 1790667660 | `(iran OR irgc) letter (americans OR midterm OR midterms OR vote)` |

Epochs updated 2026-12-13 to constants v7's corrected t0 (N2, N5, N6 earlier); queries unchanged.
A search that X blocks is logged with `"blocked": true` (not as an empty result): it does not count as searched.
X search was blocked for the burner from ~3:05 PM EST Dec 12 (home feed loads; search returns "Something went
wrong"), so N2-N6 are pending.
