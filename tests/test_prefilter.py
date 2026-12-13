"""Unit tests for tools/prefilter.py and the prefilter regexes in constants v6. Invented text only.

  <venv>/python -I -m unittest discover -s tests -v

Three kinds of regex test:
  MUST / MUST_NOT       what the filters are for; these pass.
  SURPRISING_PASS       unrelated text that passes today (too broad). Asserted as it IS, so a tightened regex shows up
                        here; listed in tests/FINDINGS.md. Broad filters cost coding work, not correctness.
  on-topic text that is missed (too narrow): written as failing tests, marked `# EXPOSES BUG:`; these lose recall.
"""
import json, os, shutil, sys, tempfile, unittest, warnings, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
from patient_zero import constants as C  # noqa: E402
import prefilter  # noqa: E402

F = prefilter.compile_filters()
NASA = "wiki:2026-11-18:NASA"
MEXICO_COURT = "wiki:2026-09-29:Crime in Mexico"
TORREON = "wiki:2026-10-01:Education in Mexico"
SENTENCING = "wiki:2026-10-01:Sentencing Act 2026"
SKOPJE = "wiki:2026-09-28:Islamic State"
ROMANIA = "wiki:2026-09-30:2026 Romanian political crisis"
LATVIA = "wiki:2026-10-03:2026 Latvian parliamentary election"
PARMA = "wiki:2026-11-21:shootout"
PIPER = "wiki:2026-11-16:Piper PA-24 Comanche"
GOLDEN_HORSE = "wiki:2026-11-22:63rd Golden Horse Awards"
NICARAGUA = "wiki:2026-10-04:Nicaragua"
SIERRA_LEONE = "wiki:2026-10-01:European Commission"


def setUpModule():
    warnings.simplefilter("ignore", ResourceWarning)


def ok(target, text):
    return prefilter.passes(text, F[target])


