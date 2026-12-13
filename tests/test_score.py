"""Unit tests for tools/score.py (constants v6). Synthetic data only; nothing outside temp folders is read.

  <venv with numpy>/python -I -m unittest discover -s tests -v

Tests marked `# EXPOSES BUG:` fail on purpose: they describe behaviour the tool should have (tests/FINDINGS.md).
"""
import argparse, contextlib, io, json, os, shutil, sys, tempfile, unittest, warnings

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
from patient_zero import constants as C  # noqa: E402
import score  # noqa: E402

DAY = 86400.0
T0 = 1_800_000_000.0            # an arbitrary t0 for the function-level tests
T0S = {"N1_flydubai": "2026-09-30T19:17", "N2_fairford": "2026-09-28T20:16", "N3_france": "2026-10-04T18:11",
       "N4_iowa": "2026-11-17T23:38", "N5_asmongold_gta": "2026-11-19T19:53", "N6_irgc_letter": "2026-09-30T01:13"}
FIVE = ["N1_flydubai", "N2_fairford", "N3_france", "N4_iowa", "N5_asmongold_gta"]
PAIR = {p: n for n, ps in C.PLACEBOS.items() for p in ps}
PLACEBOS = list(PAIR)
N_USERS = 40
USERS = {"audience": [f"aud{i}" for i in range(N_USERS)], "comparison": [f"cmp{i}" for i in range(N_USERS)]}


def setUpModule():
    warnings.simplefilter("ignore", ResourceWarning)     # the tools leave files for the garbage collector to close


def item(author, t, **kw):
    return {"author": author, "created_utc": t, **kw}


def hand_E(a0, a1, c0, c1, s=0.5):
    """E by hand: the /7 and /14 cancel between the two groups."""
    return ((a1 + s) / (a0 + s)) / ((c1 + s) / (c0 + s))


def spread_items(group, n_pre, n_post, t0, **kw):
    """n_pre items split evenly over the two pre-weeks, n_post in the post window, round robin over the accounts."""
    us, out = USERS[group], []
    for i in range(n_pre):
        dt = (-10.5 if i % 2 == 0 else -3.5) * DAY + i
        out.append(item(us[i % len(us)], t0 + dt, **kw))
    for i in range(n_post):
        out.append(item(us[i % len(us)], t0 + 1.5 * DAY + i, **kw))
    return out


class RFunction(unittest.TestCase):
    def test_smooth_in_effect_is_half(self):
        self.assertEqual(score.S, 0.5)

    def test_R_by_hand(self):
        # R = ((post + 0.5) / 7) / ((pre + 0.5) / 14)
        self.assertAlmostEqual(score.R(420, 280), (420.5 / 7) / (280.5 / 14), places=12)
        self.assertAlmostEqual(score.R(420, 280), 2.998217468805704, places=9)
        self.assertAlmostEqual(score.R(11, 7), (11.5 / 7) / (7.5 / 14), places=12)
        self.assertAlmostEqual(score.R(11, 7), 3.0666666666666664, places=9)

    def test_R_equal_rates_is_near_one(self):
        self.assertAlmostEqual(score.R(100, 200), (100.5 / 7) / (200.5 / 14), places=12)
        self.assertAlmostEqual(score.R(100, 200), 1.0, delta=0.01)

    def test_R_of_empty_windows_is_two_not_one(self):
        # SURPRISING (FINDINGS S1): 0.5 is added to both counts but the windows are 7 and 14 days long, so two empty
        # windows give R = 2. It cancels in E only when BOTH groups are empty.
        self.assertAlmostEqual(score.R(0, 0), 2.0, places=12)

    def test_ts_reads_utc(self):
        self.assertEqual(score.ts("1970-01-02T00:00"), 86400.0)
        self.assertEqual(score.ts("2026-09-30T19:17"), 1790795820.0)


class PerAccount(unittest.TestCase):
    """PREDICTIONS / constants: pre = [t0 - 14 d, t0), post = [t0, t0 + 7 d); pre halves a = [t0-14d, t0-7d), b = [t0-7d, t0)."""

    def one(self, dt):
        pre, post, pa, pb = score.per_account([item("u", T0 + dt)], ["u"], T0)
        return pre[0], post[0], pa[0], pb[0]

    def test_exactly_t0_is_post(self):
        self.assertEqual(self.one(0), (0, 1, 0, 0))

    def test_one_second_before_t0_is_pre_second_half(self):
        self.assertEqual(self.one(-1), (1, 0, 0, 1))

    def test_exactly_t0_minus_14d_is_pre_first_half(self):
        self.assertEqual(self.one(-14 * DAY), (1, 0, 1, 0))

    def test_just_before_t0_minus_14d_is_outside(self):
        self.assertEqual(self.one(-14 * DAY - 1), (0, 0, 0, 0))

    def test_exactly_t0_plus_7d_is_outside(self):
        self.assertEqual(self.one(7 * DAY), (0, 0, 0, 0))

    def test_one_second_before_t0_plus_7d_is_post(self):
        self.assertEqual(self.one(7 * DAY - 1), (0, 1, 0, 0))

    def test_exactly_t0_minus_7d_is_second_half(self):
        self.assertEqual(self.one(-7 * DAY), (1, 0, 0, 1))

    def test_just_before_t0_minus_7d_is_first_half(self):
        self.assertEqual(self.one(-7 * DAY - 1), (1, 0, 1, 0))

    def test_created_utc_may_be_a_string(self):
        pre, post, _, _ = score.per_account([item("u", str(T0 + 5))], ["u"], T0)
        self.assertEqual((pre[0], post[0]), (0, 1))

    def test_counts_go_to_the_right_account_and_zeros_are_kept(self):
        items = [item("b", T0 + 1), item("b", T0 + 2), item("a", T0 - 5), item("c", T0 - 9 * DAY)]
        pre, post, pa, pb = score.per_account(items, ["a", "b", "c", "never_posts"], T0)
        self.assertEqual(pre, [1, 0, 1, 0])
        self.assertEqual(post, [0, 2, 0, 0])
        self.assertEqual(pa, [0, 0, 1, 0])
        self.assertEqual(pb, [1, 0, 0, 0])

    def test_authors_not_in_the_sample_are_ignored(self):
        items = [item("stranger", T0 + 1), item("stranger", T0 - 1), item("a", T0 + 1)]
        pre, post, _, _ = score.per_account(items, ["a"], T0)
        self.assertEqual((pre, post), ([0], [1]))


