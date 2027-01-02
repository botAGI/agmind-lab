#!/usr/bin/env python3
"""Is the difference in Russian between NemoChonk and another model larger than chance? Standard library only.

    python3 against.py <folder of the comparison> <folder of the fixes for Qwen4>

The same 30 texts, three to each of ten tasks, were asked of every model. For two runs we take the texts that both have and count the errors per 1,000 Russian words of each.
Then the same texts are drawn again at random 4,000 times: 95 of 100 differences lie in the printed range. Texts on one task resemble each other, so a second range draws whole
tasks, each with all of its texts. If a range contains 0, the difference can be chance. The errors are those of errors.tsv in each folder: a place marked in both readings, plus
the words that a dictionary and a check found. The runs were read at different times, control.txt says how much stricter each reading was."""
import csv
import json
import random
import re
import sys
from pathlib import Path

HERE, MODELS, FIXES = Path(__file__).resolve().parent, *(Path(x).resolve() for x in sys.argv[1:3])
WORD = re.compile("[А-Яа-яЁё]+")                                               # as count.py does it
LIMIT = 16000                                                              # an answer that ran into it is not a text


def run(folder, stages, model, errors):
    """(task, seed) -> [Russian words, errors] of the texts that came."""
    parts = {}
    for stage in stages:
        with open(folder / stage / f"{model}.jsonl", encoding="utf-8", newline="\n") as f:
            for r in map(json.loads, f):
                choice = r["response"]["choices"][0]
                text = choice["message"].get("content") or ""
                if choice["finish_reason"] != "length" and text.strip():
                    parts[r["task"], str(r["seed"])] = [len(WORD.findall(text)), 0]
    with open(errors, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            if r["model"] == model and (r["task"], r["seed"]) in parts:
                parts[r["task"], r["seed"]][1] += 1
    return parts


def rate(d, keys):
    return 1000 * sum(d[k][1] for k in keys) / sum(d[k][0] for k in keys)


def between(a, b, whole, times=4000):
    rnd, groups = random.Random(1), {}
    for k in sorted(set(a) & set(b)):
        groups.setdefault(k[0] if whole else k, []).append(k)
    groups = list(groups.values())
    drawn = sorted(rate(b, k) - rate(a, k) for k in ([k for g in rnd.choices(groups, k=len(groups)) for k in g] for _ in range(times)))
    return drawn[times // 40], drawn[-times // 40 - 1]


OURS = {"1.0": ("raw/texts", "raw/texts2", "errors.tsv"), "0.5": ("half/texts", "half/texts2", "half/errors.tsv"), "0.1": ("cold/texts", "cold/texts2", "cold/errors.tsv")}
own = {t: run(HERE, x[:2], "nemochonk", HERE / x[2]) for t, x in OURS.items()}
table = [(MODELS, "gemma-4-12b", "raw", "Gemma 4 12B, Q4_K_M", ("1.0", "0.5", "0.1")), (MODELS, "gemma-4-12b-cold", "extra", "Gemma 4 12B, Q4_K_M, temperature 0.1", ("0.1",)),
         (FIXES, "qwen4-35b-a3b-4bit", "raw", "Qwen4-35B-A3B, UD-Q4_K_XL, no fix", ("1.0",)), (FIXES, "qwen4-35b-a3b-4bit-rufix", "raw", "Qwen4-35B-A3B, UD-Q4_K_XL, Russian-Fix", ("1.0",)),
         (FIXES, "qwen4-35b-a3b-4bit-head", "raw", "Qwen4-35B-A3B, UD-Q4_K_XL, langleak-fix + its head", ("1.0",)),
         (FIXES, "qwen4-35b-a3b-4bit-head-cold", "raw", "Qwen4-35B-A3B, UD-Q4_K_XL, langleak-fix + its head, temperature 0.1", ("0.5", "0.1"))]
print("| NemoChonk at temperature | the other run | texts that both have | NemoChonk, errors per 1,000 words | the other, errors per 1,000 words | 95 of 100 differences, texts drawn | 95 of 100 differences, whole tasks drawn | larger than chance |")
print("|---|---|---|---|---|---|---|---|")
for folder, model, stage, name, temperatures in table:
    other = run(folder, (f"{stage}/texts", f"{stage}/texts2"), model, folder / ("errors.tsv" if stage == "raw" else f"{stage}/errors.tsv"))
    for t in temperatures:
        both = sorted(set(own[t]) & set(other))
        ranges = [between(own[t], other, whole) for whole in (False, True)]
        print(f"| {t} | {name} | {len(both)} | {rate(own[t], both):.1f} | {rate(other, both):.1f} | " + " | ".join(f"{a:+.1f} to {b:+.1f}" for a, b in ranges) + f" | {'yes' if all(a * b > 0 for a, b in ranges) else 'no'} |")
