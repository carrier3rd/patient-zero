"""Patient Zero: the pre-registered rules no other tool applies (constants v9). Two steps, run in this order:

  gates     before scoring: coverage gaps and prefilter recall per narrative -> gates.json + exclude.json
            python -I tools/results.py gates --hist DIR --coded-dir DIR [--samples DIR] [--out DIR]
  verdicts  after scoring: overall H1 (from the lookup log's origins.json), H2 with the placebo withdrawal applied,
            placebo salience, and the score's H2-H4 verdicts in one file -> verdicts.json
            python -I tools/results.py verdicts --scores results.json --origins origins.json [--gates gates.json]
                                               [--out verdicts.json]

Counted: Reddit comments for recall; coverage uses posts + comments of the sampled accounts (both groups pooled).
"""
import argparse, json, os, sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
from patient_zero import constants as C  # noqa: E402
import score  # noqa: E402  (check_constants, ts, ON_N)
import prefilter  # noqa: E402  (read)

DAY = 86400.0


def five():
    return [n for n in C.NARRATIVES if not C.NARRATIVES[n].get("reserve")]


def write_json(obj, path):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1)
    os.replace(tmp, path)


def coverage(times, t0):
    """Largest gap in hours inside [t0 - PRE_DAYS, t0 + EVENT_DAYS); the window edges count as items."""
    lo, hi = t0 - C.PRE_DAYS * DAY, t0 + C.EVENT_DAYS * DAY
    pts = [lo] + sorted(t for t in times if lo <= t < hi) + [hi]
    return max(b - a for a, b in zip(pts, pts[1:])) / 3600


def recall(coded_items, recall_coded, counts, target):
    """P / (P + M): see constants v9. Returns (recall or None, detail)."""
    p = len({i["id"] for i in coded_items if i["target"] == target and i["kind"] == "comments"
             and i.get("code") in score.ON_N})
    smp = [i for i in recall_coded if i["target"] == target and i.get("code") not in (None, "uncoded")]
    pop = (counts.get("recall_by_target", {}).get(target) or [0, 0])[1]
    if not smp:
        return None, {"P": p, "sample_coded": 0, "population": pop}
    share = sum(i["code"] in score.ON_N for i in smp) / len(smp)
    m = share * pop
    r = p / (p + m) if p + m else None
    return r, {"P": p, "sample_coded": len(smp), "sample_on_topic_share": share, "population": pop,
               "missed_estimate": round(m, 1)}


def jsonl(path):
    if not os.path.exists(path):
        sys.exit(f"missing {path}")
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def gates(a):
    score.check_constants()
    members = None
    if a.samples:
        members = set()
        for g in ("audience", "comparison"):
            members |= {u.strip() for u in open(os.path.join(a.samples, f"{g}.txt"), encoding="utf-8") if u.strip()}
    times = []
    for group in ("audience", "comparison"):
        for kind in ("posts", "comments"):
            for d in prefilter.read(os.path.join(a.hist, group, f"{group}_{kind}.zip")):
                if members is not None and d.get("author") not in members:
                    continue
                try:
                    times.append(float(d.get("created_utc")))
                except (TypeError, ValueError):
                    continue
    coded = jsonl(os.path.join(a.coded_dir, "coded.jsonl"))
    rcoded = jsonl(os.path.join(a.coded_dir, "recall_coded.jsonl"))
    counts = json.load(open(os.path.join(a.coded_dir, "counts.json"), encoding="utf-8"))
    out, excl = {}, []
    for n in C.NARRATIVES:
        gap = coverage(times, score.ts(C.T0_UTC[n]))
        r, det = recall(coded, rcoded, counts, n)
        why = []
        if gap > C.COVERAGE_GAP_MAX_HOURS:
            why.append(f"coverage gap {gap:.1f} h > {C.COVERAGE_GAP_MAX_HOURS} h")
        if r is not None and r < C.RECALL_MIN:
            why.append(f"recall {r:.2f} < {C.RECALL_MIN} (rates are lower bounds)")
        out[n] = {"max_gap_hours": round(gap, 2), "recall": r, "recall_detail": det, "excluded_because": why}
        if why:
            excl.append(n)
    res = {"constants_version": C.VERSION, "items_read": len(times), "narratives": out, "excluded": excl}
    os.makedirs(a.out, exist_ok=True)
    write_json(res, os.path.join(a.out, "gates.json"))
    write_json(excl, os.path.join(a.out, "exclude.json"))
    for n, v in out.items():
        print(n, "gap", v["max_gap_hours"], "h; recall", None if v["recall"] is None else round(v["recall"], 3),
              "; EXCLUDED: " + "; ".join(v["excluded_because"]) if v["excluded_because"] else "")
    return res


