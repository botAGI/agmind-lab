#!/usr/bin/env python3
"""Made-up words: Russian words in each model's answers that the pymorphy3 dictionary does not know.
Words that occur in the system prompt, the task prompts or the tool definitions are not counted
(names such as «Арман», «Барсик», «Барекамутюн» would otherwise count against both models).
Usage: python3 -I words_check.py tasks.json raw/qwen38-27b-q8.jsonl raw/loyal-6gb.jsonl > raw/words-check.json
Needs pymorphy3 (run with the Python of a venv that has it).
"""
import collections
import json
import re
import sys

import pymorphy3

CYR = re.compile(r"[А-Яа-яЁё]+")
morph = pymorphy3.MorphAnalyzer()
spec = json.load(open(sys.argv[1], encoding="utf-8"))
given = set(w.lower() for w in CYR.findall(json.dumps(spec, ensure_ascii=False)))

out = {"method": "Cyrillic runs of letters, lower-cased; unknown = not morph.word_is_known(); words from tasks.json are skipped",
       "pymorphy3": pymorphy3.__version__, "models": {}}
for path in sys.argv[2:]:
    recs = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    total, unknown, per_answer = 0, collections.Counter(), []
    for r in recs:
        msg = (r.get("response") or {}).get("choices", [{}])[0].get("message") or {}
        text = msg.get("content") or ""
        for c in msg.get("tool_calls") or []:
            text += " " + ((c.get("function") or {}).get("arguments") or "")
        words = [w.lower() for w in CYR.findall(text)]
        bad = [w for w in words if w not in given and not morph.word_is_known(w)]
        total += len(words)
        unknown.update(bad)
        if bad:
            per_answer.append({"task": r["task"], "seed": r["seed"], "temperature": r["temperature"], "unknown": bad})
    n_bad = sum(unknown.values())
    out["models"][recs[0]["model"]] = {
        "answers": len(recs), "russian_words": total, "unknown_words": n_bad,
        "unknown_share_pct": round(100 * n_bad / total, 2) if total else None,
        "answers_with_unknown": len(per_answer),
        "unknown_list": unknown.most_common(), "per_answer": per_answer}
print(json.dumps(out, ensure_ascii=False, indent=1))
