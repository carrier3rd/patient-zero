"""Read-only progress for the Patient Zero chain (owner rule: stage, done/total, ETA). Changes nothing.

  python -I tools/pz_status.py

Counts finished accounts per group from the .done pairs in C:/Users/carri/pz_data/histories/<group>/_parts
(the history pull's own STATUS.txt only has a start line). Rate = finished accounts over the last RATE_HOURS of
.done marks, so pauses older than that don't drag the ETA. Prints no usernames.
"""
import os, time
from datetime import datetime, timedelta

DATA = "C:/Users/carri/pz_data"
PAUSE = "C:/Users/carri/heavy_jobs/PAUSE.md"  # machine-wide pause state (gpu_break.py; owner rule 2026-12-15)
RATE_HOURS = 3


def first_line(path):
    try:
        return open(path, encoding="utf-8").read().strip().splitlines()[-1]
    except (OSError, IndexError):
        return "(none)"


def group_progress(group):
    users = [u.strip() for u in open(f"{DATA}/samples/{group}.txt", encoding="utf-8") if u.strip()]
    parts = f"{DATA}/histories/{group}/_parts"
    names = set(os.listdir(parts)) if os.path.isdir(parts) else set()
    finished = []  # time each finished account got its last .done mark
    for u in users:
        marks = [f"{u}_{k}.jsonl.done" for k in ("posts", "comments")]
        if all(m in names for m in marks):
            finished.append(max(os.path.getmtime(os.path.join(parts, m)) for m in marks))
    last = max((os.path.getmtime(os.path.join(parts, n)) for n in names), default=None)
    return len(users), finished, last


def main():
    now = time.time()
    print(f"now        {datetime.now():%Y-%m-%d %H:%M}")
    try:
        pause = open(PAUSE, encoding="utf-8").read().strip().splitlines()[0].lstrip("# ")
    except (OSError, IndexError):
        pause = "(PAUSE.md not found)"
    print(f"pause      {pause}")
    print(f"chain      {first_line(DATA + '/CHAIN_STATUS.txt')}")
    print(f"histories  {first_line(DATA + '/histories/STATUS.txt')}")
    left_total, rates = 0, []
    for group in ("audience", "comparison"):
        if not os.path.exists(f"{DATA}/samples/{group}.txt"):
            print(f"{group:<10} no sample yet")
            continue
        total, finished, last = group_progress(group)
        recent = sum(t > now - RATE_HOURS * 3600 for t in finished)
        rate = recent / RATE_HOURS
        idle = f", last write {(now - last) / 60:.0f} min ago" if last else ""
        print(f"{group:<10} {len(finished)}/{total} accounts ({100 * len(finished) / total:.0f}%), "
              f"{rate:.0f}/h over last {RATE_HOURS} h{idle}")
        left_total += total - len(finished)
        rates.append(rate)
    rate = max(rates, default=0)
    if left_total == 0:
        print("ETA        histories done")
    elif rate > 0:
        print(f"ETA        histories ~{datetime.now() + timedelta(hours=left_total / rate):%a %b %d %H:%M} "
              f"({left_total} accounts left at {rate:.0f}/h); then prefilter and coding")
    else:
        print(f"ETA        unknown: no account finished in the last {RATE_HOURS} h (paused or stalled?)")


if __name__ == "__main__":
    main()
