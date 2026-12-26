#!/usr/bin/env python3
"""The strongest search and a reranker after it: the first twenty of multilingual-e5-large and bge-m3 reordered.

  python rerank_large.py bge-reranker-v2-m3 multilingual-reranker-small                                    → out/rerank_large.json
  python rerank_large.py --stages=embeddinggemma-300m-q8 --depth=40 --out=rerank_qmd bge-reranker-v2-m3 Qwen3-Reranker-0.6B   → out/rerank_qmd.json
"""
import json
import sys

import numpy as np

import bench_embed as B
from bench_rerank import MODELS

DEPTH, STAGES = 20, ("multilingual-e5-large", "bge-m3")

if __name__ == "__main__":
    import torch
    from sentence_transformers import CrossEncoder
    opt = dict(x[2:].split("=", 1) for x in sys.argv[1:] if x.startswith("--"))
    names = [x for x in sys.argv[1:] if not x.startswith("--")]
    STAGES = tuple(opt["stages"].split(",")) if "stages" in opt else STAGES
    DEPTH = int(opt.get("depth", DEPTH))
    ids, text, qids, qs, rel = B.load()
    first = {s: np.load(B.OUT / s / "top100.npz")["top"][:, :50] for s in STAGES}
    cand = [sorted(set(int(j) for s in first.values() for j in s[i][:DEPTH])) for i in range(len(qs))]
    p = B.H / f"out/{opt.get('out', 'rerank_large')}.json"
    res = json.loads(p.read_text()) if p.exists() else {s: {"alone": B.score(r, ids, qids, rel)} for s, r in first.items()}
    for name in names:
        folder, (fq, fd), cap = MODELS[name]
        m = CrossEncoder(str(B.MODELS_DIR / folder), device="cuda", max_length=cap, model_kwargs={"dtype": torch.float16}, trust_remote_code=False, activation_fn=torch.nn.Identity())
        pairs = [(fq(qs[i]), fd(text[j][:2000])) for i in range(len(qs)) for j in cand[i]]
        s = np.asarray(m.predict(pairs, batch_size=64, show_progress_bar=False)).reshape(len(pairs), -1)[:, 0]
        at = np.cumsum([0] + [len(c) for c in cand])
        np.savez_compressed(p.with_name(f"{p.stem}-{name}.npz"), docs=np.array([j for c in cand for j in c], np.int32), start=at.astype(np.int32), score=s.astype(np.float32))
        value = [dict(zip(cand[i], s[at[i]:at[i + 1]])) for i in range(len(qs))]
        for stage, rows in first.items():
            new = np.array([sorted(row[:DEPTH], key=lambda j: -value[i][int(j)]) + row[DEPTH:] for i, row in enumerate(rows.tolist())])
            res[stage][f"+ {name}, first {DEPTH}"] = B.score(new, ids, qids, rel)
        print(name, len(pairs), {k: v.get(f"+ {name}, first {DEPTH}") for k, v in res.items()}, flush=True)
        del m
        torch.cuda.empty_cache()
        p.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
