"""Unit tests for tools/draw_samples.py (constants v5/v6). Invented accounts only.

  <venv with numpy + zstandard>/python -I -m unittest discover -s tests -v

The script's real inputs (the pulls, the sitewide index, the salt on the server) are never touched: right after import
every data path in the module is pointed at a folder that does not exist and `subprocess` is replaced, so no test can
read real data or start ssh. main() is then driven with temp folders, a fake activity table and a fake salt.
NOT tested here: the real ssh call, the real index files' layout, and the real pull files (see tests/FINDINGS.md).
"""
import contextlib, hashlib, io, json, os, shutil, sys, tempfile, types, unittest, warnings, zipfile
from datetime import datetime, timezone
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
from patient_zero import constants as C  # noqa: E402
import draw_samples as ds  # noqa: E402

# ---- safety: nothing real is reachable from this module ----
_NOWHERE = os.path.join(tempfile.gettempdir(), "pz_tests_no_such_folder")
ds.PULLS_SS = ds.PULLS_PZ = ds.ACTS = ds.OUT = _NOWHERE
ds.SUMMARY = os.path.join(_NOWHERE, "samples_summary.json")


def _no_subprocess(*a, **k):
    raise AssertionError("a test tried to start a subprocess (ssh)")


ds.subprocess = types.SimpleNamespace(run=_no_subprocess)


def setUpModule():
    warnings.simplefilter("ignore", ResourceWarning)


def utc(y, mo, d, h=0, mi=0):
    return datetime(y, mo, d, h, mi, tzinfo=timezone.utc).timestamp()


IN_AUD = utc(2026, 8, 10, 12)        # inside AUDIENCE_LOOKBACK only
IN_BOTH = utc(2026, 9, 5, 12)        # inside both lookbacks
AFTER = utc(2026, 9, 20, 12)         # after both