class Measure(unittest.TestCase):
    def m(self, a0, a1, c0, c1, with_ci=False):
        return score.measure(spread_items("audience", a0, a1, T0), spread_items("comparison", c0, c1, T0),
                             USERS, T0, with_ci)

    def test_reviewers_case_280_420_vs_7_11(self):
        """REVIEW-FINDINGS A: the old formula scored this 1.69 ("supported"); the unsmoothed ratio is 0.95."""
        m = self.m(280, 420, 7, 11)
        self.assertEqual((m["aud_pre"], m["aud_post"], m["cmp_pre"], m["cmp_post"]), (280, 420, 7, 11))
        # by hand: R_aud = (420.5/7)/(280.5/14) = 2.99822; R_cmp = (11.5/7)/(7.5/14) = 3.06667; E = 0.97768
        self.assertAlmostEqual(m["E"], 2.998217468805704 / 3.0666666666666664, places=9)
        self.assertAlmostEqual(m["E"], 0.97768, places=4)
        self.assertAlmostEqual(m["E_unsmoothed"], (420 / 280) / (11 / 7), places=12)     # 0.9545
        self.assertLess(m["E"], C.H2_EFFECT_MIN)
        self.assertFalse(m["too_few_to_call"])
        self.assertFalse(score.supported(self.m(280, 420, 7, 11, with_ci=True)))

    def test_planted_fourfold(self):
        m = self.m(40, 80, 40, 20)
        self.assertAlmostEqual(m["E"], hand_E(40, 80, 40, 20), places=12)
        self.assertAlmostEqual(m["E"], 3.9268, places=3)
        self.assertAlmostEqual(m["E_unsmoothed"], 4.0, places=12)

    def test_flat_is_one(self):
        m = self.m(40, 20, 40, 20)
        self.assertAlmostEqual(m["E"], 1.0, places=12)
        self.assertAlmostEqual(m["E_unsmoothed"], 1.0, places=12)

    def test_no_ci_without_with_ci(self):
        self.assertEqual(self.m(40, 80, 40, 20)["ci90"], [None, None])

    def test_unsmoothed_is_none_when_a_needed_count_is_zero(self):
        self.assertIsNone(self.m(0, 20, 10, 10)["E_unsmoothed"])
        self.assertIsNone(self.m(10, 20, 0, 10)["E_unsmoothed"])
        # constants v6 A: "reported whenever both pre counts are > 0"; with comparison post = 0 it would be infinite
        self.assertIsNone(self.m(10, 20, 10, 0)["E_unsmoothed"])
        self.assertEqual(self.m(10, 0, 10, 10)["E_unsmoothed"], 0.0)

    def test_too_few_audience_post_items(self):
        self.assertTrue(self.m(40, 9, 40, 20)["too_few_to_call"])
        self.assertFalse(self.m(40, 10, 40, 20)["too_few_to_call"])
        self.assertFalse(self.m(0, 10, 40, 20)["too_few_to_call"])       # the audience PRE count has no floor

    def test_too_few_comparison_items(self):
        self.assertTrue(self.m(40, 80, 2, 2)["too_few_to_call"])         # 4 < MIN_COMPARISON_ITEMS
        self.assertFalse(self.m(40, 80, 2, 3)["too_few_to_call"])        # 5
        self.assertTrue(self.m(40, 80, 5, 0)["too_few_to_call"])         # v7: comparison post 0 = too few
        self.assertFalse(self.m(40, 80, 0, 5)["too_few_to_call"])
        self.assertTrue(self.m(40, 80, 0, 0)["too_few_to_call"])

    def test_empty_everything(self):
        m = self.m(0, 0, 0, 0)
        self.assertAlmostEqual(m["E"], 1.0, places=12)
        self.assertTrue(m["too_few_to_call"])
        self.assertTrue(m["pretrend_untestable"])
        self.assertFalse(m["pretrend_flag"])
        self.assertIsNone(m["E_unsmoothed"])

    def halves(self, aa, ab, ca, cb, a_post=20, c_post=20):
        def mk(group, first, second, post):
            u = USERS[group]
            return ([item(u[i % N_USERS], T0 - 10 * DAY + i) for i in range(first)]
                    + [item(u[i % N_USERS], T0 - 3 * DAY + i) for i in range(second)]
                    + [item(u[i % N_USERS], T0 + DAY + i) for i in range(post)])
        return score.measure(mk("audience", aa, ab, a_post), mk("comparison", ca, cb, c_post), USERS, T0, False)

    def test_pretrend_value_by_hand(self):
        m = self.halves(5, 15, 10, 10)
        self.assertAlmostEqual(m["pretrend"], (15.5 / 5.5) / (10.5 / 10.5), places=12)     # 2.818
        self.assertTrue(m["pretrend_flag"])
        self.assertFalse(m["pretrend_untestable"])

    def test_pretrend_is_relative_to_the_comparison_group(self):
        m = self.halves(5, 15, 5, 15)            # both groups rise the same way: ratio 1, no flag
        self.assertAlmostEqual(m["pretrend"], 1.0, places=12)
        self.assertFalse(m["pretrend_flag"])

    def test_pretrend_flag_needs_more_than_the_maximum(self):
        m = self.halves(10, 15, 10, 10)          # (15.5/10.5)/1 = 1.476 < 1.5
        self.assertAlmostEqual(m["pretrend"], 15.5 / 10.5, places=12)
        self.assertFalse(m["pretrend_flag"])
        m = self.halves(10, 16, 10, 10)          # (16.5/10.5) = 1.571 > 1.5
        self.assertTrue(m["pretrend_flag"])

    def test_pretrend_untestable_below_ten_audience_pre_items_and_never_flags(self):
        m = self.halves(1, 8, 10, 10)            # 9 audience pre items; ratio (8.5/1.5) = 5.67
        self.assertGreater(m["pretrend"], C.PRETREND_MAX)
        self.assertTrue(m["pretrend_untestable"])
        self.assertFalse(m["pretrend_flag"])
        m = self.halves(1, 9, 10, 10)            # 10 audience pre items: testable, flags
        self.assertFalse(m["pretrend_untestable"])
        self.assertTrue(m["pretrend_flag"])

    def test_authors_outside_the_sample_change_nothing(self):
        base = self.m(40, 80, 40, 20)
        extra = [item("stranger", T0 + 100)] * 500 + [item("stranger", T0 - 100)] * 7
        m = score.measure(spread_items("audience", 40, 80, T0) + extra, spread_items("comparison", 40, 20, T0) + extra,
                          USERS, T0, False)
        self.assertEqual(m, base)

    def test_an_audience_name_in_the_comparison_items_is_ignored(self):
        cmp_items = spread_items("comparison", 40, 20, T0) + [item("aud0", T0 + 5)] * 50
        m = score.measure(spread_items("audience", 40, 80, T0), cmp_items, USERS, T0, False)
        self.assertEqual(m["cmp_post"], 20)


