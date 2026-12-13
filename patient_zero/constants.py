"""Patient Zero study constants, version 9 (development; v1 set 2026-12-11 ~10:20 PM; v2 2026-12-11 ~10:30 PM: region
rule also matches country names and nationality words inside a link, e.g. "French police", "England and Wales";
v3 2026-12-11 ~10:45 PM: PLACEBOS added, the result of the seeded draw and Hasan screen, PILOT.md 3;
v4 2026-12-12: Oct 22 re-screen closed (no change); control roles (owner); prefilters as code; audience, comparison
group and event-study constants; prediction thresholds for PREDICTIONS.md;
v5 2026-12-13: Reddit option C (REDDIT-PLAN.md, owner "option c"): comparison lookback Sep 1-13, deciles from the
sitewide September index, samples 3,000 + 3,000; v5 values are appended below and override v4's;
v6 2026-12-13: review fixes A-G (REVIEW-FINDINGS.md, owner "go for it"), appended below, override earlier lines;
v7 2026-12-13: transcript corrections (first exposures N2, N5, N6; N5 creator event; N3 H4 phrase), T0_UTC, review-2
rule fixes, coding agreement thresholds; appended below, override earlier lines;
v8 2026-12-13: prefilter regexes widened where too narrow and bounded where they leaked (unit tests R1/R2);
v9 2026-12-13: how the coverage, recall, overall-H1 and salience rules are computed (tools/results.py)).
Design: DESIGN-DRAFT.md and PILOT.md. Hash pinned in constants_lock.py and checked at the start of every run
(owner rule). Change only with a dated note in LATEST.md and a new VERSION; never edit a constant in place.
FROZEN stays False until the owner freezes the pilot (after the predictions file and a fresh-clone review)."""
VERSION = 9
DECIDED_ON = "2026-12-13"
FROZEN = False

# ---- window (US Eastern calendar days, inclusive) ----
WINDOW = ("2026-09-14", "2026-12-09")       # 14 days before the first day 0 to 14 days after the last
EVENT_DAYS = 14                             # event study: days before and after day 0
TRANSCRIPT_SEARCH = ("2026-09-01", "2026-12-10")   # Hasan transcripts searched for first exposure / placebo screen

# ---- pilot narratives (PILOT.md 1). Day 0 = FIRST_EXPOSURE (owner, 2026-12-11). Times = seconds into the VOD. ----
# kind = the placebo match key (PILOT.md 3): (Wikipedia Current Events category set, region)
NARRATIVES = {
    "N1_flydubai": {"first_exposure": ("2026-09-30", "v2888285047", 760),
                    "creator_event": ("2026-09-30", "v2888285047", 12715),
                    "kind": ("law", "rest")},
    "N2_fairford": {"first_exposure": ("2026-09-28", "v2886521089", 8093),
                    "creator_event": ("2026-09-28", "v2886521089", 8300),
                    "kind": ("law", "europe")},
    "N3_france":   {"first_exposure": ("2026-10-04", "v2891901655", 1025),
                    "creator_event": ("2026-10-06", "v2893589665", 11778),
                    "kind": ("politics", "europe")},
    "N4_iowa":     {"first_exposure": ("2026-11-17", "v2931601927", 17162),
                    "creator_event": ("2026-11-20", "v2935213810", 8239),
                    "kind": ("domestic", "us")},
    "N5_asmongold_gta": {"first_exposure": ("2026-11-19", "v2934025082", 2696),
                         "creator_event": ("2026-11-25", "v2940591649", 3876),
                         "kind": ("drama", "any")},
    "N6_irgc_letter": {"first_exposure": ("2026-09-29", "v2887389052", 24380),
                       "creator_event": ("2026-09-29", "v2887389052", 24380),
                       "kind": ("intl", "any"), "reserve": True},
}

# ---- placebo procedure (PILOT.md 3) ----
PLACEBOS_PER_NARRATIVE = 2
PLACEBO_SEED = 20261211
LOOKBACK_DAYS = 28            # a story is "ongoing" (dropped) if its key link was a top-level item in the 28 days before its week
WEEK_START = "monday"         # pool week = Mon-Sun containing the narrative's first exposure
# Snapshot of Wikipedia's Current Events day pages (Aug 31-Oct 4, Oct 19-Nov 22 2026), fetched 2026-12-11 ~10:08 PM EST,
# stored in patient-zero-private data/wiki/current_events.json (revision ids inside).
WIKI_SNAPSHOT_SHA256 = "3f3d97476ddbb1d89a63d92839141eaa5a7293a2e9ed5f354d912bf5cc227bb2"

