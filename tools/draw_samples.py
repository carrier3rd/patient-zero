"""Patient Zero: draw the Reddit audience and comparison samples (constants v5, PREDICTIONS.md addendum A1).

  <venv with numpy+zstandard>/python -I tools/draw_samples.py [--dry]

Needs: the option C pulls finished (C:/Users/carri/pz_data/reddit/STATUS.txt says DONE) and ssh access to the server
for the study salt (read into memory only, never written or printed; checked against SALT_CHECK).
Reads only author, subreddit and created_utc of comments; no text.

Steps
 1. Audience: comment authors in r/Hasan_Piker with >= AUDIENCE_MIN_COMMENTS comments in AUDIENCE_LOOKBACK (US Eastern
    days), from socialscope's weekly pulls (+ their dumpfill/gapfill files) and this study's gap pulls, deduped by id.
 2. Pool: authors with >= AUDIENCE_MIN_COMMENTS comments in COMPARISON_POOL_SUBREDDITS in COMPARISON_LOOKBACK, minus
    anyone with any r/Hasan_Piker comment in AUDIENCE_LOOKBACK.
 3. Activity: total comments Sep 1-13 (UTC days of the index) per account from the sitewide September index, matched
    on the salted author hash. Decile cut points from the audience; stratum 0 = not in the index.
 4. Seeded draw: AUDIENCE_SAMPLE audience accounts; for each, one pool account from the same stratum, without
    replacement. Shortfalls are reported, never filled from another stratum.
Output (usernames: outside both repos): C:/Users/carri/pz_data/samples/{audience,comparison}.txt
Summary (counts only): patient-zero-private/data/samples_summary.json
Half-run protection: outputs are written to temporary names and renamed at the end; a crash leaves no partial sample.
"""
import glob, hashlib, io, json, os, random, re, subprocess, sys, zipfile
from collections import Counter
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from patient_zero import constants as C, constants_lock as L  # noqa: E402

PULLS_SS = "C:/Users/carri/socialscope_data/reddit_pulls"
PULLS_PZ = "C:/Users/carri/pz_data/reddit"
ACTS = "C:/Users/carri/socialscope_data/sitewide/acts_2026-09_full"
OUT = "C:/Users/carri/pz_data/samples"
SUMMARY = os.path.join(os.path.dirname(ROOT), "patient-zero-private", "data", "samples_summary.json")
SERVER_SALT = r"C:\Users\probs\kwstudy_tools\study_salt.txt"
SALT_CHECK = "a0ac6964658eb7a8"
EDT = timezone(timedelta(hours=-4))        # every lookback day here is in EDT


def check_constants():
    raw = open(os.path.join(ROOT, "patient_zero", "constants.py"), "rb").read().replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != L.CONSTANTS_SHA256:
        sys.exit("constants.py does not match its pin; stopping")


def et_range(a, b):
    lo = datetime.fromisoformat(a).replace(tzinfo=EDT).timestamp()
    hi = (datetime.fromisoformat(b) + timedelta(days=1)).replace(tzinfo=EDT).timestamp()
    return lo, hi


def rows(path):
    if path.endswith(".zip"):
        z = zipfile.ZipFile(path)
        fh = z.open(z.namelist()[0])
    else:
        fh = open(path, "rb")
    with fh:
        for line in fh:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            yield d.get("id"), d.get("author"), float(d.get("created_utc") or 0)


def files_for(sub):
    pats = [f"{PULLS_SS}/**/r_{sub}_comments_*", f"{PULLS_PZ}/**/r_{sub}_comments_*"]
    out = set()
    for p in pats:
        for f in glob.glob(p, recursive=True):
            if f.endswith(".zip") or f.endswith(".dumpfill.jsonl") or f.endswith(".gapfill.jsonl"):
                out.add(f.replace("\\", "/"))
    return sorted(out)


def counts(sub, lo, hi):
    seen, c, files = set(), Counter(), files_for(sub)
    for f in files:
        for i, a, t in rows(f):
            if lo <= t < hi and i and i not in seen and a and not a.startswith("[") and a not in C.EXCLUDED_AUTHORS:
                seen.add(i)
                c[a] += 1
    return c, files, len(seen)


def salt():
    r = subprocess.run(["ssh", "server", f"type {SERVER_SALT}"], capture_output=True, text=True, timeout=60)
    s = r.stdout.strip()
    if not re.fullmatch(r"[0-9a-fA-F]{64}", s):
        sys.exit("study salt missing or malformed (value not shown)")
    b = bytes.fromhex(s)
    if hashlib.blake2b(b"kwstudy-firstseen-salt-check", key=b, digest_size=8).hexdigest() != SALT_CHECK:
        sys.exit("salt check mismatch")
    return b


