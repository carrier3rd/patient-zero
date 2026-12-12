"""Patient Zero study constants, version 3 (development; v1 set 2026-12-11 ~10:20 PM; v2 2026-12-11 ~10:30 PM: region
rule also matches country names and nationality words inside a link, e.g. "French police", "England and Wales";
v3 2026-12-11 ~10:45 PM: PLACEBOS added, the result of the seeded draw and Hasan screen, PILOT.md 3).
Design: DESIGN-DRAFT.md and PILOT.md. Hash pinned in constants_lock.py and checked at the start of every run
(owner rule). Change only with a dated note in LATEST.md and a new VERSION; never edit a constant in place.
FROZEN stays False until the owner freezes the pilot (after the predictions file and a fresh-clone review)."""
VERSION = 3
DECIDED_ON = "2026-12-11"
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
# PlayStation pre-release outage. To re-screen once the full Oct 22 transcript is on the hub (captions screened so far).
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
