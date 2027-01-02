#!/usr/bin/env python3
"""Agreement of neighbouring words in the long texts, without a neural network: an adjective with the noun after it, a preposition with the case
of the noun after it (all parses of pymorphy3).
    python3 agreement.py [raw] > candidates.tsv          needs pymorphy3
Prints only the places where no parse of the pair fits. The program does not know what a word governs («полный воды» is right), so each place was
then decided by reading: agreement.tsv, "yes" in the column "error" means a real mistake. The list is a control of the proofreader, see join.py."""
import json
import re
import sys
from pathlib import Path

import pymorphy3

HERE = Path(__file__).resolve().parent
RAW = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE / "raw"
M = pymorphy3.MorphAnalyzer()
CASES = {"в": "loct accs loc2", "во": "loct accs loc2", "на": "loct accs loc2", "с": "gent ablt accs gen2", "со": "gent ablt accs gen2", "к": "datv", "ко": "datv", "у": "gent", "от": "gent gen2", "до": "gent gen2",
         "из": "gent gen2", "без": "gent gen2", "для": "gent", "около": "gent", "после": "gent", "возле": "gent", "вокруг": "gent", "ради": "gent", "среди": "gent", "против": "gent", "о": "loct accs", "об": "loct accs", "обо": "loct accs",
         "над": "ablt", "перед": "ablt", "между": "ablt gent", "под": "ablt accs", "за": "ablt accs", "по": "datv accs loct", "через": "accs", "про": "accs", "сквозь": "accs", "при": "loct", "благодаря": "datv", "вопреки": "datv"}
FREE = {"полный", "достойный", "равный", "свойственный", "присущий", "благодарный", "известный", "похожий", "нужный", "готовый", "доступный", "подобный", "верный", "чуждый", "сам", "весь", "один", "который", "этот", "тот", "такой",
        "каждый", "другой", "первый", "второй", "третий", "его", "её", "их", "два", "оба", "сей", "самый", "остальной", "данный"}        # words that may stand before a noun without agreeing with it
WORD = re.compile(r"(?<![^\W\d_])[А-Яа-яЁё]+(?:-[А-Яа-яЁё]+)*(?![^\W\d_])")


def forms(w, *pos):
    return [p for p in M.parse(w) if p.tag.POS in pos and p.is_known]


def fits(adjectives, nouns):
    """Do the adjective and the noun agree in at least one of their parses?"""
    for x in adjectives:
        for y in nouns:
            if x.tag.number != y.tag.number:
                continue
            case = x.tag.case == y.tag.case or (x.tag.case, y.tag.case) in (("loct", "loc2"), ("gent", "gen2"))
            if case and (x.tag.number == "plur" or x.tag.gender == y.tag.gender or y.tag.gender is None or "ms-f" in y.tag or "GNdr" in x.tag):
                return True
    return False


print("model\ttask\tseed\tpair\twhat\taround")
for p in sorted((RAW / "texts").glob("*.jsonl")) + sorted((RAW / "texts2").glob("*.jsonl")):
    with open(p, encoding="utf-8", newline="\n") as f:
        rows = [json.loads(x) for x in f]
    for r in rows:
        text = ((r.get("response") or {}).get("choices") or [{}])[0].get("message", {}).get("content") or ""
        text = re.sub("[\u00ad\u0301\u200b]", "", text)               # soft hyphens and stress marks inside the words
        ws = list(WORD.finditer(text))
        for i, a in enumerate(ws[:-1]):
            b = ws[i + 1]
            if text[a.end():b.start()] != " " or text[b.end():b.end() + 1] in "-\u2010\u2011":              # «жидкая хладагент-система»
                continue
            x, y, what = a[0].lower(), b[0].lower(), None
            noun = forms(y, "NOUN")
            if x in CASES:
                every = M.parse(y)
                if noun and all(q.tag.POS == "NOUN" and q.is_known for q in every) and not any(q.tag.case in CASES[x].split() for q in noun) and "Fixd" not in noun[0].tag:
                    what = "preposition"
            else:
                adj = forms(x, "ADJF")
                if adj and noun and all(q.tag.POS in ("ADJF", None) for q in M.parse(x)) and all(q.tag.POS == "NOUN" for q in M.parse(y)) and adj[0].normal_form not in FREE and not fits(adj, noun):
                    before = [w[0].lower() for w in ws[max(0, i - 2):i]]
                    few = any(w in ("два", "две", "три", "четыре", "оба", "обе") for w in before) and any(q.tag.case == "gent" and q.tag.number == "plur" for q in adj)       # «два важных процесса»
                    two = before[-1:] in (["и"], ["или"]) and bool(forms(before[0], "ADJF")) and noun[0].tag.number == "plur"        # «передний и задний переключатели»
                    what = None if few or two else "adjective"
            if what:
                around = text[max(0, a.start() - 50):b.end() + 40].replace("\n", " / ").replace("\t", " ")
                print("\t".join((p.stem, r["task"], str(r["seed"]), f"{a[0]} {b[0]}", what, f"…{around}…")))