MUST = {
    "N1_flydubai": ["flying flydubai next week", "Fly Dubai flight 1073", "they are calling it an Israeli 9/11",
                    "Israel's nine-eleven", "the Dubai cockpit attack", "that plane out of DUBAI"],
    "N2_fairford": ["the RAF bomber plot", "RAF Fairford", "arrests at fair ford", "four arrested near the RAF base",
                    "FAIRFORD was overblown"],
    "N3_france": ["riots in France", "French rioters", "Paris is burning again, riot police everywhere",
                  "the banlieues", "rioting in the banlieue", "RIOTS across french cities"],
    "N4_iowa": ["lead azide", "they detonate azides out there", "the Iowa Army Ammunition Plant",
                "showering lead on Iowans", "Iowa: the army is detonating munitions"],
    "N5_asmongold_gta": ["asmongold rant", "asmon is malding", "GTA VI Lucia actress",
                         "the Grand Theft Auto voice actor dispute", "Asmongold got banned again"],
    "N6_irgc_letter": ["the IRGC letter", "Revolutionary Guards statement", "Iranian letter about the midterms",
                       "Iran wrote letters to voters", "Iran's letter on voting"],
    MEXICO_COURT: ["Chihuahua court ruling", "SCJN strips Chihuahua of the power", "Chihuahua can no longer annul results",
                   "the Chihuahua election case"],
    TORREON: ["Torreón attack", "TORREÓN", "torreon stabbing", "Coahuila school stabbing", "knife attack in Coahuila"],
    SENTENCING: ["the early release scheme", "Sentencing Act 2026", "prisoners freed early",
                 "thousands of prisoners released early", "a prisoner was released early"],
    SKOPJE: ["Skopje raid", "North Macedonia ISIS arrests", "raid in Macedonia", "Macedonian police arrest suspects"
             " in Macedonia", "Islamic State cell found in Macedonia"],
    ROMANIA: ["Mureșan rejected", "Muresan loses the vote", "Romanian parliament votes", "Romania's prime minister",
              "Romania has no government again"],
    LATVIA: ["Saeima election", "Latvia votes", "Latvian parliament", "the election in Latvia"],
    PARMA: ["Parma, Ohio", "the Parma shooting", "baby shower shooting", "gunfire at a baby shower"],
    PIPER: ["Grand Canyon plane crash", "north rim crash", "piper comanche", "aircraft down in the Grand Canyon",
            "small plane lost near the North Rim"],
    GOLDEN_HORSE: ["Golden Horse Awards", "the 63rd golden horse", "won a Golden Horse"],
    NASA: ["voyager", "Voyager 1", "one light-day from Earth", "a full light day away", "VOYAGER probe"],
    NICARAGUA: ["Parlacen", "Nicaragua quits the Central American Parliament",
                "the Central American Parliament loses Nicaragua"],
    SIERRA_LEONE: ["Sierra Leone EU payments", "Leijdekkers", "Sierra Leone refuses to extradite him",
                   "European funds for Sierra Leone frozen"],
}
MUST_NOT = {
    "N1_flydubai": ["Dubai is hot", "Abu Dhabi flight", "the Israeli September 11", "hijacked plane with 180 Israelis",
                    "a pilot and a cockpit, no city named"],
    "N2_fairford": ["RAF pilots are great", "the raffle plot", "draft plot", "the airbase arrests in Gloucestershire",
                    "a fair deal on a ford"],
    "N3_france": ["protests in Paris turned violent", "a patriot from France", "unrest in Marseille", "riots in Leeds",
                  "France is lovely"],
    "N4_iowa": ["Iowa is cold", "leading in Iowa", "the army is detonating explosives near Middletown",
                "polyazides", "lead poisoning in Flint"],
    "N5_asmongold_gta": ["GTA is fun", "zack hoyt on gta 6", "the actress from the new Rockstar game",
                         "Lucia is a great name", "gta 6 trailer"],
    "N6_irgc_letter": ["Iran sent a letter", "a letter about voting", "the pirgc", "Tehran's ambassador on the midterms",
                       "midterm voting starts"],
    MEXICO_COURT: ["chihuahua puppy", "Mexico's supreme court on annulling elections", "Sonora court ruling"],
    TORREON: ["Coahuila is in Mexico", "school knife attack in Mexico", "the torre on the hill"],
    SENTENCING: ["prisoners released", "inmates let out early in England", "an early start", "the new sentencing rules"],
    SKOPJE: ["Macedonia is pretty", "Islamic State cell", "an ISIS raid in Syria"],
    ROMANIA: ["Romania is nice", "Bucharest political crisis", "the prime minister resigned"],
    LATVIA: ["Latvia is cold", "Riga goes to the polls", "the election in Lithuania"],
    PARMA: ["Parma ham", "baby shower", "a shooting in Cleveland, Ohio", "parmalat shooting"],
    PIPER: ["Grand Canyon hike", "a plane crash in Ohio", "the north rim is closed", "Piper Cherokee"],
    GOLDEN_HORSE: ["golden retriever and horse", "Taiwan film awards", "goldenhorse"],
    NASA: ["NASA budget", "lightyear", "daylight", "a light-year away", "voyage of discovery"],
    NICARAGUA: ["Nicaragua", "Central American Parliament", "Ortega pulls out of regional parliament"],
    SIERRA_LEONE: ["Sierra Leone is in Africa", "EU halts payments", "extradition from Dubai"],
}
# v8: which SURPRISING_PASS texts still pass (pinned; the others are blocked by word boundaries)
STILL_PASS_V8 = {
    ('N1_flydubai', 'the pilot episode was set in Dubai'),
    ('N1_flydubai', 'call Israel 911'),
    ('N2_fairford', 'Raf Simons plot twist'),
    ('N2_fairford', 'Red Army Faction (RAF) members were arrested'),
    ('N2_fairford', 'he went into cardiac arrest during the RAF flypast'),
    ('N3_france', 'Riot Games shut the French server'),
    ('N3_france', 'what a riot, pass the french fries'),
    ('N4_iowa', 'sodium azide in airbags'),
    ('N4_iowa', 'the Salvation Army in Iowa City'),
    ('N5_asmongold_gta', 'Asmongold reacts to a cooking video'),
    ('wiki:2026-10-01:Sentencing Act 2026', 'Hamas prisoners were released early this morning'),
    ('wiki:2026-09-30:2026 Romanian political crisis', 'Gheorghe Muresan was 7 ft 7'),
    ('wiki:2026-09-30:2026 Romanian political crisis', 'the Romanian government site is down'),
    ('wiki:2026-11-16:Piper PA-24 Comanche', 'my crash course in geology at the Grand Canyon'),
    ('wiki:2026-11-18:NASA', 'a light day at work'),
    ('wiki:2026-11-18:NASA', 'Bud Light day drinking'),
    ('wiki:2026-10-01:European Commission', "Sierra Leone's payment system"),
    ('wiki:2026-10-01:European Commission', 'Sierra Leone beat a European side'),
}
# Unrelated text that passed under v4-v7. (target, text, why)
SURPRISING_PASS = [
    ("N1_flydubai", "Dubai is the richest city on the planet", "`plane` matches inside 'planet'"),
    ("N1_flydubai", "the pilot episode was set in Dubai", "`pilot` any sense"),
    ("N1_flydubai", "call Israel 911", "`israel ?9[/ ]?11` matches 'Israel 911'"),
    ("N2_fairford", "that's a fair Ford dealership price", "`fair ?ford` matches 'fair Ford'"),
    ("N2_fairford", "Raf Simons plot twist", "`\\braf\\b` is also a first name; `plot` any sense"),
    ("N2_fairford", "Red Army Faction (RAF) members were arrested", "another RAF"),
    ("N2_fairford", "he went into cardiac arrest during the RAF flypast", "`arrest` matches 'cardiac arrest'"),
    ("N3_france", "the riot on Jan 6 was nothing in comparison", "`paris` matches inside 'comparison'"),
    ("N3_france", "Riot Games shut the French server", "`\\briot` matches Riot Games"),
    ("N3_france", "what a riot, pass the french fries", "figurative 'riot' + 'french fries'"),
    ("N4_iowa", "sodium azide in airbags", "`\\bazides?\\b` matches any azide chemistry"),
    ("N4_iowa", "Iowa caucus: Trump takes the lead", "`\\biowa` + `\\blead\\b` (the verb / a poll lead)"),
    ("N4_iowa", "that smarmy Iowa senator", "`army` matches inside 'smarmy'"),
    ("N4_iowa", "the Salvation Army in Iowa City", "`army` any army"),
    ("N5_asmongold_gta", "surface plasmon resonance", "`asmon` matches inside 'plasmon'"),
    ("N5_asmongold_gta", "jasmonic acid in plants", "`asmon` matches inside 'jasmonic'"),
    ("N5_asmongold_gta", "Asmongold reacts to a cooking video", "any Asmongold mention, GTA or not (by design?)"),
    (MEXICO_COURT, "my chihuahua is the best selection", "`election` matches inside 'selection'"),
    (MEXICO_COURT, "my chihuahua barked in the courtyard", "`court` matches inside 'courtyard'"),
    (TORREON, "Coahuila's unstable economy", "`stab` matches inside 'unstable'"),
    (SENTENCING, "early release of the album", "`early release` any sense"),
    (SENTENCING, "GTA VI early release date leak", "`early release` any sense (and a pilot-narrative topic)"),
    (SENTENCING, "Hamas prisoners were released early this morning", "any prisoner release"),
    (SKOPJE, "Macedonia is afraid", "`raid` matches inside 'afraid'"),
    (SKOPJE, "Alexander of Macedonia raided Persia", "ancient Macedonia"),
    (ROMANIA, "arrived in Romania at 5 pm", "`\\bpm\\b` matches a clock time"),
    (ROMANIA, "Gheorghe Muresan was 7 ft 7", "`mure[sș]an` is a common surname (the NBA player)"),
    (ROMANIA, "the Romanian government site is down", "any Romanian government mention"),
    (LATVIA, "a devoted Latvian fan", "`vote` matches inside 'devoted'"),
    (LATVIA, "Latvia's Eurovision selection", "`election` matches inside 'selection'"),
    (PARMA, "baby shower photo shoot", "`shoot` matches 'photo shoot'"),
    (PARMA, "our baby shower has begun", "`gun` matches inside 'begun'"),
    (PARMA, "Parma shoot on goal in Serie A", "Parma the football club"),
    (PIPER, "the Grand Canyon is the best place on the planet", "`plane` matches inside 'planet'"),
    (PIPER, "my crash course in geology at the Grand Canyon", "`crash` any sense"),
    (GOLDEN_HORSE, "the Golden Horseshoe region of Ontario", "`golden horse` matches inside 'Golden Horseshoe'"),
    (NASA, "Star Trek: Voyager", "`voyager` any Voyager"),
    (NASA, "a light day at work", "`light.?day` any sense"),
    (NASA, "our flight day", "`light.?day` matches inside 'flight day'"),
    (NASA, "Bud Light day drinking", "`light.?day`"),
    (NASA, "twilight days", "`light.?day` matches inside 'twilight days'"),
    (SIERRA_LEONE, "Sierra Leone's payment system", "`payment` any sense"),
    (SIERRA_LEONE, "Sierra Leone beat a European side", "`european` any sense"),
]


