"""Unit tests for tools/lookup_log.py (LOOKUPS.md rules, PREDICTIONS H1, constants v6 E). Invented entries only.

  <venv>/python -I -m unittest discover -s tests -v

The tool reads PZ_PRIVATE at import, so it is loaded here with PZ_PRIVATE pointing at a temp folder; the real private
repo is never opened. Each test then gets its own empty lookups folder.
"""
import contextlib, importlib.util, io, json, os, shutil, sys, tempfile, unittest, warnings
from datetime import datetime, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from patient_zero import constants as C  # noqa: E402

_BASE = tempfile.mkdtemp(prefix="pz_lookup_base_")
_old = os.environ.get("PZ_PRIVATE")
os.environ["PZ_PRIVATE"] = _BASE
try:
    _spec = importlib.util.spec_from_file_location("pz_lookup_log_under_test", os.path.join(ROOT, "tools", "lookup_log.py"))
    ll = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(ll)
finally:
    if _old is None:
        del os.environ["PZ_PRIVATE"]
    else:
        os.environ["PZ_PRIVATE"] = _old

N1 = "N1_flydubai"
T0 = dict(C.T0_UTC)        # constants v7: lookup_log reads t0 from the pinned constants


def setUpModule():
    warnings.simplefilter("ignore", ResourceWarning)


def tearDownModule():
    shutil.rmtree(_BASE, True)


def before(target, hours=0, minutes=0):
    """UTC time `hours` and `minutes` before the target's t0 (negative = after)."""
    t = datetime.strptime(T0[target], "%Y-%m-%dT%H:%M") - timedelta(hours=hours, minutes=minutes)
    return t.strftime("%Y-%m-%dT%H:%M")


def found(**kw):
    e = {"who": "claude-firefox", "platform": "x", "target": N1, "purpose": "origin",
         "query": "flydubai (terror OR attack) until:2026-09-30", "found": True,
         "post_time_shown": "4:32 AM · Sep 30, 2026", "post_time_utc": "2026-09-30T08:32", "account_kind": "journalist",
         "account": "@some_reporter", "post_url": "https://x.example/status/1", "stance": "states",
         "summary": "says the cockpit attack was terrorism aimed at Israelis", "screenshot": "L0001.png"}
    e.update(kw)
    return e


def ordinary(**kw):
    return found(**{"account_kind": "ordinary", "account": None, "followers_bucket": "10k-100k", **kw})


def empty(**kw):
    e = {"who": "owner", "platform": "x", "target": N1, "purpose": "origin", "query": "flydubai until:2026-09-29",
         "found": False, "summary": "nothing before Sep 30"}
    e.update(kw)
    return e


class ModuleSetup(unittest.TestCase):
    def test_pz_private_env_var_was_honoured(self):
        self.assertEqual(ll.PRIV, _BASE)
        self.assertEqual(ll.LDIR, os.path.join(_BASE, "lookups"))
        self.assertTrue(ll.LOG.startswith(_BASE))
        self.assertTrue(ll.SHOTS.startswith(_BASE))

    def test_constants_pin_check_passes(self):
        ll.check_constants()

    def test_targets_are_narratives_and_placebos(self):
        self.assertEqual(len(ll.targets()), 18)
        self.assertIn(N1, ll.targets())
        self.assertIn("wiki:2026-11-18:NASA", ll.targets())


