"""Analyse coder runs against gold. python analyse.py  -> prints tables, writes disagreements_opus.jsonl"""
import json, sys, os
from collections import Counter, defaultdict
NC = ["states", "rebuts", "mocks", "mentions_only", "not"]
def load(p):
    return {(r["id"]): r for r in map(json.loads, open(p, encoding="utf-8"))} if os.path.exists(p) else {}
gold = load("gold.jsonl")
runs = {"opus": load("coded_opus.jsonl"), "sonnet": load("coded_sonnet.jsonl"), "opus2": load("coded_opus2.jsonl")}
isn = lambda r: not r["target"].startswith("wiki:")
def kappa(pairs):
    n = len(pairs)
    if not n: return float("nan")
    po = sum(a == b for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in ca) / n / n
    return (po - pe) / (1 - pe) if pe < 1 else 1.0
def acc(pairs): return (sum(a == b for a, b in pairs), len(pairs))
def fmt(x): return f"{x[0]}/{x[1]} ({100*x[0]/x[1]:.0f}%)" if x[1] else "n/a"
on = lambda c: "off" if c == "not" else "on"
st = lambda c: "states" if c == "states" else "other"
for name, run in runs.items():
    if not run: print(f"\n== {name}: no file"); continue
    ids = [i for i in gold if i in run]
    unc = [i for i in ids if run[i]["code"] == "uncoded"]
    print(f"\n== {name} vs gold: {len(ids)}/{len(gold)} items returned; uncoded (own outcome, counted as wrong, shown as no column) = {len(unc)}; prompt_version {sorted({run[i].get('prompt_version') for i in ids})}; coder {sorted({run[i].get('coder') for i in ids})}")
    N = [i for i in ids if isn(gold[i])]; P = [i for i in ids if not isn(gold[i])]
    pr = lambda S: [(gold[i]["gold"], run[i]["code"]) for i in S]
    print(" narratives 5-way:", fmt(acc(pr(N))), "kappa %.2f" % kappa(pr(N)))
    print("   easy:", fmt(acc(pr([i for i in N if not gold[i]["hard"]]))), " hard:", fmt(acc(pr([i for i in N if gold[i]["hard"]]))))
    o = [(on(a), on(b)) for a, b in pr(N)]
    print(" on-topic vs not:", fmt(acc(o)), "kappa %.2f" % kappa(o),
          "| gold-not coded on-topic:", sum(a == "off" and b == "on" for a, b in o), "| gold-on coded not:", sum(a == "on" and b == "off" for a, b in o))
    s = [(st(a), st(b)) for a, b in pr(N)]
    print(" states vs rest:", fmt(acc(s)), "kappa %.2f" % kappa(s),
          "| false states:", sum(a == "other" and b == "states" for a, b in s), "| missed states:", sum(a == "states" and b == "other" for a, b in s))
    for t in sorted({gold[i]["target"] for i in N}):
        S = [i for i in N if gold[i]["target"] == t]
        print(f"   {t:18s} 5-way {fmt(acc(pr(S)))} k={kappa(pr(S)):.2f} | on/not {fmt(acc([(on(a), on(b)) for a, b in pr(S)]))} | states {fmt(acc([(st(a), st(b)) for a, b in pr(S)]))}")
    print(" confusion (rows gold, cols model):  " + " ".join(f"{c[:8]:>8s}" for c in NC))
    cm = Counter(pr(N))
    for g in NC: print(f"   {g:14s}" + " ".join(f"{cm[(g, c)]:8d}" for c in NC))
    print(" placebos about/not:", fmt(acc(pr(P))), "kappa %.2f" % kappa(pr(P)), " easy:", fmt(acc(pr([i for i in P if not gold[i]["hard"]]))), " hard:", fmt(acc(pr([i for i in P if gold[i]["hard"]]))))
    cp = Counter(pr(P)); print("   gold about->not:", cp[("about", "not")], " gold not->about:", cp[("not", "about")])
    for t in sorted({gold[i]["target"] for i in P}):
        S = [i for i in P if gold[i]["target"] == t]; a = acc(pr(S))
        if a[0] != a[1]: print(f"   {t}: {fmt(a)}")
def between(a, b, label):
    A, B = runs[a], runs[b]
    if not A or not B: return
    N = [i for i in gold if i in A and i in B and isn(gold[i])]; P = [i for i in gold if i in A and i in B and not isn(gold[i])]
    p = [(A[i]["code"], B[i]["code"]) for i in N]; o = [(on(x), on(y)) for x, y in p]; q = [(A[i]["code"], B[i]["code"]) for i in P]
    print(f"\n== {label}: narratives 5-way agree {fmt(acc(p))} kappa {kappa(p):.2f} | on/not agree {fmt(acc(o))} kappa {kappa(o):.2f} | placebos agree {fmt(acc(q))} kappa {kappa(q):.2f}")
    for t in sorted({gold[i]["target"] for i in N}):
        S = [(A[i]["code"], B[i]["code"]) for i in N if gold[i]["target"] == t]
        print(f"   {t:18s} 5-way k={kappa(S):.2f} on/not k={kappa([(on(x), on(y)) for x, y in S]):.2f}")
    for i in N + P:
        if A[i]["code"] != B[i]["code"]: print(f"   diff {i} {gold[i]['target'][:22]} gold={gold[i]['gold']} {a}={A[i]['code']} {b}={B[i]['code']} :: {gold[i]['text'][:70]}")
between("opus", "opus2", "Opus run 1 vs run 2"); between("opus", "sonnet", "Opus vs Sonnet")
for name in ("opus", "sonnet"):
    run = runs[name]
    if not run: continue
    print(f"\n== {name} disagreements with gold")
    with open(f"disagreements_{name}.jsonl", "w", encoding="utf-8") as f:
        for i in sorted(gold):
            if i in run and run[i]["code"] != gold[i]["gold"]:
                g = gold[i]; d = {"id": i, "target": g["target"], "gold": g["gold"], "model": run[i]["code"], "hard": g["hard"], "note": g["note"], "text": g["text"]}
                f.write(json.dumps(d, ensure_ascii=False) + "\n")
                print(f" {i} [{g['target'][:24]}] gold={g['gold']} model={run[i]['code']} hard={g['hard']} | {g['note']}\n     {g['text'][:260]}")