class RegexTables(unittest.TestCase):
    def test_tables_cover_every_target(self):
        every = set(C.NARRATIVES) | {p for ps in C.PLACEBOS.values() for p in ps}
        self.assertEqual(set(F), every)
        self.assertEqual(set(MUST), every)
        self.assertEqual(set(MUST_NOT), every)
        for k in every:
            self.assertGreaterEqual(len(MUST[k]), 3, k)
            self.assertGreaterEqual(len(MUST_NOT[k]), 3, k)

    def test_must_pass(self):
        for k, texts in MUST.items():
            for t in texts:
                with self.subTest(target=k, text=t):
                    self.assertTrue(ok(k, t))

    def test_must_not_pass(self):
        for k, texts in MUST_NOT.items():
            for t in texts:
                with self.subTest(target=k, text=t):
                    self.assertFalse(ok(k, t))

    def test_matching_is_case_insensitive(self):
        for k, texts in MUST.items():
            for t in texts:
                with self.subTest(target=k, text=t):
                    self.assertTrue(ok(k, t.upper()))
                    self.assertTrue(ok(k, t.lower()))

    def test_and_group_needs_every_regex(self):
        self.assertFalse(ok("N1_flydubai", "Dubai"))
        self.assertFalse(ok("N1_flydubai", "pilot"))
        self.assertTrue(ok("N1_flydubai", "pilot ... Dubai"))            # order does not matter
        self.assertFalse(ok("N6_irgc_letter", "Iran letter"))            # 2 of 3
        self.assertTrue(ok("N6_irgc_letter", "Iran letter vote"))

    def test_passes_with_no_groups_is_false(self):
        self.assertFalse(prefilter.passes("anything", []))

    def test_surprisingly_broad_matches_today(self):
        """FINDINGS R1, after constants v8 (2026-12-13): the substring leaks are blocked; the rest still pass on
        purpose (broad-but-on-topic terms are left to the coder) and are pinned here."""
        still = STILL_PASS_V8
        for k, t, why in SURPRISING_PASS:
            with self.subTest(target=k, text=t, why=why):
                self.assertEqual(ok(k, t), (k, t) in still)

    # ---- too narrow: on-topic wording that is missed (recall) ----
    def test_n1_israels_9_11_with_a_hyphen(self):
        # EXPOSES BUG: `israel(i|'s)? ?(9[/ ]?11|nine.?eleven)` allows "9/11", "9 11", "911" and "nine-eleven" but not
        # "9-11" (FINDINGS R2).
        self.assertTrue(ok("N1_flydubai", "Israel's 9-11 moment"))

    def test_piper_pa24_comanche_by_its_own_name(self):
        # EXPOSES BUG: `piper comanche` cannot match the aircraft's name as written in the placebo's own id,
        # "Piper PA-24 Comanche" (FINDINGS R2).
        self.assertTrue(ok(PIPER, "a Piper PA-24 Comanche went down near the North Rim"))

    def test_sentencing_early_release_with_a_hyphen(self):
        # EXPOSES BUG: `early release` misses "early-release" (FINDINGS R2).
        self.assertTrue(ok(SENTENCING, "the early-release scheme in England and Wales"))

    def test_parma_baby_shower_with_a_hyphen(self):
        # EXPOSES BUG: `baby shower` misses "baby-shower"; the event's usual headline wording fails without "Parma"
        # (FINDINGS R2).
        self.assertTrue(ok(PARMA, "the Ohio baby-shower shootout"))


