#!/usr/bin/env python3
"""Every Russian word of the answers against the pymorphy3 dictionary: prints the ones it does not know, each with its context, and the
words in Latin letters or CJK characters. No word is skipped, so two names from the tasks themselves are on the list: the cat «Барсик»
and the metro station «Барекамутюн». Words in Latin letters that stand in tasks.json are left out. Needs pymorphy3.

    python3 words.py [raw] > words.txt

The script only lists candidates; which of them are real words is decided by reading, see reading-notes.md."""
import json
import re
import sys
from pathlib import Path

import pymorphy3

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
from translate_keys import translate

RAW = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE / "raw"
CYR = re.compile(r"[А-Яа-яЁё]+")
ALIEN = re.compile(r"[A-Za-z][A-Za-z'’]+|[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]+")
morph = pymorphy3.MorphAnalyzer()
latin = {w.lower() for w in re.findall(r"[A-Za-z]+", (HERE / "tasks.json").read_text(encoding="utf-8"))}


def lines(p):
    with open(p, encoding="utf-8", newline="\n") as f:
        return [translate(json.loads(x)) for x in f]


def report(name, answers):
    total, found, alien = 0, [], []
    for label, text in answers:
        for m in CYR.finditer(text):
            total += 1
            if not morph.word_is_known(m[0].lower()):
                found.append((m[0].lower(), label, text[max(0, m.start() - 40):m.end() + 40].replace("\n", " / ")))
        words = [m[0] for m in ALIEN.finditer(text) if m[0].lower() not in latin]
        if words and "{" not in text:
            alien.append((label, words))
    print(f"\n{name}: {len(answers)} answers, {total:,} Russian words, {len(found)} not in the dictionary")
    for w, label, around in found:
        print(f"  {w:14} {label:22} ...{around}...")
    for label, words in alien:
        print(f"  other letters  {label:22} {' '.join(words[:14])}")


print("pymorphy3", pymorphy3.__version__)
for p in sorted((RAW / "tasks").glob("*.jsonl")):
    out = []
    for r in lines(p):
        m = ((r.get("response") or {}).get("choices") or [{}])[0].get("message") or {}
        out.append((f"{r['task']}, seed {r['seed']}", " ".join([m.get("content") or ""] + [(c.get("function") or {}).get("arguments") or "" for c in m.get("tool_calls") or []])))
    report(p.stem, out)
if (RAW / "interview.jsonl").exists():
    report("interview", [(f"seed {r['seed']}", r["answer"]) for r in lines(RAW / "interview.jsonl")])
