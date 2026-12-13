"""Patient Zero: keyword prefilter over the outcome histories -> items to code, plus the recall sample.

  python -I tools/prefilter.py [--hist DIR] [--out DIR]

Input: <hist>/<group>/<group>_{posts,comments}.zip (tools/pull_histories.py). Default hist C:/Users/carri/pz_data/histories.
Output (private, outside the repos; default C:/Users/carri/pz_data/coding):
  items.jsonl   one line per (item, target) the prefilter passes: id, group, author, kind, created_utc, subreddit,
                target (narrative key or placebo id), text. Text = title + selftext (posts) or body (comments).
  recall.jsonl  RECALL_SAMPLE_PER_PLATFORM items drawn (seed SAMPLE_SEED) from items that pass NO prefilter, from the
                same subreddits and days as passing items: coded for missed mentions (PREDICTIONS.md 3).
  recall_by_target.jsonl  (v6 F) up to RECALL_PER_TARGET non-passing comments per target, from threads that hold a
                passing item for that target: coded to estimate each narrative's prefilter recall.
  counts.json   items per target and group (no text).
Text matching: case-insensitive; a prefilter passes if every regex of any one AND-group matches (constants v4).
"""
import argparse, hashlib, json, os, random, re, sys, zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from patient_zero import constants as C, constants_lock as L  # noqa: E402


def check_constants():
    raw = open(os.path.join(ROOT, "patient_zero", "constants.py"), "rb").read().replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != L.CONSTANTS_SHA256:
        sys.exit("constants.py does not match its pin; stopping")


def compile_filters():
    f = {}
    for k, groups in list(C.NARRATIVE_PREFILTER.items()) + list(C.PLACEBO_PREFILTER.items()):
        f[k] = [[re.compile(r, re.I) for r in g] for g in groups]
    return f


def passes(text, groups):
    return any(all(r.search(text) for r in g) for g in groups)


def read(path):
    if not os.path.exists(path):
        sys.exit(f"missing history file {path} (review 2 finding 7): refusing to prefilter without it")
    z = zipfile.ZipFile(path)
    for name in z.namelist():                     # every member, not only the first
        with z.open(name) as fh:
            for line in fh:
                try:
                    yield json.loads(line)
                except ValueError:
                    continue


def text_of(d, kind):
    if kind == "posts":
        return f"{d.get('title') or ''}\n{d.get('selftext') or ''}"
    return d.get("body") or ""


