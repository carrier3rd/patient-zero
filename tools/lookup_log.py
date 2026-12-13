"""Patient Zero origin lookup log (format and rules: LOOKUPS.md). Append-only JSONL in the private repo.

Usage:
  python -I tools/lookup_log.py add '<json object>'    # stamps id + logged_at, validates, appends
  python -I tools/lookup_log.py check                   # validates every entry and that screenshots exist
  python -I tools/lookup_log.py origins                 # earliest 'states' per narrative -> origins.json

Private dir: ../patient-zero-private/lookups (override with PZ_PRIVATE). t0 per narrative (first exposure, UTC) is
read from lookups/t0.json when present; without it gap_hours and verdict stay null."""
import datetime as dt, hashlib, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from patient_zero import constants as C, constants_lock as L  # noqa: E402

PRIV = os.environ.get("PZ_PRIVATE") or os.path.join(os.path.dirname(ROOT), "patient-zero-private")
LDIR = os.path.join(PRIV, "lookups")
LOG, SHOTS = os.path.join(LDIR, "log.jsonl"), os.path.join(LDIR, "shots")

PLATFORMS = {"x", "bluesky", "reddit", "news", "web"}
PURPOSES = {"origin", "source_accounts", "path_to_stream", "hasan_post", "example"}
KINDS = {"outlet", "journalist", "creator", "official", "politician", "ordinary"}
BUCKETS = {"<1k", "1k-10k", "10k-100k", "100k+"}
STANCES = {"states", "rebuts", "mocks", "mentions_only", "about", "not"}
WHO = {"claude-firefox", "owner"}
DST_END = dt.datetime(2026, 11, 1, 6, 0)   # 2 AM EDT = 06:00 UTC; window is Sep-Dec 2026 only


def check_constants():
    raw = open(os.path.join(ROOT, "patient_zero", "constants.py"), "rb").read().replace(b"\r\n", b"\n")
    h = hashlib.sha256(raw).hexdigest()
    if h != L.CONSTANTS_SHA256:
        sys.exit(f"constants.py sha256 {h} is not the pinned {L.CONSTANTS_SHA256}; stopping")


def targets():
    return set(C.NARRATIVES) | {p for v in C.PLACEBOS.values() for p in v}


def utc(s):
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M")


def to_et(s):
    t = utc(s)
    off = 4 if t < DST_END else 5
    return (t - dt.timedelta(hours=off)).strftime("%Y-%m-%d %H:%M ") + ("EDT" if off == 4 else "EST")


def problems(e, ids):
    p = []
    need = ["who", "platform", "target", "purpose", "query", "found", "summary"]
    p += [f"missing {k}" for k in need if e.get(k) in (None, "")]
    if e.get("who") not in WHO: p.append("who")
    if e.get("platform") not in PLATFORMS: p.append("platform")
    if e.get("target") not in targets(): p.append("target not a narrative or placebo id")
    if e.get("purpose") not in PURPOSES: p.append("purpose")
    if not isinstance(e.get("found"), bool): p.append("found must be true/false")
    if len(str(e.get("summary", "")).split()) > 25: p.append("summary over 25 words")
    if e.get("corrects") and e["corrects"] not in ids: p.append("corrects an unknown id")
    if e.get("account_kind") == "ordinary" and e.get("account"):          # B7: on any entry, found or not
        p.append("ordinary account must not be named (account must be null)")
    if "blocked" in e and not isinstance(e["blocked"], bool): p.append("blocked must be true/false")
    if e.get("blocked") and e.get("found"): p.append("a blocked search cannot have found anything")
    # C4 (2026-12-13): optional broad-reading stance, a sensitivity check; the primary result uses `stance` only
    if "stance_broad" in e and e["stance_broad"] not in STANCES: p.append("stance_broad")
    if e.get("found"):
        for k in ("post_time_shown", "post_time_utc", "account_kind", "post_url", "stance", "screenshot"):
            if not e.get(k): p.append(f"found: missing {k}")
        try:
            utc(e.get("post_time_utc", ""))
        except (ValueError, TypeError):
            p.append("post_time_utc not YYYY-MM-DDTHH:MM")
        if e.get("account_kind") not in KINDS: p.append("account_kind")
        if e.get("stance") not in STANCES: p.append("stance")
        if e.get("account_kind") == "ordinary":
            if e.get("followers_bucket") not in BUCKETS: p.append("ordinary: followers_bucket")
        elif e.get("found") and not e.get("account"):
            p.append("public figure: account handle missing")
    return p


def read():
    if not os.path.exists(LOG):
        return []
    return [json.loads(x) for x in open(LOG, encoding="utf-8") if x.strip()]


