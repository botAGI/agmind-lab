#!/usr/bin/env python3
"""Counts the published table again from the saved talks. No packages needed: python3 count.py"""
import json
import statistics as st
from pathlib import Path

H = Path(__file__).resolve().parent
for p in sorted((H / "results").glob("*.json")):
    d = json.loads(p.read_text(encoding="utf-8"))
    asleep, awake = d["asleep_watts"], d["awake_watts"]
    a, t = ([x[k]["joules_total"] - awake * x[k]["window_s"] for x in d["talks"]] for k in ("answer", "thanks"))
    print(f"{d['name']}: {len(a)} talks, asleep {asleep} W, awake without a request {awake} W")
    for name, v, k in (("answer", a, "answer"), ("thanks", t, "thanks")):
        tok = [x[k]["tokens"] for x in d["talks"]]
        print(f"  {name:7} {st.mean(v):7.1f} J on average, {min(v):.1f} to {max(v):.1f}; {st.mean(tok):.0f} tokens; {st.mean(v) / st.mean(tok):.2f} J per token")
    print(f"  one answer costs as much as {st.mean(a) / st.mean(t):.1f} replies to a thank you")
    print("  the same window with no request, J:", d["zero_check_joules"])
    runs = d["watts_each_second_after_a_reply_from_the_4th"]
    sec = [3 + next((i for i, w in enumerate(r) if w < (asleep + awake) / 2), len(r)) for r in runs]
    extra = [(awake - asleep) * 3 + sum(w - asleep for w in r) for r in runs]
    print(f"  after a reply the card stays awake for {st.mean(sec):.0f} s (runs: {sec}) and spends {st.mean(extra):.0f} J more than asleep")
old = json.loads((H / "sleeping-baseline/qwen3-4b.json").read_text(encoding="utf-8"))
print(f"with a sleeping card subtracted: {st.mean(x['thanks']['joules_above_idle'] for x in old['talks']):.1f} J for the reply of {old['model_file']}")
first = [(m["seconds"], m["joules_above_idle"], m["what"]) for m in json.loads((H / "first-run/results.json").read_text(encoding="utf-8"))["marks"]]
fit = lambda w, late: (sum((max(0, w * (x - late)) - y) ** 2 for x, y, _ in first) / len(first)) ** 0.5
err, w, late = min((fit(w / 100, late / 200), w / 100, late / 200) for w in range(2600, 3000, 2) for late in range(100, 220))
short = [y for x, y, what in first if what != "answer" and x < 0.76]
print(f"first run: a line with a floor at zero, {w:.1f} W x (seconds - {late:.2f}), error {err:.1f} J; {len(short)} replies shorter than 0.76 s have {min(short):.2f} to {max(short):.2f} J")
print(f"  without the shift: {st.mean(w * x for x, _, k in first if k != 'answer'):.0f} J for a thank you, {st.mean(w * x for x, _, k in first if k == 'answer'):.0f} J for an answer")