class Supported(unittest.TestCase):
    BASE = {"too_few_to_call": False, "pretrend_flag": False, "pretrend_untestable": False, "E": 2.0, "ci90": [1.2, 3.0]}

    def s(self, **kw):
        return score.supported({**self.BASE, **kw})

    def test_supported(self):
        self.assertTrue(self.s())

    def test_effect_bar_is_inclusive(self):
        self.assertTrue(self.s(E=1.5))
        self.assertFalse(self.s(E=1.4999))

    def test_interval_must_sit_strictly_above_one(self):
        self.assertFalse(self.s(ci90=[1.0, 3.0]))
        self.assertTrue(self.s(ci90=[1.0001, 3.0]))
        self.assertFalse(self.s(ci90=[0.9, 3.0]))

    def test_no_interval_is_not_supported(self):
        self.assertFalse(self.s(ci90=[None, None]))

    def test_too_few_is_not_supported(self):
        self.assertFalse(self.s(too_few_to_call=True))

    def test_pretrend_flag_blocks(self):
        self.assertFalse(self.s(pretrend_flag=True))

    def test_pretrend_untestable_does_not_block(self):
        self.assertTrue(self.s(pretrend_untestable=True))


class Bootstrap(unittest.TestCase):
    def groups(self):
        # every audience account: 1-2 pre items and 4-7 post items; every comparison account: 2 pre, 1 post
        aud = ([1 + i % 2 for i in range(N_USERS)], [4 + i % 4 for i in range(N_USERS)])
        cmp_ = ([2] * N_USERS, [1] * N_USERS)
        return aud, cmp_

    def test_interval_contains_E_and_sits_above_one(self):
        aud, cmp_ = self.groups()
        e = score.R(sum(aud[1]), sum(aud[0])) / score.R(sum(cmp_[1]), sum(cmp_[0]))
        lo, hi = score.boot(aud, cmp_, C.BOOTSTRAP_SEED)
        self.assertLess(lo, hi)
        self.assertLessEqual(lo, e)
        self.assertGreaterEqual(hi, e)
        self.assertGreater(lo, 1)
        self.assertLess(hi / lo, 2)              # a stable effect gives a tight interval

    def test_deterministic_for_a_fixed_seed(self):
        aud, cmp_ = self.groups()
        self.assertEqual(score.boot(aud, cmp_, 7), score.boot(aud, cmp_, 7))
        self.assertNotEqual(score.boot(aud, cmp_, 7), score.boot(aud, cmp_, 8))

    def test_identical_accounts_give_a_degenerate_interval(self):
        aud, cmp_ = ([1] * N_USERS, [3] * N_USERS), ([2] * N_USERS, [1] * N_USERS)
        lo, hi = score.boot(aud, cmp_, 1)
        e = score.R(120, 40) / score.R(40, 80)
        self.assertAlmostEqual(lo, e, places=9)
        self.assertAlmostEqual(hi, e, places=9)

    def test_measure_uses_the_constants_seed(self):
        a, c = spread_items("audience", 30, 90, T0), spread_items("comparison", 30, 20, T0)
        m1, m2 = score.measure(a, c, USERS, T0, True), score.measure(a, c, USERS, T0, True)
        self.assertEqual(m1["ci90"], m2["ci90"])
        self.assertEqual(tuple(m1["ci90"]), score.boot(score.per_account(a, USERS["audience"], T0),
                                                       score.per_account(c, USERS["comparison"], T0), C.BOOTSTRAP_SEED))
        self.assertLessEqual(m1["ci90"][0], m1["E"])
        self.assertGreaterEqual(m1["ci90"][1], m1["E"])

    def test_one_heavy_account_widens_the_interval_below_one(self):
        """Account-level resampling: an effect carried by one account must not look certain."""
        pre, post = [1] * N_USERS, [0] * N_USERS
        post[0] = 200
        lo, hi = score.boot((pre, post), ([2] * N_USERS, [1] * N_USERS), C.BOOTSTRAP_SEED)
        self.assertLess(lo, 1)
        self.assertGreater(hi, 5)


class Spearman(unittest.TestCase):
    def test_perfect(self):
        self.assertAlmostEqual(score.spearman([1, 2, 3, 4, 5], [10, 20, 30, 40, 50]), 1.0)
        self.assertAlmostEqual(score.spearman([1, 2, 3, 4, 5], [5, 4, 3, 2, 1]), -1.0)

    def test_ties_use_average_ranks(self):
        # x ranks 1.5 1.5 3 4, y ranks 1 2 3 4 -> Pearson of the ranks = 4.5 / sqrt(4.5 * 5)
        self.assertAlmostEqual(score.spearman([1, 1, 2, 3], [1, 2, 3, 4]), 4.5 / (4.5 * 5) ** 0.5, places=12)

    def test_constant_input_or_single_point_is_none(self):
        self.assertIsNone(score.spearman([3, 3, 3], [1, 2, 3]))
        self.assertIsNone(score.spearman([1], [1]))


