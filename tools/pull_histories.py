"""Patient Zero outcome pull: every post and comment by the sampled accounts in WINDOW (PREDICTIONS.md 4, step 3).

  python -I tools/pull_histories.py            # rerun to resume; finished accounts are skipped

Input: C:/Users/carri/pz_data/samples/{audience,comparison}.txt (tools/draw_samples.py).
Output (usernames: outside both repos): C:/Users/carri/pz_data/histories/<group>_{posts,comments}.zip
Status: C:/Users/carri/pz_data/histories/STATUS.txt (group, accounts done/total, ETA); log run.log.
Uses socialscope's pull_user_histories (per-account part files with .done marks: half-run safe).
WINDOW only (Sep 14-Dec 9, end exclusive Dec 10); no item cap (max_items=None); no overview or oldest-item calls.
This is the first step that reads outcome-period data: run it only after the predictions file and addendum A1.
"""
import hashlib, os, sys, time, traceback
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(os.path.dirname(ROOT), "socialscope"))
from patient_zero import constants as C, constants_lock as L  # noqa: E402
from socialscope import arctic  # noqa: E402

SAMPLES = "C:/Users/carri/pz_data/samples"
OUT = "C:/Users/carri/pz_data/histories"
START, END = C.WINDOW[0], "2026-12-10"


def status(msg):
    line = f"{datetime.now().isoformat(timespec='seconds')}  {msg}"
    open(os.path.join(OUT, "STATUS.txt"), "w", encoding="utf-8").write(line + "\n")
    with open(os.path.join(OUT, "run.log"), "a", encoding="utf-8") as f:
        f.write(line + "\n")


def done_count(group, users):
    parts = os.path.join(OUT, group, "_parts")
    return sum(all(os.path.exists(os.path.join(parts, f"{u}_{k}.jsonl.done")) for k in ("posts", "comments")) for u in users)


def main():
    raw = open(os.path.join(ROOT, "patient_zero", "constants.py"), "rb").read().replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != L.CONSTANTS_SHA256:
        sys.exit("constants.py does not match its pin; stopping")
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    for group in ("audience", "comparison"):
        users = [u.strip() for u in open(f"{SAMPLES}/{group}.txt", encoding="utf-8") if u.strip()]
        before = done_count(group, users)
        status(f"RUNNING {group}: {before}/{len(users)} accounts done at start (pid {os.getpid()})")
        arctic.pull_user_histories(users, kinds=("posts", "comments"), start=START, end=END, max_items=None,
                                   out_dir=os.path.join(OUT, group), name=group, overview=False, oldest=False)
        after = done_count(group, users)
        rate = (after - before) / max(1, time.time() - t0) * 3600
        if after < len(users):
            status(f"STOPPED {group}: {after}/{len(users)} done ({rate:.0f}/h); rerun to resume")
            return 1
        status(f"DONE {group}: {after}/{len(users)}")
    status("DONE all groups")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        os.makedirs(OUT, exist_ok=True)
        status("CRASHED: " + traceback.format_exc().strip().splitlines()[-1] + " (rerun to resume)")
        raise