def write_zip(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("data.jsonl", "".join(json.dumps(r) + "\n" if isinstance(r, dict) else r for r in rows))


def write_jsonl(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write("".join(json.dumps(r) + "\n" if isinstance(r, dict) else r for r in rows))


def row(i, author, t, sub="Hasan_Piker"):
    return {"id": i, "author": author, "subreddit": sub, "created_utc": t}


class EtRange(unittest.TestCase):
    def test_audience_lookback_is_jul_20_to_sep_14_midnight_edt(self):
        lo, hi = ds.et_range(*C.AUDIENCE_LOOKBACK)
        self.assertEqual(lo, utc(2026, 7, 20, 4))        # Jul 20 00:00 EDT
        self.assertEqual(hi, utc(2026, 9, 14, 4))        # Sep 14 00:00 EDT (end day inclusive)

    def test_comparison_lookback_is_sep_1_to_sep_14_midnight_edt(self):
        lo, hi = ds.et_range(*C.COMPARISON_LOOKBACK)
        self.assertEqual(lo, utc(2026, 9, 1, 4))
        self.assertEqual(hi, utc(2026, 9, 14, 4))
        self.assertEqual(hi - lo, 13 * 86400)

    def test_single_day(self):
        lo, hi = ds.et_range("2026-09-13", "2026-09-13")
        self.assertEqual((lo, hi), (utc(2026, 9, 13, 4), utc(2026, 9, 14, 4)))

    def test_fixed_edt_offset_would_be_an_hour_off_in_november(self):
        # SURPRISING (FINDINGS S8): the offset is a fixed -4 h. Right for both lookbacks (July-September); for a day
        # after Nov 1 2026 (EST, -5 h) the bounds would be one hour early. Nothing uses it that way today.
        lo, _ = ds.et_range("2026-11-10", "2026-11-10")
        self.assertEqual(lo, utc(2026, 11, 10, 4))       # US Eastern midnight is 05:00 UTC on that day


class Rows(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="pz_draw_")
        self.addCleanup(shutil.rmtree, self.d, True)

    DATA = [row("a1", "alice", 100.5), "{broken\n", row("a2", "bob", "200"), {"id": "a3"}, "\n",
            {"id": "a4", "author": None, "created_utc": None}]
    WANT = [("a1", "alice", 100.5), ("a2", "bob", 200.0), ("a3", None, 0.0), ("a4", None, 0.0)]

    def test_zip(self):
        p = os.path.join(self.d, "x.zip")
        write_zip(p, self.DATA)
        self.assertEqual(list(ds.rows(p)), self.WANT)

    def test_jsonl(self):
        p = os.path.join(self.d, "x.gapfill.jsonl")
        write_jsonl(p, self.DATA)
        self.assertEqual(list(ds.rows(p)), self.WANT)

    def test_zip_reads_only_the_first_member(self):
        p = os.path.join(self.d, "x.zip")
        with zipfile.ZipFile(p, "w") as z:
            z.writestr("first.jsonl", json.dumps(row("a1", "alice", 1)) + "\n")
            z.writestr("second.jsonl", json.dumps(row("a2", "bob", 2)) + "\n")
        self.assertEqual([r[0] for r in ds.rows(p)], ["a1"])


class PullsCase(unittest.TestCase):
    """Temp folders standing in for socialscope's pulls (ss) and this study's pulls (pz)."""

    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="pz_draw_")
        self.addCleanup(shutil.rmtree, self.d, True)
        self.ss, self.pz = os.path.join(self.d, "ss").replace("\\", "/"), os.path.join(self.d, "pz").replace("\\", "/")
        os.makedirs(self.ss)
        os.makedirs(self.pz)
        for name, val in (("PULLS_SS", self.ss), ("PULLS_PZ", self.pz)):
            p = mock.patch.object(ds, name, val)
            p.start()
            self.addCleanup(p.stop)


class FilesFor(PullsCase):
    def test_which_files_are_read(self):
        keep = [f"{self.ss}/2026-08-03/r_Hasan_Piker_comments_2026-08-03_2026-08-10.zip",
                f"{self.ss}/2026-08-03/r_Hasan_Piker_comments_2026-08-03_2026-08-10.dumpfill.jsonl",
                f"{self.ss}/deep/er/r_Hasan_Piker_comments_x.gapfill.jsonl",
                f"{self.pz}/2026-07-29_2026-08-18/r_Hasan_Piker_comments_2026-07-29_2026-08-18.zip"]
        skip = [f"{self.ss}/2026-08-03/r_Hasan_Piker_posts_2026-08-03_2026-08-10.zip",          # posts
                f"{self.ss}/2026-08-03/r_Hasan_Piker_comments_2026-08-03_2026-08-10.jsonl",       # a part file
                f"{self.ss}/2026-08-03/r_Hasan_Piker_comments_2026-08-03_2026-08-10.zip.tmp",
                f"{self.pz}/x/r_politics_comments_2026-09-01_2026-09-14.zip",                     # another subreddit
                f"{self.pz}/x/r_Hasan_Piker2_comments_2026-09-01_2026-09-14.zip"]
        for f in keep + skip:
            write_jsonl(f, [])
        self.assertEqual(ds.files_for("Hasan_Piker"), sorted(keep))

    def test_news_does_not_pick_up_worldnews(self):
        a = f"{self.pz}/x/r_news_comments_2026-09-01_2026-09-14.zip"
        b = f"{self.pz}/x/r_worldnews_comments_2026-09-01_2026-09-14.zip"
        write_zip(a, [])
        write_zip(b, [])
        self.assertEqual(ds.files_for("news"), [a])
        self.assertEqual(ds.files_for("worldnews"), [b])

    def test_no_files(self):
        self.assertEqual(ds.files_for("politics"), [])


class Counts(PullsCase):
    LO, HI = 1000.0, 2000.0

    def put(self, rows_zip=(), rows_gap=(), rows_pz=(), sub="Hasan_Piker"):
        write_zip(f"{self.ss}/w/r_{sub}_comments_w.zip", list(rows_zip))
        write_jsonl(f"{self.ss}/w/r_{sub}_comments_w.gapfill.jsonl", list(rows_gap))
        write_zip(f"{self.pz}/r/r_{sub}_comments_r.zip", list(rows_pz))

    def test_counts_per_author(self):
        self.put([row("1", "alice", 1500), row("2", "alice", 1501), row("3", "bob", 1502)])
        c, files, n = ds.counts("Hasan_Piker", self.LO, self.HI)
        self.assertEqual(dict(c), {"alice": 2, "bob": 1})
        self.assertEqual((len(files), n), (3, 3))

    def test_dedup_by_id_across_files(self):
        self.put([row("1", "alice", 1500), row("2", "alice", 1501)],
                 [row("2", "alice", 1501), row("3", "alice", 1502)],
                 [row("1", "alice", 1500), row("3", "alice", 1502), row("4", "bob", 1503)])
        c, _, n = ds.counts("Hasan_Piker", self.LO, self.HI)
        self.assertEqual(dict(c), {"alice": 3, "bob": 1})
        self.assertEqual(n, 4)

    def test_dedup_within_one_file(self):
        self.put([row("1", "alice", 1500)] * 5)
        self.assertEqual(dict(ds.counts("Hasan_Piker", self.LO, self.HI)[0]), {"alice": 1})

    def test_window_is_lo_inclusive_hi_exclusive(self):
        self.put([row("1", "at_lo", 1000.0), row("2", "before_lo", 999.9), row("3", "at_hi", 2000.0),
                  row("4", "before_hi", 1999.9)])
        self.assertEqual(set(ds.counts("Hasan_Piker", self.LO, self.HI)[0]), {"at_lo", "before_hi"})

    def test_excluded_authors(self):
        self.put([row("1", "[deleted]", 1500), row("2", "AutoModerator", 1500), row("3", "[removed]", 1500),
                  row("4", None, 1500), row("5", "", 1500), row("6", "alice", 1500)])
        c, _, n = ds.counts("Hasan_Piker", self.LO, self.HI)
        self.assertEqual(dict(c), {"alice": 1})
        self.assertEqual(n, 1)

    def test_rows_without_an_id_are_dropped(self):
        # by design of the dedup (an id is needed); pull_reddit_c.py always asks for the id field
        self.put([{"author": "alice", "created_utc": 1500}, row("", "alice", 1500), row("7", "alice", 1500)])
        self.assertEqual(dict(ds.counts("Hasan_Piker", self.LO, self.HI)[0]), {"alice": 1})

    def test_only_the_named_subreddits_files(self):
        self.put([row("1", "alice", 1500)], sub="Hasan_Piker")
        self.put([row("2", "bob", 1500)], sub="politics")
        self.assertEqual(dict(ds.counts("politics", self.LO, self.HI)[0]), {"bob": 1})

    def test_author_names_are_case_sensitive(self):
        self.put([row("1", "Alice", 1500), row("2", "alice", 1500)])
        self.assertEqual(dict(ds.counts("Hasan_Piker", self.LO, self.HI)[0]), {"Alice": 1, "alice": 1})


class Strata(unittest.TestCase):
    def test_zero_activity_is_stratum_zero(self):
        self.assertEqual(ds.strata({"a": 0}, [3, 5, 7]), {"a": 0})
        self.assertEqual(ds.strata({"a": 0}, []), {"a": 0})

    def test_cut_points_by_hand(self):
        act = {"v1": 1, "v2": 2, "v3": 3, "v4": 4, "v5": 5, "v6": 6, "v7": 7, "v100": 100}
        # a value equal to a cut point goes to the stratum above it
        self.assertEqual(ds.strata(act, [3, 5, 7]),
                         {"v1": 1, "v2": 1, "v3": 2, "v4": 2, "v5": 3, "v6": 3, "v7": 4, "v100": 4})

    def test_nine_cuts_give_strata_1_to_10(self):
        cuts = [10, 20, 30, 40, 50, 60, 70, 80, 90]
        act = {f"v{v}": v for v in (1, 9, 10, 19, 55, 89, 90, 5000)}
        self.assertEqual(ds.strata(act, cuts),
                         {"v1": 1, "v9": 1, "v10": 2, "v19": 2, "v55": 6, "v89": 9, "v90": 10, "v5000": 10})

    def test_tied_cut_points_leave_the_middle_strata_empty(self):
        cuts = [5] * 9
        self.assertEqual(ds.strata({"low": 4, "tie": 5, "high": 6, "none": 0}, cuts),
                         {"low": 1, "tie": 10, "high": 10, "none": 0})

    def test_no_cuts_puts_every_active_account_in_stratum_one(self):
        self.assertEqual(ds.strata({"a": 1, "b": 999, "c": 0}, []), {"a": 1, "b": 1, "c": 0})


class Salt(unittest.TestCase):
    KEY = bytes(range(32))

    def fake(self, stdout):
        calls = []

        def run(cmd, **kw):
            calls.append((cmd, kw))
            return types.SimpleNamespace(stdout=stdout, stderr="", returncode=0)
        p = mock.patch.object(ds, "subprocess", types.SimpleNamespace(run=run))
        p.start()
        self.addCleanup(p.stop)
        return calls

    def test_good_salt(self):
        calls = self.fake(self.KEY.hex() + "\r\n")
        check = hashlib.blake2b(b"kwstudy-firstseen-salt-check", key=self.KEY, digest_size=8).hexdigest()
        with mock.patch.object(ds, "SALT_CHECK", check):
            self.assertEqual(ds.salt(), self.KEY)
        self.assertEqual(calls[0][0][:2], ["ssh", "server"])

    def test_wrong_salt_is_refused_without_showing_it(self):
        self.fake(self.KEY.hex() + "\n")
        with self.assertRaises(SystemExit) as cm:
            ds.salt()
        self.assertEqual(str(cm.exception), "salt check mismatch")

    def test_malformed_or_missing_salt_is_refused_without_showing_it(self):
        for out in ("", "The system cannot find the file specified.", self.KEY.hex()[:-2], self.KEY.hex() + "zz"):
            with self.subTest(out=out):
                self.fake(out)
                with self.assertRaises(SystemExit) as cm:
                    ds.salt()
                self.assertNotIn(self.KEY.hex()[:16], str(cm.exception))
                self.assertIn("value not shown", str(cm.exception))


class Activity(unittest.TestCase):
    """activity(): comments per account over the index's Sep 1-13 day files, matched on the keyed hash."""
    KEY = b"k" * 32

    def h(self, name):
        return int.from_bytes(hashlib.blake2b(name.encode("utf-8"), key=self.KEY, digest_size=8).digest(), "big")

    def setUp(self):
        import numpy as np, zstandard
        self.d = tempfile.mkdtemp(prefix="pz_acts_")
        self.addCleanup(shutil.rmtree, self.d, True)
        os.makedirs(os.path.join(self.d, "acts"))
        p = mock.patch.object(ds, "ACTS", self.d.replace("\\", "/"))
        p.start()
        self.addCleanup(p.stop)
        self.np = np

        def day(d, hashes):
            buf = io.BytesIO()
            np.savez(buf, a=np.array(hashes, dtype=np.uint64))
            with open(os.path.join(self.d, "acts", f"2026-09-{d:02d}.npz.zst"), "wb") as f:
                f.write(zstandard.ZstdCompressor().compress(buf.getvalue()))
        self.day = day

    def run_activity(self, names):
        with contextlib.redirect_stdout(io.StringIO()):
            return ds.activity(names, self.KEY)

    def test_counts_over_thirteen_days_only(self):
        a, b, big, small = self.h("alice"), self.h("bob"), 2 ** 64 - 1, 1
        for d in range(1, 14):
            self.day(d, [small, big, 12345])                       # strangers on every day (unsorted on purpose)
        self.day(1, [big, a, small, a])                            # alice twice on day 1
        self.day(13, [b, a])                                       # alice and bob on day 13
        self.day(14, [a] * 100)                                    # day 14 is outside the lookback: never read
        self.assertEqual(self.run_activity({"alice", "bob", "carol"}), {"alice": 3, "bob": 1, "carol": 0})

    def test_a_missing_day_file_stops_the_run(self):
        for d in range(1, 13):
            self.day(d, [1])
        with self.assertRaises(FileNotFoundError):
            self.run_activity({"alice"})

    def test_names_are_hashed_case_sensitively(self):
        for d in range(1, 14):
            self.day(d, [self.h("Alice")])
        self.assertEqual(self.run_activity({"Alice", "alice"}), {"Alice": 13, "alice": 0})


# ---------------------------------------------------------------------------------------------------------------
# main(): audience, pool, decile cuts and the matched-pairs draw, with a fake activity table and a fake salt
# ---------------------------------------------------------------------------------------------------------------
class MainCase(PullsCase):
    def setUp(self):
        super().setUp()
        self.out = os.path.join(self.d, "samples").replace("\\", "/")
        self.summary = os.path.join(self.d, "private", "data", "samples_summary.json")
        os.makedirs(os.path.dirname(self.summary))
        self.act = {}
        self.calls = []

        def fake_activity(names, key):
            self.calls.append(("activity", key))
            return {n: self.act.get(n, 0) for n in names}

        def fake_salt():
            self.calls.append(("salt",))
            return b"fake-salt"
        for name, val in (("OUT", self.out), ("SUMMARY", self.summary), ("activity", fake_activity),
                          ("salt", fake_salt)):
            p = mock.patch.object(ds, name, val)
            p.start()
            self.addCleanup(p.stop)
        self.k = 0
        self.hp, self.pool_rows = [], {s: [] for s in C.COMPARISON_POOL_SUBREDDITS}

    def comments(self, author, n, t=IN_BOTH, sub="Hasan_Piker"):
        for _ in range(n):
            self.k += 1
            (self.hp if sub == "Hasan_Piker" else self.pool_rows[sub]).append(row(f"id{self.k}", author, t, sub))

    def flush(self, status="2026-12-13T14:00:00  DONE 6/6\n"):
        write_zip(f"{self.pz}/a/r_Hasan_Piker_comments_a.zip", self.hp)
        for s, rows in self.pool_rows.items():
            write_zip(f"{self.pz}/b/r_{s}_comments_b.zip", rows)
        if status is not None:
            with open(f"{self.pz}/STATUS.txt", "w", encoding="utf-8") as f:
                f.write(status)

    def run_main(self, dry=False):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            ds.main(dry)
        self.stdout = buf.getvalue()

    def names(self, group):
        with open(f"{self.out}/{group}.txt", encoding="utf-8") as f:
            return f.read().split("\n")[:-1]

    def read_summary(self):
        with open(self.summary, encoding="utf-8") as f:
            return json.load(f)


class Guards(MainCase):
    def test_refuses_until_the_pulls_are_done(self):
        self.comments("a1", 3)
        for st in (None, "", "2026-12-13T14:00:00  RUNNING 3/6: r/news comments 2026-09-01..2026-09-14 (exclusive)\n",
                   "2026-12-13T14:00:00  STOPPED at 6/6 r/politics 2026-09-01..2026-09-14: not finished (busy server "
                   "or stop request); rerun to resume\n", "2026-12-13T14:00:00  STARTED pid 5: 6 sub-pulls\n"):
            with self.subTest(status=st):
                self.flush(status=st)
                if st is None and os.path.exists(f"{self.pz}/STATUS.txt"):
                    os.remove(f"{self.pz}/STATUS.txt")
                with self.assertRaises(SystemExit):
                    self.run_main()
                self.assertFalse(os.path.exists(self.out))
                self.assertEqual(self.calls, [])

    def test_dry_run_counts_without_salt_activity_or_output(self):
        for i in range(4):
            self.comments(f"a{i}", 3, IN_AUD)
        self.comments("p1", 3, sub="politics")
        self.flush(status=None)
        self.run_main(dry=True)
        self.assertEqual(self.calls, [])
        self.assertFalse(os.path.exists(self.out))
        self.assertFalse(os.path.exists(self.summary))
        last = json.loads(self.stdout.strip().splitlines()[-1])
        self.assertEqual((last["audience_accounts"], last["audience_comments"], last["pool_accounts"],
                          last["pool_comments"]), (4, 12, 1, 3))
        self.assertNotIn("a0", self.stdout)                 # counts only, no usernames

    def test_pin_mismatch_stops_the_run(self):
        self.flush()
        with mock.patch.object(ds.L, "CONSTANTS_SHA256", "0" * 64):
            with self.assertRaises(SystemExit):
                self.run_main()


class AudienceAndPool(MainCase):
    def build(self):
        # audience
        self.comments("aud_three", 3, IN_AUD)
        self.comments("aud_edge_first_minute", 3, utc(2026, 7, 20, 4, 0))          # Jul 20 00:00 EDT: inside
        self.comments("aud_edge_last_minute", 3, utc(2026, 9, 14, 3, 59))          # Sep 13 23:59 EDT: inside
        self.comments("too_early", 3, utc(2026, 7, 20, 3, 59))                     # Jul 19 23:59 EDT: outside
        self.comments("too_late", 3, utc(2026, 9, 14, 4, 0))                       # Sep 14 00:00 EDT: outside
        self.comments("visitor_two", 2, IN_AUD)                                    # below AUDIENCE_MIN_COMMENTS
        self.comments("AutoModerator", 50, IN_AUD)
        self.comments("[deleted]", 50, IN_AUD)
        # pool
        self.comments("pool_politics", 3, sub="politics")
        self.comments("pool_two_subs", 2, sub="news")
        self.comments("pool_two_subs", 1, sub="LivestreamFail")                    # 3 across pool subreddits
        self.comments("pool_too_few", 2, sub="worldnews")
        self.comments("pool_before_sep", 3, utc(2026, 9, 1, 3, 59), sub="politics")    # Aug 31 23:59 EDT
        self.comments("pool_sep_1", 3, utc(2026, 9, 1, 4, 0), sub="politics")          # Sep 1 00:00 EDT
        self.comments("visitor_two", 5, sub="politics")                            # ANY r/Hasan_Piker comment excludes
        self.comments("aud_three", 5, sub="politics")
        self.comments("too_late", 5, sub="politics")                               # his sub only after the lookback
        self.comments("too_early", 5, sub="politics")
        self.comments("AutoModerator", 5, sub="politics")
        self.act = {n: 7 for n in ("aud_three", "aud_edge_first_minute", "aud_edge_last_minute", "pool_politics",
                                   "pool_two_subs", "pool_sep_1", "too_late", "too_early")}
        self.flush()

    def test_who_qualifies(self):
        self.build()
        self.run_main()
        s = self.read_summary()
        self.assertEqual(s["audience_accounts"], 3)
        # pool: 3+ comments in the pool subreddits Sep 1-13, no r/Hasan_Piker comment in Jul 20-Sep 13
        self.assertEqual(s["pool_accounts"], 5)
        self.assertEqual(sorted(self.names("audience")), ["aud_edge_first_minute", "aud_edge_last_minute", "aud_three"])
        comp = self.names("comparison")
        self.assertEqual(len(comp), 3)
        self.assertLessEqual(set(comp), {"pool_politics", "pool_two_subs", "pool_sep_1", "too_late", "too_early"})
        self.assertEqual(s["constants_version"], C.VERSION)
        self.assertEqual(self.calls, [("salt",), ("activity", b"fake-salt")])

    def test_summary_holds_counts_not_usernames(self):
        self.build()
        self.run_main()
        text = open(self.summary, encoding="utf-8").read()
        for name in ("aud_three", "pool_politics", "visitor_two"):
            self.assertNotIn(name, text)
            self.assertNotIn(name, self.stdout)


class Draw(MainCase):
    """30 audience accounts with activity 0..29; a pool built per stratum."""

    def build(self, pool_per_stratum):
        for i in range(30):
            self.comments(f"aud{i:02d}", 3, IN_AUD)
            self.act[f"aud{i:02d}"] = i
        self.cuts = [3, 6, 9, 12, 15, 18, 21, 24, 27]           # sorted nonzero audience values 1..29, index int(29q/10)
        k = 0
        for stratum, n in pool_per_stratum.items():
            value = 0 if stratum == 0 else ([1] + self.cuts)[stratum - 1]
            for _ in range(n):
                k += 1
                self.comments(f"pool{k:03d}", 3, sub="politics")
                self.act[f"pool{k:03d}"] = value
        self.flush()
        self.aud_strata = ds.strata({f"aud{i:02d}": i for i in range(30)}, self.cuts)

    def test_decile_cuts_come_from_the_active_audience(self):
        self.build({s: 5 for s in range(11)})
        self.run_main()
        s = self.read_summary()
        self.assertEqual(s["decile_cuts"], self.cuts)
        # audience strata: 0 -> {aud00}; 1 -> {1, 2}; 2..9 -> three each; 10 -> {27, 28, 29}
        self.assertEqual(s["audience_strata"], {"0": 1, "1": 2, **{str(k): 3 for k in range(2, 11)}})

    def test_one_to_one_within_stratum_with_a_big_pool(self):
        self.build({s: 5 for s in range(11)})
        self.run_main()
        aud, comp, s = self.names("audience"), self.names("comparison"), self.read_summary()
        self.assertEqual(sorted(aud), [f"aud{i:02d}" for i in range(30)])
        self.assertEqual(len(comp), 30)
        self.assertEqual(len(set(comp)), 30)                                   # no reuse
        self.assertTrue(all(c.startswith("pool") for c in comp))
        self.assertFalse(set(aud) & set(comp))
        all_strata = ds.strata(self.act, self.cuts)
        self.assertEqual([all_strata[a] for a in aud], [all_strata[c] for c in comp])     # line i pairs with line i
        self.assertEqual(s["audience_strata"], s["comparison_strata"])
        self.assertEqual((s["audience_sampled"], s["comparison_sampled"], s["unmatched_audience_dropped"]), (30, 30, 0))
        self.assertEqual(s["shortfall_by_stratum"], {})
        self.assertEqual(os.listdir(self.out), ["audience.txt", "comparison.txt"])     # no .tmp left

    def test_unmatched_audience_accounts_are_dropped_and_counted(self):
        # no pool at all in stratum 0 or 10, one account in stratum 5, plenty elsewhere
        pool = {s: 5 for s in range(1, 10)}
        pool[5] = 1
        self.build(pool)
        self.run_main()
        aud, comp, s = self.names("audience"), self.names("comparison"), self.read_summary()
        # dropped: aud00 (stratum 0), two of the three in stratum 5, all three in stratum 10
        self.assertEqual(s["unmatched_audience_dropped"], 6)
        self.assertEqual(s["shortfall_by_stratum"], {"0": 1, "5": 2, "10": 3})
        self.assertEqual((len(aud), len(comp)), (24, 24))
        self.assertEqual((s["audience_sampled"], s["comparison_sampled"]), (24, 24))
        self.assertNotIn("aud00", aud)
        self.assertFalse({"aud27", "aud28", "aud29"} & set(aud))
        self.assertEqual(sum(self.aud_strata[a] == 5 for a in aud), 1)
        all_strata = ds.strata(self.act, self.cuts)
        self.assertEqual([all_strata[a] for a in aud], [all_strata[c] for c in comp])
        self.assertEqual(len(set(comp)), 24)
        self.assertEqual(s["audience_strata"], s["comparison_strata"])

    def test_never_filled_from_another_stratum(self):
        self.build({1: 100})                       # the whole pool sits in stratum 1
        self.run_main()
        aud = self.names("audience")
        self.assertEqual(sorted(aud), ["aud01", "aud02"])
        self.assertEqual(len(self.names("comparison")), 2)
        self.assertEqual(self.read_summary()["unmatched_audience_dropped"], 28)

    def test_deterministic_for_the_seed(self):
        self.build({s: 8 for s in range(11)})
        self.run_main()
        first = (self.names("audience"), self.names("comparison"))
        self.run_main()
        self.assertEqual((self.names("audience"), self.names("comparison")), first)
        self.assertNotEqual(first[0], sorted(first[0]))            # a seeded shuffle, not file order
        with mock.patch.object(ds.C, "SAMPLE_SEED", C.SAMPLE_SEED + 1):
            self.run_main()
        self.assertNotEqual((self.names("audience"), self.names("comparison")), first)

    def test_audience_sample_size_caps_the_draw(self):
        self.build({s: 8 for s in range(11)})
        with mock.patch.object(ds.C, "AUDIENCE_SAMPLE", 10):
            self.run_main()
        self.assertEqual(len(self.names("audience")), 10)
        self.assertEqual(len(self.names("comparison")), 10)
        self.assertEqual(self.read_summary()["audience_accounts"], 30)

    def test_tied_activity_puts_everyone_in_the_top_stratum(self):
        for i in range(20):
            self.comments(f"aud{i:02d}", 3, IN_AUD)
            self.act[f"aud{i:02d}"] = 5
        for i in range(30):
            self.comments(f"pool{i:02d}", 3, sub="news")
            self.act[f"pool{i:02d}"] = 5 if i < 12 else 4          # 12 tie with the audience, 18 sit just below
        self.flush()
        self.run_main()
        s = self.read_summary()
        self.assertEqual(s["decile_cuts"], [5] * 9)
        self.assertEqual(s["audience_strata"], {"10": 12})
        self.assertEqual(s["unmatched_audience_dropped"], 8)
        self.assertTrue(all(self.act[c] == 5 for c in self.names("comparison")))

    def test_audience_absent_from_the_index_gives_no_cuts(self):
        for i in range(5):
            self.comments(f"aud{i}", 3, IN_AUD)                    # activity 0 for all
        for i in range(10):
            self.comments(f"pool{i}", 3, sub="news")
            self.act[f"pool{i}"] = 0 if i < 3 else 50
        self.flush()
        self.run_main()
        s = self.read_summary()
        self.assertEqual(s["decile_cuts"], [])
        self.assertEqual(s["audience_strata"], {"0": 3})
        self.assertEqual(sorted(self.names("comparison")), ["pool0", "pool1", "pool2"])

    def test_comparison_sample_constant_matches_the_one_to_one_draw(self):
        # COMPARISON_SAMPLE is not read by the tool; 1:1 matching makes it equal to AUDIENCE_SAMPLE at most
        self.assertEqual(C.COMPARISON_SAMPLE, C.AUDIENCE_SAMPLE)


if __name__ == "__main__":
    unittest.main()