# Wikipedia Current Events headings grouped into the match categories.
CATEGORY_GROUPS = {
    "law": {"Law and crime"},
    "politics": {"Politics and elections"},
    "intl": {"International relations"},
    # Iowa (not in the portal): US stories outside war, diplomacy, sport and the arts
    "domestic": {"Law and crime", "Politics and elections", "Health and environment", "Disasters and accidents",
                 "Business and economy", "Science and technology"},
    # streamer drama: Wikipedia culture/tech items. Destiny's episode feed was dropped as a source on 2026-12-11: its
    # episodes that week (Nov 16-22) are debates and a creator handle with empty descriptions, not datable stories.
    "drama": {"Arts and culture", "Science and technology"},
}
# Region = decided by the first wiki link in the story's text (top line, then sub-items) that names a US or European
# place: exact match on the lists below, or (v2) one of REGION_WORDS appearing as a whole word inside the link.
US_LINKS = {"United States", "U.S.", "US", "American"}           # plus any link ending ", United States" or naming a state
US_STATES = {"Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado", "Connecticut", "Delaware", "Florida",
             "Georgia (U.S. state)", "Hawaii", "Idaho", "Illinois", "Indiana", "Iowa", "Kansas", "Kentucky", "Louisiana",
             "Maine", "Maryland", "Massachusetts", "Michigan", "Minnesota", "Mississippi", "Missouri", "Montana",
             "Nebraska", "Nevada", "New Hampshire", "New Jersey", "New Mexico", "New York (state)", "New York City",
             "North Carolina", "North Dakota", "Ohio", "Oklahoma", "Oregon", "Pennsylvania", "Rhode Island",
             "South Carolina", "South Dakota", "Tennessee", "Texas", "Utah", "Vermont", "Virginia", "Washington (state)",
             "West Virginia", "Wisconsin", "Wyoming", "Washington, D.C."}
EUROPE_LINKS = {"Albania", "Andorra", "Austria", "Belarus", "Belgium", "Bosnia and Herzegovina", "Bulgaria", "Croatia",
                "Cyprus", "Czech Republic", "Denmark", "Estonia", "Finland", "France", "Germany", "Greece", "Hungary",
                "Iceland", "Ireland", "Republic of Ireland", "Italy", "Kosovo", "Latvia", "Liechtenstein", "Lithuania",
                "Luxembourg", "Malta", "Moldova", "Monaco", "Montenegro", "Netherlands", "North Macedonia", "Norway",
                "Poland", "Portugal", "Romania", "Russia", "San Marino", "Serbia", "Slovakia", "Slovenia", "Spain",
                "Sweden", "Switzerland", "Ukraine", "United Kingdom", "England", "Scotland", "Wales", "Northern Ireland",
                "London", "Paris", "Berlin", "European Union", "European Commission", "European Parliament"}
REGION_WORDS = {
    "us": {"United States", "American", "U.S."},
    "europe": {"France", "French", "United Kingdom", "British", "England", "English", "Scotland", "Scottish", "Wales",
               "Welsh", "Germany", "German", "Netherlands", "Dutch", "Spain", "Spanish", "Italy", "Italian", "Poland",
               "Polish", "Ukraine", "Ukrainian", "Russia", "Russian", "Belgium", "Belgian", "Sweden", "Swedish", "Norway",
               "Norwegian", "Denmark", "Danish", "Finland", "Finnish", "Greece", "Greek", "Portugal", "Portuguese",
               "Ireland", "Irish", "Austria", "Austrian", "Switzerland", "Swiss", "Romania", "Romanian", "Hungary",
               "Hungarian", "Czech", "Slovakia", "Slovak", "Serbia", "Serbian", "Croatia", "Croatian", "Bulgaria",
               "Bulgarian", "Latvia", "Latvian", "Lithuania", "Lithuanian", "Estonia", "Estonian", "Bosnia", "Bosnian",
               "Albania", "Albanian", "Kosovo", "Moldova", "Moldovan", "Macedonia", "Macedonian", "Slovenia", "Slovenian",
               "European"},
}
REGION_UNKNOWN_GOES_TO = "rest"

# Hasan screen: a candidate is dropped if Hasan mentioned it at all in TRANSCRIPT_SEARCH (passing mentions included).
# Keywords per candidate: its wiki link targets minus country/region/generic links, matched case-insensitively as
# phrases in every transcript segment; each hit is read by hand and drops the candidate only if it is about that story.
# Walk the seeded shuffle of each pool in order; the first PLACEBOS_PER_NARRATIVE that pass are the placebos.
SCREEN_MAX_KEYWORDS = 4
GENERIC_LINKS = {"airstrike", "protest", "riot", "police", "arrest", "terrorism", "election", "court", "president",
                 "prime minister", "parliament", "government", "military", "law", "death", "murder", "fire", "flood",
                 "earthquake", "inflation", "tariff", "video game"}

