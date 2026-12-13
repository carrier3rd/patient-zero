"""Patient Zero option C chain: runs on its own until the outcome histories are pulled.

  python -I tools/chain_option_c.py          # detached; rerun any time (every step resumes or skips when done)

 1. pull_reddit_c.py: if its STATUS isn't DONE and no pull process is alive, (re)start it; retry up to 12 times,
    waiting 10 min, then 20, 40 ... (cap 2 h) after a stop (busy server).
 2. draw_samples.py (venv with numpy + zstandard) once the pulls are DONE; skipped if both sample files exist.
 3. pull_histories.py, retried like step 1.
Status: C:/Users/carri/pz_data/CHAIN_STATUS.txt (step, attempt, last result); log C:/Users/carri/pz_data/chain.log.
Single instance: C:/Users/carri/pz_data/chain.pid (a second copy exits if that pid is alive).
"""
import os, subprocess, sys, time
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = "C:/Users/carri/pz_data"
PY = sys.executable
VENV = "C:/Users/carri/kwwaves_local/venv/Scripts/python.exe"


def say(msg):
    line = f"{datetime.now().isoformat(timespec='seconds')}  {msg}"
    open(f"{DATA}/CHAIN_STATUS.txt", "w", encoding="utf-8").write(line + "\n")
    with open(f"{DATA}/chain.log", "a", encoding="utf-8") as f:
        f.write(line + "\n")


def alive(pid):
    r = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True)
    return str(pid) in r.stdout


def status_of(path):
    try:
        return open(path, encoding="utf-8").read()
    except OSError:
        return ""


def pull_alive():
    s = status_of(f"{DATA}/reddit/STATUS.txt")
    if "STARTED pid" in status_of(f"{DATA}/reddit/run.log"):
        last = [l for l in status_of(f"{DATA}/reddit/run.log").splitlines() if "STARTED pid" in l][-1]
        pid = int(last.split("STARTED pid")[1].split(":")[0])
        return alive(pid) and "DONE" not in s
    return False


def run_with_retries(name, cmd, done_test, wait_alive=None):
    wait = 600
    for attempt in range(1, 13):
        # waiting on a live process never uses up a retry (review finding 1, 2026-12-13)
        while wait_alive and wait_alive() and not done_test():
            say(f"{name}: running in another process; checking again in 5 min")
            time.sleep(300)
        if done_test():
            say(f"{name}: DONE")
            return True
        say(f"{name}: attempt {attempt} starting")
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        with open(f"{DATA}/chain.log", "a", encoding="utf-8") as f:
            f.write((r.stderr or "")[-2000:] + "\n")
        if done_test():
            say(f"{name}: DONE")
            return True
        say(f"{name}: attempt {attempt} ended (exit {r.returncode}); waiting {wait // 60} min")
        time.sleep(wait)
        wait = min(wait * 2, 7200)
    say(f"{name}: gave up after 12 attempts; rerun chain_option_c.py")
    return False


