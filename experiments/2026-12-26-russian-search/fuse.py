#!/usr/bin/env python3
"""Hybrid search from the saved rank lists: keyword search and a dense model, reciprocal rank fusion with the usual k = 60.

  python fuse.py                 every dense model in out/embed next to BM25 with stemming
"""
import json
import sys

import numpy as np

import bench_embed as B


def rrf(lists, k=60, depth=100):
    out = []
    for rows in zip(*lists):
        s = {}
        for row in rows:
            for rank, j in enumerate(row):
                s[int(j)] = s.get(int(j), 0.0) + 1 / (k + rank + 1)
        best = sorted(s, key=lambda j: (-s[j], j))[:depth]
        out.append(best + [best[-1]] * (depth - len(best)))
    return np.array(out, dtype=np.int32)


if __name__ == "__main__":
    ids, text, qids, qs, rel = B.load()
    top = lambda n: np.load(B.OUT / n / "top100.npz")["top"]
    names = sys.argv[1:] or sorted(p.name for p in B.OUT.iterdir() if (p / "top100.npz").is_file() and not p.name.startswith(("bm25", "hybrid", "rerank")))
    base = top("bm25-stem")
    print("bm25-stem", B.score(base, ids, qids, rel))
    res = {}
    for n in names:
        alone, both = B.score(top(n), ids, qids, rel), B.score(rrf([base, top(n)]), ids, qids, rel)
        res[n] = {"alone": alone, "with BM25": both}
        print(f"{n:28} alone {alone['hit@1']:.3f} {alone['recall@10']:.3f} {alone['recall@50']:.3f} {alone['ndcg@10']:.3f} | with BM25 {both['hit@1']:.3f} {both['recall@10']:.3f} {both['recall@50']:.3f} {both['ndcg@10']:.3f}")
    (B.H / "out/hybrid.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