# Placebos (v3): seeded order from tools/pick_placebos.py, walked in order through the Hasan screen
# (placebo/screen_keywords.json, hits read by hand). Dropped on the way: Apple outage (N4, N5: he covered it live Nov 17),
# Pattinson as Bond (N5: covered Nov 16); excluded as pilot/parent stories: Flydubai, French unrest, GTA VI release,
# PlayStation pre-release outage. Oct 22 re-screened on its Whisper transcript 2026-12-12: no placebo hit (v4 note).
PLACEBOS = {
    "N1_flydubai": ["wiki:2026-09-29:Crime in Mexico",                 # Mexico's Supreme Court strips Chihuahua's power to annul elections
                    "wiki:2026-10-01:Education in Mexico"],            # Torreon, Coahuila school knife attack
    "N2_fairford": ["wiki:2026-10-01:Sentencing Act 2026",             # England and Wales early prisoner release
                    "wiki:2026-09-28:Islamic State"],                  # Skopje raid on suspected Islamic State members
    "N3_france": ["wiki:2026-09-30:2026 Romanian political crisis",    # Romania's parliament rejects PM-designate Muresan
                  "wiki:2026-10-03:2026 Latvian parliamentary election"],
    "N4_iowa": ["wiki:2026-11-21:shootout",                            # Parma, Ohio baby-shower shootout
                "wiki:2026-11-16:Piper PA-24 Comanche"],               # Grand Canyon North Rim plane crash
    "N5_asmongold_gta": ["wiki:2026-11-22:63rd Golden Horse Awards",   # weak match for streamer drama (PILOT.md 3)
                         "wiki:2026-11-18:NASA"],                      # Voyager 1 reaches one light-day
    "N6_irgc_letter": ["wiki:2026-10-04:Nicaragua",                    # Nicaragua quits the Central American Parliament
                       "wiki:2026-10-01:European Commission"],         # EU halts payments to Sierra Leone over extradition
}

# ---- coding (PILOT.md 2) ----
RECALL_SAMPLE_PER_PLATFORM = 400   # random non-prefilter posts/comments per platform checked for missed mentions

# ======== v4 (2026-12-12) ========

# ---- controls (owner, 2026-12-12; PILOT.md 3) ----
CONTROL_PRIMARY = "comparison_group"   # same narrative among non-audience accounts: salience matched by construction
CONTROL_SECONDARY = "placebos"         # placebo volume always reported next to narrative volume

# ---- prefilters (PILOT.md 2 and 3, as code). Text = post title + body, or comment body; case-insensitive.
# A prefilter is a list of AND-groups: the text passes if every regex of ANY one group matches.
# Prefilters only filter: everything that passes is coded; recall checked with RECALL_SAMPLE_PER_PLATFORM.
NARRATIVE_PREFILTER = {
    "N1_flydubai": [[r"fly ?dubai"], [r"israel(i|'s)? ?(9[/ ]?11|nine.?eleven)"],
                    [r"\bdubai", r"pilot|cockpit|plane|flight"]],
    "N2_fairford": [[r"fair ?ford"], [r"\braf\b", r"plot|arrest|bomber"]],
    "N3_france":   [[r"\briot", r"france|french|paris|banlieue"], [r"banlieue"]],      # 3a and 3b coded on the same items
    "N4_iowa":     [[r"lead azide"], [r"\bazides?\b"], [r"\biowa", r"army|detonat|ammunition|munition|\blead\b"]],
    "N5_asmongold_gta": [[r"asmon"], [r"\bgta\b|grand theft auto", r"actress|lucia|voice act"]],
    "N6_irgc_letter": [[r"\birgc\b"], [r"revolutionary guard"], [r"\biran", r"\bletter", r"vote|voting|midterm"]],
}
# Placebos (written 2026-12-12 before any platform data; tighter than the transcript-screen keywords, which were
# built to catch any mention by Hasan, not to filter platform text).
PLACEBO_PREFILTER = {
    "wiki:2026-09-29:Crime in Mexico":       [[r"chihuahua", r"court|scjn|annul|election"]],
    "wiki:2026-10-01:Education in Mexico":   [[r"torre[oó]n"], [r"coahuila", r"school|stab|knife"]],
    "wiki:2026-10-01:Sentencing Act 2026":   [[r"early release"], [r"sentencing act"], [r"prisoners?", r"released early|freed early"]],
    "wiki:2026-09-28:Islamic State":         [[r"skopje"], [r"macedonia", r"raid|islamic state|\bisis\b|arrest"]],
    "wiki:2026-09-30:2026 Romanian political crisis": [[r"mure[sș]an"], [r"romania", r"prime minister|\bpm\b|parliament|government"]],
    "wiki:2026-10-03:2026 Latvian parliamentary election": [[r"saeima"], [r"latvia", r"election|vote|parliament"]],
    "wiki:2026-11-21:shootout":              [[r"\bparma\b", r"shoot|ohio"], [r"baby shower", r"shoot|gun"]],
    "wiki:2026-11-16:Piper PA-24 Comanche":  [[r"grand canyon", r"crash|plane|aircraft"], [r"piper comanche"], [r"north rim", r"crash|plane"]],
    "wiki:2026-11-22:63rd Golden Horse Awards": [[r"golden horse"]],
    "wiki:2026-11-18:NASA":                  [[r"voyager"], [r"light.?day"]],
    "wiki:2026-10-04:Nicaragua":             [[r"parlacen"], [r"nicaragua", r"central american parliament"]],
    "wiki:2026-10-01:European Commission":   [[r"sierra leone", r"\beu\b|european|payment|extradit"], [r"leijdekkers"]],
}
# Placebo coding: one code only, ABOUT (refers to that specific event) vs NOT (the country or topic in general).
# No stance: a placebo has no core claim. Placebo measures use all ABOUT items.