# ---------------------------------------------------------------------------------------------------------------
# main()
# ---------------------------------------------------------------------------------------------------------------
DAY0 = 1790000000            # 2026-09-21 UTC, mid-day


def comment(i, body, link="t3_plain", sub="politics", t=DAY0, author="u1"):
    return {"id": f"c{i}", "author": author, "subreddit": sub, "link_id": link, "created_utc": t, "body": body}


def post(i, title, selftext="", sub="politics", t=DAY0, author="u1"):
    return {"id": f"p{i}", "author": author, "subreddit": sub, "created_utc": t, "title": title, "selftext": selftext}


class MainCase(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="pz_prefilter_")
        self.addCleanup(shutil.rmtree, self.d, True)
        self.hist, self.out = os.path.join(self.d, "hist"), os.path.join(self.d, "coding")

    def write(self, data, status="2026-12-13T12:00:00  DONE all groups\n", hist=None):
        """data: {(group, kind): [rows]}; every missing (group, kind) gets an empty file."""
        hist = hist or self.hist
        for g in ("audience", "comparison"):
            os.makedirs(os.path.join(hist, g), exist_ok=True)
            for kind in ("posts", "comments"):
                rows = data.get((g, kind), [])
                with zipfile.ZipFile(os.path.join(hist, g, f"{g}_{kind}.zip"), "w") as z:
                    z.writestr(f"{g}_{kind}.jsonl", "".join(json.dumps(r) + "\n" if isinstance(r, dict) else r
                                                           for r in rows))
        if status is not None:
            with open(os.path.join(hist, "STATUS.txt"), "w", encoding="utf-8") as f:
                f.write(status)

    def run_main(self, allow_partial=False, hist=None, out=None):
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()):
            prefilter.main(hist or self.hist, out or self.out, allow_partial)

    def jsonl(self, name, out=None):
        with open(os.path.join(out or self.out, name), encoding="utf-8") as f:
            return [json.loads(x) for x in f]

    def counts(self):
        with open(os.path.join(self.out, "counts.json"), encoding="utf-8") as f:
            return json.load(f)