class Problems(unittest.TestCase):
    def p(self, e, ids=()):
        return ll.problems(e, set(ids))

    def test_valid_entries(self):
        self.assertEqual(self.p(found()), [])
        self.assertEqual(self.p(ordinary()), [])
        self.assertEqual(self.p(empty()), [])
        self.assertEqual(self.p(empty(target="wiki:2026-11-18:NASA", platform="news")), [])

    def test_ordinary_account_must_not_be_named(self):
        got = self.p(ordinary(account="@private_person"))
        self.assertEqual(got, ["ordinary account must not be named (account must be null)"])

    def test_ordinary_account_needs_a_followers_bucket(self):
        self.assertEqual(self.p(found(account_kind="ordinary", account=None)), ["ordinary: followers_bucket"])
        self.assertEqual(self.p(ordinary(followers_bucket="12,345")), ["ordinary: followers_bucket"])
        for b in ("<1k", "1k-10k", "10k-100k", "100k+"):
            self.assertEqual(self.p(ordinary(followers_bucket=b)), [])

    def test_public_figure_needs_a_handle(self):
        for kind in ("outlet", "journalist", "creator", "official", "politician"):
            with self.subTest(kind=kind):
                self.assertEqual(self.p(found(account_kind=kind)), [])
                self.assertEqual(self.p(found(account_kind=kind, account=None)), ["public figure: account handle missing"])

    def test_required_fields_always(self):
        for k in ("who", "platform", "target", "purpose", "query", "summary"):
            with self.subTest(field=k):
                e = empty()
                del e[k]
                self.assertIn(f"missing {k}", self.p(e))
                self.assertIn(f"missing {k}", self.p(empty(**{k: ""})))
        e = empty()
        del e["found"]
        self.assertEqual(self.p(e), ["missing found", "found must be true/false"])

    def test_required_fields_when_found(self):
        for k in ("post_time_shown", "post_time_utc", "account_kind", "post_url", "stance", "screenshot"):
            with self.subTest(field=k):
                e = found()
                del e[k]
                self.assertIn(f"found: missing {k}", self.p(e))

    def test_not_found_needs_none_of_the_post_fields(self):
        self.assertEqual(self.p(empty()), [])

    def test_enumerated_values(self):
        self.assertEqual(self.p(empty(who="claude")), ["who"])
        self.assertEqual(self.p(empty(platform="twitter")), ["platform"])
        self.assertEqual(self.p(empty(purpose="timing")), ["purpose"])
        self.assertEqual(self.p(empty(target="N7_new")), ["target not a narrative or placebo id"])
        self.assertEqual(self.p(found(account_kind="influencer")), ["account_kind"])
        self.assertEqual(self.p(found(stance="supports")), ["stance"])
        for platform in ("x", "bluesky", "reddit", "news", "web"):
            self.assertEqual(self.p(empty(platform=platform)), [])

    def test_found_must_be_a_boolean(self):
        self.assertIn("found must be true/false", self.p(empty(found="false")))
        self.assertIn("found must be true/false", self.p(empty(found=0)))

    def test_summary_is_25_words_at_most(self):
        self.assertEqual(self.p(empty(summary=" ".join(["word"] * 25))), [])
        self.assertEqual(self.p(empty(summary=" ".join(["word"] * 26))), ["summary over 25 words"])
        self.assertEqual(self.p(empty(summary="  spaced   out \n words  ")), [])

    def test_post_time_utc_format(self):
        for bad in ("2026-09-30 08:32", "2026-09-30T08:32:10", "2026-09-30T08:32Z", "Sep 30 2026", "2026-13-01T00:00"):
            with self.subTest(value=bad):
                self.assertEqual(self.p(found(post_time_utc=bad)), ["post_time_utc not YYYY-MM-DDTHH:MM"])

    def test_missing_post_time_utc_is_reported_once_as_missing_and_as_malformed(self):
        e = found()
        del e["post_time_utc"]
        self.assertEqual(self.p(e), ["found: missing post_time_utc", "post_time_utc not YYYY-MM-DDTHH:MM"])

    def test_null_post_time_utc_is_reported_not_a_crash(self):
        # EXPOSES BUG: lookup_log.py:66 calls utc(e.get("post_time_utc", "")); a JSON null gives strptime(None) and a
        # TypeError (only ValueError is caught), so `add` and `check` die with a traceback (FINDINGS B8).
        self.assertIn("found: missing post_time_utc", self.p(found(post_time_utc=None)))

    def test_corrects_must_name_a_known_id(self):
        self.assertEqual(self.p(empty(corrects="L0009")), ["corrects an unknown id"])
        self.assertEqual(self.p(empty(corrects="L0009"), ids={"L0009"}), [])

    def test_ordinary_account_named_on_a_not_found_entry_is_refused(self):
        # EXPOSES BUG: the "ordinary accounts are never named" check sits inside `if e.get("found")`
        # (lookup_log.py:62-76). LOOKUPS.md C2 says lookups that saw only mentions_only posts are logged found: false
        # and described: such an entry can carry an ordinary account's handle and is accepted (FINDINGS B7).
        e = empty(account_kind="ordinary", account="@private_person",
                  summary="only a bare first report by an ordinary account")
        self.assertIn("ordinary account must not be named (account must be null)", self.p(e))

    def test_placebo_stance_on_a_narrative_is_accepted(self):
        # SURPRISING (FINDINGS S10): stance is checked against one pooled list, so "about" (a placebo code) passes on a
        # narrative and "states" passes on a placebo.
        self.assertEqual(self.p(found(stance="about")), [])
        self.assertEqual(self.p(found(target="wiki:2026-11-18:NASA", stance="states")), [])