# ---------------------------------------------------------------------------------------------------------------
# main(), end to end through temp files
# ---------------------------------------------------------------------------------------------------------------
def coded(target, group, n_pre, n_post, subreddit="politics", text="x", kind="comments", code=None, users=None,
          post_day=1.5):
    """Coded lines for one target: n_pre spread over both pre-weeks, n_post from t0 + post_day."""
    t0 = score.ts(T0S[PAIR.get(target, target)])
    us = users or USERS[group]
    code = code or ("about" if target.startswith("wiki:") else "states")
    out = []
    for i in range(n_pre):
        out.append((us[i % len(us)], t0 + (-10.5 if i % 2 == 0 else -3.5) * DAY + i))
    for i in range(n_post):
        out.append((us[i % len(us)], t0 + post_day * DAY + i))
    return [{"id": f"{target}:{group}:{kind}:{subreddit}:{k}", "group": group, "author": a, "kind": kind,
             "created_utc": t, "subreddit": subreddit, "target": target, "code": code, "text": text}
            for k, (a, t) in enumerate(out)]


def spec_items(spec):
    """spec: target -> (aud_pre, aud_post, cmp_pre, cmp_post)."""
    out = []
    for tg, (a0, a1, c0, c1) in spec.items():
        out += coded(tg, "audience", a0, a1) + coded(tg, "comparison", c0, c1)
    return out


class MainCase(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="pz_score_")
        self.addCleanup(shutil.rmtree, self.d, True)

    def run_main(self, items, exclude=None, onset=None, users=USERS, t0s=T0S):
        d = self.d
        os.makedirs(os.path.join(d, "samples"), exist_ok=True)
        for g, us in users.items():
            with open(os.path.join(d, "samples", f"{g}.txt"), "w", encoding="utf-8") as f:
                f.write("\n".join(us) + "\n")
        with open(os.path.join(d, "coded.jsonl"), "w", encoding="utf-8") as f:
            for it in items:
                f.write(json.dumps(it) + "\n")

        def dump(name, obj):
            if obj is None:
                return None
            with open(os.path.join(d, name), "w", encoding="utf-8") as f:
                json.dump(obj, f)
            return os.path.join(d, name)
        a = argparse.Namespace(coded=os.path.join(d, "coded.jsonl"), t0=dump("t0.json", t0s),
                               samples=os.path.join(d, "samples"), onset=dump("onset.json", onset),
                               exclude=dump("excl.json", exclude), out=os.path.join(d, "results.json"))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            score.main(a)
        self.stdout = buf.getvalue()
        with open(a.out, encoding="utf-8") as f:
            return json.load(f)


UP = (40, 80, 40, 20)      # planted: E = 3.93, interval above 1
FLAT = (40, 20, 40, 20)    # E = 1.0


