"""Tests for tools/results.py (constants v9 rules), synthetic data only."""
import json, os, shutil, sys, tempfile, unittest, zipfile
from types import SimpleNamespace

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
from patient_zero import constants as C  # noqa: E402
import results, score  # noqa: E402

DAY, H = 86400.0, 3600.0
N1 = "N1_flydubai"
FIVE = [n for n in C.NARRATIVES if not C.NARRATIVES[n].get("reserve")]


class Coverage(unittest.TestCase):
    t0 = score.ts(C.T0_UTC[N1])

    def even(self, step_h):
        lo, hi = self.t0 - C.PRE_DAYS * DAY, self.t0 + C.EVENT_DAYS * DAY
        t, out = lo, []
        while t < hi:
            out.append(t)
            t += step_h * H
        return out

    def test_even_stream_gap_is_the_step(self):
        self.assertAlmostEqual(results.coverage(self.even(2), self.t0), 2.0)

    def test_a_silent_day_inside_the_window(self):
        ts = [t for t in self.even(1) if not (self.t0 - 3 * DAY <= t < self.t0 - 2 * DAY)]
        self.assertAlmostEqual(results.coverage(ts, self.t0), 25.0)

    def test_silent_window_edges_count(self):
        ts = [t for t in self.even(1) if t >= self.t0 - C.PRE_DAYS * DAY + 30 * H]
        self.assertGreaterEqual(results.coverage(ts, self.t0), 30.0)

    def test_items_outside_the_window_are_ignored(self):
        self.assertAlmostEqual(results.coverage([], self.t0), (C.PRE_DAYS + C.EVENT_DAYS) * 24)


def item(i, target, code, kind="comments"):
    return {"id": f"x{i}", "target": target, "code": code, "kind": kind}


class Recall(unittest.TestCase):
    def test_formula(self):
        coded = [item(i, N1, "states") for i in range(80)] + [item(100 + i, N1, "not") for i in range(50)]
        rc = [item(200 + i, N1, "mentions_only") for i in range(10)] + [item(300 + i, N1, "not") for i in range(90)]
        r, d = results.recall(coded, rc, {"recall_by_target": {N1: [100, 200]}}, N1)
        self.assertEqual(d["P"], 80)
        self.assertAlmostEqual(d["missed_estimate"], 20.0)          # 10% of 200
        self.assertAlmostEqual(r, 0.80)

    def test_posts_and_duplicates_do_not_add_to_P(self):
        coded = [item(1, N1, "states"), item(1, N1, "states"), item(2, N1, "states", kind="posts")]
        r, d = results.recall(coded, [item(9, N1, "not")], {"recall_by_target": {N1: [1, 10]}}, N1)
        self.assertEqual(d["P"], 1)
        self.assertEqual(r, 1.0)

    def test_uncoded_sample_items_are_left_out(self):
        rc = [item(1, N1, "uncoded"), item(2, N1, "states"), item(3, N1, "not")]
        _, d = results.recall([item(9, N1, "states")], rc, {"recall_by_target": {N1: [3, 10]}}, N1)
        self.assertEqual(d["sample_coded"], 2)
        self.assertAlmostEqual(d["sample_on_topic_share"], 0.5)

    def test_no_sample_is_none(self):
        r, _ = results.recall([item(1, N1, "states")], [], {}, N1)
        self.assertIsNone(r)

    def test_other_targets_ignored(self):
        rc = [item(1, "N2_fairford", "states")]
        r, _ = results.recall([item(2, N1, "states")], rc, {"recall_by_target": {N1: [0, 0]}}, N1)
        self.assertIsNone(r)


class H1(unittest.TestCase):
    def org(self, *verdicts):
        return {n: {"verdict": v} for n, v in zip(FIVE, verdicts)}

    def test_cutoffs(self):
        self.assertEqual(results.h1(self.org(*["follows"] * 4, "leads_or_ties"))["verdict"], "supported")
        self.assertEqual(results.h1(self.org(*["follows"] * 3, *["leads_or_ties"] * 2))["verdict"], "mixed")
        self.assertEqual(results.h1(self.org(*["follows"] * 2, *["leads_or_ties"] * 3))["verdict"], "against")

    def test_undetermined_counts_as_neither_and_marks_provisional(self):
        h = results.h1(self.org("leads_or_ties", *["undetermined"] * 4))
        self.assertEqual((h["verdict"], h["if_undetermined_all_follow"], h["provisional"]),
                         ("against", "supported", True))

    def test_missing_narrative_is_undetermined(self):
        h = results.h1({})
        self.assertEqual(h["undetermined"], 5)

    def test_settled_is_not_provisional(self):
        h = results.h1(self.org(*["leads_or_ties"] * 3, "undetermined", "follows"))
        self.assertFalse(h["provisional"])                          # at most 2 follow either way


