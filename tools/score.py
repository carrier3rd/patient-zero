"""Patient Zero scorer (constants v6): event study (Q1b), H2-H4, the spread measure and placebo checks from coded items.

  python -I tools/score.py --coded coded.jsonl --t0 t0.json --samples DIR [--onset onset.json] [--exclude excl.json]
                           [--out results.json]

coded.jsonl: one line per (item, target): id, group (audience|comparison), author, kind (posts|comments), created_utc,
  subreddit, target, code (states|rebuts|mocks|mentions_only|not; placebos about|not), text.
t0.json (optional): narrative -> UTC "YYYY-MM-DDTHH:MM"; default constants.T0_UTC (v7). onset.json (optional): narrative -> news onset UTC (v6 C).
excl.json (optional): list of narratives excluded by the early-stop rules (counted as not supported, v6 G3).
samples DIR: audience.txt, comparison.txt. Accounts with no items count as zeros.
Counted: Reddit comments primary; posts reported separately, never added in. Placebos use their narrative's t0.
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
S = C.SMOOTH


def check_constants():
    raw = open(os.path.join(ROOT, "patient_zero", "constants.py"), "rb").read().replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != L.CONSTANTS_SHA256:
        sys.exit("constants.py does not match its pin; stopping")


def ts(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc).timestamp()


def R(post, pre):
    """v6 A: rate ratio on counts, SMOOTH added to each count."""
    return ((post + S) / C.POST_DAYS) / ((pre + S) / C.PRE_DAYS)


def per_account(items, users, t0):
    ix = {u: i for i, u in enumerate(users)}
    n = len(users)
    pre, post, pa, pb = [0] * n, [0] * n, [0] * n, [0] * n
    for it in items:
        i = ix.get(it["author"])
        if i is None:
            continue
        dt = float(it["created_utc"]) - t0
        if -C.PRE_DAYS * DAY <= dt < 0:
            pre[i] += 1
            (pa if dt < -C.PRE_DAYS * DAY / 2 else pb)[i] += 1
        elif 0 <= dt < C.POST_DAYS * DAY:
            post[i] += 1
    return pre, post, pa, pb


def boot(aud, cmp_, seed):
    """Account-level bootstrap of E (resample accounts in both groups) via multinomial weights."""
    import numpy as np
    if not aud[0] or not cmp_[0]:
        return None, None
    rng = np.random.default_rng(seed)

    def sums(pre, post):
        n = len(pre)
        w = rng.multinomial(n, [1.0 / n] * n, size=C.BOOTSTRAP_DRAWS)
        return w @ np.asarray(pre, dtype=np.int64), w @ np.asarray(post, dtype=np.int64)
    ap, aq = sums(aud[0], aud[1])
    cp, cq = sums(cmp_[0], cmp_[1])
    r = lambda post, pre: ((post + S) / C.POST_DAYS) / ((pre + S) / C.PRE_DAYS)
    e = np.sort(r(aq, ap) / r(cq, cp))
    return float(e[int(0.05 * len(e))]), float(e[int(0.95 * len(e)) - 1])


def measure(items_aud, items_cmp, users, t0, with_ci):
    aud = per_account(items_aud, users["audience"], t0)
    cmp_ = per_account(items_cmp, users["comparison"], t0)
    a0, a1, c0, c1 = sum(aud[0]), sum(aud[1]), sum(cmp_[0]), sum(cmp_[1])
    e = R(a1, a0) / R(c1, c0)
    raw = (a1 / a0) / (c1 / c0) if a0 and c0 and c1 else None   # None also when comparison post = 0
    lo, hi = boot(aud, cmp_, C.BOOTSTRAP_SEED) if with_ci else (None, None)
    aa, ab, ca, cb = sum(aud[2]), sum(aud[3]), sum(cmp_[2]), sum(cmp_[3])
    pt = ((ab + S) / (aa + S)) / ((cb + S) / (ca + S))
    too_few = a1 < C.MIN_POST_ITEMS or (c0 + c1) < C.MIN_COMPARISON_ITEMS or c1 == 0     # v7 3: c1 == 0
    return {"aud_pre": a0, "aud_post": a1, "cmp_pre": c0, "cmp_post": c1, "E": e, "E_unsmoothed": raw,
            "ci90": [lo, hi], "pretrend": pt, "pretrend_untestable": a0 < C.MIN_PRE_ITEMS_PRETREND,
            "pretrend_flag": (a0 >= C.MIN_PRE_ITEMS_PRETREND) and pt > C.PRETREND_MAX, "too_few_to_call": too_few}


def supported(m):
    return (not m["too_few_to_call"] and not m["pretrend_flag"] and m["E"] >= C.H2_EFFECT_MIN
            and m["ci90"][0] is not None and m["ci90"][0] > 1)


def spearman(x, y):
    def rank(v):  # average ranks for ties
        o = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
                j += 1
            for k in range(i, j + 1):
                r[o[k]] = (i + j) / 2 + 1
            i = j + 1
        return r
    if len(x) < 2:
        return None
    rx, ry = rank(x), rank(y)
    n = len(x)
    mx, my = sum(rx) / n, sum(ry) / n
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den if den else None


def main(a):
    check_constants()
    t0s = {k: ts(v) for k, v in (json.load(open(a.t0)) if a.t0 else C.T0_UTC).items()}   # v7: default from constants
    onset = {k: ts(v) for k, v in json.load(open(a.onset)).items()} if a.onset else {}
    excluded = set(json.load(open(a.exclude))) if a.exclude else set()
    if excluded - set(C.NARRATIVES):
        sys.exit(f"--exclude names unknown narratives: {sorted(excluded - set(C.NARRATIVES))}")
    users = {g: [u.strip() for u in open(os.path.join(a.samples, f"{g}.txt"), encoding="utf-8") if u.strip()]
             for g in ("audience", "comparison")}
    by = defaultdict(list)
    members = {g: set(u) for g, u in users.items()}
    seen = set()
    for line in open(a.coded, encoding="utf-8"):
        if not line.strip():
            continue
        it = json.loads(line)
        key = (it.get("id"), it.get("target"))
        if key in seen:                       # S3: a repeated (id, target) line counts once
            continue
        seen.add(key)
        if it.get("author") not in members.get(it.get("group"), ()):   # B2/B3: sampled accounts only, every measure
            continue
        on = ON_P if it["target"].startswith("wiki:") else ON_N
        if it.get("code") in on:
            by[(it["target"], it["group"], it["kind"])].append(it)
    pair = {p: n for n, ps in C.PLACEBOS.items() for p in ps}
    res = {"constants_version": C.VERSION, "counted": "Reddit comments primary; posts separate", "targets": {}}
    for tg in list(C.NARRATIVES) + list(pair):
        t0 = t0s[pair.get(tg, tg)]
        r = {}
        for kind in ("comments", "posts"):
            r[kind] = measure(by[(tg, "audience", kind)], by[(tg, "comparison", kind)], users, t0, kind == "comments")
        excl = {x.lower() for x in C.EXCLUDE_FOR_SPREAD}
        nohp = lambda L_: [i for i in L_ if (i.get("subreddit") or "").lower() not in excl]
        r["comments_spread"] = measure(nohp(by[(tg, "audience", "comments")]), nohp(by[(tg, "comparison", "comments")]),
                                       users, t0, True)
        c = r["comments"]
        r["aud_items_all"] = len(by[(tg, "audience", "comments")])
        if not tg.startswith("wiki:"):
            r["excluded"] = tg in excluded
            r["H2_supported"] = (tg not in excluded) and supported(c)
            r["H2_spread_supported"] = (tg not in excluded) and supported(r["comments_spread"])
            if tg in onset:   # v6 C: breaking-story secondary
                its = by[(tg, "audience", "comments")] + by[(tg, "comparison", "comments")]
                win = lambda lo, hi, g: sum(1 for i in its if i["group"] == g and lo <= float(i["created_utc"]) < hi)
                o = onset[tg]
                h = C.SECONDARY_HOURS * 3600
                pre_a, pre_c = win(o, t0, "audience"), win(o, t0, "comparison")
                post_a, post_c = win(t0, t0 + h, "audience"), win(t0, t0 + h, "comparison")
                r["secondary"] = {"onset_to_t0": [pre_a, pre_c], "t0_to_48h": [post_a, post_c],
                                  "aud_share_before": pre_a / (pre_a + pre_c) if pre_a + pre_c else None,
                                  "aud_share_after": post_a / (post_a + post_c) if post_a + post_c else None}
        else:
            too_few = c["too_few_to_call"]
            r["inside_null_band"] = (not too_few) and C.PLACEBO_NULL_BAND[0] <= c["E"] <= C.PLACEBO_NULL_BAND[1]
            r["above_band"] = (not too_few) and c["E"] > C.PLACEBO_NULL_BAND[1]
        res["targets"][tg] = r
    five = [n for n in C.NARRATIVES if not C.NARRATIVES[n].get("reserve")]
    for key, field in (("H2", "H2_supported"), ("H2_spread", "H2_spread_supported")):
        sup = sum(res["targets"][n][field] for n in five)
        res[key] = {"supported_n": sup, "verdict": "supported" if sup >= C.H2_SUPPORT_MIN else
                    "against" if sup <= C.H2_AGAINST_MAX else "mixed"}
    # v7 3: H3 ranks only callable narratives; ties give N4 the worse rank
    call = [n for n in five if not res["targets"][n]["excluded"] and not res["targets"][n]["comments"]["too_few_to_call"]]
    es = {n: res["targets"][n]["comments"]["E"] for n in call}
    rho = spearman([res["targets"][n]["comments"]["aud_pre"] for n in call], [es[n] for n in call]) if len(call) >= 2 else None
    if "N4_iowa" not in call or len(call) < C.H3_MIN_CALLABLE:
        res["H3"] = {"callable": call, "rank_of_N4": None, "spearman_pre_vs_E": rho, "verdict": "untestable"}
    else:
        k4 = 1 + sum(1 for n in call if n != "N4_iowa" and es[n] >= es["N4_iowa"])
        bottom = 1 if len(call) == 3 else 2
        res["H3"] = {"callable": call, "rank_of_N4": k4, "spearman_pre_vs_E": rho,
                     "verdict": "against" if k4 > len(call) - bottom else
                     ("supported" if k4 == 1 and rho is not None and rho < 0 else "mixed")}
    pls = list(pair)
    few = sum(res["targets"][p]["comments"]["too_few_to_call"] for p in pls)
    inside = sum(res["targets"][p]["inside_null_band"] for p in pls)
    above = sum(res["targets"][p]["above_band"] for p in pls)
    res["placebos"] = {"too_few": few, "inside_band": inside, "above_band": above,
                       "fewer_items_than_narrative": sum(res["targets"][p]["aud_items_all"] <
                                                         res["targets"][pair[p]]["aud_items_all"] for p in pls),
                       "untestable": few >= C.PLACEBO_UNTESTABLE_IF_TOO_FEW}
    res["placebos"]["null_holds"] = (not res["placebos"]["untestable"] and inside + few >= C.PLACEBO_NULL_MIN
                                     and above < C.PLACEBO_ABOVE_FAIL)
    res["placebos"]["withdraws_H2_credit"] = above >= C.PLACEBO_ABOVE_FAIL
    h4 = {}
    for n, pats in C.H4_PHRASES.items():
        rx = [re.compile(p, re.I) for p in pats]
        t0 = t0s[n]
        in_post = lambda i: 0 <= float(i["created_utc"]) - t0 < C.EVENT_DAYS * DAY
        in_pre = lambda i: -C.PRE_DAYS * DAY <= float(i["created_utc"]) - t0 < 0
        share = lambda L_: (sum(any(r.search(i.get("text", "")) for r in rx) for i in L_) / len(L_)) if L_ else None
        ap = [i for i in by[(n, "audience", "comments")] if in_post(i)]
        ab = [i for i in by[(n, "audience", "comments")] if in_pre(i)]
        cp = [i for i in by[(n, "comparison", "comments")] if in_post(i)]
        untest = len(ab) < C.MIN_PRE_ITEMS_PRETREND or len(ap) < C.H4_MIN_POST_ITEMS or not cp    # v7 3
        sp, sb, sc = share(ap), share(ab), share(cp)
        h4[n] = {"post_items": len(ap), "post_share": sp, "pre_items": len(ab), "pre_share": sb,
                 "comparison_post_share": sc, "untestable": untest,
                 "supported": (not untest) and sp is not None and sp >= C.H4_PHRASE_SHARE_MIN
                 and sb <= C.H4_PHRASE_BASE_MAX and sc <= C.H4_PHRASE_BASE_MAX}
    res["H4"] = h4
    testable = [v for v in h4.values() if not v["untestable"]]
    res["H4_overall"] = ("untestable" if not testable else
                         "supported_somewhere" if any(v["supported"] for v in testable) else "against")   # v7 3
    tmp = a.out + ".tmp"
    json.dump(res, open(tmp, "w", encoding="utf-8"), indent=1)
    os.replace(tmp, a.out)
    print(json.dumps({"H2": res["H2"], "H2_spread": res["H2_spread"], "H3": res["H3"], "placebos": res["placebos"],
                      "H4": {k: (v["supported"], v["untestable"]) for k, v in h4.items()}}, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--coded", required=True)
    ap.add_argument("--t0", help="override t0 (tests / N3 sensitivity); default constants.T0_UTC")
    ap.add_argument("--samples", required=True)
    ap.add_argument("--onset")
    ap.add_argument("--exclude")
    ap.add_argument("--out", default="results.json")
    main(ap.parse_args())
