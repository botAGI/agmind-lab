#!/usr/bin/env python3
"""Russian rerankers on RuBQ: the same candidates for everybody.

  python bench_rerank.py                      all rerankers in MODELS, results in out/rerank/<name>/
  python bench_rerank.py hs-rerank-1          only this one

Candidates for a question are the union of three first stages, 50 passages each: BM25 with stemming, BM25 + Strizh (reciprocal
rank fusion), multilingual-e5-small. Every model scores every pair once, so any first stage can be evaluated afterwards.
Pairs are cut at 512 tokens, passages at 2 000 symbols, weights run in fp16 on the GPU and fp32 on the processor.
"""
import json
import statistics as st
import sys
import time

import numpy as np

import bench_embed as B
from fuse import rrf

OUT = B.H / "out/rerank"
DEPTH = 50
QSYS = '<|im_start|>system\nJudge whether the Document meets the requirements based on the Query and the Instruct provided. Note that the answer can only be "yes" or "no".<|im_end|>\n<|im_start|>user\n'
QASK = "Given a web search query, retrieve relevant passages that answer the query"
plain = (lambda q: q, lambda d: d)
qwen = (lambda q: f"{QSYS}<Instruct>: {QASK}\n<Query>: {q}\n", lambda d: f"<Document>: {d}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n")
MODELS = {  # name: (folder, how to write a question and a passage, longest pair in tokens)
    "hs-rerank-1": ("hindsight-ai__hs-rerank-1", plain, 512),
    "mmarco-mMiniLMv2-L12": ("cross-encoder__mmarco-mMiniLMv2-L12-H384-v1", plain, 512),
    "multilingual-reranker-small": ("Horizon-Labs__multilingual-reranker-small", plain, 512),
    "multilingual-reranker-base": ("Horizon-Labs__multilingual-reranker-base", plain, 512),
    "russian-msmarco": ("DiTy__cross-encoder-russian-msmarco", plain, 512),
    "bge-reranker-v2-m3": ("BAAI__bge-reranker-v2-m3", plain, 512),
    "Qwen3-Reranker-0.6B": ("tomaarsen__Qwen3-Reranker-0.6B-seq-cls", qwen, 1024),
}


def stages(n):
    top = lambda name: np.load(B.OUT / name / "top100.npz")["top"]
    bm, st_, e5 = top("bm25-stem"), top("strizh"), top("multilingual-e5-small")
    return {"BM25": bm[:n, :DEPTH], "BM25 + Strizh": rrf([bm[:n], st_[:n]])[:, :DEPTH], "e5-small": e5[:n, :DEPTH]}


def run(name, text, qids, qs, ids, rel, limit=0, device="cuda"):
    import torch
    from sentence_transformers import CrossEncoder, __version__ as stv
    folder, (fq, fd), cap = MODELS[name]
    path = B.MODELS_DIR / folder
    n = limit or len(qs)
    first = stages(n)
    cand = [sorted(set(int(j) for s in first.values() for j in s[i])) for i in range(n)]
    pairs = [(fq(qs[i]), fd(text[j][:2000])) for i in range(n) for j in cand[i]]
    load = lambda dev, dt: CrossEncoder(str(path), device=dev, max_length=cap, model_kwargs={"dtype": dt}, trust_remote_code=False, activation_fn=torch.nn.Identity())
    m = load(device, torch.float16 if device == "cuda" else torch.float32)
    params = sum(p.numel() for p in m.parameters())
    size = lambda x: x.reshape(len(x), -1)[:, 0].astype(np.float32)
    m.predict(pairs[:256], batch_size=64, show_progress_bar=False)
    t = time.perf_counter()
    s = size(np.asarray(m.predict(pairs, batch_size=64, show_progress_bar=False)))
    sec = time.perf_counter() - t
    res, at = {}, np.cumsum([0] + [len(c) for c in cand])
    value = [dict(zip(cand[i], s[at[i]:at[i + 1]])) for i in range(n)]
    for stage, rows in first.items():
        res[stage] = {"before": B.score(rows, ids, qids[:n], rel)}
        for depth in (10, 20, 50):
            new = np.array([sorted(row[:depth], key=lambda j: -value[i][int(j)]) for i, row in enumerate(rows.tolist())])
            res[stage][f"top {depth}"] = B.score(new, ids, qids[:n], rel)
    info = {"model": name, "repo": folder.replace("__", "/"), "revision": (B.MODELS_DIR / f"{folder}.sha").read_text().strip(), "params_m": round(params / 1e6, 1), "questions": n, "pairs": len(pairs),
            "pairs_per_s": round(len(pairs) / sec), "stages": res, "nan_scores": int(np.isnan(s).sum())}
    one = lambda i: m.predict([(fq(qs[i]), fd(text[int(j)][:2000])) for j in first["BM25 + Strizh"][i]], batch_size=50, show_progress_bar=False)
    def lat(k):
        v = []
        for i in range(k):
            t = time.perf_counter(); one(i); v.append(time.perf_counter() - t)
        return st.median(v)
    if device == "cuda":
        one(0); info["ms_per_question_50_gpu"] = round(1000 * lat(min(60, n)), 1)
        info["gpu_peak_mib"] = round(torch.cuda.max_memory_allocated() / 2**20)
        del m; torch.cuda.empty_cache()
        m = load("cpu", torch.float32); torch.set_num_threads(8)
        one(0); info["s_per_question_50_cpu8"] = round(lat(5), 2)
    info["stack"] = f"torch {torch.__version__}, sentence-transformers {stv}"
    d = OUT / name; d.mkdir(parents=True, exist_ok=True)
    if not limit:
        (d / "result.json").write_text(json.dumps(info, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        np.savez_compressed(d / "scores.npz", docs=np.array([j for c in cand for j in c], np.int32), start=at.astype(np.int32), score=s)
    print(json.dumps({k: v for k, v in info.items() if k != "stages"}, ensure_ascii=False), flush=True)
    for stage, r in res.items():
        print("  ", stage, {k: (v["hit@1"], v["ndcg@10"]) for k, v in r.items()}, flush=True)


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    limit = next((int(x.split("=")[1]) for x in sys.argv if x.startswith("--limit=")), 0)
    dev = "cpu" if "--cpu" in sys.argv else "cuda"
    ids, text, qids, qs, rel = B.load()
    for name in a or MODELS:
        run(name, text, qids, qs, ids, rel, limit, dev)