class ToEt(unittest.TestCase):
    def test_edt_before_the_change(self):
        self.assertEqual(ll.to_et("2026-09-30T08:32"), "2026-09-30 04:32 EDT")
        self.assertEqual(ll.to_et("2026-10-01T02:00"), "2026-09-30 22:00 EDT")       # date rolls back

    def test_last_minute_of_edt(self):
        self.assertEqual(ll.to_et("2026-11-01T05:59"), "2026-11-01 01:59 EDT")

    def test_first_minute_of_est(self):
        self.assertEqual(ll.to_et("2026-11-01T06:00"), "2026-11-01 01:00 EST")       # 2 AM EDT falls back to 1 AM EST

    def test_est_after_the_change(self):
        self.assertEqual(ll.to_et("2026-11-01T07:00"), "2026-11-01 02:00 EST")
        self.assertEqual(ll.to_et("2026-11-17T23:38"), "2026-11-17 18:38 EST")
        self.assertEqual(ll.to_et("2026-12-09T04:59"), "2026-12-08 23:59 EST")

    def test_times_before_march_2026_would_be_labelled_edt(self):
        # SURPRISING (FINDINGS S9): only the Nov 1 2026 change is known (documented: "window is Sep-Dec 2026 only").
        # A January 2026 post would be shown as EDT, one hour off. Harmless inside the study window.
        self.assertEqual(ll.to_et("2026-01-15T12:00"), "2026-01-15 08:00 EDT")       # really 07:00 EST

    def test_bad_format_raises(self):
        with self.assertRaises(ValueError):
            ll.to_et("2026-09-30 08:32")


class LogCase(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="pz_lookup_")
        self.addCleanup(shutil.rmtree, self.d, True)
        self.saved = (ll.LDIR, ll.LOG, ll.SHOTS)
        ll.LDIR = os.path.join(self.d, "lookups")
        ll.LOG, ll.SHOTS = os.path.join(ll.LDIR, "log.jsonl"), os.path.join(ll.LDIR, "shots")
        os.makedirs(ll.LDIR)
        self.addCleanup(lambda: setattr(ll, "LDIR", self.saved[0]) or setattr(ll, "LOG", self.saved[1])
                        or setattr(ll, "SHOTS", self.saved[2]))
        self.n = 0

    def call(self, fn, *a):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            r = fn(*a)
        self.stdout = buf.getvalue()
        return r

    def log(self, e):
        """Append an entry the way `add` stores it (id, logged_at, post_time_et)."""
        self.n += 1
        e = {"id": f"L{self.n:04d}", "logged_at": "2026-12-12T14:00:00-05:00", **e}
        if e.get("found") and "post_time_et" not in e:
            e["post_time_et"] = ll.to_et(e["post_time_utc"])
        with open(ll.LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(e) + "\n")
        return e["id"]

    def write_t0(self, t0=T0):
        with open(os.path.join(ll.LDIR, "t0.json"), "w", encoding="utf-8") as f:
            json.dump(t0, f)

    def origins(self):
        self.call(ll.origins)
        with open(os.path.join(ll.LDIR, "origins.json"), encoding="utf-8") as f:
            return json.load(f)