class MainBasics(MainCase):
    def test_output_shape_and_planted_effect(self):
        res = self.run_main(spec_items({"N1_flydubai": UP, "N2_fairford": FLAT}))
        self.assertEqual(res["constants_version"], C.VERSION)
        self.assertEqual(set(res["targets"]), set(C.NARRATIVES) | set(PLACEBOS))
        n1 = res["targets"]["N1_flydubai"]
        self.assertAlmostEqual(n1["comments"]["E"], hand_E(*UP), places=9)
        self.assertGreater(n1["comments"]["ci90"][0], 1)
        self.assertTrue(n1["H2_supported"])
        self.assertTrue(n1["H2_spread_supported"])
        n2 = res["targets"]["N2_fairford"]
        self.assertAlmostEqual(n2["comments"]["E"], 1.0, places=9)
        self.assertFalse(n2["H2_supported"])
        self.assertFalse(os.path.exists(os.path.join(self.d, "results.json.tmp")))
        self.assertEqual(json.loads(self.stdout)["H2"], res["H2"])

    def test_posts_are_reported_separately_and_never_added_in(self):
        items = spec_items({"N1_flydubai": FLAT}) + coded("N1_flydubai", "audience", 0, 300, kind="posts")
        n1 = self.run_main(items)["targets"]["N1_flydubai"]
        self.assertEqual(n1["comments"]["aud_post"], 20)
        self.assertEqual(n1["posts"]["aud_post"], 300)
        self.assertEqual(n1["posts"]["ci90"], [None, None])
        self.assertFalse(n1["H2_supported"])

    def test_off_topic_codes_are_not_counted(self):
        items = (spec_items({"N1_flydubai": FLAT})
                 + coded("N1_flydubai", "audience", 0, 100, code="not")
                 + coded("N1_flydubai", "audience", 0, 100, code="about")        # a placebo code on a narrative
                 + coded("wiki:2026-11-18:NASA", "audience", 0, 100, code="states")   # a narrative code on a placebo
                 + coded("wiki:2026-11-18:NASA", "audience", 0, 100, code="not"))
        res = self.run_main(items)
        self.assertEqual(res["targets"]["N1_flydubai"]["comments"]["aud_post"], 20)
        self.assertEqual(res["targets"]["wiki:2026-11-18:NASA"]["comments"]["aud_post"], 0)

    def test_every_on_topic_stance_counts(self):
        items = []
        for code in ("states", "rebuts", "mocks", "mentions_only"):
            items += coded("N1_flydubai", "audience", 0, 5, code=code, subreddit=code)
        self.assertEqual(self.run_main(items)["targets"]["N1_flydubai"]["comments"]["aud_post"], 20)

    def test_placebos_use_their_narratives_t0(self):
        # NASA is paired with N5 (t0 Nov 19); items are placed around N5's t0 by coded()
        res = self.run_main(spec_items({"wiki:2026-11-18:NASA": (20, 10, 20, 10)}))
        c = res["targets"]["wiki:2026-11-18:NASA"]["comments"]
        self.assertEqual((c["aud_pre"], c["aud_post"], c["cmp_pre"], c["cmp_post"]), (20, 10, 20, 10))

    def test_accounts_outside_the_sample_do_not_move_E(self):
        items = spec_items({"N1_flydubai": FLAT}) + coded("N1_flydubai", "audience", 0, 500, users=["stranger"])
        n1 = self.run_main(items)["targets"]["N1_flydubai"]
        self.assertEqual(n1["comments"]["aud_post"], 20)
        self.assertAlmostEqual(n1["comments"]["E"], 1.0, places=9)

    def test_aud_items_all_ignores_accounts_outside_the_sample(self):
        # EXPOSES BUG: aud_items_all (score.py:142) is len() of every on-topic audience comment, whoever wrote it, so it
        # disagrees with the E counts and feeds placebos["fewer_items_than_narrative"] (FINDINGS B3).
        items = spec_items({"N1_flydubai": FLAT}) + coded("N1_flydubai", "audience", 0, 500, users=["stranger"])
        n1 = self.run_main(items)["targets"]["N1_flydubai"]
        self.assertEqual(n1["aud_items_all"], 60)

    def test_duplicate_coded_lines_count_once(self):
        # FINDINGS S3, fixed 2026-12-13: a repeated (id, target) line counts once.
        one = spec_items({"N1_flydubai": FLAT})
        n1 = self.run_main(one + one)["targets"]["N1_flydubai"]
        self.assertEqual(n1["comments"]["aud_post"], 20)

    def test_secondary_onset_measure(self):
        t0 = score.ts(T0S["N1_flydubai"])
        def at(group, author, t):
            return {"id": f"s{group}{t}", "group": group, "author": author, "kind": "comments", "created_utc": t,
                    "subreddit": "news", "target": "N1_flydubai", "code": "mentions_only", "text": ""}
        onset = t0 - 2 * DAY
        items = ([at("audience", "aud0", onset + i) for i in range(3)] + [at("comparison", "cmp0", onset + 50)]
                 + [at("audience", "aud1", onset - 1)]                      # before onset: not counted
                 + [at("audience", "aud2", t0 + i) for i in range(6)]       # exactly t0 belongs to "after"
                 + [at("comparison", "cmp1", t0 + 100), at("comparison", "cmp1", t0 + 200)]
                 + [at("audience", "aud3", t0 + 48 * 3600)])                # exactly +48 h: outside
        res = self.run_main(items, onset={"N1_flydubai": "2026-09-28T19:17"})
        sec = res["targets"]["N1_flydubai"]["secondary"]
        self.assertEqual(sec["onset_to_t0"], [3, 1])
        self.assertEqual(sec["t0_to_48h"], [6, 2])
        self.assertAlmostEqual(sec["aud_share_before"], 0.75)
        self.assertAlmostEqual(sec["aud_share_after"], 0.75)
        self.assertNotIn("secondary", res["targets"]["N2_fairford"])

    def test_secondary_shares_are_none_without_items(self):
        res = self.run_main([], onset={"N1_flydubai": "2026-09-28T19:17"})
        sec = res["targets"]["N1_flydubai"]["secondary"]
        self.assertIsNone(sec["aud_share_before"])
        self.assertIsNone(sec["aud_share_after"])

    def test_pin_mismatch_stops_the_run(self):
        old = score.L.CONSTANTS_SHA256
        score.L.CONSTANTS_SHA256 = "0" * 64
        try:
            with self.assertRaises(SystemExit):
                self.run_main([])
        finally:
            score.L.CONSTANTS_SHA256 = old
        self.assertFalse(os.path.exists(os.path.join(self.d, "results.json")))


class MainH2(MainCase):
    def verdict(self, ups, **kw):
        res = self.run_main(spec_items({n: UP for n in ups}), **kw)
        return res

    def test_three_supported_is_supported(self):
        res = self.verdict(FIVE[:3])
        self.assertEqual(res["H2"], {"supported_n": 3, "verdict": "supported"})
        self.assertEqual(res["H2_spread"], {"supported_n": 3, "verdict": "supported"})

    def test_two_supported_is_mixed(self):
        self.assertEqual(self.verdict(FIVE[:2])["H2"], {"supported_n": 2, "verdict": "mixed"})

    def test_one_supported_is_against(self):
        self.assertEqual(self.verdict(FIVE[:1])["H2"], {"supported_n": 1, "verdict": "against"})

    def test_none_supported_is_against(self):
        self.assertEqual(self.verdict([])["H2"], {"supported_n": 0, "verdict": "against"})

    def test_all_five(self):
        self.assertEqual(self.verdict(FIVE)["H2"], {"supported_n": 5, "verdict": "supported"})

    def test_reserve_narrative_is_measured_but_never_counted(self):
        res = self.verdict(FIVE[:2] + ["N6_irgc_letter"])
        self.assertTrue(res["targets"]["N6_irgc_letter"]["H2_supported"])
        self.assertEqual(res["H2"], {"supported_n": 2, "verdict": "mixed"})

    def test_excluded_narrative_counts_as_not_supported(self):
        res = self.verdict(FIVE[:3], exclude=["N3_france"])
        n3 = res["targets"]["N3_france"]
        self.assertTrue(n3["excluded"])
        self.assertFalse(n3["H2_supported"])
        self.assertFalse(n3["H2_spread_supported"])
        self.assertAlmostEqual(n3["comments"]["E"], hand_E(*UP), places=9)      # still measured and reported
        self.assertEqual(res["H2"], {"supported_n": 2, "verdict": "mixed"})
        self.assertEqual(res["H2_spread"], {"supported_n": 2, "verdict": "mixed"})
        self.assertFalse(res["targets"]["N1_flydubai"]["excluded"])

    def test_too_few_to_call_counts_as_not_supported(self):
        # E is huge but the audience has 9 post items
        res = self.run_main(spec_items({"N1_flydubai": (0, 9, 40, 20)}))
        c = res["targets"]["N1_flydubai"]["comments"]
        self.assertGreater(c["E"], 10)
        self.assertTrue(c["too_few_to_call"])
        self.assertFalse(res["targets"]["N1_flydubai"]["H2_supported"])

    def test_pretrend_flag_blocks_h2(self):
        t0 = score.ts(T0S["N1_flydubai"])
        items = coded("N1_flydubai", "audience", 0, 200) + coded("N1_flydubai", "comparison", 40, 20)
        # audience pre window: 2 items in the first week, 18 in the second (rising before t0)
        for i in range(20):
            it = dict(items[0], id=f"pre{i}", author=USERS["audience"][i],
                      created_utc=t0 - (10 if i < 2 else 3) * DAY)
            items.append(it)
        n1 = self.run_main(items)["targets"]["N1_flydubai"]
        self.assertAlmostEqual(n1["comments"]["pretrend"], (18.5 / 2.5) / (20.5 / 20.5), places=9)
        self.assertTrue(n1["comments"]["pretrend_flag"])
        self.assertGreater(n1["comments"]["E"], C.H2_EFFECT_MIN)
        self.assertGreater(n1["comments"]["ci90"][0], 1)
        self.assertFalse(n1["H2_supported"])