# ---- audience and comparison group (DESIGN-DRAFT 3). Reddit is the primary platform. ----
AUDIENCE_LOOKBACK = ("2026-07-20", "2026-09-13")   # the 8 weeks before WINDOW
AUDIENCE_SUBREDDITS = {"Hasan_Piker"}
AUDIENCE_MIN_COMMENTS = 3          # in AUDIENCE_LOOKBACK; drops one-off visitors from r/all
EXCLUDED_AUTHORS = {"[deleted]", "AutoModerator"}  # plus any account flagged by socialscope's bot list (reported)
AUDIENCE_SAMPLE = 5000             # accounts, seeded draw from all qualifying accounts
COMPARISON_POOL_SUBREDDITS = {"politics", "news", "worldnews", "LivestreamFail"}   # >= AUDIENCE_MIN_COMMENTS there in the lookback
COMPARISON_EXCLUDE = "any comment in AUDIENCE_SUBREDDITS during AUDIENCE_LOOKBACK"  # later visits during WINDOW are counted and reported, not dropped
COMPARISON_MATCH = "deciles of total Reddit comments in AUDIENCE_LOOKBACK, 1:1 within decile"
SAMPLE_SEED = 20261212
# Outcome = every post and comment by sampled accounts anywhere on Reddit in WINDOW (Arctic Shift by author).
# Bluesky: audience = accounts that replied to, quoted or reposted Hasan's account in AUDIENCE_LOOKBACK, only if he
# posted there in WINDOW (checked after predictions are committed); otherwise Bluesky is used for Q1a timing only.

# ---- event study (Q1b) ----
# t0 = first exposure as a UTC timestamp: VOD start (hub DB) + offset in NARRATIVES. Windows are exact hours from t0.
PRE_DAYS = 14                      # [t0 - 14 d, t0)
POST_DAYS = 7                      # [t0, t0 + 7 d) primary; days 0-14 reported
SMOOTH = 1                         # add-one on both counts before taking rates
MIN_POST_ITEMS = 10                # audience items in the post window; below this a narrative is "too few to call"
# rate ratio R = (post items / POST_DAYS + SMOOTH) / (pre items / PRE_DAYS + SMOOTH), per group;
# effect E = R_audience / R_comparison. Placebo check: R_audience(placebo) / R_comparison(placebo).
# Counted: Reddit comments (primary) and posts, reported separately; items = all coded on-topic (any stance);
# adoption (first STATES per account) reported alongside.
PRETREND_MAX = 1.5                 # audience rate in [t0-7d, t0) over [t0-14d, t0-7d): above this the pre-trend flags
BOOTSTRAP_DRAWS = 2000             # account-level bootstrap for E's 90% interval
BOOTSTRAP_SEED = 20261212