class AddAndCheck(LogCase):
    def test_add_stamps_id_time_and_eastern_time(self):
        self.call(ll.add, json.dumps(found()))
        self.call(ll.add, json.dumps(empty()))
        rows = ll.read()
        self.assertEqual([r["id"] for r in rows], ["L0001", "L0002"])
        self.assertEqual(rows[0]["post_time_et"], "2026-09-30 04:32 EDT")
        self.assertNotIn("post_time_et", rows[1])
        datetime.fromisoformat(rows[0]["logged_at"])
        self.assertIsNotNone(datetime.fromisoformat(rows[0]["logged_at"]).tzinfo)
        self.assertTrue(os.path.isdir(ll.SHOTS))
        self.assertIn("logged L0002", self.stdout)

    def test_add_refuses_a_named_ordinary_account_and_writes_nothing(self):
        with self.assertRaises(SystemExit) as cm:
            self.call(ll.add, json.dumps(ordinary(account="@private_person")))
        self.assertIn("ordinary account must not be named", str(cm.exception))
        self.assertEqual(ll.read(), [])
        self.assertFalse(os.path.exists(ll.LOG))

    def test_add_refuses_a_supplied_id_or_logged_at(self):
        for extra in ({"id": "L0042"}, {"logged_at": "2026-01-01T00:00:00"}):
            with self.assertRaises(SystemExit):
                self.call(ll.add, json.dumps(empty(**extra)))
        self.assertEqual(ll.read(), [])

    def test_add_is_append_only(self):
        self.call(ll.add, json.dumps(empty()))
        first = open(ll.LOG, "rb").read()
        self.call(ll.add, json.dumps(empty(corrects="L0001", summary="correction: searched again")))
        self.assertTrue(open(ll.LOG, "rb").read().startswith(first))
        self.assertEqual(ll.read()[1]["corrects"], "L0001")

    def test_add_refuses_a_correction_of_an_unknown_id(self):
        with self.assertRaises(SystemExit):
            self.call(ll.add, json.dumps(empty(corrects="L0007")))

    def test_check_flags_a_missing_screenshot(self):
        self.log(found(screenshot="L0001.png"))
        self.log(empty())
        self.assertEqual(self.call(ll.check), 1)
        self.assertIn("L0001 screenshot file missing", self.stdout)
        os.makedirs(ll.SHOTS)
        open(os.path.join(ll.SHOTS, "L0001.png"), "wb").close()
        self.assertEqual(self.call(ll.check), 0)
        self.assertIn("2 entries, 0 with problems", self.stdout)

    def test_check_flags_rule_breaks_and_forward_corrections(self):
        os.makedirs(ll.SHOTS)
        self.log(empty(corrects="L0002"))                      # corrects an entry that comes later
        self.log(empty(summary=" ".join(["w"] * 30)))
        self.log(empty())
        self.assertEqual(self.call(ll.check), 2)
        self.assertIn("L0001 corrects an unknown id", self.stdout)
        self.assertIn("L0002 summary over 25 words", self.stdout)

    def test_empty_log(self):
        self.assertEqual(ll.read(), [])
        self.assertEqual(self.call(ll.check), 0)