def h1(origins):
    v = {n: (origins.get(n) or {}).get("verdict") for n in five()}
    f = sum(x == "follows" for x in v.values())
    und = sum(x in (None, "undetermined") for x in v.values())
    cut = lambda k: "supported" if k >= C.H1_SUPPORT_MIN else "against" if k <= C.H1_AGAINST_MAX else "mixed"
    lo, hi = cut(f), cut(f + und)
    return {"per_narrative": v, "follows": f, "undetermined": und, "verdict": lo,
            "if_undetermined_all_follow": hi, "provisional": lo != hi,
            "note": "N3 scored on 3a (the logged N3 target is the immigrants claim)"}


def verdicts(a):
    score.check_constants()
    sc = json.load(open(a.scores, encoding="utf-8"))
    if sc.get("constants_version") != C.VERSION:
        sys.exit(f"scores were made with constants v{sc.get('constants_version')}, this is v{C.VERSION}; rescore")
    org = json.load(open(a.origins, encoding="utf-8"))
    pl = sc["placebos"]
    withdraw = bool(pl.get("withdraws_H2_credit"))
    res = {"constants_version": C.VERSION,
           "counted": "Reddit comments (H2-H4, placebos); X/Bluesky/Reddit first posts (H1)",
           "H1": h1(org),
           "H2": dict(sc["H2"], credited_to_him=(sc["H2"]["verdict"] == "supported" and not withdraw),
                      placebo_withdrawal=withdraw),
           "H2_spread": dict(sc["H2_spread"], credited_to_him=(sc["H2_spread"]["verdict"] == "supported"
                                                               and not withdraw)),
           "H3": sc["H3"], "H4": sc["H4"], "H4_overall": sc["H4_overall"],
           "placebos": dict(pl, salience_weakness_confirmed=pl["fewer_items_than_narrative"] >= C.PLACEBO_SALIENCE_MIN)}
    if a.gates:
        g = json.load(open(a.gates, encoding="utf-8"))
        used = {n for n in C.NARRATIVES if sc["targets"].get(n, {}).get("excluded")}
        if set(g["excluded"]) != used:
            sys.exit(f"scores excluded {sorted(used)} but gates.json excludes {sorted(g['excluded'])}; rescore with "
                     f"--exclude exclude.json")
        res["gates"] = {n: {k: v[k] for k in ("max_gap_hours", "recall", "excluded_because")}
                        for n, v in g["narratives"].items()}
    write_json(res, a.out)
    print(json.dumps({k: res[k] for k in ("H1", "H2", "H2_spread", "H3", "H4_overall")}, indent=1, default=str))
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("gates")
    g.add_argument("--hist", required=True)
    g.add_argument("--coded-dir", required=True)
    g.add_argument("--samples")
    g.add_argument("--out", default=".")
    v = sub.add_parser("verdicts")
    v.add_argument("--scores", required=True)
    v.add_argument("--origins", required=True)
    v.add_argument("--gates")
    v.add_argument("--out", default="verdicts.json")
    a = ap.parse_args()
    gates(a) if a.cmd == "gates" else verdicts(a)
