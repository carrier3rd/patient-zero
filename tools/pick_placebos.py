"""Patient Zero: build each narrative's placebo pool and its seeded order (PILOT.md section 3). Reads no platform data.
Usage: python -I tools/pick_placebos.py <private_repo_dir>
Input (private repo): data/wiki/current_events.json
Output (private repo): data/placebo_pools.json  (pools, seeded order, screen keywords). The Hasan screen is then run
on the order with tools/screen.py and read by hand; the first PLACEBOS_PER_NARRATIVE that pass are the placebos."""
import datetime as dt, hashlib, json, os, random, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from patient_zero import constants as C, constants_lock as L  # noqa: E402


def check_constants():
    raw = open(os.path.join(os.path.dirname(HERE), "patient_zero", "constants.py"), "rb").read().replace(b"\r\n", b"\n")
    h = hashlib.sha256(raw).hexdigest()
    if h != L.CONSTANTS_SHA256:
        sys.exit(f"constants.py sha256 {h} is not the pinned {L.CONSTANTS_SHA256}; stopping")


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


LINK = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]")


def parse_day(title, text):
    """Top-level stories of one day: {date, category, key, lines, links}."""
    m = re.search(r"(\d{4}) (\w+) (\d+)$", title)
    date = dt.datetime.strptime(" ".join(m.groups()), "%Y %B %d").date()
    cat, cur, out = None, None, []
    for line in text.split("\n"):
        h = re.match(r"'''(.+?)'''\s*$", line.strip())
        if h:
            cat, cur = h.group(1), None
            continue
        if re.match(r"\*[^*]", line):
            links = LINK.findall(line)
            key = links[0].strip() if links else line.strip("* ")[:80]
            cur = {"date": date.isoformat(), "category": cat, "key": key, "lines": [line], "links": list(links),
                   "standalone": "[http" in line}
            out.append(cur)
        elif line.startswith("**") and cur is not None:
            cur["lines"].append(line)
            cur["links"] += LINK.findall(line)
    return out


def region(st):
    for ln in st["links"]:
        ln = ln.strip()
        if ln in C.US_LINKS or ln in C.US_STATES or ln.endswith(", United States"):
            return "us"
        if ln in C.EUROPE_LINKS:
            return "europe"
        for reg in ("us", "europe"):
            if any(re.search(r"(?<![A-Za-z])" + re.escape(w) + r"(?![A-Za-z])", ln) for w in C.REGION_WORDS[reg]):
                return reg
    return C.REGION_UNKNOWN_GOES_TO


def keywords(st):
    skip = C.US_LINKS | C.US_STATES | C.EUROPE_LINKS
    out = []
    for ln in [st["key"]] + st["links"]:
        k = re.sub(r"\s*\([^)]*\)", "", ln).strip()
        k = re.sub(r"^(19|20)\d\d(–\d\d)?\s+", "", k)          # drop leading years ("2026 French civil unrest")
        if len(k) < 4 or k in skip or k.lower() in C.GENERIC_LINKS or k.lower() in (x.lower() for x in out):
            continue
        out.append(k)
        if len(out) >= C.SCREEN_MAX_KEYWORDS:
            break
    return out


def main(priv):
    check_constants()
    wpath = os.path.join(priv, "data", "wiki", "current_events.json")
    if sha(wpath) != C.WIKI_SNAPSHOT_SHA256:
        sys.exit("Wikipedia snapshot hash differs from constants; stopping")
    pages = json.load(open(wpath, encoding="utf-8"))["pages"]
    stories = [s for t, p in pages.items() for s in parse_day(t, p["text"])]

    result = {}
    for nid, n in C.NARRATIVES.items():               # fixed order; at screening a story already picked earlier is skipped
        day0 = dt.date.fromisoformat(n["first_exposure"][0])
        wk0 = day0 - dt.timedelta(days=day0.weekday())
        wk1, look0 = wk0 + dt.timedelta(days=6), wk0 - dt.timedelta(days=C.LOOKBACK_DAYS)
        prior = {s["key"] for s in stories if look0.isoformat() <= s["date"] < wk0.isoformat()}
        group, reg = n["kind"]
        cats = C.CATEGORY_GROUPS[group]
        pool, seen = [], set()
        for s in sorted(stories, key=lambda s: s["date"]):  # source order: day, then position on the page
            if not (wk0.isoformat() <= s["date"] <= wk1.isoformat()) or s["category"] not in cats:
                continue
            if reg != "any" and region(s) != reg:
                continue
            if not s["standalone"] and s["key"] in prior:   # ongoing story
                continue
            if s["key"] in seen:
                continue
            seen.add(s["key"])
            pool.append({"id": f"wiki:{s['date']}:{s['key']}", "source": "wikipedia", "date": s["date"],
                         "category": s["category"], "region": region(s), "keywords": keywords(s),
                         "text": " ".join(s["lines"])[:600]})
        order = [p["id"] for p in pool]
        random.Random(f"{C.PLACEBO_SEED}:{nid}").shuffle(order)
        result[nid] = {"week": [wk0.isoformat(), wk1.isoformat()], "kind": n["kind"], "pool_size": len(pool),
                       "pool": pool, "order": order}
    out = os.path.join(priv, "data", "placebo_pools.json")
    json.dump({"constants_version": C.VERSION, "made": dt.datetime.now().isoformat(timespec="seconds"),
               "narratives": result}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for nid, r in result.items():
        print(nid, r["week"], r["kind"], "pool", r["pool_size"])


if __name__ == "__main__":
    main(sys.argv[1])