# ---- prediction thresholds (PREDICTIONS.md) ----
H1_MIN_GAP_HOURS = 12              # "he follows": the claim circulated on a platform >= 12 h before his first exposure
H2_EFFECT_MIN = 1.5                # "he amplifies": E >= 1.5 with the 90% interval above 1
H4_PHRASE_SHARE_MIN = 0.05         # share of audience items in [t0, t0+14 d) carrying one of his phrases
H4_PHRASE_BASE_MAX = 0.01          # the same phrases' share among audience items in the pre window
PLACEBO_NULL_BAND = (0.67, 1.5)    # a placebo's audience/comparison ratio inside this band = "no effect"
# H4 wording markers (Q1c), fixed 2026-12-12 from his transcripts only by the PILOT.md 2 rule (his phrases in the
# segment that are not in the clips he played). Tested on two narratives only: N2 and N3 (his counter, 3b).
H4_PHRASES = {
    "N2_fairford": [r"diesel thie(f|ves)", r"four lions"],
    "N3_france":   [r"french tradition", r"have you seen france"],
}
# Scoring cutoffs (PREDICTIONS.md 2-3). Counts are over N1-N5; N6 is reported, never counted.
H1_SUPPORT_MIN = 4                 # narratives that "follow" for H1 supported
H1_AGAINST_MAX = 2                 # at or below: against; in between: mixed
H2_SUPPORT_MIN = 3                 # narratives with H2 supported for H2 overall supported
H2_AGAINST_MAX = 1
PLACEBO_NULL_MIN = 10              # of 12 placebos inside PLACEBO_NULL_BAND (or too few to call)
PLACEBO_ABOVE_FAIL = 3             # placebos above the band that withdraw credit for H2
PLACEBO_SALIENCE_MIN = 9           # of 12 placebos with fewer audience items than their narrative (expected)
RECALL_MIN = 0.80                  # prefilter recall below this: rates are lower bounds, narrative not counted in H2
COVERAGE_GAP_MAX_HOURS = 24        # Reddit (Arctic Shift) gap in a t0 week above this: narrative dropped

# ======== v5 (2026-12-13): Reddit option C. These assignments override v4's; v4's lines stay above for the record. ====
# Why: the v4 comparison pool needed 8 weeks of r/politics, r/news, r/worldnews and July-August sitewide totals,
# which the PC doesn't have (REDDIT-PLAN.md). No outcome data had been read when this was decided.
AUDIENCE_SAMPLE = 3000             # was 5000: brings the outcome history pull near one day
COMPARISON_SAMPLE = 3000
COMPARISON_LOOKBACK = ("2026-09-01", "2026-09-13")   # pool = >= AUDIENCE_MIN_COMMENTS comments in COMPARISON_POOL_SUBREDDITS here
# Pool usernames come from Arctic Shift pulls of those subs for COMPARISON_LOOKBACK (authors only, tools/pull_reddit_c.py):
# the sitewide index holds salted hashes only, and an outcome history pull needs usernames.
COMPARISON_EXCLUDE = "any comment in AUDIENCE_SUBREDDITS during AUDIENCE_LOOKBACK"   # unchanged
COMPARISON_MATCH = ("deciles of total Reddit comments in COMPARISON_LOOKBACK (Sep 1-13), for BOTH groups, from the "
                    "sitewide September index; 1:1 within decile")
DECILE_SOURCE = "socialscope_data/sitewide/acts_2026-09_full (author = blake2b-64 keyed with the study salt, held on the server; read into memory only)"
DECILE_SOURCE_SHA256SUMS = "396ffa0395929f6a03f6d8d91cdcada0ac44ea6c5548515efbec199e5df93153"   # sha256 of its SHA256SUMS file
AUDIENCE_NOT_IN_INDEX = "accounts with no Sep 1-13 activity in the index form their own bottom stratum (decile 0) in both groups"
SAMPLE_SEED = 20261213

