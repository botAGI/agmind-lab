#!/usr/bin/env python3
"""A side effect of the weights in qmd: 0.75 for places 1 to 3, 0.60 for 4 to 10, 0.40 below (src/store.ts, main at efce8a2f0e4a).

The deeper the place, the more the reranker weighs, so a result that is worse in BOTH numbers (lower place in the first list and
no better score of the reranker) can end up higher. We count how often that happens in the first three and the first ten.

  python qmd_blend_order.py      needs out/rerank_qmd-*.npz; output out/qmd/blend_order.json
"""
import json

import numpy as np

import bench_embed as B
from qmd_blend import DEPTH, weight

if __name__ == "__main__":
    mix = lambda p, s: weight(p) / p + (1 - weight(p)) * s
    same = {f"both scored {s}": {p: round(mix(p, s), 4) for p in (1, 2, 3, 4, 10, 11, 12, 15, 16, 40)} for s in (1.0, 0.99, 0.9, 0.7, 0.5)}
    for k, v in same.items():
        print(k, v)
    ids, text, qids, qs, rel = B.load()
    top = np.load(B.OUT / "embeddinggemma-300m-q8/top100.npz")["top"][:, :DEPTH]
    out = {"formula at equal scores": same}
    for f in sorted((B.H / "out").glob("rerank_qmd-*.npz")):
        name = f.stem[len("rerank_qmd-"):]
        z = np.load(f)
        docs, start, s = z["docs"], z["start"], 1 / (1 + np.exp(-z["score"].astype(np.float64)))
        n3 = n10 = lost = 0
        high = []
        for i, row in enumerate(top.tolist()):
            v = dict(zip(docs[start[i]:start[i + 1]].tolist(), s[start[i]:start[i + 1]].tolist()))
            place = {j: k + 1 for k, j in enumerate(row)}
            order = sorted(row, key=lambda j: -mix(place[j], v[j]))
            high.append(sum(v[j] > 0.9 for j in row))
            bad = lambda k: any(place[a] > place[b] and v[a] <= v[b] for x, a in enumerate(order[:k]) for b in order[x + 1:])
            n3 += bad(3)
            n10 += bad(10)
            right = [j for j in row[:3] if ids[j] in rel[qids[i]]]  # a right paragraph that stood in the first three and left them
            lost += bool(right) and not any(ids[j] in rel[qids[i]] for j in order[:3])
        q = len(qids)
        out[name] = {"questions": q, "a result worse in both numbers stands higher, first three": n3, "the same, first ten": n10, "right paragraph pushed out of the first three": lost,
                     "candidates of 40 scored above 0.9, mean": round(float(np.mean(high)), 2), "questions with three or more such candidates": int(sum(h >= 3 for h in high))}
        print(name, out[name], flush=True)
    (B.H / "out/qmd/blend_order.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")

    # the same data with one weight for every place: nothing can overtake a result that is better in both numbers
    from qmd_blend import extra
    fix = {}
    for f in sorted((B.H / "out").glob("rerank_qmd-*.npz")):
        name = f.stem[len("rerank_qmd-"):]
        z = np.load(f)
        docs, start, s = z["docs"], z["start"], 1 / (1 + np.exp(-z["score"].astype(np.float64)))
        for w in (None, 0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.75):
            rows = []
            for i, row in enumerate(top.tolist()):
                v = dict(zip(docs[start[i]:start[i + 1]].tolist(), s[start[i]:start[i + 1]].tolist()))
                place = {j: k + 1 for k, j in enumerate(row)}
                rows.append(sorted(row, key=lambda j: -(mix(place[j], v[j]) if w is None else w / place[j] + (1 - w) * v[j])))
            m = {**B.score(np.array(rows), ids, qids, rel), **extra(rows, ids, qids, rel)}
            fix.setdefault(name, {})["as in qmd" if w is None else f"one weight {w}"] = {k: m[k] for k in ("hit@1", "hit@3", "recall@10", "ndcg@10")}
        print(name, {k: (round(v["hit@1"], 3), round(v["hit@3"], 3), round(v["ndcg@10"], 3)) for k, v in fix[name].items()}, flush=True)
    out["one weight for every place"] = fix
    (B.H / "out/qmd/blend_order.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
