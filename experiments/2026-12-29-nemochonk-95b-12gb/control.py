#!/usr/bin/env python3
"""Was the proofreader as strict as when the 21 models of the comparison were read? Standard library only.

    python3 control.py <folder of the comparison> [control-readings.jsonl]

These texts were read later than those of the comparison. So 30 texts of the comparison, drawn at random, went into the same packs and were read
twice once more (control-readings.jsonl). Here the errors found in them then and now are counted by the same rule: a place marked in both readings."""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE, SISTER = Path(__file__).resolve().parent, Path(sys.argv[1]).resolve()
AGAIN = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else HERE / "control-readings.jsonl"


def lines(p):
    with open(p, encoding="utf-8", newline="\n") as f:
        return [json.loads(x) for x in f if x.strip()]


text = {}
for stage in ("texts", "texts2"):
    for p in sorted((SISTER / "raw" / stage).glob("*.jsonl")):
        for r in lines(p):
            text[p.stem, r["task"], int(r["seed"])] = ((r.get("response") or {}).get("choices") or [{}])[0].get("message", {}).get("content") or ""


def whole(text, a, b):
    """Does text[a:b] begin and end where a word of the text does?"""
    letter = lambda c: bool(re.fullmatch(r"[^\W\d_]|[\u00ad\u0301\u200b]", c))
    return not (a and letter(text[a - 1]) and letter(text[a]) or b < len(text) and letter(text[b - 1]) and letter(text[b]))


def places(readings, keys):
    """The places of a text that both readings mark."""
    marks, seen = defaultdict(lambda: defaultdict(list)), set()
    for r in readings:
        key = r["model"], r["task"], int(r["seed"])
        if key not in keys or (key, r["reading"]) in seen:
            continue
        seen.add((key, r["reading"]))
        for m in r["marks"]:
            found = [x.span() for x in re.finditer(r"\s+".join(map(re.escape, m["quote"].split())), text[key])] if m["quote"].split() else []
            if found:                                                  # the first place where the quote is made of whole words, as in join.py
                marks[key][r["reading"]].append(next((x for x in found if whole(text[key], *x)), found[0]))
    out = {}
    for key in keys:
        assert (key, "A") in seen and (key, "B") in seen, key
        free, both = list(marks[key]["B"]), []
        for a, b in marks[key]["A"]:
            o = next((x for x in free if x[0] < b and a < x[1]), None)
            if o:
                free.remove(o)
                both.append((a, b))
        out[key] = both
    return out


again = lines(AGAIN)
keys = {(r["model"], r["task"], int(r["seed"])) for r in again}
old, new = places(lines(SISTER / "readings.jsonl"), keys), places(again, keys)
words = {k: len(re.findall("[А-Яа-яЁё]+", text[k])) for k in keys}
print("model\ttask\tseed\tRussian words\terrors then\terrors now\tthe same place")
same = {k: sum(any(a < d and c < b for c, d in new[k]) for a, b in old[k]) for k in keys}
for k in sorted(keys):
    print("\t".join(map(str, (*k, words[k], len(old[k]), len(new[k]), same[k]))))
a, b, n = sum(map(len, old.values())), sum(map(len, new.values())), sum(words.values())
print(f"\n{len(keys)} texts of {len({k[0] for k in keys})} models, {n:,} Russian words: {a} errors then ({1000 * a / n:.1f} per 1,000 words), {b} now ({1000 * b / n:.1f}), {sum(same.values())} of the first ones marked again")