# ======== v6 (2026-12-13): review fixes A-G (REVIEW-FINDINGS.md; owner "go for it"). Override earlier lines. ========
# Decided before any outcome data was read (histories not yet pulled; nothing prefiltered, coded or scored).
# A. E on COUNTS (the v4 comment said counts, the formula added 1 per day to rates, which biased E upward):
#    R = ((post + SMOOTH) / POST_DAYS) / ((pre + SMOOTH) / PRE_DAYS) per group; E = R_audience / R_comparison.
SMOOTH = 0.5                       # added to each count (Haldane-Anscombe), not to rates
MIN_COMPARISON_ITEMS = 5           # comparison pre + post items below this: "too few to call" (as MIN_POST_ITEMS)
# Unsmoothed E is reported beside E whenever both pre counts are > 0.
# B. Pre-trend on the audience/comparison RATIO, on counts:
#    PT = [(aud_b + S)/(aud_a + S)] / [(cmp_b + S)/(cmp_a + S)], a = [t0-14d, t0-7d), b = [t0-7d, t0).
#    PT > PRETREND_MAX flags (H2 not credited). Audience pre items < MIN_PRE_ITEMS_PRETREND: "untestable" (reported,
#    does not block H2).
MIN_PRE_ITEMS_PRETREND = 10
# C. Breaking stories: secondary, reported only: audience share of all on-topic items in [news onset, t0) vs
#    [t0, t0 + SECONDARY_HOURS), with hourly counts plotted. News onset = earliest logged post or report of the event
#    (any stance, any source) in the lookup log; missing onset -> not computed.
SECONDARY_HOURS = 48
# D. Co-primary "spread" measure: E recomputed excluding r/Hasan_Piker for BOTH groups (EXCLUDE_FOR_SPREAD); reported
#    with its own H2-style verdict ("H2_spread") under the same thresholds. H2 itself is scored as predicted.
EXCLUDE_FOR_SPREAD = {"Hasan_Piker"}
# E. H1 "undetermined": a narrative whose X origin lookups could not be run (search blocked or not attempted) gets
#    verdict "undetermined", counted neither as follows nor as leads; H1's cutoffs are unchanged (so undetermined
#    narratives make "supported" harder, never easier).
# F. Recall per narrative: RECALL_PER_TARGET comments drawn (seed SAMPLE_SEED) from threads holding >= 1 passing item for
#    that target, among comments that pass no prefilter; recall estimate per narrative. RECALL_MIN unchanged.
RECALL_PER_TARGET = 100
# G. Ambiguities settled: (1) N3 keeps t0 = first exposure Oct 4 (owner rule, PILOT.md 1); the Oct 6 creator event is
#    reported as a sensitivity t0. (2) Placebos: "too few to call" are reported separately; the null holds if at least
#    PLACEBO_NULL_MIN of 12 are inside the band OR too few, AND fewer than PLACEBO_ABOVE_FAIL are above it; if more than
#    6 are too few, the placebo check is "untestable". (3) A narrative excluded by the early-stop rules counts as NOT
#    supported in every "x of 5". (4) H4 for a narrative is "untestable" if its audience pre-window has
#    < MIN_PRE_ITEMS_PRETREND items; "supported" also needs the comparison group's post-window phrase share <=
#    H4_PHRASE_BASE_MAX.
PLACEBO_UNTESTABLE_IF_TOO_FEW = 7

# ======== v7 (2026-12-13): transcript corrections + review-2 rule fixes + coding agreement. Override earlier lines. ====
# Decided before any outcome data was read (samples not drawn, histories not pulled, nothing coded or scored).
# 1. First exposures corrected from a full read of the transcripts (docs/path-to-stream-summary.md; each checked by
#    hand): the Dec 11 keyword search missed mentions that did not use the story's proper names.
#    N2: 1301 s (title rundown "UK terror plot foiled"), was 8093. N5: 1770 s, was 2696. N6: 4438 s, was 24380.
#    N5's voice-actress dispute is first on stream Nov 23 (v2938617081, 922 s), not Nov 25.
NARRATIVES = {**NARRATIVES,
    "N2_fairford": {**NARRATIVES["N2_fairford"], "first_exposure": ("2026-09-28", "v2886521089", 1301)},
    "N5_asmongold_gta": {**NARRATIVES["N5_asmongold_gta"], "first_exposure": ("2026-11-19", "v2934025082", 1770),
                         "creator_event": ("2026-11-23", "v2938617081", 922)},
    "N6_irgc_letter": {**NARRATIVES["N6_irgc_letter"], "first_exposure": ("2026-09-29", "v2887389052", 4438),
                       "creator_event": ("2026-09-29", "v2887389052", 4438)},
}
# t0 per narrative, UTC minute = Twitch VOD start (info.json "timestamp") + first-exposure offset. Scripts read t0 from
# here (review 2 finding 12: t0 used to live outside the pinned module).
VOD_START_UTC = {"v2888285047": "2026-09-30T19:04:39", "v2886521089": "2026-09-28T18:01:59", "v2891901655": "2026-10-04T17:53:57",
                 "v2931601927": "2026-11-17T18:52:29", "v2934025082": "2026-11-19T19:08:42", "v2887389052": "2026-09-29T18:27:09"}
T0_UTC = {"N1_flydubai": "2026-09-30T19:17", "N2_fairford": "2026-09-28T18:23", "N3_france": "2026-10-04T18:11",
          "N4_iowa": "2026-11-17T23:38", "N5_asmongold_gta": "2026-11-19T19:38", "N6_irgc_letter": "2026-09-29T19:41"}