class PartialPullGuard(MainCase):
    DATA = {("audience", "comments"): [comment(1, "flydubai pilot")]}

    def test_refuses_without_status_file(self):
        self.write(self.DATA, status=None)
        with self.assertRaises(SystemExit) as cm:
            self.run_main()
        self.assertIn("refusing to prefilter a partial pull", str(cm.exception))
        self.assertFalse(os.path.exists(self.out))

    def test_refuses_while_running_stopped_or_crashed(self):
        for st in ("2026-12-13T12:00:00  RUNNING comparison: 10/3000 accounts done at start (pid 1)\n",
                   "2026-12-13T12:00:00  STOPPED audience: 2990/3000 done (120/h); rerun to resume\n",
                   "2026-12-13T12:00:00  CRASHED: OSError (rerun to resume)\n", ""):
            with self.subTest(status=st):
                self.write(self.DATA, status=st)
                with self.assertRaises(SystemExit):
                    self.run_main()

    def test_refuses_when_only_the_first_group_is_done(self):
        self.write(self.DATA, status="2026-12-13T12:00:00  DONE audience: 3000/3000\n")
        with self.assertRaises(SystemExit):
            self.run_main()
        self.assertFalse(os.path.exists(self.out))

    def test_runs_when_done(self):
        self.write(self.DATA)
        self.run_main()
        self.assertEqual(len(self.jsonl("items.jsonl")), 1)

    def test_allow_partial_overrides(self):
        self.write(self.DATA, status=None)
        self.run_main(allow_partial=True)
        self.assertEqual(len(self.jsonl("items.jsonl")), 1)

    def test_pin_mismatch_stops_the_run(self):
        self.write(self.DATA)
        old = prefilter.L.CONSTANTS_SHA256
        prefilter.L.CONSTANTS_SHA256 = "0" * 64
        try:
            with self.assertRaises(SystemExit):
                self.run_main()
        finally:
            prefilter.L.CONSTANTS_SHA256 = old

    def test_a_missing_history_file_stops_the_run(self):
        # EXPOSES BUG: prefilter.read() (prefilter.py:43-44) returns nothing for a file that does not exist, so a
        # "DONE all groups" folder with a missing or misplaced zip is prefiltered as if that group had no items, with
        # exit code 0 (FINDINGS B4). pull_histories' docstring names a different path (<hist>/<group>_posts.zip).
        self.write(self.DATA)
        os.remove(os.path.join(self.hist, "comparison", "comparison_comments.zip"))
        with self.assertRaises((SystemExit, FileNotFoundError)):
            self.run_main()