class Origins(LogCase):
    def test_earliest_states_post_on_a_platform(self):
        self.write_t0()
        self.log(found(platform="x", post_time_utc=before(N1, 20)))
        want = self.log(found(platform="reddit", post_time_utc=before(N1, 30), account="u/some_outlet"))
        self.log(found(platform="bluesky", post_time_utc=before(N1, 10)))
        o = self.origins()[N1]
        self.assertEqual(o["origin_lookup"], want)
        self.assertEqual(o["platform"], "reddit")
        self.assertEqual(o["origin_time_utc"], before(N1, 30))
        self.assertEqual(o["origin_time_et"], ll.to_et(before(N1, 30)))
        self.assertEqual(o["first_exposure_utc"], T0[N1])
        self.assertEqual(o["gap_hours"], 30.0)
        self.assertEqual(o["verdict"], "follows")
        self.assertEqual(o["lookups"], 3)
        self.assertEqual(o["account"], "u/some_outlet")

    def test_each_platform_can_be_the_origin(self):
        self.write_t0()
        for platform in ("x", "bluesky", "reddit"):
            with self.subTest(platform=platform):
                open(ll.LOG, "w").close()
                self.n = 0
                self.log(empty())                                           # an X lookup exists
                self.log(found(platform=platform, post_time_utc=before(N1, 48)))
                self.assertEqual(self.origins()[N1]["platform"], platform)

    def test_news_and_web_entries_are_ignored(self):
        self.write_t0()
        self.log(found(platform="news", post_time_utc=before(N1, 100), account_kind="outlet", account="Some Wire"))
        self.log(found(platform="web", post_time_utc=before(N1, 90), account_kind="outlet", account="a blog"))
        x = self.log(found(platform="x", post_time_utc=before(N1, 5)))
        o = self.origins()[N1]
        self.assertEqual(o["origin_lookup"], x)
        self.assertEqual(o["gap_hours"], 5.0)
        self.assertEqual(o["verdict"], "leads_or_ties")

    def test_only_states_can_be_an_origin(self):
        self.write_t0()
        for stance in ("mentions_only", "rebuts", "mocks", "not", "about"):
            self.log(found(post_time_utc=before(N1, 40), stance=stance))
        x = self.log(found(post_time_utc=before(N1, 13)))
        self.assertEqual(self.origins()[N1]["origin_lookup"], x)

    def test_only_origin_lookups_count(self):
        self.write_t0()
        for purpose in ("source_accounts", "path_to_stream", "hasan_post", "example"):
            self.log(found(post_time_utc=before(N1, 40), purpose=purpose))
        x = self.log(found(post_time_utc=before(N1, 13)))
        o = self.origins()[N1]
        self.assertEqual(o["origin_lookup"], x)
        self.assertEqual(o["lookups"], 1)

    def test_other_targets_entries_are_not_mixed_in(self):
        self.write_t0()
        self.log(found(target="N2_fairford", post_time_utc="2026-09-01T00:00"))
        self.log(found(target="wiki:2026-11-18:NASA", post_time_utc="2026-09-01T00:00", stance="about"))
        self.log(empty())
        out = self.origins()
        self.assertIsNone(out[N1]["origin_lookup"])
        self.assertEqual(out["N2_fairford"]["origin_time_utc"], "2026-09-01T00:00")
        self.assertEqual(set(out), set(C.NARRATIVES))

    def test_correction_replaces_the_corrected_entry(self):
        self.write_t0()
        wrong = self.log(found(post_time_utc=before(N1, 40)))            # misread time
        right = self.log(found(post_time_utc=before(N1, 4), corrects=wrong))
        o = self.origins()[N1]
        self.assertEqual(o["origin_lookup"], right)
        self.assertEqual(o["gap_hours"], 4.0)
        self.assertEqual(o["verdict"], "leads_or_ties")
        self.assertEqual(o["lookups"], 1)

    def test_correction_to_not_found_removes_the_origin(self):
        self.write_t0()
        wrong = self.log(found(post_time_utc=before(N1, 40)))
        fix = self.log(empty(corrects=wrong, summary="the post was satire, not a statement"))
        o = self.origins()[N1]
        self.assertIsNone(o["origin_lookup"])
        self.assertEqual(o["searched"], [fix])
        self.assertEqual(o["verdict"], "leads_or_ties")

    def test_chain_of_corrections(self):
        self.write_t0()
        a = self.log(found(post_time_utc=before(N1, 40)))
        b = self.log(found(post_time_utc=before(N1, 30), corrects=a))
        c = self.log(found(post_time_utc=before(N1, 20), corrects=b))
        self.assertEqual(self.origins()[N1]["origin_lookup"], c)

    def test_searched_lists_the_empty_lookups(self):
        self.write_t0()
        a = self.log(empty())
        self.log(found(post_time_utc=before(N1, 13)))
        b = self.log(empty(platform="bluesky"))
        self.assertEqual(self.origins()[N1]["searched"], [a, b])

    # ---- gap and the 12 h boundary ----
    def gap_case(self, hours=0, minutes=0):
        self.write_t0()
        open(ll.LOG, "w").close()
        self.n = 0
        self.log(found(post_time_utc=before(N1, hours, minutes)))
        o = self.origins()[N1]
        return o["gap_hours"], o["verdict"]

    def test_exactly_twelve_hours_follows(self):
        self.assertEqual(self.gap_case(12), (12.0, "follows"))

    def test_more_than_twelve_hours_follows(self):
        self.assertEqual(self.gap_case(12, 1), (12.0, "follows"))
        self.assertEqual(self.gap_case(36, 30), (36.5, "follows"))

    def test_under_twelve_hours_leads_or_ties(self):
        self.assertEqual(self.gap_case(11, 30), (11.5, "leads_or_ties"))
        self.assertEqual(self.gap_case(10, 45), (10.8, "leads_or_ties"))        # the N1 result in LATEST.md
        self.assertEqual(self.gap_case(0), (0.0, "leads_or_ties"))

    def test_eleven_hours_59_minutes_leads_or_ties(self):
        # EXPOSES BUG: lookup_log.py:141-142 rounds the gap to one decimal BEFORE comparing it with H1_MIN_GAP_HOURS,
        # so any gap from 11 h 58 m up is rounded to 12.0 and scored "follows" (FINDINGS B6).
        self.assertEqual(self.gap_case(11, 59)[1], "leads_or_ties")

    def test_post_after_his_first_exposure_is_a_negative_gap(self):
        self.assertEqual(self.gap_case(-3), (-3.0, "leads_or_ties"))

    def test_nothing_found_after_x_searches_is_leads_or_ties(self):
        self.write_t0()
        self.log(empty())
        o = self.origins()[N1]
        self.assertEqual((o["origin_lookup"], o["gap_hours"], o["verdict"]), (None, None, "leads_or_ties"))

    # ---- undetermined (constants v6 E) ----
    def test_no_lookups_at_all_is_undetermined(self):
        self.write_t0()
        out = self.origins()
        for n in C.NARRATIVES:
            self.assertEqual(out[n]["verdict"], "undetermined", n)
            self.assertEqual(out[n]["lookups"], 0)

    def test_no_x_lookup_is_undetermined(self):
        self.write_t0()
        self.log(empty(platform="bluesky"))
        self.log(empty(platform="reddit"))
        self.log(found(platform="news", post_time_utc=before(N1, 40), account_kind="outlet", account="Some Wire"))
        self.assertEqual(self.origins()[N1]["verdict"], "undetermined")

    def test_x_lookups_for_another_narrative_or_purpose_do_not_count(self):
        self.write_t0()
        self.log(empty(target="N2_fairford"))
        self.log(empty(purpose="hasan_post"))
        self.assertEqual(self.origins()[N1]["verdict"], "undetermined")
        self.assertEqual(self.origins()["N2_fairford"]["verdict"], "leads_or_ties")

    def test_reddit_origin_two_days_early_without_x_is_follows(self):
        # FINDINGS S11, fixed in constants v7 3: an origin >= 12 h early settles "follows" whatever else was searched.
        self.write_t0()
        r = self.log(found(platform="reddit", post_time_utc=before(N1, 48), account="u/some_outlet"))
        o = self.origins()[N1]
        self.assertEqual(o["origin_lookup"], r)
        self.assertEqual((o["gap_hours"], o["verdict"]), (48.0, "follows"))

    def test_blocked_x_search_does_not_count_as_searched(self):
        self.write_t0()
        self.log(empty(blocked=True))
        self.assertEqual(self.origins()[N1]["verdict"], "undetermined")

    def test_t0_comes_from_constants_even_without_a_t0_file(self):
        # constants v7: t0 lives in the pinned module, not in lookups/t0.json
        self.log(found(post_time_utc=before(N1, 40)))
        o = self.origins()[N1]
        self.assertEqual(o["first_exposure_utc"], C.T0_UTC[N1])
        self.assertEqual((o["gap_hours"], o["verdict"]), (40.0, "follows"))

    # ---- privacy ----
    def test_ordinary_origin_is_never_named(self):
        self.write_t0()
        self.log(ordinary(post_time_utc=before(N1, 13)))
        o = self.origins()[N1]
        self.assertEqual(o["account_kind"], "ordinary")
        self.assertIsNone(o["account"])

    def test_ordinary_origin_is_not_named_even_if_the_log_holds_a_handle(self):
        self.write_t0()
        self.log(ordinary(post_time_utc=before(N1, 13), account="@private_person"))     # a hand-edited, invalid entry
        self.assertIsNone(self.origins()[N1]["account"])
        with open(os.path.join(ll.LDIR, "origins.json"), encoding="utf-8") as f:
            self.assertNotIn("private_person", f.read())

    def test_post_url_and_summary_are_not_copied(self):
        self.write_t0()
        self.log(found(post_time_utc=before(N1, 13)))
        o = self.origins()[N1]
        self.assertEqual(set(o), {"target", "origin_lookup", "origin_time_utc", "origin_time_et", "platform",
                                  "account_kind", "account", "first_exposure_utc", "gap_hours", "verdict", "searched",
                                  "lookups", "broad"})


class BroadStanceC4(LogCase):
    """LOOKUPS.md C4 (2026-12-13): stance_broad is a sensitivity reading; the primary verdict ignores it."""

    def test_broad_states_moves_only_the_broad_verdict(self):
        self.log(ordinary(stance="mentions_only", stance_broad="states", post_time_utc=before(N1, hours=20)))
        self.log(ordinary(post_time_utc=before(N1, hours=2)))
        r = self.origins()[N1]
        self.assertEqual(r["verdict"], "leads_or_ties")
        self.assertEqual(r["origin_lookup"], "L0002")
        self.assertEqual(r["broad"]["origin_lookup"], "L0001")
        self.assertEqual(r["broad"]["verdict"], "follows")
        self.assertEqual(r["broad"]["gap_hours"], 20.0)

    def test_without_broad_entries_both_verdicts_agree(self):
        self.log(ordinary(post_time_utc=before(N1, hours=30)))
        r = self.origins()[N1]
        self.assertEqual(r["verdict"], "follows")
        self.assertEqual(r["broad"]["verdict"], "follows")

    def test_bad_stance_broad_is_refused(self):
        self.assertIn("stance_broad", ll.problems(found(stance_broad="maybe"), set()))


if __name__ == "__main__":
    unittest.main()
