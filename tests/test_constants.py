"""Unit tests for patient_zero/constants.py (v6) and what the tools expect from it. No data is read.

  <venv>/python -I -m unittest discover -s tests -v
"""
import ast, glob, hashlib, os, re, sys, unittest
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from patient_zero import constants as C, constants_lock as L  # noqa: E402

CONSTANTS_PY = os.path.join(ROOT, "patient_zero", "constants.py")


def slurp(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def placebo_ids():
    return [p for ps in C.PLACEBOS.values() for p in ps]


class Pin(unittest.TestCase):
    def test_pin_matches_file(self):
        with open(CONSTANTS_PY, "rb") as f:
            raw = f.read().replace(b"\r\n", b"\n")
        self.assertEqual(hashlib.sha256(raw).hexdigest(), L.CONSTANTS_SHA256)

    def test_pin_is_the_hash_named_in_the_latest_predictions_addendum(self):
        text = slurp(os.path.join(ROOT, "PREDICTIONS.md"))
        hashes = re.findall(r"constants v(\d+) sha256 `([0-9a-f]+)\.\.\.`", text)
        self.assertTrue(hashes)
        v, h = hashes[-1]
        self.assertEqual(int(v), C.VERSION)
        self.assertTrue(L.CONSTANTS_SHA256.startswith(h))

    def test_version_and_not_frozen(self):
        self.assertIs(C.FROZEN, False)
        self.assertIn(f"version {C.VERSION}", C.__doc__)


class Overrides(unittest.TestCase):
    """Later assignments override earlier ones: the values in effect must be the v5/v6 ones."""

    def test_v5_values_in_effect(self):
        self.assertEqual(C.AUDIENCE_SAMPLE, 3000)
        self.assertEqual(C.COMPARISON_SAMPLE, 3000)
        self.assertEqual(C.COMPARISON_LOOKBACK, ("2026-09-01", "2026-09-13"))
        self.assertEqual(C.SAMPLE_SEED, 20261213)
        self.assertIn("COMPARISON_LOOKBACK", C.COMPARISON_MATCH)

    def test_v6_values_in_effect(self):
        self.assertEqual(C.SMOOTH, 0.5)
        self.assertEqual(C.MIN_COMPARISON_ITEMS, 5)
        self.assertEqual(C.MIN_PRE_ITEMS_PRETREND, 10)
        self.assertEqual(C.SECONDARY_HOURS, 48)
        self.assertEqual(C.EXCLUDE_FOR_SPREAD, {"Hasan_Piker"})
        self.assertEqual(C.RECALL_PER_TARGET, 100)
        self.assertEqual(C.PLACEBO_UNTESTABLE_IF_TOO_FEW, 7)

    def test_unchanged_v4_values(self):
        self.assertEqual((C.PRE_DAYS, C.POST_DAYS, C.EVENT_DAYS), (14, 7, 14))
        self.assertEqual(C.MIN_POST_ITEMS, 10)
        self.assertEqual(C.PRETREND_MAX, 1.5)
        self.assertEqual(C.H1_MIN_GAP_HOURS, 12)
        self.assertEqual(C.H2_EFFECT_MIN, 1.5)
        self.assertEqual((C.H2_SUPPORT_MIN, C.H2_AGAINST_MAX), (3, 1))
        self.assertEqual((C.H1_SUPPORT_MIN, C.H1_AGAINST_MAX), (4, 2))
        self.assertEqual(C.PLACEBO_NULL_BAND, (0.67, 1.5))
        self.assertEqual((C.PLACEBO_NULL_MIN, C.PLACEBO_ABOVE_FAIL), (10, 3))
        self.assertEqual((C.H4_PHRASE_SHARE_MIN, C.H4_PHRASE_BASE_MAX), (0.05, 0.01))
        self.assertEqual(C.AUDIENCE_LOOKBACK, ("2026-07-20", "2026-09-13"))
        self.assertEqual(C.AUDIENCE_MIN_COMMENTS, 3)
        self.assertEqual(C.EXCLUDED_AUTHORS, {"[deleted]", "AutoModerator"})
        self.assertEqual((C.BOOTSTRAP_DRAWS, C.BOOTSTRAP_SEED), (2000, 20261212))
        self.assertEqual(C.RECALL_SAMPLE_PER_PLATFORM, 400)

    def test_only_the_documented_names_are_assigned_twice(self):
        """A name assigned twice by accident would silently change a study constant."""
        tree = ast.parse(slurp(CONSTANTS_PY))
        seen, twice = set(), set()
        for node in tree.body:
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    (twice if t.id in seen else seen).add(t.id)
        self.assertEqual(twice, {"AUDIENCE_SAMPLE", "COMPARISON_EXCLUDE", "COMPARISON_MATCH", "SAMPLE_SEED", "SMOOTH",
                                 "NARRATIVES", "H4_PHRASES", "NARRATIVE_PREFILTER", "PLACEBO_PREFILTER"})   # v5-v8


class Structure(unittest.TestCase):
    def test_placebo_prefilter_keys_are_exactly_the_placebos(self):
        self.assertEqual(set(C.PLACEBO_PREFILTER), set(placebo_ids()))

    def test_twelve_distinct_placebos_two_per_narrative(self):
        ids = placebo_ids()
        self.assertEqual(len(ids), 12)
        self.assertEqual(len(set(ids)), 12)
        self.assertEqual(set(C.PLACEBOS), set(C.NARRATIVES))
        for n, ps in C.PLACEBOS.items():
            self.assertEqual(len(ps), C.PLACEBOS_PER_NARRATIVE, n)

    def test_placebo_ids_have_the_shape_the_tools_split_on(self):
        # score.py uses startswith("wiki:"); code_items.placebo_rule splits on ":" into (wiki, date, title)
        for p in placebo_ids():
            m = re.fullmatch(r"wiki:(\d{4}-\d{2}-\d{2}):(.+)", p)
            self.assertIsNotNone(m, p)
            date.fromisoformat(m.group(1))
            self.assertNotIn(":", m.group(2), p)

    def test_narrative_prefilter_keys_are_exactly_the_narratives(self):
        self.assertEqual(set(C.NARRATIVE_PREFILTER), set(C.NARRATIVES))

    def test_no_narrative_key_looks_like_a_placebo(self):
        for n in C.NARRATIVES:
            self.assertFalse(n.startswith("wiki:"))

    def test_five_scored_narratives_and_one_reserve(self):
        five = [n for n in C.NARRATIVES if not C.NARRATIVES[n].get("reserve")]
        self.assertEqual(five, ["N1_flydubai", "N2_fairford", "N3_france", "N4_iowa", "N5_asmongold_gta"])
        self.assertTrue(C.NARRATIVES["N6_irgc_letter"]["reserve"])

    def test_h4_phrases_belong_to_narratives(self):
        self.assertEqual(set(C.H4_PHRASES), {"N2_fairford", "N3_france"})
        self.assertLessEqual(set(C.H4_PHRASES), set(C.NARRATIVES))

    def test_every_regex_compiles(self):
        n = 0
        for table in (C.NARRATIVE_PREFILTER, C.PLACEBO_PREFILTER):
            for k, groups in table.items():
                self.assertTrue(groups, k)
                for g in groups:
                    self.assertTrue(g, k)
                    for r in g:
                        re.compile(r, re.I)
                        n += 1
        for k, pats in C.H4_PHRASES.items():
            for r in pats:
                re.compile(r, re.I)
                n += 1
        self.assertGreater(n, 50)

    def test_no_regex_matches_the_empty_string(self):
        for table in (C.NARRATIVE_PREFILTER, C.PLACEBO_PREFILTER):
            for k, groups in table.items():
                for g in groups:
                    for r in g:
                        self.assertIsNone(re.search(r, "", re.I), (k, r))

    def test_event_windows_fit_inside_the_outcome_window(self):
        """WINDOW = 14 days before the first day 0 to 14 days after the last (pull_histories pulls WINDOW only)."""
        lo, hi = (date.fromisoformat(x) for x in C.WINDOW)
        for n, v in C.NARRATIVES.items():
            d0 = date.fromisoformat(v["first_exposure"][0])
            self.assertGreaterEqual(d0 - timedelta(days=C.PRE_DAYS), lo, n)
            self.assertLessEqual(d0 + timedelta(days=C.EVENT_DAYS), hi, n)
            self.assertLessEqual(v["first_exposure"][0], v["creator_event"][0], n)

    def test_lookbacks_end_before_the_window(self):
        self.assertLess(C.AUDIENCE_LOOKBACK[1], C.WINDOW[0])
        self.assertLess(C.COMPARISON_LOOKBACK[1], C.WINDOW[0])
        self.assertGreaterEqual(C.COMPARISON_LOOKBACK[0], C.AUDIENCE_LOOKBACK[0])

    def test_threshold_orderings(self):
        self.assertLess(C.PLACEBO_NULL_BAND[0], 1)
        self.assertGreater(C.PLACEBO_NULL_BAND[1], 1)
        self.assertLess(C.H2_AGAINST_MAX, C.H2_SUPPORT_MIN)
        self.assertLess(C.H1_AGAINST_MAX, C.H1_SUPPORT_MIN)
        self.assertLess(C.H4_PHRASE_BASE_MAX, C.H4_PHRASE_SHARE_MIN)
        self.assertLess(C.PLACEBO_UNTESTABLE_IF_TOO_FEW, len(placebo_ids()))
        self.assertLessEqual(C.PLACEBO_NULL_MIN, len(placebo_ids()))


class ToolsAndDocs(unittest.TestCase):
    def test_every_constant_the_tools_read_exists(self):
        used = {}
        for f in sorted(glob.glob(os.path.join(ROOT, "tools", "*.py"))):
            for name in re.findall(r"\bC\.([A-Z][A-Z_0-9]*)\b", slurp(f)):
                used.setdefault(name, os.path.basename(f))
        self.assertGreater(len(used), 30)
        missing = {n: f for n, f in used.items() if not hasattr(C, n)}
        self.assertEqual(missing, {})

    def test_every_lock_name_the_tools_read_exists(self):
        for f in sorted(glob.glob(os.path.join(ROOT, "tools", "*.py"))):
            for name in re.findall(r"\bL\.([A-Z][A-Z_0-9]*)\b", slurp(f)):
                self.assertTrue(hasattr(L, name), (name, f))

    def test_prediction_thresholds_no_tool_reads(self):
        """GAP, not a failure (FINDINGS G1): these cutoffs exist in constants and PREDICTIONS.md but no tool applies
        them, so today they are applied by hand. The list is pinned here so that a change shows up."""
        text = "".join(slurp(f) for f in sorted(glob.glob(os.path.join(ROOT, "tools", "*.py"))))
        names = ["H1_SUPPORT_MIN", "H1_AGAINST_MAX", "PLACEBO_SALIENCE_MIN", "RECALL_MIN", "COVERAGE_GAP_MAX_HOURS",
                 "COMPARISON_SAMPLE", "H1_MIN_GAP_HOURS", "H2_SUPPORT_MIN", "PLACEBO_NULL_MIN"]
        unread = [n for n in names if not re.search(r"\bC\." + n + r"\b", text)]
        # 2026-12-13: tools/results.py now applies the H1, salience, recall and coverage cutoffs. COMPARISON_SAMPLE
        # stays unread on purpose: the comparison sample is the 1:1 match of the audience sample, so it equals it.
        self.assertEqual(unread, ["COMPARISON_SAMPLE"])

    def test_numbers_quoted_in_predictions_match_the_constants(self):
        """PREDICTIONS.md quotes thresholds as `NAME` (number ...): each must equal the constant in effect."""
        text = slurp(os.path.join(ROOT, "PREDICTIONS.md"))
        found = re.findall(r"`([A-Z][A-Z_0-9]+)` \((\d+(?:\.\d+)?)(%?)", text)
        self.assertGreaterEqual(len(found), 12)
        for name, num, pct in found:
            want = getattr(C, name)
            if isinstance(want, tuple):
                want = want[0]
            got = float(num) / (100 if pct else 1)
            self.assertAlmostEqual(got, want, msg=name)

    def test_predictions_names_exist(self):
        text = slurp(os.path.join(ROOT, "PREDICTIONS.md"))
        for name in set(re.findall(r"`([A-Z][A-Z_0-9]{3,})`", text)):
            self.assertTrue(hasattr(C, name), name)


if __name__ == "__main__":
    unittest.main()
