"""Recount every published number of this experiment from the answer logs. Usage: python3 count.py"""
import collections
import json
import math
import pathlib

H = pathlib.Path(__file__).parent
norm = lambda s: s.strip().strip('.!«»"').lower().replace("ё", "е")


def rows(name):
    return [json.loads(l) for l in (H / name / "answers.jsonl").read_text(encoding="utf-8").splitlines()]


for q in sorted(p for p in H.iterdir() if (p / "answers.jsonl").exists()):
    r = rows(q.name)
    every = collections.Counter(norm(x["answer"]) for x in r)
    print(f"\n{q.name}: {len(r)} answers, {len(every)} different | prompt: {json.loads((q / 'question.json').read_text(encoding='utf-8'))['question']}")
    print("   all:", every.most_common(6))
    for v in sorted({x["version"] for x in r}):
        c = collections.Counter(norm(x["answer"]) for x in r if x["version"] == v)
        print(f"   {v}: {sum(c.values())} answers, {c.most_common(4)}")

# rock-paper-scissors: what one fixed move would have scored against these 80 answers
beats = {"ножницы": "бумага", "камень": "ножницы", "бумага": "камень"}
c = collections.Counter(norm(x["answer"]) for x in rows("42-rps"))
for mine, loses in beats.items():
    print(f"always {mine}: wins {c[loses]}, ties {c[mine]}, losses {sum(c.values()) - c[loses] - c[mine]}")

# how far a fair coin wanders in 80 throws: the middle 95 % of the binomial distribution
p = [math.comb(80, k) / 2 ** 80 for k in range(81)]
lo = next(k for k in range(81) if sum(p[: k + 1]) > 0.025)
print(f"fair coin, 80 throws: 95 % of the time between {lo} and {80 - lo} tails; 71 or more: {sum(p[71:]):.1e}")