class MainSpread(MainCase):
    def test_spread_drops_hasan_piker_rows_for_both_groups(self):
        items = (coded("N1_flydubai", "audience", 40, 20)                                    # elsewhere: flat
                 + coded("N1_flydubai", "audience", 0, 60, subreddit="Hasan_Piker")          # the jump is in his sub
                 + coded("N1_flydubai", "comparison", 40, 20)
                 + coded("N1_flydubai", "comparison", 10, 3, subreddit="Hasan_Piker"))
        n1 = self.run_main(items)["targets"]["N1_flydubai"]
        c, s = n1["comments"], n1["comments_spread"]
        self.assertEqual((c["aud_pre"], c["aud_post"], c["cmp_pre"], c["cmp_post"]), (40, 80, 50, 23))
        self.assertEqual((s["aud_pre"], s["aud_post"], s["cmp_pre"], s["cmp_post"]), (40, 20, 40, 20))
        self.assertAlmostEqual(c["E"], hand_E(40, 80, 50, 23), places=9)
        self.assertAlmostEqual(s["E"], 1.0, places=9)
        self.assertIsNotNone(s["ci90"][0])
        self.assertTrue(n1["H2_supported"])
        self.assertFalse(n1["H2_spread_supported"])

    def test_spread_equals_primary_without_hasan_piker_rows(self):
        n1 = self.run_main(spec_items({"N1_flydubai": UP}))["targets"]["N1_flydubai"]
        self.assertEqual(n1["comments"], n1["comments_spread"])

    def test_spread_exclusion_is_case_insensitive(self):
        # FINDINGS S4, fixed 2026-12-13.
        items = coded("N1_flydubai", "audience", 0, 60, subreddit="hasan_piker")
        s = self.run_main(items)["targets"]["N1_flydubai"]["comments_spread"]
        self.assertEqual(s["aud_post"], 0)


class MainH3(MainCase):
    CMP = (40, 20)

    def h3(self, aud):
        return self.run_main(spec_items({n: (*aud[n], *self.CMP) for n in aud}))["H3"]

    def by_rank(self, k):
        """All five share 60 post items; E falls as the pre count rises. N4 gets the k-th smallest pre count."""
        pres = [10, 20, 30, 40, 50]
        others = [n for n in FIVE if n != "N4_iowa"]
        order = others[:k - 1] + ["N4_iowa"] + others[k - 1:]
        return {n: (p, 60) for n, p in zip(order, pres)}

    def test_rank_1_with_negative_spearman_is_supported(self):
        h = self.h3(self.by_rank(1))
        self.assertEqual(h["rank_of_N4"], 1)
        self.assertAlmostEqual(h["spearman_pre_vs_E"], -1.0)
        self.assertEqual(h["verdict"], "supported")

    def test_rank_2_and_3_are_mixed(self):
        for k in (2, 3):
            with self.subTest(rank=k):
                h = self.h3(self.by_rank(k))
                self.assertEqual(h["rank_of_N4"], k)
                self.assertEqual(h["verdict"], "mixed")

    def test_rank_4_and_5_are_against(self):
        for k in (4, 5):
            with self.subTest(rank=k):
                h = self.h3(self.by_rank(k))
                self.assertEqual(h["rank_of_N4"], k)
                self.assertEqual(h["verdict"], "against")

    def test_rank_1_with_positive_spearman_is_mixed(self):
        aud = {"N1_flydubai": (10, 10), "N2_fairford": (20, 24), "N3_france": (30, 42), "N5_asmongold_gta": (40, 64),
               "N4_iowa": (50, 400)}
        h = self.h3(aud)
        self.assertEqual(h["rank_of_N4"], 1)
        self.assertAlmostEqual(h["spearman_pre_vs_E"], 1.0)
        self.assertEqual(h["verdict"], "mixed")

    def test_reserve_narrative_is_not_ranked(self):
        aud = self.by_rank(1)
        aud["N6_irgc_letter"] = (1, 500)          # by far the largest E, but N6 is never counted
        self.assertEqual(self.h3(aud)["rank_of_N4"], 1)

    def test_tied_E_does_not_put_N4_fourth(self):
        # EXPOSES BUG: score.py:168-170 ranks with a stable sort, so ties are broken by dictionary order and N4 (4th
        # in NARRATIVES) lands 4th whenever E is tied. With no items at all every E is exactly 1.0 and H3 comes out
        # "against" (PREDICTIONS: against only "if N4's E ranks 4th or 5th"). FINDINGS B1.
        h = self.run_main([])["H3"]
        self.assertNotEqual(h["verdict"], "against")

    def test_N4_tied_for_first_gets_the_worse_rank(self):
        # constants v7 3 (decided 2026-12-13): ties give N4 the worse rank (conservative for H3), independent of order.
        aud = {"N1_flydubai": (10, 60), "N4_iowa": (10, 60), "N2_fairford": (30, 60), "N3_france": (40, 60),
               "N5_asmongold_gta": (50, 60)}
        self.assertEqual(self.h3(aud)["rank_of_N4"], 2)

    def test_too_few_and_excluded_narratives_are_not_ranked(self):
        # SURPRISING (FINDINGS S5): H3 ranks E for all five, including narratives that are "too few to call" or
        # excluded. Here N1 has 3 audience items in all, E = 7, and pushes N4 to rank 2.
        aud = self.by_rank(1)
        aud["N1_flydubai"] = (0, 3)
        items = spec_items({n: (*aud[n], *self.CMP) for n in aud})
        res = self.run_main(items, exclude=["N1_flydubai"])
        self.assertTrue(res["targets"]["N1_flydubai"]["comments"]["too_few_to_call"])
        self.assertNotIn("N1_flydubai", res["H3"]["callable"])        # v7: not ranked
        self.assertEqual(res["H3"]["rank_of_N4"], 1)