class Files(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def scores(self, h2="supported", above=0, fewer=10, excluded=()):
        targets = {n: {"excluded": n in excluded} for n in C.NARRATIVES}
        sc = {"constants_version": C.VERSION, "targets": targets,
              "H2": {"supported_n": 3, "verdict": h2}, "H2_spread": {"supported_n": 3, "verdict": h2},
              "H3": {"verdict": "mixed"}, "H4": {}, "H4_overall": "against",
              "placebos": {"above_band": above, "withdraws_H2_credit": above >= C.PLACEBO_ABOVE_FAIL,
                           "fewer_items_than_narrative": fewer}}
        p = os.path.join(self.d, "scores.json")
        json.dump(sc, open(p, "w"))
        return p

    def origins(self):
        p = os.path.join(self.d, "origins.json")
        json.dump({N1: {"verdict": "leads_or_ties"}}, open(p, "w"))
        return p

    def run_v(self, **kw):
        g = kw.pop("gates", None)
        a = SimpleNamespace(scores=self.scores(**kw), origins=self.origins(), gates=g,
                            out=os.path.join(self.d, "v.json"))
        return results.verdicts(a)

    def test_h2_credited_unless_placebos_withdraw(self):
        self.assertTrue(self.run_v()["H2"]["credited_to_him"])
        v = self.run_v(above=C.PLACEBO_ABOVE_FAIL)
        self.assertEqual(v["H2"]["verdict"], "supported")
        self.assertFalse(v["H2"]["credited_to_him"])

    def test_salience(self):
        self.assertTrue(self.run_v(fewer=C.PLACEBO_SALIENCE_MIN)["placebos"]["salience_weakness_confirmed"])
        self.assertFalse(self.run_v(fewer=C.PLACEBO_SALIENCE_MIN - 1)["placebos"]["salience_weakness_confirmed"])

    def test_old_constants_refused(self):
        p = self.scores()
        sc = json.load(open(p)); sc["constants_version"] = C.VERSION - 1; json.dump(sc, open(p, "w"))
        with self.assertRaises(SystemExit):
            results.verdicts(SimpleNamespace(scores=p, origins=self.origins(), gates=None, out=p + ".v"))

    def test_gates_and_scores_must_agree_on_exclusions(self):
        g = os.path.join(self.d, "gates.json")
        json.dump({"excluded": [N1], "narratives": {}}, open(g, "w"))
        with self.assertRaises(SystemExit):
            self.run_v(gates=g)
        self.run_v(gates=g, excluded=(N1,))

    def test_gates_end_to_end(self):
        hist, cod = os.path.join(self.d, "hist"), os.path.join(self.d, "cod")
        t0 = score.ts(C.T0_UTC[N1])
        for g in ("audience", "comparison"):
            os.makedirs(os.path.join(hist, g))
            for kind in ("posts", "comments"):
                rows = []
                if g == "audience" and kind == "comments":     # hourly for the whole study span, except a hole
                    lo = min(score.ts(v) for v in C.T0_UTC.values()) - 20 * DAY
                    hi = max(score.ts(v) for v in C.T0_UTC.values()) + 15 * DAY
                    t = lo
                    while t < hi:
                        if not (t0 + 1 * DAY <= t < t0 + 2.5 * DAY):
                            rows.append({"id": str(int(t)), "author": "u1", "created_utc": t, "body": "x"})
                        t += H
                with zipfile.ZipFile(os.path.join(hist, g, f"{g}_{kind}.zip"), "w") as z:
                    z.writestr("a.jsonl", "".join(json.dumps(r) + "\n" for r in rows))
        os.makedirs(cod)
        coded = [dict(item(i, n, "states"), group="audience") for n in C.NARRATIVES for i in range(10)]
        rc = [item(900 + i, "N2_fairford", "states") for i in range(5)] + [item(950, "N2_fairford", "not")]
        open(os.path.join(cod, "coded.jsonl"), "w").write("".join(json.dumps(x) + "\n" for x in coded))
        open(os.path.join(cod, "recall_coded.jsonl"), "w").write("".join(json.dumps(x) + "\n" for x in rc))
        json.dump({"recall_by_target": {"N2_fairford": [6, 60]}}, open(os.path.join(cod, "counts.json"), "w"))
        res = results.gates(SimpleNamespace(hist=hist, coded_dir=cod, samples=None, out=os.path.join(self.d, "o")))
        self.assertGreater(res["narratives"][N1]["max_gap_hours"], 24)
        self.assertIn(N1, res["excluded"])                           # coverage (the hole is in N1/N2/N3/N6's windows)
        self.assertIn("N2_fairford", res["excluded"])                # recall 10 / (10 + 50) = 0.17
        self.assertNotIn("N4_iowa", res["excluded"])
        self.assertEqual(json.load(open(os.path.join(self.d, "o", "exclude.json"))), res["excluded"])


if __name__ == "__main__":
    unittest.main()