N3_SENSITIVITY_T0_UTC = "2026-10-06T21:15"     # Oct 6 creator event (v2893589665 + 11778 s), reported only (v6 G1)
# 2. H4 phrases: "French tradition" is never said by him in any transcript Sep 1-Dec 10 (0 uses), so it was not a valid
#    marker under PILOT.md 2's rule. N3's marker is "have you seen France" alone (his words, once, Oct 4).
#    "most French thing" (9 uses) echoes a post he was reading: reported as exploratory, not scored.
H4_PHRASES = {"N2_fairford": [r"diesel thie(f|ves)", r"four lions"], "N3_france": [r"have you seen france"]}
H4_EXPLORATORY = {"N3_france": [r"most french thing"], "N5_asmongold_gta": [r"chud fatigue"]}
H4_MIN_POST_ITEMS = 10             # audience post-window items below this: H4 "untestable" for that narrative
# 3. Review-2 rule fixes (docs/reviews/2026-12-13-code-review-2.md findings 8-10, 15):
#    H3: ranks only narratives that are callable (not excluded, not too few to call). Ties get the worse rank for N4.
#        N4 not callable, or fewer than H3_MIN_CALLABLE callable narratives: "untestable". Against = N4 in the bottom two
#        of the callable set (the last one when only 3 are callable).
H3_MIN_CALLABLE = 3
#    H4 overall: "untestable" when no H4 narrative is testable; "against" only if at least one is testable and none is
#        supported. A missing comparison share (no comparison items) does not pass: that narrative is untestable.
#    H1: a platform origin found >= H1_MIN_GAP_HOURS before t0 is "follows" whatever else was or wasn't searched.
#        "undetermined" applies only when no qualifying origin was found AND X was not searched for that narrative; a
#        logged X search that was blocked (entry field "blocked": true) does not count as searched.
#    H2: a narrative whose comparison group has 0 post-window items is "too few to call" (E would be driven by the
#        smoothing constant alone).
# 4. Coding agreement (CODING.md; thresholds from the invented-item validation, tests/coder_validation):
AGREE_PER_NARRATIVE = 40           # second-pass items per narrative (all of them when fewer); placebos: AGREE_PER_PLACEBO
AGREE_PER_PLACEBO = 10
AGREE_SEED = 20261213
AGREE_ONTOPIC_KAPPA_MIN = 0.80     # per narrative, on-topic vs not: hard gate (below: dated rule clarification, recode)
AGREE_ONTOPIC_RAW_MIN = 0.95       # raw agreement floor on the same split (kappa is unstable when one class is rare)
AGREE_FIVEWAY_KAPPA_MIN = 0.70     # per narrative, five codes: reported; below it, stance-based measures get a warning
CODER_MODEL = "opus"               # resolved model id is recorded on every coded line

