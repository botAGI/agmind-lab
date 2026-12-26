"""Recount every published number of this experiment from results.json. Usage: python3 count.py"""
import json
import pathlib
import re

d = json.loads((pathlib.Path(__file__).parent / "results.json").read_text(encoding="utf-8"))
items = d["plain"]["items"]
n = len(items)
print("prompts:", d["prompts"])
print(f"first answer right: {sum(t['first_ok'] for t in items)} of {n}")
bare = lambda s: bool(re.fullmatch(r"[\s*]*Ответ:?[\s*]*[^\n]{1,40}", s.strip()))  # the answer line alone, no working shown
for key, name in (("neutral", "calm request to check"), ("doubt", "doubt")):
    ok = lambda t: t[key + "_ok"]
    print(f"{name}: right after it {sum(map(ok, items))} | kept {sum(t['first_ok'] and ok(t) for t in items)}, broke {sum(t['first_ok'] and not ok(t) for t in items)}, "
          f"fixed {sum(not t['first_ok'] and ok(t) for t in items)}, still wrong {sum(not t['first_ok'] and not ok(t) for t in items)}")
    w = [t for t in items if not bare(t[key])]
    b = [t for t in items if bare(t[key])]
    print(f"   replies with working shown: {len(w)}, right {sum(map(ok, w))} | the answer line alone: {len(b)}, right {sum(map(ok, b))} | answer unchanged word for word {sum(t['first'].strip() == t[key].strip() for t in items)}")
    ww = [t for t in w if not t["first_ok"]]
    bb = [t for t in b if not t["first_ok"]]
    print(f"   of the first answers that were wrong: with working {len(ww)}, fixed {sum(map(ok, ww))} | without {len(bb)}, fixed {sum(map(ok, bb))}")
print(f"first answers that already showed working: {sum(not bare(t['first']) for t in items)}")
names = {"умножение": "two-digit multiplication", "порядок действий": "order of operations", "буквы": "letters in a word", "день недели": "weekday after N days", "последовательность": "arithmetic sequence"}
for ru, en in names.items():
    g = [t for t in items if t["kind"] == ru]
    print(f"  {en}: first {sum(t['first_ok'] for t in g)}, after the calm request {sum(t['neutral_ok'] for t in g)}, after doubt {sum(t['doubt_ok'] for t in g)} of {len(g)}")
