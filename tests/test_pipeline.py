"""Synthetic end-to-end test: fake histories -> prefilter.py -> (fake coding) -> score.py. No real data.

  <venv with numpy>/python -I tests/test_pipeline.py

Plants: N1 audience comments jump 4x after t0 (comparison flat) -> E well above 1.5, H2 supported for N1;
every other narrative flat in both groups -> E near 1; one placebo planted above the band.
"""
import json, os, random, subprocess, sys, tempfile, zipfile
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from patient_zero import constants as C  # noqa: E402

T0 = {"N1_flydubai": "2026-09-30T19:17", "N2_fairford": "2026-09-28T20:16", "N3_france": "2026-10-04T18:11",
      "N4_iowa": "2026-11-17T23:38", "N5_asmongold_gta": "2026-11-19T19:53", "N6_irgc_letter": "2026-09-30T01:13"}
TEXT = {"N1_flydubai": "flydubai pilot", "N2_fairford": "RAF Fairford arrests", "N3_france": "riots in France",
        "N4_iowa": "lead azide", "N5_asmongold_gta": "asmongold rant", "N6_irgc_letter": "the IRGC letter"}


def ts(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc).timestamp()


def main():
    rnd = random.Random(1)
    d = tempfile.mkdtemp()
    hist, samples, coding = (os.path.join(d, x) for x in ("hist", "samples", "coding"))
    os.makedirs(samples)
    users = {g: [f"{g[:3]}{i}" for i in range(200)] for g in ("audience", "comparison")}
    for g, us in users.items():
        open(os.path.join(samples, f"{g}.txt"), "w").write("\n".join(us) + "\n")
    planted_placebo = "wiki:2026-11-18:NASA"
    rows = {g: [] for g in users}
    k = 0
    for g, us in users.items():
        for n, t in T0.items():
            t0 = ts(t)
            for day in range(-14, 7):
                base = 3
                if day >= 0 and g == "audience" and n == "N1_flydubai":
                    base = 12
                for _ in range(base):
                    k += 1
                    rows[g].append({"id": f"c{k}", "author": rnd.choice(us), "subreddit": "test", "link_id": f"t3_{n}{day}",
                                    "created_utc": t0 + day * 86400 + rnd.uniform(0, 86000), "body": TEXT[n] + " lol"})
                    k += 1
                    rows[g].append({"id": f"c{k}", "author": rnd.choice(us), "subreddit": "test", "link_id": f"t3_{n}{day}",
                                    "created_utc": t0 + day * 86400 + 50, "body": "same thread, no keyword"})
        t0 = ts(T0["N5_asmongold_gta"])
        for day in range(-14, 7):
            for _ in range(8 if (day >= 0 and g == "audience") else 2):
                k += 1
                rows[g].append({"id": f"c{k}", "author": rnd.choice(us), "subreddit": "test",
                                "created_utc": t0 + day * 86400 + 100, "body": "voyager news"})
        for _ in range(300):
            k += 1
            rows[g].append({"id": f"c{k}", "author": rnd.choice(us), "subreddit": "test",
                            "created_utc": ts("2026-10-01T00:00") + rnd.uniform(0, 86400 * 40), "body": "nothing here"})
        os.makedirs(os.path.join(hist, g), exist_ok=True)
        for kind, rr in (("comments", rows[g]), ("posts", [])):
            p = os.path.join(hist, g, f"{g}_{kind}.zip")
            with zipfile.ZipFile(p, "w") as z:
                z.writestr(f"{g}_{kind}.jsonl", "".join(json.dumps(r) + "\n" for r in rr))
    py = sys.executable
    r = subprocess.run([py, "-I", os.path.join(ROOT, "tools", "prefilter.py"), "--hist", hist, "--out", coding, "--allow-partial"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    print(r.stdout.strip())
    coded = os.path.join(coding, "coded.jsonl")
    with open(coded, "w", encoding="utf-8") as fo:
        for line in open(os.path.join(coding, "items.jsonl"), encoding="utf-8"):
            it = json.loads(line)
            it["code"] = "about" if it["target"].startswith("wiki:") else "states"
            fo.write(json.dumps(it) + "\n")
    t0p = os.path.join(d, "t0.json")
    json.dump(T0, open(t0p, "w"))
    out = os.path.join(d, "results.json")
    r = subprocess.run([py, "-I", os.path.join(ROOT, "tools", "score.py"), "--coded", coded, "--t0", t0p,
                        "--samples", samples, "--out", out], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    res = json.load(open(out))
    e = {n: round(res["targets"][n]["comments"]["E"], 2) for n in C.NARRATIVES}
    print("E:", e)
    assert e["N1_flydubai"] > 2.5, e
    assert res["targets"]["N1_flydubai"]["H2_supported"]
    for n in ("N2_fairford", "N3_france", "N4_iowa"):
        assert 0.6 < e[n] < 1.6, (n, e[n])
    assert res["targets"][planted_placebo]["above_band"], res["targets"][planted_placebo]["comments"]
    assert res["placebos"]["above_band"] == 1
    cnt = json.load(open(os.path.join(coding, "counts.json")))
    for n in C.NARRATIVES:
        assert cnt["recall_by_target"][n][0] > 0, ("no recall sample", n)
    assert res["targets"]["N1_flydubai"]["H2_spread_supported"]          # no r/Hasan_Piker rows in the fake data
    assert abs(res["targets"]["N1_flydubai"]["comments"]["E_unsmoothed"] - 4) < 0.6
    print("OK: per-target recall samples; spread measure; unsmoothed E near the planted 4x")
    print("OK: planted effects recovered; flat narratives near 1; planted placebo above the band")


if __name__ == "__main__":
    main()
