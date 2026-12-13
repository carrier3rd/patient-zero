"""Patient Zero option C pulls (REDDIT-PLAN.md; owner "option c", 2026-12-13): authors-only comment pulls from
Arctic Shift, using socialscope's puller (resumes by itself).

  python -I tools/pull_reddit_c.py            # runs every job in order; rerun to resume after a stop or crash

Jobs (end dates exclusive):
  1. r/Hasan_Piker  2026-07-29 .. 2026-08-18   audience lookback gap (Jul 29-Aug 17)
  2. r/Hasan_Piker  2026-09-01 .. 2026-09-14   audience lookback gap (Sep 1-7) + Sep 8-13 again, same format
  3. r/LivestreamFail, r/news, r/worldnews, r/politics  2026-09-01 .. 2026-09-14   comparison pool (option C: Sep 1-13)
Fields: id, author, subreddit, created_utc only (no text: none is needed to define the groups).
Output: C:/Users/carri/pz_data/reddit/<range>/r_<sub>_comments_<range>.zip (outside both repos: holds usernames).
Status: C:/Users/carri/pz_data/reddit/STATUS.txt (stage, job k/n, items, last update); log run.log beside it.
Half-run protection: socialscope's _page_all resumes from the last saved item; a finished job's zip is skipped.
"""
import hashlib, os, sys, time, traceback
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(os.path.dirname(ROOT), "socialscope"))
from patient_zero import constants_lock as L  # noqa: E402
from socialscope import arctic  # noqa: E402

OUT = "C:/Users/carri/pz_data/reddit"
FIELDS = "id,author,subreddit,created_utc"
JOBS = [(["Hasan_Piker"], "2026-07-29", "2026-08-18"),
        (["Hasan_Piker"], "2026-09-01", "2026-09-14"),
        (["LivestreamFail", "news", "worldnews", "politics"], "2026-09-01", "2026-09-14")]


def status(msg):
    line = f"{datetime.now().isoformat(timespec='seconds')}  {msg}"
    with open(os.path.join(OUT, "STATUS.txt"), "w", encoding="utf-8") as f:
        f.write(line + "\n")
    with open(os.path.join(OUT, "run.log"), "a", encoding="utf-8") as f:
        f.write(line + "\n")


def main():
    raw = open(os.path.join(ROOT, "patient_zero", "constants.py"), "rb").read().replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != L.CONSTANTS_SHA256:
        sys.exit("constants.py does not match its pin; stopping")
    os.makedirs(OUT, exist_ok=True)
    n = sum(len(s) for s, _, _ in JOBS)
    k = 0
    status(f"STARTED pid {os.getpid()}: {n} sub-pulls")
    for subs, a, b in JOBS:
        for sub in subs:
            k += 1
            status(f"RUNNING {k}/{n}: r/{sub} comments {a}..{b} (exclusive)")
            made = arctic.pull_subreddits([sub], a, b, kinds=("comments",), out_dir=OUT, fields=FIELDS)
            if not made:
                status(f"STOPPED at {k}/{n} r/{sub} {a}..{b}: not finished (busy server or stop request); rerun to resume")
                return 1
    status(f"DONE {n}/{n}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        os.makedirs(OUT, exist_ok=True)
        status("CRASHED: " + traceback.format_exc().strip().splitlines()[-1] + " (rerun to resume)")
        raise