class Items(MainCase):
    def test_item_fields(self):
        self.write({("audience", "comments"): [comment(1, "flydubai pilot", sub="news", author="alice", t=DAY0 + 5)]})
        self.run_main()
        self.assertEqual(self.jsonl("items.jsonl"), [
            {"id": "c1", "group": "audience", "author": "alice", "kind": "comments", "created_utc": DAY0 + 5,
             "subreddit": "news", "target": "N1_flydubai", "text": "flydubai pilot"}])
        self.assertFalse(os.path.exists(os.path.join(self.out, "items.jsonl.tmp")))

    def test_item_passing_two_targets_is_written_twice(self):
        self.write({("audience", "comments"): [comment(1, "asmongold on the flydubai thing")]})
        self.run_main()
        items = self.jsonl("items.jsonl")
        self.assertEqual([i["id"] for i in items], ["c1", "c1"])
        self.assertEqual({i["target"] for i in items}, {"N1_flydubai", "N5_asmongold_gta"})
        c = self.counts()
        self.assertEqual(c["items_read"], 1)
        self.assertEqual(c["per_target"], {"N1_flydubai": {"audience_comments": 1},
                                           "N5_asmongold_gta": {"audience_comments": 1}})

    def test_item_passing_a_narrative_and_a_placebo(self):
        self.write({("comparison", "comments"): [comment(1, "voyager and the IRGC")]})
        self.run_main()
        self.assertEqual({i["target"] for i in self.jsonl("items.jsonl")}, {"N6_irgc_letter", "wiki:2026-11-18:NASA"})

    def test_two_groups_of_one_target_write_one_line(self):
        self.write({("audience", "comments"): [comment(1, "flydubai: the Dubai pilot, an Israeli 9/11")]})
        self.run_main()
        self.assertEqual(len(self.jsonl("items.jsonl")), 1)

    def test_posts_use_title_plus_selftext(self):
        self.write({("audience", "posts"): [
            post(1, "What happened in Dubai?", "The pilot was attacked."),      # AND-group split over title and body
            post(2, "flydubai", ""),                                            # title only
            post(3, "a question", "about asmongold"),                           # selftext only
            dict(post(4, "nothing", "nothing"), body="flydubai"),               # a post's "body" field is not read
            {"id": "p5", "author": "u", "subreddit": "politics", "created_utc": DAY0, "title": "voyager",
             "selftext": None}]})
        self.run_main()
        items = {i["id"]: i for i in self.jsonl("items.jsonl")}
        self.assertEqual(set(items), {"p1", "p2", "p3", "p5"})
        self.assertEqual(items["p1"]["text"], "What happened in Dubai?\nThe pilot was attacked.")
        self.assertEqual(items["p1"]["kind"], "posts")
        self.assertEqual(items["p5"]["text"], "voyager\n")

    def test_comments_use_body_only(self):
        self.write({("audience", "comments"): [dict(comment(1, "nothing"), title="flydubai", selftext="flydubai"),
                                               dict(comment(2, None))]})
        self.run_main()
        self.assertEqual(self.jsonl("items.jsonl"), [])

    def test_a_phrase_does_not_match_across_the_title_selftext_break(self):
        self.write({("audience", "posts"): [post(1, "we fly", "dubai is far")]})   # `fly ?dubai`: the break is "\\n"
        self.run_main()
        self.assertEqual(self.jsonl("items.jsonl"), [])

    def test_groups_and_kinds_are_labelled(self):
        self.write({("audience", "comments"): [comment(1, "voyager")], ("audience", "posts"): [post(1, "voyager")],
                    ("comparison", "comments"): [comment(2, "voyager")], ("comparison", "posts"): [post(2, "voyager")]})
        self.run_main()
        self.assertEqual([(i["group"], i["kind"]) for i in self.jsonl("items.jsonl")],
                         [("audience", "posts"), ("audience", "comments"), ("comparison", "posts"),
                          ("comparison", "comments")])
        self.assertEqual(self.counts()["per_target"]["wiki:2026-11-18:NASA"],
                         {"audience_posts": 1, "audience_comments": 1, "comparison_posts": 1, "comparison_comments": 1})

    def test_non_ascii_text_survives(self):
        self.write({("audience", "comments"): [comment(1, "ataque en Torreón, qué horror")]})
        self.run_main()
        items = self.jsonl("items.jsonl")
        self.assertEqual(items[0]["text"], "ataque en Torreón, qué horror")
        self.assertEqual(items[0]["target"], "wiki:2026-10-01:Education in Mexico")

    def test_broken_lines_are_skipped(self):
        self.write({("audience", "comments"): ["{not json\n", comment(1, "voyager"), "\n"]})
        self.run_main()
        self.assertEqual(len(self.jsonl("items.jsonl")), 1)
        self.assertEqual(self.counts()["items_read"], 1)

    def test_counts_json(self):
        self.write({("audience", "comments"): [comment(1, "voyager"), comment(2, "plain"), comment(3, "plain")]})
        self.run_main()
        c = self.counts()
        self.assertEqual(c["items_read"], 3)
        self.assertEqual(c["constants_version"], C.VERSION)
        self.assertEqual((c["recall_pool"], c["recall_sample"]), (2, 2))