# ======== v8 (2026-12-13): prefilters, from the unit tests (tests/FINDINGS.md R1, R2). Override earlier lines. ========
# Before anything was prefiltered. Too narrow (R2): hyphen/space variants and the placebo's own name. Too broad (R1):
# substring leaks fixed with word boundaries. Broad-but-on-topic terms (asmon, voyager, azide) stay broad on purpose:
# the coder sorts them (on-topic vs not was 180/180 on the invented set) and recall matters more than coding volume.
NARRATIVE_PREFILTER = {
    "N1_flydubai": [[r"fly ?dubai"], [r"israel(i|'s)? ?(9[-/ ]?11|nine.?eleven)"], [r"\bfz ?1073\b"],
                    [r"\bdubai", r"\b(pilot|co-?pilot|cockpit|planes?|flight)\b"]],
    "N2_fairford": [[r"\bfair ?ford\b(?! (dealer|motor|truck))"], [r"\b(raf|r\.a\.f\.)\b", r"\b(plot|arrest\w*|bomber|base)\b"]],
    "N3_france":   [[r"\briot", r"\b(france|french|paris|banlieue)"], [r"\bbanlieue"]],
    "N4_iowa":     [[r"lead[- ]azide"], [r"\bazides?\b"], [r"\biowa", r"\b(army|detonat\w*|ammunition|munitions?)\b"],
                    [r"\biowa", r"(shower\w*|rain\w*) (of )?lead\b|\blead (poison\w*|contamina\w*|dust|plume|exposure|fallout)"]],
    "N5_asmongold_gta": [[r"\basmon"], [r"\bgta ?(6|vi|six)?\b|grand theft auto", r"\b(actress|lucia|mandy|voice act\w*)\b"]],
    "N6_irgc_letter": [[r"\birgc\b"], [r"revolutionary guard"], [r"\b(iran\w*|tehran)\b", r"\bletter", r"\b(vot(e|es|ed|ers?|ing)|midterms?)\b"]],
}
PLACEBO_PREFILTER = {
    "wiki:2026-09-29:Crime in Mexico":       [[r"\bchihuahua\b", r"\b(courts?|scjn|annul\w*|elections?|ruling)\b"]],
    "wiki:2026-10-01:Education in Mexico":   [[r"torre[oó]n"], [r"\bcoahuila\b", r"\b(school|stab\w*|knife)\b"]],
    "wiki:2026-10-01:Sentencing Act 2026":   [[r"early.?release", r"\b(prison\w*|sentenc\w*|england|wales|inmates?|scheme)\b"], [r"sentencing act"],
                                              [r"\bprisoners?\b", r"released early|freed early"]],
    "wiki:2026-09-28:Islamic State":         [[r"\bskopje\b"], [r"\bmacedonia\w*", r"\b(raids?|islamic state|isis|arrest\w*)\b"]],
    "wiki:2026-09-30:2026 Romanian political crisis": [[r"mure[sș]an"], [r"\bromania\w*", r"\b(prime minister|pm-designate|parliament|government)\b"]],
    "wiki:2026-10-03:2026 Latvian parliamentary election": [[r"\bsaeima\b"], [r"\blatvia\w*", r"\b(elections?|vot(e|es|ed|ing)|parliament\w*)\b"]],
    "wiki:2026-11-21:shootout":              [[r"\bparma\b", r"\b(shooting|shootout|ohio)\b"], [r"baby.?shower", r"\b(shooting|shootout|shots? fired|guns?|gunfire|gunman)\b"]],
    "wiki:2026-11-16:Piper PA-24 Comanche":  [[r"grand canyon", r"\b(crash\w*|planes?|aircraft)\b"], [r"piper (pa-?24 )?comanche"],
                                              [r"north rim", r"\b(crash\w*|planes?)\b"]],
    "wiki:2026-11-22:63rd Golden Horse Awards": [[r"golden horse\b(?!shoe)"]],
    "wiki:2026-11-18:NASA":                  [[r"(?<!trek )(?<!trek: )\bvoyager\b"], [r"\blight[- ]day\b"]],
    "wiki:2026-10-04:Nicaragua":             [[r"\bparlacen\b"], [r"\bnicaragua", r"central american parliament"]],
    "wiki:2026-10-01:European Commission":   [[r"sierra leone", r"\b(eu|europe\w*|payments?|funds?|funding|extradit\w*)\b"], [r"leijdekkers"]],
}

# ======== v9 (2026-12-13): how the remaining pre-registered rules are computed (tools/results.py). ========
# Before any outcome data was read. No threshold changes; these settle what "coverage gap", "recall", the overall H1
# verdict and "salience" are computed on, which PREDICTIONS.md left open.
# Coverage (PREDICTIONS 3): the largest gap, in hours, between consecutive items (posts + comments, both groups pooled,
# sampled accounts only) inside each narrative's scoring window [t0 - PRE_DAYS, t0 + EVENT_DAYS); the window's own
# edges count as items, so a silent start or end is a gap too. Above COVERAGE_GAP_MAX_HOURS: the narrative is dropped.
COVERAGE_WINDOW = "scoring"        # [t0 - PRE_DAYS, t0 + EVENT_DAYS)
# Recall (PREDICTIONS 3, v6 F): recall = P / (P + M), P = passing comments coded on-topic for the narrative (both groups,
# whole pull window), M = (share of the coded per-target recall sample that is on-topic) x (number of non-passing
# comments in that narrative's hit threads, counts.json). Uncoded sample items are left out of the share. Below
# RECALL_MIN: rates are lower bounds and the narrative is excluded from the H2 count (counted as not supported, v6 G3).
# Narratives with no recall sample (no hit threads) get recall None and are not excluded on recall.
RECALL_METHOD = "hit_threads"
# H1 overall (PREDICTIONS H1, v6 E): the verdict uses the cutoffs as written with "undetermined" counted as neither;
# the output also gives the verdict if every undetermined narrative had gone each way, and is marked "provisional"
# when those two differ. Only the as-written verdict is scored.
# Salience: "expected weakness confirmed" when fewer_items_than_narrative >= PLACEBO_SALIENCE_MIN (item counts in
# score.py's aud_items_all: on-topic audience comments, sampled accounts, whole pull window).
