#!/usr/bin/env python3
"""How much weight keyword search deserves next to a dense model, from the saved rank lists of bench_embed.py.

  python fuse_weights.py      weights 0 to 1 for BM25, the dense list always has weight 1; output out/hybrid_weights.json
"""
import json

import numpy as np

import bench_embed as B

WEIGHTS = (0, 0.05, 0.1, 0.2, 0.3, 0.5, 1.0)


def fuse(a, b, wa, k=60):
    out = []
    for ra, rb in zip(a.tolist(), b.tolist()):
        s = {}
        for row, w in ((ra, wa), (rb, 1.0)):
            for r, j in enumerate(row):
                s[j] = s.get(j, 0.0) + w / (k + r + 1)
        best = sorted(s, key=lambda j: (-s[j], j))[:100]
        out.append(best)
    return np.array(out, dtype=np.int32)


if __name__ == "__main__":
    ids, text, qids, qs, rel = B.load()
    top = lambda n: np.load(B.OUT / n / "top100.npz")["top"]
    bm = top("bm25-stem")
    good = [np.array([ids[j] in rel[q] for j in row]) for row, q in zip(bm, qids)]
    res = {}
    for p in sorted(B.OUT.iterdir()):
        if not (p / "top100.npz").is_file() or p.name.startswith("bm25"):
            continue
        t = top(p.name)
        g = [np.array([ids[j] in rel[q] for j in row]) for row, q in zip(t, qids)]
        only = lambda a, b: round(float(np.mean([x[0] and not y[:10].any() for x, y in zip(a, b)])), 4)
        res[p.name] = {"bm25 weight": {str(w): B.score(fuse(bm, t, w), ids, qids, rel) for w in WEIGHTS},
                       "bm25 first, model not in ten": only(good, g), "model first, bm25 not in ten": only(g, good),
                       "somebody has it in 50": round(float(np.mean([x[:50].any() or y[:50].any() for x, y in zip(good, g)])), 4), "model has it in 50": round(float(np.mean([y[:50].any() for y in g])), 4)}
        r = res[p.name]
        print(f"{p.name:30}", {w: v["ndcg@10"] for w, v in r["bm25 weight"].items()}, {k: v for k, v in r.items() if k != "bm25 weight"}, flush=True)
    (B.H / "out/hybrid_weights.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
