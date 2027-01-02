#!/usr/bin/env python3
"""Every Russian word of the answers against the pymorphy3 dictionary. Writes the ones it does not know, each with its surroundings.
    python3 words.py [raw] > words-found.tsv           needs pymorphy3
Words of the prompts themselves (tasks.json, texts.json, caps.json) are left out. A dictionary does not know every real word, so each one on
the list was then decided by reading: words.tsv, "yes" means a real word, a name, slang or a sound, "no" means there is no such word.
Soft hyphens and stress marks inside a word do not matter. A word with foreign letters in it («contamинации») is a foreign insertion, not a word of this list."""
import json
import re
import sys
from pathlib import Path

import pymorphy3

HERE = Path(__file__).resolve().parent
RAW = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE / "raw"
CYR = re.compile(r"(?<![^\W\d_])[А-Яа-яЁё]+(?![^\W\d_])")               # a run of Cyrillic letters with no other letter glued to it
SOFT = re.compile("[\u00ad\u0301\u200b]")
own = {w.lower() for n in ("tasks.json", "texts.json", "caps.json") if (HERE / n).exists() for w in CYR.findall((HERE / n).read_text(encoding="utf-8"))}
known = pymorphy3.MorphAnalyzer().word_is_known
print("model\tstage\ttask\tseed\tword\taround")
for stage in ("tasks", "think", "texts", "texts2", "caps"):
    for p in sorted((RAW / stage).glob("*.jsonl")):
        with open(p, encoding="utf-8", newline="\n") as f:
            for r in map(json.loads, f):
                if r.get("kind") == "tokens" or r.get("task") == "t08_translate":                        # the last line of caps is a count, one task asks for English
                    continue
                text = r["answer"] if stage == "caps" else (((r.get("response") or {}).get("choices") or [{}])[0].get("message") or {}).get("content") or ""
                if stage == "caps" and r["kind"].startswith("copy"):
                    continue
                text = SOFT.sub("", text)
                for m in CYR.finditer(text):
                    w = m[0].lower()
                    if w not in own and not known(w):
                        around = text[max(0, m.start() - 40):m.end() + 40].replace("\n", " / ").replace("\t", " ")
                        print("\t".join((p.stem, stage, r["given"] if stage == "caps" else r["task"], r["kind"] if stage == "caps" else str(r["seed"]), w, around)))
