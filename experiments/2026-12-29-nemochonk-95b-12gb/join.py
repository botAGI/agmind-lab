#!/usr/bin/env python3
"""Makes errors.tsv, the list of language errors in the long texts. Standard library only.

    python3 join.py [folder] [--sample N [--of name,name]] [--missed]       without a folder: raw/; the lists it needs and errors.tsv lie next to raw/, for any other folder inside it

The list has two sources, and one piece of text counts once, whichever of them found it:
1. readings.jsonl: a proofreader (ChatGPT, GPT-6.2) read every text twice without knowing the model, up to five texts at a time, each time with
   other neighbours. An error counts if both readings quote the same piece of the text. A quote that stands in the text more than once is taken
   at the first place where it is made of whole words, not where it is a part of a longer one. The kind of an error is the one that the first
   reading named; if that is none of the four kinds the proofreader was given, it is the one of the second.
2. words-found.tsv with words.tsv: words that do not exist, found with a dictionary. The ones that the proofreader did not mark twice are added.

Three controls show how much the proofreader misses: the words of the dictionary check; the pairs of agreement.tsv, where an adjective or
a preposition does not fit the noun next to it; the places with letters of another alphabet inside a Russian word or with Chinese, Japanese or
Korean letters. The last two are only a control, they are not added to the list; --missed prints the third kind that was not marked twice.
--sample N prints N random marks of both readings with the text around them, for checking by eye; --of draws them only from the models whose
names begin like this. With --sample or --missed errors.tsv is left as it is."""
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
OF = tuple(sys.argv[sys.argv.index("--of") + 1].split(",")) if "--of" in sys.argv else ("",)
args = [a for i, a in enumerate(sys.argv[1:]) if not a.startswith("--") and not a.isdigit() and sys.argv[i] != "--of"]
RAW = Path(args[0]).resolve() if args else HERE / "raw"
LISTS = RAW.parent if RAW.name == "raw" else RAW                        # readings.jsonl, words-found.tsv, agreement.tsv, errors.tsv; the verdicts on the words (words.tsv) are common
KIND = {"слово": "word", "форма": "form", "значение": "meaning", "чужое": "foreign"}


def lines(p):
    with open(p, encoding="utf-8", newline="\n") as f:
        return [json.loads(x) for x in f if x.strip()]


def tsv(p):
    rows = p.read_text(encoding="utf-8").split("\n")
    head = rows[0].split("\t")
    return [dict(zip(head, x.split("\t"))) for x in rows[1:] if x]


def whole(text, a, b):
    """Does text[a:b] begin and end where a word of the text does?"""
    letter = lambda c: bool(re.fullmatch(r"[^\W\d_]|[\u00ad\u0301\u200b]", c))
    return not (a and letter(text[a - 1]) and letter(text[a]) or b < len(text) and letter(text[b - 1]) and letter(text[b]))


TEXT = {}
for stage in ("texts", "texts2"):
    for p in sorted((RAW / stage).glob("*.jsonl")):
        for r in lines(p):
            TEXT[p.stem, r["task"], int(r["seed"])] = ((r.get("response") or {}).get("choices") or [{}])[0].get("message", {}).get("content") or ""
marks, read, lost = defaultdict(lambda: defaultdict(list)), defaultdict(set), 0
for r in lines(LISTS / "readings.jsonl"):
    key = r["model"], r["task"], int(r["seed"])
    if r["reading"] in read[key]:                                      # a pack that was read again after a failure counts once
        continue
    read[key].add(r["reading"])
    for m in r["marks"]:
        found = [x.span() for x in re.finditer(r"\s+".join(map(re.escape, m["quote"].split())), TEXT[key])] if m["quote"].split() else []
        if not found:
            lost += 1
            continue
        a, b = next((x for x in found if whole(TEXT[key], *x)), found[0])
        marks[key][r["reading"]].append({**m, "a": a, "b": b})
total, single, out = sum(len(m) for k in marks.values() for m in k.values()), 0, defaultdict(list)
for key in TEXT:
    free = list(marks[key]["B"])
    for m in marks[key]["A"]:
        o = next((x for x in free if x["a"] < m["b"] and m["a"] < x["b"]), None)
        if o:
            free.remove(o)
            out[key].append((KIND.get(m["kind"]) or KIND.get(o["kind"], m["kind"]), "both readings", m["a"], m["b"], m["quote"], m["fix"]))
        else:
            single += 1
    single += len(free)