def activity(names, key):
    import numpy as np, zstandard
    h = {n: int.from_bytes(hashlib.blake2b(n.encode("utf-8"), key=key, digest_size=8).digest(), "big") for n in names}
    want = np.array(sorted(set(h.values())), dtype=np.uint64)
    tot = np.zeros(len(want), dtype=np.int64)
    for day in range(1, 14):
        f = f"{ACTS}/acts/2026-09-{day:02d}.npz.zst"
        raw = zstandard.ZstdDecompressor().stream_reader(open(f, "rb")).read()
        a = np.load(io.BytesIO(raw))["a"]
        idx = np.searchsorted(want, a)
        idx[idx >= len(want)] = 0
        hit = want[idx] == a
        np.add.at(tot, idx[hit], 1)
        print(f"  index day {day}/13", flush=True)
    by = dict(zip(want.tolist(), tot.tolist()))
    return {n: by[h[n]] for n in names}


def strata(act, cuts):
    import bisect
    return {n: (0 if v == 0 else 1 + bisect.bisect_right(cuts, v)) for n, v in act.items()}


def main(dry):
    check_constants()
    st = open(f"{PULLS_PZ}/STATUS.txt", encoding="utf-8").read() if os.path.exists(f"{PULLS_PZ}/STATUS.txt") else ""
    if "DONE" not in st and not dry:
        sys.exit("option C pulls not finished (STATUS.txt); stopping")
    k = C.AUDIENCE_MIN_COMMENTS
    lo, hi = et_range(*C.AUDIENCE_LOOKBACK)
    hp, hp_files, hp_n = counts("Hasan_Piker", lo, hi)
    audience = sorted(a for a, v in hp.items() if v >= k)
    print(f"audience: {len(audience)} accounts with >= {k} of {hp_n} comments ({len(hp_files)} files)")
    clo, chi = et_range(*C.COMPARISON_LOOKBACK)
    pool_c, pool_files, pool_n = Counter(), [], 0
    for sub in sorted(C.COMPARISON_POOL_SUBREDDITS):
        c, f, n = counts(sub, clo, chi)
        pool_c.update(c); pool_files += f; pool_n += n
    pool = sorted(a for a, v in pool_c.items() if v >= k and a not in hp)
    print(f"pool: {len(pool)} accounts ({pool_n} comments, {len(pool_files)} files)")
    summary = dict(constants_version=C.VERSION, audience_accounts=len(audience), audience_comments=hp_n,
                   audience_files=hp_files, pool_accounts=len(pool), pool_comments=pool_n, pool_files=pool_files)
    if dry:
        print(json.dumps({k: v for k, v in summary.items() if not k.endswith("files")}))
        return
    act = activity(set(audience) | set(pool), salt())
    aud_act = sorted(v for n, v in act.items() if n in set(audience) and v > 0)
    cuts = [aud_act[int(len(aud_act) * q / 10)] for q in range(1, 10)] if aud_act else []
    s = strata(act, cuts)
    rnd = random.Random(C.SAMPLE_SEED)
    aud_s = rnd.sample(audience, min(C.AUDIENCE_SAMPLE, len(audience)))
    bins = {}
    for n in pool:
        bins.setdefault(s[n], []).append(n)
    for b in bins.values():
        rnd.shuffle(b)
    comp, short, matched = [], Counter(), []
    for n in aud_s:
        b = bins.get(s[n], [])
        if b:
            comp.append(b.pop())
            matched.append(n)
        else:
            short[s[n]] += 1
    # 1:1 within stratum means matched pairs only: an audience account without a match is dropped and counted
    # (review finding 4, 2026-12-13), so the two groups have the same activity mix by construction.
    unmatched_audience = len(aud_s) - len(matched)
    aud_s = matched
    os.makedirs(OUT, exist_ok=True)
    for name, lst in (("audience", aud_s), ("comparison", comp)):
        tmp = f"{OUT}/{name}.txt.tmp"
        open(tmp, "w", encoding="utf-8").write("\n".join(lst) + "\n")
        os.replace(tmp, f"{OUT}/{name}.txt")
    summary.update(decile_cuts=cuts, audience_sampled=len(aud_s), comparison_sampled=len(comp),
                   shortfall_by_stratum=dict(short), unmatched_audience_dropped=unmatched_audience,
                   audience_strata=dict(Counter(s[n] for n in aud_s)), comparison_strata=dict(Counter(s[n] for n in comp)),
                   drawn_at=datetime.now().isoformat(timespec="seconds"))
    tmp = SUMMARY + ".tmp"
    json.dump(summary, open(tmp, "w", encoding="utf-8"), indent=1)
    os.replace(tmp, SUMMARY)
    print("done:", len(aud_s), "audience,", len(comp), "comparison; shortfall", dict(short))


if __name__ == "__main__":
    main("--dry" in sys.argv)
