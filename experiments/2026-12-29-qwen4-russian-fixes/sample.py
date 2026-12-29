#!/usr/bin/env python3
"""How the marks of checked.tsv were drawn: 100 random lines out of the list of errors (errors.tsv), those of the two readings and those of the dictionary alike.
The list was then that of the first eleven runs: the texts at a temperature of 0.1 were proofread later, their marks are not in the draw. Standard library only.

    python3 sample.py        prints the 100 lines with the text around each, and says whether they are the ones of checked.tsv

The verdicts in checked.tsv were then written by an AI assistant (Claude), who read each mark in its sentence."""
import json
import random
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
rows = [x.split("\t") for x in (HERE / "errors.tsv").read_text(encoding="utf-8").split("\n")[1:] if x]
rows = [r for r in rows if not r[0].endswith("-cold")]
text = {}
for stage in ("texts", "texts2"):
    for p in (HERE / "raw" / stage).glob("*.jsonl"):
        with open(p, encoding="utf-8", newline="\n") as f:
            for x in f:
                r = json.loads(x)
                text[p.stem, r["task"], str(r["seed"])] = re.sub(r"\s+", " ", r["response"]["choices"][0]["message"].get("content") or "")
drawn = []
for i in sorted(random.Random(20261229).sample(range(len(rows)), 100)):
    model, task, seed, kind, source, quote, fix = rows[i][:7]
    drawn.append((model, task, seed, kind, quote, fix))
    t = text[model, task, seed]
    a = t.find(quote)
    print("\t".join((model, task, seed, kind, source, quote, fix, t[max(0, a - 60):a + len(quote) + 60] if a >= 0 else "")))
checked = [tuple(x.split("\t")[:6]) for x in (HERE / "checked.tsv").read_text(encoding="utf-8").split("\n")[1:] if x]
print(f"\n{len(set(drawn) & set(checked))} of the {len(checked)} lines of checked.tsv are the ones drawn here, out of {len(rows)} errors")