def main():
    os.makedirs(DATA, exist_ok=True)
    pidf = f"{DATA}/chain.pid"
    if os.path.exists(pidf):
        old = open(pidf).read().strip()
        if old.isdigit() and alive(int(old)) and int(old) != os.getpid():
            print("chain already running as pid", old)
            return 0
    open(pidf, "w").write(str(os.getpid()))
    say(f"chain started pid {os.getpid()}")
    ok = run_with_retries("pulls", [PY, "-I", "tools/pull_reddit_c.py"],
                          lambda: "DONE" in status_of(f"{DATA}/reddit/STATUS.txt"), wait_alive=pull_alive)
    if not ok:
        return 1
    if not (os.path.exists(f"{DATA}/samples/audience.txt") and os.path.exists(f"{DATA}/samples/comparison.txt")):
        say("samples: drawing")
        r = subprocess.run([VENV, "-I", "tools/draw_samples.py"], cwd=ROOT, capture_output=True, text=True)
        with open(f"{DATA}/chain.log", "a", encoding="utf-8") as f:
            f.write(r.stdout[-3000:] + (r.stderr or "")[-2000:] + "\n")
        if r.returncode:
            say(f"samples: FAILED (exit {r.returncode}); see chain.log")
            return 1
    say("samples: ready")
    hold = f"{DATA}/HOLD_HISTORIES.txt"
    if os.path.exists(hold):
        say("histories: ON HOLD (" + open(hold, encoding="utf-8").read().strip()[:200] + "). Delete that file and rerun "
            "chain_option_c.py to continue.")
        return 0
    ok = run_with_retries("histories", [PY, "-I", "tools/pull_histories.py"],
                          lambda: "DONE all groups" in status_of(f"{DATA}/histories/STATUS.txt"))
    if not ok:
        say("chain stopped at histories")
        return 1
    # coding (owner "yes" to CODING.md, 2026-12-13): prefilter -> code items -> code recall samples -> agreement pass
    cod = f"{DATA}/coding"
    if not os.path.exists(f"{cod}/PREFILTER_DONE"):
        say("prefilter: running")
        r = subprocess.run([PY, "-I", "tools/prefilter.py"], cwd=ROOT, capture_output=True, text=True)
        with open(f"{DATA}/chain.log", "a", encoding="utf-8") as f:
            f.write(r.stdout[-2000:] + (r.stderr or "")[-2000:] + "\n")
        if r.returncode:
            say(f"prefilter: FAILED (exit {r.returncode}); see chain.log")
            return 1
    # done = every input line coded (code_items.py --check), not a STATUS file (review 2 finding 6)
    def coded_all(src, dst):
        r = subprocess.run([PY, "-I", "tools/code_items.py", "--items", f"{cod}/{src}", "--out", f"{cod}/{dst}", "--check"],
                           cwd=ROOT, capture_output=True, text=True)
        return r.returncode == 0
    for name, src, dst in (("coding", "items.jsonl", "coded.jsonl"),
                           ("recall coding", "recall_by_target.jsonl", "recall_coded.jsonl")):
        if os.path.getsize(f"{cod}/{src}") == 0:
            say(f"{name}: input empty, nothing to code")
            continue
        ok = run_with_retries(name, [PY, "-I", "tools/code_items.py", "--items", f"{cod}/{src}", "--out", f"{cod}/{dst}",
                                     "--model", "opus"], lambda s_=src, d_=dst: coded_all(s_, d_))
        if not ok:
            return 1
    # agreement sample, stratified (constants v7): AGREE_PER_NARRATIVE per narrative, AGREE_PER_PLACEBO per placebo
    if not os.path.exists(f"{cod}/agree_items.jsonl"):
        import json as _j, random as _r
        sys.path.insert(0, ROOT)
        from patient_zero import constants as C
        by = {}
        for l in open(f"{cod}/items.jsonl", encoding="utf-8"):
            if l.strip():
                by.setdefault(_j.loads(l)["target"], []).append(l.rstrip("\n"))
        rnd, pick = _r.Random(C.AGREE_SEED), []
        for t in sorted(by):
            k = C.AGREE_PER_PLACEBO if t.startswith("wiki:") else C.AGREE_PER_NARRATIVE
            pick += rnd.sample(by[t], min(k, len(by[t])))
        rnd.shuffle(pick)
        tmp = f"{cod}/agree_items.jsonl.tmp"
        open(tmp, "w", encoding="utf-8").write("".join(x + "\n" for x in pick))
        os.replace(tmp, f"{cod}/agree_items.jsonl")
    ok = (os.path.getsize(f"{cod}/agree_items.jsonl") == 0 or
          run_with_retries("agreement pass", [PY, "-I", "tools/code_items.py", "--items", f"{cod}/agree_items.jsonl",
                                              "--out", f"{cod}/agree_coded.jsonl", "--model", "opus", "--batch", "20"],
                           lambda: coded_all("agree_items.jsonl", "agree_coded.jsonl")))
    say("chain finished: coded; scoring waits for a Claude session (verify, then tools/score.py)" if ok
        else "chain stopped at the agreement pass")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