class MainPlacebos(MainCase):
    IN = (20, 10, 20, 10)       # E = 1.0, 10 audience post items: callable, inside the band
    ABOVE = (20, 40, 20, 10)    # E = 3.86
    BELOW = (40, 10, 20, 10)    # E = 0.51

    def placebos(self, n_in=0, n_above=0, n_below=0, extra=None):
        kinds = [self.IN] * n_in + [self.ABOVE] * n_above + [self.BELOW] * n_below
        spec = dict(zip(PLACEBOS, kinds))
        spec.update(extra or {})
        self.res = self.run_main(spec_items(spec))
        return self.res["placebos"]

    def test_values_by_hand(self):
        self.placebos(1, 1, 1)
        t = self.res["targets"]
        self.assertAlmostEqual(t[PLACEBOS[0]]["comments"]["E"], 1.0, places=9)
        self.assertAlmostEqual(t[PLACEBOS[1]]["comments"]["E"], 40.5 / 10.5, places=9)
        self.assertAlmostEqual(t[PLACEBOS[2]]["comments"]["E"], 20.5 / 40.5, places=9)
        self.assertEqual((t[PLACEBOS[0]]["inside_null_band"], t[PLACEBOS[0]]["above_band"]), (True, False))
        self.assertEqual((t[PLACEBOS[1]]["inside_null_band"], t[PLACEBOS[1]]["above_band"]), (False, True))
        self.assertEqual((t[PLACEBOS[2]]["inside_null_band"], t[PLACEBOS[2]]["above_band"]), (False, False))
        self.assertNotIn("H2_supported", t[PLACEBOS[0]])

    def test_all_too_few_is_untestable_and_the_null_does_not_hold(self):
        p = self.placebos()
        self.assertEqual((p["too_few"], p["inside_band"], p["above_band"]), (12, 0, 0))
        self.assertTrue(p["untestable"])
        self.assertFalse(p["null_holds"])
        self.assertFalse(p["withdraws_H2_credit"])

    def test_six_too_few_is_testable_seven_is_not(self):
        p = self.placebos(n_in=6)
        self.assertEqual((p["too_few"], p["inside_band"]), (6, 6))
        self.assertFalse(p["untestable"])
        self.assertTrue(p["null_holds"])
        p = self.placebos(n_in=5)
        self.assertEqual(p["too_few"], 7)
        self.assertTrue(p["untestable"])
        self.assertFalse(p["null_holds"])

    def test_twelve_inside_holds(self):
        p = self.placebos(n_in=12)
        self.assertEqual((p["too_few"], p["inside_band"], p["above_band"]), (0, 12, 0))
        self.assertTrue(p["null_holds"])

    def test_two_above_still_holds(self):
        p = self.placebos(n_in=10, n_above=2)
        self.assertEqual((p["inside_band"], p["above_band"]), (10, 2))
        self.assertTrue(p["null_holds"])
        self.assertFalse(p["withdraws_H2_credit"])

    def test_three_above_fails_and_withdraws_h2_credit(self):
        p = self.placebos(n_in=9, n_above=3)
        self.assertFalse(p["null_holds"])
        self.assertTrue(p["withdraws_H2_credit"])

    def test_three_above_fails_even_with_ten_inside_or_too_few(self):
        # 7 inside + 2 too few + 3 above: only 9 inside-or-too-few and 3 above
        p = self.placebos(n_in=7, n_above=3)
        self.assertEqual((p["too_few"], p["inside_band"], p["above_band"]), (2, 7, 3))
        self.assertFalse(p["null_holds"])
        self.assertTrue(p["withdraws_H2_credit"])

    def test_too_few_count_toward_the_ten(self):
        p = self.placebos(n_in=8, n_above=2)          # 8 inside + 2 too few = 10, 2 above
        self.assertEqual((p["too_few"], p["inside_band"], p["above_band"]), (2, 8, 2))
        self.assertTrue(p["null_holds"])

    def test_below_the_band_breaks_the_null_without_withdrawing_credit(self):
        p = self.placebos(n_in=9, n_below=3)
        self.assertEqual((p["inside_band"], p["above_band"]), (9, 0))
        self.assertFalse(p["null_holds"])
        self.assertFalse(p["withdraws_H2_credit"])
        p = self.placebos(n_in=10, n_below=2)
        self.assertTrue(p["null_holds"])

    def test_too_few_placebo_above_the_band_is_not_counted_above(self):
        p = self.placebos(n_in=6, extra={PLACEBOS[11]: (0, 9, 20, 10)})      # E = 18, but 9 post items
        self.assertEqual(p["above_band"], 0)
        self.assertEqual(p["too_few"], 6)

    def test_h2_verdict_is_not_changed_by_the_placebo_withdrawal(self):
        # SURPRISING (FINDINGS S6): withdraws_H2_credit is reported, but res["H2"]["verdict"] stays "supported".
        spec = dict(zip(PLACEBOS, [self.IN] * 9 + [self.ABOVE] * 3))
        spec.update({n: UP for n in FIVE[:3]})
        res = self.run_main(spec_items(spec))
        self.assertTrue(res["placebos"]["withdraws_H2_credit"])
        self.assertEqual(res["H2"]["verdict"], "supported")

    def test_fewer_items_than_narrative(self):
        n1a, n1b = C.PLACEBOS["N1_flydubai"]
        n2a, n2b = C.PLACEBOS["N2_fairford"]
        spec = {"N1_flydubai": UP, n1a: self.IN, "N2_fairford": self.IN, n2a: UP, n2b: self.IN}
        p = self.run_main(spec_items(spec))["placebos"]
        # N1 (120 audience items): both placebos have fewer (30 and 0). N2 (30): one has more (120), one equal (30).
        # The other eight pairs are 0 vs 0: not fewer.
        self.assertEqual(p["fewer_items_than_narrative"], 2)


