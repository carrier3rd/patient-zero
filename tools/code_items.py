"""Patient Zero: blind coding of prefiltered items with `claude -p` (CODING.md; owner approval needed before a real run).

  python -I tools/code_items.py --items items.jsonl --out coded.jsonl [--model opus] [--batch 50] [--limit N]

Each call gets ONE target's rule and up to --batch items (text only, renumbered 1..n): no date, group, author,
subreddit or id. Output: coded.jsonl = the input lines plus "code" (and "coder" = model name).
Resumable: items already in --out are skipped. Status: <out>.STATUS.txt (done/total, ETA).
"""
import argparse, json, os, subprocess, sys, time
from collections import defaultdict
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from patient_zero import constants as C  # noqa: E402

RULES = {
    "N1_flydubai": "Core claim: the Sep 30 2026 FlyDubai cockpit attack was terrorism aimed at Israel/Israelis, an 'Israeli 9/11'.",
    "N2_fairford": "Core claim: the Sep 27 2026 RAF Fairford arrests were overblown / not a real terror plot (e.g. fuel or diesel theft, the men were released).",
    "N3_france": "Core claim: France's autumn 2026 riots are caused by immigrants / migrants.",
    "N4_iowa": "Core claim: the US Army's lead azide detonation in Iowa poisons people ('showering lead'); fear our own government.",
    "N5_asmongold_gta": "Core claim: Asmongold's complaints about GTA VI (that it is for women, a 'simp simulator', the voice-actress dispute) are pathetic or wrong.",
    "N6_irgc_letter": "Core claim: Iran/the IRGC is meddling in the US midterms with its letter to Americans.",
}
NARR_CODES = ["states", "rebuts", "mocks", "mentions_only", "not"]
PLAC_CODES = ["about", "not"]
GUIDE_N = ("Codes: states = asserts or approvingly repeats the core claim; rebuts = denies or argues against it; "
           "mocks = ridicules the claim or its believers; mentions_only = refers to the story without taking the claim "
           "(a bare news report of the event is mentions_only); not = not about this story despite the keyword.")


def placebo_rule(pid):
    return (f"Story: the news event listed on Wikipedia's Current Events as '{pid.split(':', 2)[2]}' "
            f"(dated {pid.split(':')[1]}). Codes: about = the item refers to that specific event; "
            "not = it does not (e.g. the country or topic in general).")


def prompt(target, texts):
    if target.startswith("wiki:"):
        rule, codes = placebo_rule(target), PLAC_CODES
    else:
        rule, codes = RULES[target] + " " + GUIDE_N, NARR_CODES
    body = "\n\n".join(f"[{i}] {t[:1500]}" for i, t in enumerate(texts, 1))
    return (f"You are coding Reddit items for a research study. {rule}\n"
            f"Return JSON only: {{\"codes\": [ ... ]}} with exactly {len(texts)} entries, entry i = the code for item [i], "
            f"each one of {codes}. Judge each item on its own text.\n\nITEMS:\n{body}"), codes


def call(p, model, n, codes):
    schema = {"type": "object", "properties": {"codes": {"type": "array", "items": {"enum": codes},
                                                         "minItems": n, "maxItems": n}}, "required": ["codes"]}
    r = subprocess.run(["claude", "-p", "--model", model, "--output-format", "json", "--json-schema", json.dumps(schema)],
                       input=p, capture_output=True, text=True, encoding="utf-8", timeout=600)
    if r.returncode:
        raise RuntimeError((r.stderr or r.stdout)[-300:])
    out = json.loads(r.stdout)
    data = out.get("structured_output") or json.loads(out.get("result", "{}"))
    got = data["codes"]
    if len(got) != n or any(c not in codes for c in got):
        raise RuntimeError("bad shape")
    return got


def main(a):
    items = [json.loads(l) for l in open(a.items, encoding="utf-8")]
    done = set()
    if os.path.exists(a.out):
        done = {(json.loads(l)["id"], json.loads(l)["target"]) for l in open(a.out, encoding="utf-8")}
    todo = [it for it in items if (it["id"], it["target"]) not in done]
    if a.limit:
        todo = todo[:a.limit]
    by = defaultdict(list)
    for it in todo:
        by[it["target"]].append(it)
    total, n_done, t0 = len(todo), 0, time.time()
    st = a.out + ".STATUS.txt"
    with open(a.out, "a", encoding="utf-8") as fo:
        for target, its in by.items():
            for i in range(0, len(its), a.batch):
                chunk = its[i:i + a.batch]
                p, codes = prompt(target, [c.get("text", "") for c in chunk])
                for attempt in range(3):
                    try:
                        got = call(p, a.model, len(chunk), codes)
                        break
                    except Exception as e:  # noqa: BLE001
                        err = e
                        time.sleep(30 * (attempt + 1))
                else:
                    open(st, "w").write(f"{datetime.now():%Y-%m-%dT%H:%M:%S} STOPPED at {n_done}/{total}: {err}; rerun to resume\n")
                    return 1
                for it, c in zip(chunk, got):
                    fo.write(json.dumps({**it, "code": c, "coder": a.model}, ensure_ascii=False) + "\n")
                fo.flush()
                n_done += len(chunk)
                el = time.time() - t0
                eta = el / n_done * (total - n_done) / 60
                open(st, "w").write(f"{datetime.now():%Y-%m-%dT%H:%M:%S} RUNNING {n_done}/{total} items, ETA {eta:.0f} min\n")
    open(st, "w").write(f"{datetime.now():%Y-%m-%dT%H:%M:%S} DONE {n_done}/{total}\n")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="opus")
    ap.add_argument("--batch", type=int, default=50)
    ap.add_argument("--limit", type=int, default=0)
    sys.exit(main(ap.parse_args()))
