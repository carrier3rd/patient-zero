"""Patient Zero scorer: event study (Q1b), H2-H4 and placebo checks from coded items, per PREDICTIONS.md + constants.

  python -I tools/score.py --coded coded.jsonl --t0 t0.json --samples DIR [--out results.json]

coded.jsonl: one line per (item, target): id, group (audience|comparison), author, kind (posts|comments),
  created_utc, target, code (states|rebuts|mocks|mentions_only|not for narratives; about|not for placebos), text.
t0.json: narrative -> first exposure UTC "YYYY-MM-DDTHH:MM" (patient-zero-private/lookups/t0.json).
samples DIR: audience.txt, comparison.txt (group sizes; accounts with no items count as zeros).
Counted (PREDICTIONS.md 1): comments are primary; posts are reported separately and never added in.
Placebos use their paired narrative's t0. H1 is scored from lookups/origins.json, not here.
Output: a JSON with every number the results file needs; nothing is printed about individual accounts.
"""
import argparse, hashlib, json, os, re, sys
from collections import defaultdict
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from patient_zero import constants as C, constants_lock as L  # noqa: E402

DAY = 86400.0
ON_N = {"states", "rebuts", "mocks", "mentions_only"}
ON_P = {"about"}


def check_constants():
    raw = open(os.path.join(ROOT, "patient_zero", "constants.py"), "rb").read().replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != L.CONSTANTS_SHA256:
        sys.exit("constants.py does not match its pin; stopping")


def ts(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc).timestamp()


def ratio(post, pre):
    return (post / C.POST_DAYS + C.SMOOTH) / (pre / C.PRE_DAYS + C.SMOOTH)


def per_account(items, users, t0):
    """pre/post counts per account (index-aligned with users), plus pre-trend halves."""
    ix = {u: i for i, u in enumerate(users)}
    n = len(users)
    pre, post, pre_a, pre_b = [0] * n, [0] * n, [0] * n, [0] * n
    for it in items:
        i = ix.get(it["author"])
        if i is None:
            continue
        dt = float(it["created_utc"]) - t0
        if -C.PRE_DAYS * DAY <= dt < 0:
            pre[i] += 1
            if dt < -C.PRE_DAYS * DAY / 2:
                pre_a[i] += 1
            else:
                pre_b[i] += 1
        elif 0 <= dt < C.POST_DAYS * DAY:
            post[i] += 1
    return pre, post, pre_a, pre_b


def effect(aud, cmp_):
    return ratio(sum(aud[1]), sum(aud[0])) / ratio(sum(cmp_[1]), sum(cmp_[0]))


def boot(aud, cmp_, seed):
    """Account-level bootstrap (resample accounts with replacement, both groups), via multinomial weights."""
    import numpy as np
    rng = np.random.default_rng(seed)
    def sums(pre, post):
        n = len(pre)
        w = rng.multinomial(n, [1.0 / n] * n, size=C.BOOTSTRAP_DRAWS)
        return w @ np.asarray(pre, dtype=np.int64), w @ np.asarray(post, dtype=np.int64)
    ap, aq = sums(aud[0], aud[1])
    cp, cq = sums(cmp_[0], cmp_[1])
    r = lambda post, pre: (post / C.POST_DAYS + C.SMOOTH) / (pre / C.PRE_DAYS + C.SMOOTH)
    e = np.sort(r(aq, ap) / r(cq, cp))
    return float(e[int(0.05 * len(e))]), float(e[int(0.95 * len(e)) - 1])


def pretrend(aud):
    half = C.PRE_DAYS / 2
    a, b = sum(aud[2]), sum(aud[3])
    return (b / half + C.SMOOTH) / (a / half + C.SMOOTH)


def spearman(x, y):
    def rank(v):
        o = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        for k, i in enumerate(o):
            r[i] = k + 1.0
        return r
    rx, ry = rank(x), rank(y)
    n = len(x)
    if n < 2:
        return None
    mx, my = sum(rx) / n, sum(ry) / n
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den if den else None