class RecallSample(MainCase):
    """recall.jsonl: non-passing items from the (subreddit, UTC day) cells that hold a passing item."""

    def test_only_from_cells_with_a_passing_item_and_never_a_passing_item(self):
        rows = [comment(1, "flydubai pilot", sub="news"),
                comment(2, "same cell, plain", sub="news", t=DAY0 + 60),
                comment(3, "other subreddit", sub="pics"),
                comment(4, "same subreddit, next day", sub="news", t=DAY0 + 86400),
                comment(5, "voyager", sub="news"),                             # passes another target: never sampled
                comment(6, "same cell again", sub="news", t=DAY0 - 60)]
        self.write({("audience", "comments"): rows,
                    ("comparison", "posts"): [post(7, "plain post", "in the same cell", sub="news")]})
        self.run_main()
        rec = self.jsonl("recall.jsonl")
        self.assertEqual(sorted(r["id"] for r in rec), ["c2", "c6", "p7"])
        self.assertEqual({r["subreddit"] for r in rec}, {"news"})
        for r in rec:
            self.assertFalse(any(prefilter.passes(r["text"], g) for g in F.values()))
            self.assertEqual(set(r), {"id", "group", "kind", "created_utc", "subreddit", "text"})   # no author

    def test_capped_at_400_and_seeded(self):
        rows = [comment(0, "flydubai pilot")] + [comment(i, f"plain {i}") for i in range(1, 1001)]
        self.write({("audience", "comments"): rows})
        self.run_main()
        rec = self.jsonl("recall.jsonl")
        self.assertEqual(len(rec), C.RECALL_SAMPLE_PER_PLATFORM)
        ids = [r["id"] for r in rec]
        self.assertEqual(len(set(ids)), 400)
        self.assertTrue(any(int(i[1:]) > 400 for i in ids))        # a reservoir, not the first 400
        self.assertTrue(any(int(i[1:]) > 900 for i in ids))
        c = self.counts()
        self.assertEqual((c["recall_pool"], c["recall_sample"]), (1000, 400))

    def test_no_passing_items_gives_empty_samples(self):
        self.write({("audience", "comments"): [comment(i, "plain") for i in range(5)]})
        self.run_main()
        self.assertEqual(self.jsonl("items.jsonl"), [])
        self.assertEqual(self.jsonl("recall.jsonl"), [])
        self.assertEqual(self.jsonl("recall_by_target.jsonl"), [])


