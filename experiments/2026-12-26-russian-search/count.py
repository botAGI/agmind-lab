#!/usr/bin/env python3
"""Counts the published tables again from the saved lists. Needs only numpy: python3 count.py

right.json holds, for each of the 1,692 questions, the numbers of its right paragraphs (order of rows as in the corpus file of
mteb/RuBQRetrieval, the questions in the order of the queries file). top100.npz holds the first hundred paragraphs of a search.
"""
import json
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
RIGHT = [set(x) for x in json.loads((H / "right.json").read_text())]


def score(top):
    first, ten, gain = [], [], []
    for row, good in zip(top, RIGHT):
        hit = [int(j) in good for j in row[:10]]
        first.append(hit[0])
        ten.append(sum(hit) / len(good))
        gain.append(sum(1 / np.log2(i + 2) for i, h in enumerate(hit) if h) / sum(1 / np.log2(i + 2) for i in range(min(10, len(good)))))
    return 100 * np.mean(first), 100 * np.mean(ten), np.mean(gain)


def line(name, top):
    a, b, c = score(top)
    print(f"{name:44} right one first {a:5.1f} %   in the first ten {b:5.1f} %   nDCG@10 {c:.3f}")
    return c


def rrf(a, b, weight=1.0, k=60):
    out = []
    for x, y in zip(a, b):
        s = {}
        for w, row in ((weight, x), (1.0, y)):
            for r, j in enumerate(row):
                s[int(j)] = s.get(int(j), 0.0) + w / (k + r + 1)
        out.append(sorted(s, key=lambda j: (-s[j], j))[:100])
    return out


print("Search alone")
TOP = {p.parent.name: np.load(p)["top"] for p in (H / "results/embed").glob("*/top100.npz")}
for n in sorted(TOP, key=lambda n: -score(TOP[n])[2]):
    line(n, TOP[n])
print("\nTogether with BM25 (stemming), equal votes")
for n in sorted((n for n in TOP if not n.startswith("bm25")), key=lambda n: -score(TOP[n])[2]):
    line(n, rrf(TOP["bm25-stem"], TOP[n]))
print("\nAfter a reranker, first fifty of multilingual-e5-small reordered")
for p in sorted((H / "results/rerank").glob("*/scores.npz")):
    z = np.load(p)
    docs, start, value = z["docs"], z["start"], z["score"]
    rows = []
    for i in range(len(RIGHT)):
        v = dict(zip(docs[start[i]:start[i + 1]].tolist(), value[start[i]:start[i + 1]].tolist()))
        rows.append(sorted(TOP["multilingual-e5-small"][i][:50].tolist(), key=lambda j: -v[j]))
    line(p.parent.name, rows)
print("\nThe vector half of qmd: its first forty after a reranker, mixed with the place as qmd does it, and with one weight of 0.5 for every place")
steps = lambda place: 0.75 if place <= 3 else 0.60 if place <= 10 else 0.40
first = TOP["embeddinggemma-300m-q8"]
for p in sorted((H / "results/second-stage").glob("rerank_qmd-*.npz")):
    z = np.load(p)
    docs, start, value = z["docs"], z["start"], 1 / (1 + np.exp(-z["score"].astype(np.float64)))
    for name, weight in (("own order", lambda place: 0.0), ("as in qmd", steps), ("one weight", lambda place: 0.5)):
        rows, third = [], 0
        for i in range(len(RIGHT)):
            v = dict(zip(docs[start[i]:start[i + 1]].tolist(), value[start[i]:start[i + 1]].tolist()))
            head = first[i][:40].tolist()
            place = {j: k + 1 for k, j in enumerate(head)}
            rows.append(sorted(head, key=lambda j: -(weight(place[j]) / place[j] + (1 - weight(place[j])) * v[j])))
            third += any(j in RIGHT[i] for j in rows[-1][:3])
        line(f"{p.stem[len('rerank_qmd-'):]}, {name}", rows)
        print(f"{'':44} in the first three {100 * third / len(RIGHT):.1f} %")