def add(raw):
    e = json.loads(raw)
    rows = read()
    ids = {r["id"] for r in rows}
    if "id" in e or "logged_at" in e:
        sys.exit("id and logged_at are stamped by the tool; leave them out")
    bad = problems(e, ids)
    if bad:
        sys.exit("refused: " + "; ".join(bad))
    if e.get("found"):
        e["post_time_et"] = to_et(e["post_time_utc"])
    e = {"id": f"L{len(rows) + 1:04d}", "logged_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"), **e}
    os.makedirs(SHOTS, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(e, ensure_ascii=False) + "\n")
    print("logged", e["id"], "| screenshot expected:" if e.get("found") else "", e.get("screenshot", ""))


def check():
    rows, ids, n = read(), set(), 0
    for r in rows:
        bad = problems(r, ids)
        if r.get("found") and r.get("screenshot") and not os.path.exists(os.path.join(SHOTS, r["screenshot"])):
            bad.append("screenshot file missing")
        if bad:
            n += 1
            print(r.get("id"), "; ".join(bad))
        ids.add(r.get("id"))
    print(f"{len(rows)} entries, {n} with problems")
    return n


def origins():
    rows = read()
    corrected = {r["corrects"] for r in rows if r.get("corrects")}
    live = [r for r in rows if r["id"] not in corrected]
    t0 = dict(C.T0_UTC)        # v7: t0 lives in the pinned constants
    out = {}
    for n in C.NARRATIVES:
        mine = [r for r in live if r["target"] == n and r["purpose"] == "origin"]
        # PREDICTIONS.md H1: origin = first PLATFORM post (X, Bluesky, Reddit); news/web entries are context only
        hits = sorted((r for r in mine if r.get("found") and r.get("stance") == "states"
                       and r.get("platform") in ("x", "bluesky", "reddit")), key=lambda r: r["post_time_utc"])
        o = hits[0] if hits else None
        broad = sorted((r for r in mine if r.get("found") and "states" in (r.get("stance"), r.get("stance_broad"))
                        and r.get("platform") in ("x", "bluesky", "reddit")), key=lambda r: r["post_time_utc"])
        b = broad[0] if broad else None
        rec = {"target": n, "origin_lookup": o and o["id"], "origin_time_utc": o and o["post_time_utc"],
               "origin_time_et": o and o["post_time_et"], "platform": o and o["platform"],
               "account_kind": o and o["account_kind"],
               "account": o["account"] if o and o["account_kind"] != "ordinary" else None,
               "first_exposure_utc": t0.get(n), "gap_hours": None, "verdict": None,
               "searched": [r["id"] for r in mine if not r.get("found")], "lookups": len(mine)}
        # v7 3: a qualifying origin >= 12 h early is "follows" whatever else was searched; "undetermined" only when
        # no such origin exists AND X was not searched (a logged X search with "blocked": true does not count)
        x_ran = any(r["platform"] == "x" and not r.get("blocked") for r in mine)
        gap = (utc(t0[n]) - utc(o["post_time_utc"])).total_seconds() / 3600 if o else None
        if o:
            rec["gap_hours"] = round(gap, 1)                       # display only
        if o and gap >= C.H1_MIN_GAP_HOURS:                        # B6: compare the unrounded gap
            rec["verdict"] = "follows"
        elif not x_ran:
            rec["verdict"] = "undetermined"
        else:
            rec["verdict"] = "leads_or_ties"
        # C4 sensitivity: same rule with the broad reading; reported beside the primary, never instead of it
        bgap = (utc(t0[n]) - utc(b["post_time_utc"])).total_seconds() / 3600 if b else None
        rec["broad"] = {"origin_lookup": b and b["id"], "origin_time_utc": b and b["post_time_utc"],
                        "gap_hours": None if bgap is None else round(bgap, 1),
                        "verdict": "follows" if b and bgap >= C.H1_MIN_GAP_HOURS else rec["verdict"]}  # broad set includes strict
        out[n] = rec
    json.dump(out, open(os.path.join(LDIR, "origins.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for n, r in out.items():
        print(n, r["origin_time_et"], r["platform"], r["account_kind"], r["gap_hours"], r["verdict"],
              "| broad:", r["broad"]["gap_hours"], r["broad"]["verdict"], f"({r['lookups']} lookups)")


if __name__ == "__main__":
    check_constants()
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "add" and len(sys.argv) == 3:
        add(sys.argv[2])
    elif cmd == "check":
        sys.exit(1 if check() else 0)
    elif cmd == "origins":
        origins()
    else:
        sys.exit(__doc__)
