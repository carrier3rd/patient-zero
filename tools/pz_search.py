"""Patient Zero pre-freeze check: earliest mention of each pilot narrative in Hasan transcripts.
Read-only. Usage: python pz_search.py <transcripts_dir> <public.db or -> <out.json>
Searches segment text (all speakers) with regexes; writes every hit with video date and timestamp."""
import json, os, re, sqlite3, sys

TDIR, DB, OUT = sys.argv[1], sys.argv[2], sys.argv[3]

# Pattern sets: a hit = any "strong" regex, or an "anchor" regex co-occurring with a "context" regex
# within the same +-60 s window. Deliberately broad; hits are reviewed by hand.
N = {
 "1_flydubai": {"strong": [r"fly ?dubai", r"flight ?dubai", r"israel(i|'s)? 9[/ ]?11", r"israeli nine.?eleven"],
                "anchor": [r"dubai"], "context": [r"cockpit", r"pilot", r"plane", r"flight", r"9/11", r"nine.?eleven", r"netanyahu"]},
 "2_fairford":  {"strong": [r"fair ?ford", r"fairfield raf", r"raf fair"],
                "anchor": [r"\braf\b", r"r\.a\.f"], "context": [r"plot", r"arrest", r"terror", r"base", r"palestine action"]},
 "3_france":    {"strong": [r"banlieue", r"french tradition", r"have you seen france"],
                "anchor": [r"\briot", r"rioting"], "context": [r"france", r"french", r"paris", r"macron", r"marseille", r"lyon"]},
 "4_iowa":      {"strong": [r"lead azide", r"\bazide", r"\bazides\b"],
                "anchor": [r"iowa"], "context": [r"\blead\b", r"army", r"detonat", r"ammunition", r"munition", r"explos"]},
 "5_gta":       {"strong": [r"asmon.{0,40}(gta|voice actress|actress)", r"(gta|voice actress|actress).{0,40}asmon"],
                "anchor": [r"asmon", r"asmongold"], "context": [r"\bgta\b", r"grand theft", r"actress", r"voice act", r"lucia"]},
 "6_irgc":      {"strong": [r"\birgc\b", r"revolutionary guard"],
                "anchor": [r"\biran"], "context": [r"letter", r"midterm", r"vote", r"meddl", r"interfer"]},
}
C = {k: {t: [re.compile(p, re.I) for p in v[t]] for t in v} for k, v in N.items()}

dates, titles = {}, {}
if DB != "-":
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    for vid, title, d in con.execute("select id,title,upload_date from videos"):
        dates[vid], titles[vid] = d, title

hits = {k: [] for k in N}
files = sorted(f for f in os.listdir(TDIR) if f.endswith(".json"))
for i, f in enumerate(files):
    try:
        d = json.load(open(os.path.join(TDIR, f), encoding="utf-8"))
    except Exception as e:
        print("SKIP", f, e, file=sys.stderr); continue
    vid = d.get("video_id") or f[:-5]
    segs = d.get("segments", [])
    for k, c in C.items():
        last = -999
        for j, s in enumerate(segs):
            t = s.get("text", "")
            strong = any(r.search(t) for r in c["strong"])
            anchored = False
            if not strong and any(r.search(t) for r in c["anchor"]):
                win = " ".join(x.get("text", "") for x in segs[max(0, j-15):j+16]
                               if abs(x.get("start", 0) - s.get("start", 0)) <= 60)
                anchored = any(r.search(win) for r in c["context"])
            if strong or anchored:
                if s["start"] - last < 30:  # collapse runs
                    continue
                last = s["start"]
                ctx = " ".join(x.get("text", "").strip() for x in segs[max(0, j-2):j+3])
                hits[k].append({"vid": vid, "date": dates.get(vid), "t": round(s["start"]),
                                "spk": s.get("speaker"), "kind": "strong" if strong else "anchor",
                                "ctx": ctx[:400]})
    print(f"{i+1}/{len(files)} {f}", file=sys.stderr) if (i + 1) % 25 == 0 else None

json.dump({"n_files": len(files), "undated": sorted({f[:-5] for f in files} - set(dates)),
           "dates": {f[:-5]: dates.get(f[:-5]) for f in files}, "titles": titles, "hits": hits},
          open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("done", {k: len(v) for k, v in hits.items()})
