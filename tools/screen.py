"""Patient Zero: Hasan screen for placebo candidates (PILOT.md 3, step 2). Read-only; no platform data.
Usage: python -I screen.py <transcripts_dir> <public.db or -> <screen_keywords.json> <out.json> <from YYYYMMDD> <to YYYYMMDD>
Every regex hit in a transcript dated within [from, to] is written with its context, for reading by hand.
Files with no date in the DB (e.g. a captions-only file) are searched too and marked undated."""
import json, os, re, sqlite3, sys

TDIR, DB, KW, OUT, D0, D1 = sys.argv[1:7]
kw = json.load(open(KW, encoding="utf-8"))["keywords"]
pats = {cid: [re.compile(p, re.I) for p in ps] for cid, ps in kw.items()}
dates = {}
if DB != "-":
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    dates = dict(con.execute("select id, upload_date from videos"))

hits = {cid: [] for cid in pats}
n = 0
for f in sorted(os.listdir(TDIR)):
    if not f.endswith(".json"):
        continue
    vid = f[:-5]
    d = dates.get(vid)
    if d is not None and not (D0 <= d <= D1):
        continue
    segs = json.load(open(os.path.join(TDIR, f), encoding="utf-8")).get("segments", [])
    n += 1
    for cid, ps in pats.items():
        last = -999
        for j, s in enumerate(segs):
            t = s.get("text", "")
            if any(p.search(t) for p in ps) and s["start"] - last >= 30:
                last = s["start"]
                ctx = " ".join(x.get("text", "").strip() for x in segs[max(0, j - 1):j + 2])
                hits[cid].append({"vid": vid, "date": d or "undated", "t": round(s["start"]),
                                  "spk": s.get("speaker"), "ctx": ctx[:350]})
json.dump({"files_searched": n, "range": [D0, D1], "hits": hits}, open(OUT, "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("files", n, {k[:40]: len(v) for k, v in hits.items()})
