#!/usr/bin/env python3
"""Counts the published table again from the saved places of the right passage. No packages needed: python3 count.py [language code]

python3 count.py prefixes      the prefix test of multilingual-e5, needs numpy
python3 count.py page hy       the tables of the page about Armenian (also ka, kk, uz)
"""
import json
import sys
from pathlib import Path

if sys.argv[1:] == ["prefixes"]:
    import numpy as np
    for p in sorted((Path(__file__).resolve().parent / "results/prefixes").glob("*.npz"), key=lambda p: ("small", "base", "large").index(p.stem.split("-")[-1])):
        z = np.load(p)
        hit = {w: (z[w] == 1).mean(1) for w in z.files if w != "codes"}
        print(p.stem)
        for w, h in hit.items():
            gap = 100 * (h - hit["card"])
            print(f"  {w:18} mean of 122 languages {100 * h.mean():5.1f} %   ahead of the card by 3 points or more in {int((gap >= 3 - 1e-9).sum()):3}, behind in {int((gap <= -3 + 1e-9).sum()):3}")
    sys.exit()
if sys.argv[1:2] == ["page"]:
    lang, H = sys.argv[2], Path(__file__).resolve().parent / "results"
    load = lambda d: {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted((H / d).glob("*.json"))}
    first = lambda v: 100 * v["rank"].split().count("1") / len(v["rank"].split())  # counted from the place of the right passage for every question
    print("the question as people type it, right passage first, %")
    for n, d in load("typed").items():
        if "model" in d and lang in d:
            print(f"  {n:36}", "; ".join(f"{k}: {first(v):.1f}" for k, v in d[lang].items()))
    print("questions in one language, passages in another, right passage first, %")
    for n, d in load("cross").items():
        t = {k: v for k, v in d["questions → passages"].items() if lang in k.split(" → ")}
        if t:
            print(f"  {n:36}", "; ".join(f"{k}: {first(v):.1f}" for k, v in t.items()))
    if lang == "hy":
        print("ArmBench, 184 questions by people, right passage first, %")
        for n, d in load("armbench").items():
            print(f"  {n:36}", "; ".join(f"{k}: {100 * sum(d[k]['first_is_right']) / len(d[k]['first_is_right']):.1f}" for k in ("armenian letters", "latin letters")))
        rule = json.loads((H / "arm_rule.json").read_text(encoding="utf-8"))
        print("the same questions in Latin letters after the rule of typed.py")
        for n, d in rule.items():
            if isinstance(d, dict):
                print(f"  {n:36}", f"{100 * d['latin letters, then the rule']['hit@1']:.1f}")
    sys.exit()
R = {p.stem: json.loads(p.read_text(encoding="utf-8"))["languages"] for p in sorted((Path(__file__).resolve().parent / "results/languages").glob("*.json"))}
FIVE = [n for n in R if len(R[n]) > 100]
codes = sys.argv[1:] or sorted(R[FIVE[0]])
print(f"{'language':10}" + "".join(f"{n[:26]:>28}" for n in FIVE))
for c in codes:
    print(f"{c:10}" + "".join(f"{100 * sum(r == 1 for r in R[n][c]['rank']) / len(R[n][c]['rank']):28.1f}" for n in FIVE))
print("\nshare of 900 questions where the right passage came first, %")
