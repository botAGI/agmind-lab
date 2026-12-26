#!/usr/bin/env python3
"""What the reranker really changes in qmd: its score is mixed with the place from the first stage (src/store.ts).

  final = w / place + (1 - w) * reranker,   w = 0.75 for places 1 to 3, 0.60 for 4 to 10, 0.40 below

  python qmd_blend.py      needs out/rerank_qmd-*.npz; output out/qmd/blend.json
"""
import json

import numpy as np

import bench_embed as B

DEPTH = 40


def weight(place):
    return 0.75 if place <= 3 else 0.60 if place <= 10 else 0.40


def extra(rows, ids, qids, rel):
    good = [[ids[j] in rel[q] for j in r[:10]] for r, q in zip(rows, qids)]
    return {f"hit@{k}": round(float(np.mean([any(g[:k]) for g in good])), 6) for k in (3, 5)}


if __name__ == "__main__":
    ids, text, qids, qs, rel = B.load()
    top = np.load(B.OUT / "embeddinggemma-300m-q8/top100.npz")["top"][:, :50]
    m = lambda rows: {**B.score(np.array(rows), ids, qids, rel), **extra(rows, ids, qids, rel)}
    res = {"no reranker": m(top.tolist())}
    for f in sorted((B.H / "out").glob("rerank_qmd-*.npz")):
        name = f.stem[len("rerank_qmd-"):]
        z = np.load(f)
        docs, start, s = z["docs"], z["start"], 1 / (1 + np.exp(-z["score"].astype(np.float64)))  # node-llama-cpp gives a number from 0 to 1
        pure, mixed, kept = [], [], 0
        for i, row in enumerate(top.tolist()):
            v = dict(zip(docs[start[i]:start[i + 1]].tolist(), s[start[i]:start[i + 1]].tolist()))
            head = row[:DEPTH]
            pure.append(sorted(head, key=lambda j: -v[j]) + row[DEPTH:])
            place = {j: k + 1 for k, j in enumerate(head)}
            mixed.append(sorted(head, key=lambda j: -(weight(place[j]) / place[j] + (1 - weight(place[j])) * v[j])) + row[DEPTH:])
            kept += mixed[-1][0] == row[0]
        res[name] = {"order of the reranker": m(pure), "mixed as in qmd": m(mixed), "first result unchanged": kept}
        print(name, {k: ({a: round(b, 3) for a, b in v.items()} if isinstance(v, dict) else v) for k, v in res[name].items()}, flush=True)
    print("no reranker", res["no reranker"])
    (B.H / "out/qmd/blend.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