def main(coded, t0p, samples, out):
    check_constants()
    t0s = {k: ts(v) for k, v in json.load(open(t0p)).items()}
    users = {g: [u.strip() for u in open(os.path.join(samples, f"{g}.txt"), encoding="utf-8") if u.strip()]
             for g in ("audience", "comparison")}
    by = defaultdict(list)          # (target, group, kind) -> on-topic items
    for line in open(coded, encoding="utf-8"):
        it = json.loads(line)
        on = ON_P if it["target"].startswith("wiki:") else ON_N
        if it.get("code") in on:
            by[(it["target"], it["group"], it["kind"])].append(it)
    pair = {p: n for n, ps in C.PLACEBOS.items() for p in ps}
    res = {"constants_version": C.VERSION, "counted": "Reddit comments primary; posts separate", "targets": {}}
    targets = list(C.NARRATIVES) + list(pair)
    for tg in targets:
        t0 = t0s[pair.get(tg, tg)]
        r = {}
        for kind in ("comments", "posts"):
            aud = per_account(by[(tg, "audience", kind)], users["audience"], t0)
            cmp_ = per_account(by[(tg, "comparison", kind)], users["comparison"], t0)
            e = effect(aud, cmp_)
            lo, hi = boot(aud, cmp_, C.BOOTSTRAP_SEED) if kind == "comments" else (None, None)
            r[kind] = {"aud_pre": sum(aud[0]), "aud_post": sum(aud[1]), "cmp_pre": sum(cmp_[0]),
                       "cmp_post": sum(cmp_[1]), "E": e, "ci90": [lo, hi], "pretrend": pretrend(aud),
                       "aud_items_28d": len(by[(tg, "audience", kind)])}
        c = r["comments"]
        too_few = c["aud_post"] < C.MIN_POST_ITEMS
        r["too_few_to_call"] = too_few
        r["pretrend_flag"] = c["pretrend"] > C.PRETREND_MAX
        if not tg.startswith("wiki:"):
            r["H2_supported"] = (not too_few and not r["pretrend_flag"] and c["E"] >= C.H2_EFFECT_MIN
                                 and c["ci90"][0] is not None and c["ci90"][0] > 1)
        else:
            r["inside_null_band"] = too_few or (C.PLACEBO_NULL_BAND[0] <= c["E"] <= C.PLACEBO_NULL_BAND[1])
            r["above_band"] = (not too_few) and c["E"] > C.PLACEBO_NULL_BAND[1]
        res["targets"][tg] = r
    five = [n for n in C.NARRATIVES if not C.NARRATIVES[n].get("reserve")]
    sup = sum(res["targets"][n]["H2_supported"] for n in five)
    res["H2"] = {"supported_n": sup, "verdict": "supported" if sup >= C.H2_SUPPORT_MIN else
                 "against" if sup <= C.H2_AGAINST_MAX else "mixed"}
    es = {n: res["targets"][n]["comments"]["E"] for n in five}
    order = sorted(five, key=lambda n: -es[n])
    rho = spearman([res["targets"][n]["comments"]["aud_pre"] for n in five], [es[n] for n in five])
    res["H3"] = {"rank_of_N4": order.index("N4_iowa") + 1, "spearman_pre_vs_E": rho,
                 "verdict": "against" if order.index("N4_iowa") >= 3 else
                 ("supported" if order[0] == "N4_iowa" and rho is not None and rho < 0 else "mixed")}
    pls = [p for p in pair]
    res["placebos"] = {"inside_band_or_too_few": sum(res["targets"][p]["inside_null_band"] for p in pls),
                       "above_band": sum(res["targets"][p]["above_band"] for p in pls),
                       "fewer_items_than_narrative": sum(res["targets"][p]["comments"]["aud_items_28d"] <
                                                         res["targets"][pair[p]]["comments"]["aud_items_28d"] for p in pls)}
    res["placebos"]["null_holds"] = res["placebos"]["inside_band_or_too_few"] >= C.PLACEBO_NULL_MIN
    res["placebos"]["withdraws_H2_credit"] = res["placebos"]["above_band"] >= C.PLACEBO_ABOVE_FAIL
    # H4: phrase share among audience comments+posts? No: comments only (primary), [t0, t0+14d) vs pre window
    h4 = {}
    for n, pats in C.H4_PHRASES.items():
        rx = [re.compile(p, re.I) for p in pats]
        t0 = t0s[n]
        its = by[(n, "audience", "comments")]
        post = [i for i in its if 0 <= float(i["created_utc"]) - t0 < C.EVENT_DAYS * DAY]
        pre = [i for i in its if -C.PRE_DAYS * DAY <= float(i["created_utc"]) - t0 < 0]
        share = lambda L_: (sum(any(r.search(i.get("text", "")) for r in rx) for i in L_) / len(L_)) if L_ else None
        sp, sb = share(post), share(pre)
        h4[n] = {"post_items": len(post), "post_share": sp, "pre_items": len(pre), "pre_share": sb,
                 "supported": sp is not None and sp >= C.H4_PHRASE_SHARE_MIN and (sb is None or sb <= C.H4_PHRASE_BASE_MAX)}
    res["H4"] = h4
    res["H4_overall_against"] = not any(v["supported"] for v in h4.values())
    tmp = out + ".tmp"
    json.dump(res, open(tmp, "w", encoding="utf-8"), indent=1)
    os.replace(tmp, out)
    print(json.dumps({"H2": res["H2"], "H3": res["H3"], "placebos": res["placebos"],
                      "H4": {k: v["supported"] for k, v in h4.items()}}, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--coded", required=True)
    ap.add_argument("--t0", required=True)
    ap.add_argument("--samples", required=True)
    ap.add_argument("--out", default="results.json")
    a = ap.parse_args()
    main(a.coded, a.t0, a.samples, a.out)