def main(hist, out, allow_partial=False):
    check_constants()
    st = os.path.join(hist, "STATUS.txt")
    if not allow_partial and "DONE all groups" not in (open(st, encoding="utf-8").read() if os.path.exists(st) else ""):
        sys.exit("history pull not finished (STATUS.txt lacks 'DONE all groups'); refusing to prefilter a partial pull "
                 "(review finding 6). Use --allow-partial only for tests.")
    F = compile_filters()
    os.makedirs(out, exist_ok=True)
    counts = defaultdict(Counter)
    hit_cells = set()
    threads = defaultdict(set)      # v6 F: target -> threads holding >= 1 passing item
    n_items = 0

    def thread_of(d, kind):
        return ("t3_" + str(d.get("id"))) if kind == "posts" else d.get("link_id")

    def stream():
        for group in ("audience", "comparison"):
            for kind in ("posts", "comments"):
                for d in read(os.path.join(hist, group, f"{group}_{kind}.zip")):
                    t = text_of(d, kind)
                    day = datetime.fromtimestamp(float(d.get("created_utc") or 0), timezone.utc).date().isoformat()
                    yield group, kind, d, t, (d.get("subreddit"), day)

    # pass 1: prefilter; remember the (subreddit, day) cells that hold any passing item
    with open(os.path.join(out, "items.jsonl.tmp"), "w", encoding="utf-8") as fo:
        for group, kind, d, t, cell in stream():
            n_items += 1
            hit = False
            for k, g in F.items():
                if passes(t, g):
                    hit = True
                    counts[k][f"{group}_{kind}"] += 1
                    th_ = thread_of(d, kind)
                    if th_:                                   # B5: no link_id -> no thread
                        threads[k].add(th_)
                    fo.write(json.dumps({"id": d.get("id"), "group": group, "author": d.get("author"), "kind": kind,
                                         "created_utc": d.get("created_utc"), "subreddit": d.get("subreddit"),
                                         "target": k, "text": t}, ensure_ascii=False) + "\n")
            if hit:
                hit_cells.add(cell)
    os.replace(os.path.join(out, "items.jsonl.tmp"), os.path.join(out, "items.jsonl"))
    # pass 2: reservoir sample of non-passing items from those cells (memory stays at the sample size)
    rnd = random.Random(C.SAMPLE_SEED)
    k_max, seen, sample = C.RECALL_SAMPLE_PER_PLATFORM, 0, []
    for group, kind, d, t, cell in stream():
        if cell not in hit_cells or any(passes(t, g) for g in F.values()):
            continue
        seen += 1
        m = {"id": d.get("id"), "group": group, "kind": kind, "created_utc": d.get("created_utc"),
             "subreddit": d.get("subreddit"), "text": t}
        if len(sample) < k_max:
            sample.append(m)
        else:
            j = rnd.randrange(seen)
            if j < k_max:
                sample[j] = m
    pool = range(seen)
    # v6 F: per-target recall samples: non-passing COMMENTS in threads that hold a passing item for that target
    rt = {k: random.Random(f"{C.SAMPLE_SEED}:{k}") for k in F}
    rseen, rsample = Counter(), defaultdict(list)
    for group, kind, d, t, cell in stream():
        if kind != "comments":
            continue
        th = d.get("link_id")
        ks = [k for k in F if th and th in threads[k]]
        if not ks or any(passes(t, g) for g in F.values()):
            continue
        for k in ks:
            rseen[k] += 1
            m = {"id": d.get("id"), "group": group, "kind": kind, "created_utc": d.get("created_utc"),
                 "subreddit": d.get("subreddit"), "target": k, "text": t}
            if len(rsample[k]) < C.RECALL_PER_TARGET:
                rsample[k].append(m)
            else:
                j = rt[k].randrange(rseen[k])
                if j < C.RECALL_PER_TARGET:
                    rsample[k][j] = m
    with open(os.path.join(out, "recall_by_target.jsonl"), "w", encoding="utf-8") as fo:
        for k in sorted(rsample):
            for m in rsample[k]:
                fo.write(json.dumps(m, ensure_ascii=False) + "\n")
    done_mark = os.path.join(out, "PREFILTER_DONE")
    if os.path.exists(done_mark):
        os.remove(done_mark)
    with open(os.path.join(out, "recall.jsonl"), "w", encoding="utf-8") as fo:
        for m in sample:
            fo.write(json.dumps(m, ensure_ascii=False) + "\n")
    json.dump({"items_read": n_items, "per_target": {k: dict(v) for k, v in counts.items()},
               "recall_pool": len(pool), "recall_sample": len(sample),
               "recall_by_target": {k: [len(rsample[k]), rseen[k]] for k in sorted(rsample)},
               "constants_version": C.VERSION},
              open(os.path.join(out, "counts.json"), "w"), indent=1)
    open(done_mark, "w").write(f"{datetime.now(timezone.utc).isoformat()} constants v{C.VERSION}\n")   # all outputs written
    print(f"read {n_items} items; {sum(sum(v.values()) for v in counts.values())} (item, target) passes; "
          f"recall sample {len(sample)} of {len(pool)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--hist", default="C:/Users/carri/pz_data/histories")
    ap.add_argument("--out", default="C:/Users/carri/pz_data/coding")
    ap.add_argument("--allow-partial", action="store_true")
    a = ap.parse_args()
    main(a.hist, a.out, a.allow_partial)