pairs = sum(map(len, out.values()))


def readings_that_saw(key, places):
    """In how many of the two readings a mark covers one of these places of the text."""
    return sum(any(x["a"] < b and a < x["b"] for x in marks[key][k] for a, b in places) for k in "AB")


def places(key, words):
    """Where these words stand in the text; soft hyphens and stress marks inside them do not matter."""
    x = r"\s+".join("[\u00ad\u0301\u200b]*".join(map(re.escape, w)) for w in words.split())
    return [m.span() for m in re.finditer(rf"(?<![^\W\d_]){x}(?![^\W\d_])", TEXT[key], re.I)]


OURS, OTHER, CJK = "[А-Яа-яЁё]", r"[A-Za-z\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]", r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]"
MIXED = rf"(?:{OURS}+{OTHER}|{OTHER}+{OURS}|{OURS}*{CJK})(?:{OURS}|{OTHER})*"         # one word in two alphabets, or Chinese, Japanese and Korean letters
MIXED = re.compile(rf"{MIXED}(?:[^\w]+{MIXED})*")                       # neighbours are one place
saw = {"dictionary": Counter(), "agreement": Counter(), "alphabets": Counter()}
for key in TEXT:
    if len(read[key]) == 2:
        for m in MIXED.finditer(TEXT[key]):
            n = readings_that_saw(key, [m.span()])
            saw["alphabets"][n] += 1
            if n < 2 and "--missed" in sys.argv:
                print("\t".join([*map(str, key), str(n), m.group()[:60]]))
real, done = {r["word"]: r for r in tsv(HERE / "words.tsv")}, set()
for r in tsv(LISTS / "words-found.tsv"):
    if r["stage"] not in ("texts", "texts2"):                          # the other stages are not proofread
        continue
    key = r["model"], r["task"], int(r["seed"])
    if real.get(r["word"], {}).get("real") == "no" and len(read[key]) == 2 and (key, r["word"]) not in done:
        done.add((key, r["word"]))                                     # the same word again in one text counts once
        found = places(key, r["word"])
        saw["dictionary"][readings_that_saw(key, found)] += 1
        if not any(e[2] < b and a < e[3] for e in out[key] for a, b in found):
            out[key].append(("word", "dictionary", *found[0], TEXT[key][slice(*found[0])], real[r["word"]]["note"]))
for r in tsv(LISTS / "agreement.tsv"):
    key = r["model"], r["task"], int(r["seed"])
    if r["error"] == "yes" and len(read[key]) == 2:
        saw["agreement"][readings_that_saw(key, places(key, r["pair"]))] += 1
rows = [(*key, *e) for key in sorted(out) for e in sorted(out[key], key=lambda e: e[2])]
if "--sample" not in sys.argv and "--missed" not in sys.argv:
    with open(LISTS / "errors.tsv", "w", encoding="utf-8") as f:
        f.write("model\ttask\tseed\tkind\tfound by\tquote\tshould be\n")
        for m, t, s, kind, source, a, b, quote, fix in rows:
            f.write("\t".join([m, t, str(s), kind, source, *(re.sub(r"\s+", " ", z) for z in (quote, fix))]) + "\n")
print(f"{len(TEXT)} texts, {sum(len(read[k]) == 2 for k in TEXT)} of them read twice")
print(f"{total + lost} marks: {2 * pairs} are {pairs} pairs about one place, {single} stand in one reading only, {lost} quote something that is not in the text word for word")
print(f"{len(rows)} errors: {pairs} marked in both readings and {len(rows) - pairs} words that do not exist, added from the dictionary check")
for name, what in (("dictionary", "words that do not exist, found with the dictionary"), ("agreement", "wrong pairs, found by agreement.py"), ("alphabets", "places with two alphabets in one word or with Chinese, Japanese or Korean letters")):
    c = saw[name]
    print(f"control, {what}: {sum(c.values())}; marked in both readings {c[2]}, in one {c[1]}, in none {c[0]}")
if "--sample" in sys.argv:
    n = int(sys.argv[sys.argv.index("--sample") + 1])
    for m, t, s, kind, source, a, b, quote, fix in random.Random(7).sample([r for r in rows if r[4] == "both readings" and r[0].startswith(OF)], n):
        text = TEXT[m, t, s]
        print("\t".join([m, t, str(s), kind, quote, fix, text[max(0, a - 60):b + 60]]).replace("\n", " / "))