class RecallByTarget(MainCase):
    """recall_by_target.jsonl (v6 F): non-passing comments from threads holding a passing item for that target."""

    def rows(self):
        return {("audience", "comments"): [
                    comment(1, "flydubai pilot", link="t3_A"),
                    comment(2, "plain in A", link="t3_A"),
                    comment(3, "plain in B", link="t3_B"),
                    comment(4, "asmongold", link="t3_B"),
                    comment(5, "plain in C (no passing item)", link="t3_C"),
                    comment(6, "voyager", link="t3_A"),                    # passes another target: never sampled
                    comment(7, "plain under the post", link="t3_p9")],
                ("comparison", "comments"): [comment(8, "comparison account, plain in A", link="t3_A")],
                ("comparison", "posts"): [post(9, "The IRGC letter", ""), post(10, "plain post", "")]}

    def test_threads_and_targets(self):
        self.write(self.rows())
        self.run_main()
        got = sorted((r["target"], r["id"]) for r in self.jsonl("recall_by_target.jsonl"))
        self.assertEqual(got, [("N1_flydubai", "c2"), ("N1_flydubai", "c8"),
                               ("N5_asmongold_gta", "c3"),
                               ("N6_irgc_letter", "c7"),                    # thread of a passing POST = t3_<post id>
                               ("wiki:2026-11-18:NASA", "c2"), ("wiki:2026-11-18:NASA", "c8")])
        self.assertEqual(self.counts()["recall_by_target"],
                         {"N1_flydubai": [2, 2], "N5_asmongold_gta": [1, 1], "N6_irgc_letter": [1, 1],
                          "wiki:2026-11-18:NASA": [2, 2]})

    def test_never_a_passing_item_and_only_comments(self):
        self.write(self.rows())
        self.run_main()
        for r in self.jsonl("recall_by_target.jsonl"):
            self.assertEqual(r["kind"], "comments")
            self.assertFalse(any(prefilter.passes(r["text"], g) for g in F.values()))
            self.assertEqual(set(r), {"id", "group", "kind", "created_utc", "subreddit", "target", "text"})

    def test_capped_at_100_per_target_and_seeded(self):
        rows = [comment(0, "flydubai pilot", link="t3_A")] + [comment(i, f"plain {i}", link="t3_A") for i in range(1, 501)]
        self.write({("audience", "comments"): rows})
        self.run_main()
        rec = self.jsonl("recall_by_target.jsonl")
        self.assertEqual(len(rec), C.RECALL_PER_TARGET)
        self.assertEqual({r["target"] for r in rec}, {"N1_flydubai"})
        self.assertEqual(len({r["id"] for r in rec}), 100)
        self.assertTrue(any(int(r["id"][1:]) > 100 for r in rec))
        self.assertEqual(self.counts()["recall_by_target"], {"N1_flydubai": [100, 500]})

    def test_comments_without_a_link_id_do_not_form_one_thread(self):
        # EXPOSES BUG: a passing comment with no link_id puts None into threads[target] (prefilter.py:93), and every
        # other comment without a link_id then counts as "the same thread" (prefilter.py:122-123). tests/test_pipeline.py
        # builds exactly this (its "voyager news" rows have no link_id). FINDINGS B5.
        rows = [{"id": "c1", "author": "u", "subreddit": "s", "created_utc": DAY0, "body": "voyager"},
                {"id": "c2", "author": "u", "subreddit": "other", "created_utc": DAY0 + 9 * 86400, "body": "unrelated"}]
        self.write({("audience", "comments"): rows})
        self.run_main()
        self.assertEqual(self.jsonl("recall_by_target.jsonl"), [])


class Determinism(MainCase):
    def test_same_input_same_output_bytes(self):
        rows = ([comment(0, "flydubai pilot", link="t3_A"), comment(5000, "asmongold", link="t3_B")]
                + [comment(i, f"plain {i}", link="t3_A" if i % 2 else "t3_B") for i in range(1, 1500)])
        data = {("audience", "comments"): rows, ("comparison", "comments"): [comment(9000 + i, f"c {i}", link="t3_A")
                                                                             for i in range(300)]}
        outs = []
        for k in ("a", "b"):
            hist, out = os.path.join(self.d, "hist" + k), os.path.join(self.d, "out" + k)
            self.write(data, hist=hist)
            self.run_main(hist=hist, out=out)
            got = {}
            for name in ("items.jsonl", "recall.jsonl", "recall_by_target.jsonl", "counts.json"):
                with open(os.path.join(out, name), "rb") as f:
                    got[name] = f.read()
            outs.append(got)
        self.assertEqual(outs[0], outs[1])
        self.assertEqual(outs[0]["recall.jsonl"].count(b"\n"), 400)
        self.assertEqual(outs[0]["recall_by_target.jsonl"].count(b"\n"), 200)

    def test_seed_comes_from_constants(self):
        rows = [comment(0, "flydubai pilot")] + [comment(i, f"plain {i}") for i in range(1, 1001)]
        self.write({("audience", "comments"): rows})
        self.run_main()
        first = [r["id"] for r in self.jsonl("recall.jsonl")]
        old = C.SAMPLE_SEED
        C.SAMPLE_SEED = old + 1
        try:
            self.run_main(out=os.path.join(self.d, "other"))
        finally:
            C.SAMPLE_SEED = old
        second = [r["id"] for r in self.jsonl("recall.jsonl", out=os.path.join(self.d, "other"))]
        self.assertNotEqual(first, second)


if __name__ == "__main__":
    unittest.main()