class MainH4(MainCase):
    N = "N2_fairford"

    def h4(self, pre_phrase=0, pre_plain=10, post_phrase=2, post_plain=18, cmp_phrase=0, cmp_plain=20, post_day=1.5,
           phrase="those diesel thieves again", extra=()):
        n = self.N
        items = (coded(n, "audience", pre_phrase, 0, text=phrase, subreddit="a")
                 + coded(n, "audience", pre_plain, 0, text="fairford arrests", subreddit="b")
                 + coded(n, "audience", 0, post_phrase, text=phrase, subreddit="c", post_day=post_day)
                 + coded(n, "audience", 0, post_plain, text="fairford arrests", subreddit="d")
                 + coded(n, "comparison", 0, cmp_phrase, text=phrase, subreddit="e")
                 + coded(n, "comparison", 0, cmp_plain, text="fairford arrests", subreddit="f")
                 + list(extra))
        self.res = self.run_main(items)
        return self.res["H4"][n]

    def test_supported(self):
        h = self.h4()
        self.assertEqual((h["post_items"], h["pre_items"]), (20, 10))
        self.assertAlmostEqual(h["post_share"], 0.10)
        self.assertEqual(h["pre_share"], 0)
        self.assertEqual(h["comparison_post_share"], 0)
        self.assertFalse(h["untestable"])
        self.assertTrue(h["supported"])
        self.assertEqual(self.res["H4_overall"], "supported_somewhere")
        self.assertEqual(self.res["H4"]["N3_france"]["supported"], False)

    def test_share_bar_is_inclusive_at_five_percent(self):
        self.assertTrue(self.h4(post_phrase=1, post_plain=19)["supported"])        # 1 of 20 = 5%
        self.assertFalse(self.h4(post_phrase=1, post_plain=20)["supported"])       # 1 of 21 = 4.8%

    def test_untestable_below_ten_pre_items(self):
        h = self.h4(pre_plain=9)
        self.assertTrue(h["untestable"])
        self.assertFalse(h["supported"])
        self.assertEqual(self.res["H4_overall"], "untestable")        # v7: no testable narrative

    def test_phrase_already_used_before_is_not_supported(self):
        h = self.h4(pre_phrase=1, pre_plain=9)                                     # 10% of the pre window
        self.assertFalse(h["untestable"])
        self.assertAlmostEqual(h["pre_share"], 0.10)
        self.assertFalse(h["supported"])

    def test_pre_share_bar_is_inclusive_at_one_percent(self):
        self.assertTrue(self.h4(pre_phrase=1, pre_plain=99)["supported"])          # 1 of 100 = 1%
        self.assertFalse(self.h4(pre_phrase=1, pre_plain=98)["supported"])         # 1 of 99

    def test_comparison_group_using_the_phrase_blocks(self):
        h = self.h4(cmp_phrase=1, cmp_plain=19)                                    # 5% > 1%
        self.assertAlmostEqual(h["comparison_post_share"], 0.05)
        self.assertFalse(h["supported"])
        self.assertTrue(self.h4(cmp_phrase=1, cmp_plain=99)["supported"])          # exactly 1%

    def test_no_comparison_items_is_untestable(self):
        h = self.h4(cmp_plain=0)                                     # v7 3: a missing comparison share does not pass
        self.assertIsNone(h["comparison_post_share"])
        self.assertTrue(h["untestable"])
        self.assertFalse(h["supported"])

    def test_no_post_items_is_not_supported(self):
        h = self.h4(post_phrase=0, post_plain=0)
        self.assertIsNone(h["post_share"])
        self.assertFalse(h["supported"])

    def test_post_window_is_fourteen_days(self):
        self.assertEqual(self.h4(post_day=13.9)["post_items"], 20)                 # day 13.9: inside [t0, t0 + 14 d)
        self.assertTrue(self.h4(post_day=13.9)["supported"])
        h = self.h4(post_day=14.0)                                                 # exactly + 14 d: outside
        self.assertEqual(h["post_items"], 18)
        self.assertFalse(h["supported"])

    def test_phrases_match_case_insensitively_and_in_both_forms(self):
        for phrase in ("Diesel THIEF spotted", "like the film Four Lions"):
            with self.subTest(phrase=phrase):
                self.assertTrue(self.h4(phrase=phrase)["supported"])
        self.assertFalse(self.h4(phrase="diesel was stolen by thieves")["supported"])

    def test_n3_uses_its_own_phrases(self):
        self.N = "N3_france"
        self.assertTrue(self.h4(phrase="have you seen France lately")["supported"])       # v7 marker
        self.assertFalse(self.h4(phrase="rioting is a French tradition")["supported"])  # dropped in v7
        self.assertFalse(self.h4(phrase="those diesel thieves again")["supported"])
        self.N = "N2_fairford"

    def test_only_n2_and_n3_are_tested(self):
        self.h4()
        self.assertEqual(set(self.res["H4"]), {"N2_fairford", "N3_france"})

    def test_both_untestable_is_reported_as_untestable(self):
        # FINDINGS S7, fixed in constants v7 3.
        res = self.run_main([])
        self.assertTrue(all(v["untestable"] for v in res["H4"].values()))
        self.assertEqual(res["H4_overall"], "untestable")

    def test_accounts_outside_the_sample_are_ignored(self):
        # EXPOSES BUG: H4 (score.py:191-193) filters by time window only, never by sample membership, unlike
        # per_account(). 50 phrase-free items by an account outside the sample dilute the share to 2/70 (FINDINGS B2).
        extra = coded(self.N, "audience", 0, 50, text="fairford arrests", subreddit="g", users=["stranger"])
        h = self.h4(extra=extra)
        self.assertEqual(h["post_items"], 20)
        self.assertTrue(h["supported"])


if __name__ == "__main__":
    unittest.main()
