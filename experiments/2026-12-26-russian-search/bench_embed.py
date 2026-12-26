#!/usr/bin/env python3
"""Russian passage search on RuBQ: BM25 and dense retrievers on one machine.

  python bench_embed.py                     all models listed in MODELS, results in out/embed/<name>.json
  python bench_embed.py strizh rubert-tiny2 only these

Data: mteb/RuBQRetrieval (CC BY-SA 4.0): 1 692 questions, 56 826 Wikipedia paragraphs, human relevance labels.
Every model gets the prefixes its own card asks for, inputs are cut at 512 tokens, weights run in fp16 on the GPU.
Saved for every model: metrics, speed, memory, and the ranked top 100 for every question (top100.npz).
"""
import json
import platform
import statistics as st
import sys
import time
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

H = Path(__file__).resolve().parent
DATA, MODELS_DIR, OUT = H / "data/RuBQRetrieval", H / "models", H / "out/embed"
MAXLEN = 512
QWEN = "Instruct: Given a web search query, retrieve relevant passages that answer the query\nQuery:"
MODELS = {  # name: (folder, query prefix, document prefix)
    "strizh": ("AGmind__strizh-ru-retriever", "", ""),
    "rubert-tiny2": ("cointegrated__rubert-tiny2", "", ""),
    "USER2-small": ("deepvk__USER2-small", "search_query: ", "search_document: "),
    "USER2-base": ("deepvk__USER2-base", "search_query: ", "search_document: "),
    "multilingual-e5-small": ("intfloat__multilingual-e5-small", "query: ", "passage: "),
    "multilingual-e5-large": ("intfloat__multilingual-e5-large", "query: ", "passage: "),
    "granite-97m-multilingual-r2": ("ibm-granite__granite-embedding-97m-multilingual-r2", "", ""),
    "granite-311m-multilingual-r2": ("ibm-granite__granite-embedding-311m-multilingual-r2", "", ""),
    "bge-m3": ("BAAI__bge-m3", "", ""),
    "USER-bge-m3": ("deepvk__USER-bge-m3", "", ""),
    "Qwen3-Embedding-0.6B": ("Qwen__Qwen3-Embedding-0.6B", QWEN, ""),
    "embeddinggemma-2": ("google__embeddinggemma-2", "task: search result | query: ", "title: none | text: "),
}


def load():
    rd = lambda p: pq.read_table(DATA / p / "test-00000-of-00001.parquet").to_pylist()
    docs, queries, rel = rd("corpus"), rd("queries"), {}
    for r in rd("qrels"):
        if int(r["score"]) > 0:
            rel.setdefault(str(r["query-id"]), set()).add(str(r["corpus-id"]))
    ids = [str(d.get("id", d.get("_id"))) for d in docs]
    text = [((d.get("title") or "") + " " + d["text"]).strip() for d in docs]
    q = [(str(x.get("id", x.get("_id"))), x["text"]) for x in queries if str(x.get("id", x.get("_id"))) in rel]
    return ids, text, [a for a, _ in q], [b for _, b in q], rel


def score(top, ids, qids, rel):
    """top: question × rank → document number. Binary relevance, the usual definitions."""
    r1, r10, r50, nd, mrr = [], [], [], [], []
    for row, q in zip(top, qids):
        good = rel[q]
        hit = [ids[j] in good for j in row]
        r1.append(any(hit[:1]))
        r10.append(sum(hit[:10]) / len(good))
        r50.append(sum(hit[:50]) / len(good))
        dcg = sum(1 / np.log2(i + 2) for i, h in enumerate(hit[:10]) if h)
        nd.append(dcg / sum(1 / np.log2(i + 2) for i in range(min(10, len(good)))))
        mrr.append(next((1 / (i + 1) for i, h in enumerate(hit[:10]) if h), 0.0))
    m = lambda x: round(float(np.mean(x)), 6)
    return {"hit@1": m(r1), "recall@10": m(r10), "recall@50": m(r50), "ndcg@10": m(nd), "mrr@10": m(mrr)}


def save(name, info, top):
    d = OUT / name
    d.mkdir(parents=True, exist_ok=True)
    (d / "result.json").write_text(json.dumps(info, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    np.savez_compressed(d / "top100.npz", top=top.astype(np.int32))
    print(json.dumps(info, ensure_ascii=False), flush=True)


def bm25(ids, text, qids, qs, rel):
    import bm25s
    import Stemmer
    for name, stem in (("bm25-stem", Stemmer.Stemmer("russian")), ("bm25-plain", None)):
        t = time.perf_counter()
        ix = bm25s.BM25()
        ix.index(bm25s.tokenize(text, stopwords=None, stemmer=stem, show_progress=False), show_progress=False)
        built = time.perf_counter() - t
        t = time.perf_counter()
        top, _ = ix.retrieve(bm25s.tokenize(qs, stopwords=None, stemmer=stem, show_progress=False), k=100, show_progress=False, n_threads=1)
        save(name, {"model": name, "params_m": 0, **score(top, ids, qids, rel), "index_docs_per_s": round(len(text) / built),
                    "query_ms_mean": round(1000 * (time.perf_counter() - t) / len(qs), 3), "lib": f"bm25s {bm25s.__version__}, Snowball russian" if stem else f"bm25s {bm25s.__version__}, no stemming"}, top)


def dense(name, ids, text, qids, qs, rel):
    import torch
    from sentence_transformers import SentenceTransformer, __version__ as stv
    import transformers
    folder, qp, dp = MODELS[name]
    path = MODELS_DIR / folder
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    m = SentenceTransformer(str(path), device="cuda", model_kwargs={"dtype": torch.float16}, trust_remote_code=False)
    m.max_seq_length = min(MAXLEN, m.max_seq_length or MAXLEN)
    enc = lambda x, p, b: m.encode([p + s for s in x], batch_size=b, normalize_embeddings=True, convert_to_tensor=True, show_progress_bar=False, prompt="")
    enc(text[:512], dp, 128)  # warm-up
    torch.cuda.synchronize()
    t = time.perf_counter()
    D = enc(text, dp, 128)
    torch.cuda.synchronize()
    sec = time.perf_counter() - t
    Q = enc(qs, qp, 128)
    top = torch.cat([(Q[i:i + 256].float() @ D.float().T).topk(100).indices.cpu() for i in range(0, len(qs), 256)]).numpy()
    lat = []
    for s in qs[:300]:
        t = time.perf_counter()
        enc([s], qp, 1)
        torch.cuda.synchronize()
        lat.append(1000 * (time.perf_counter() - t))
    params = sum(p.numel() for p in m.parameters())
    weights = sum(f.stat().st_size for f in path.rglob("*") if f.suffix in (".safetensors", ".bin"))
    info = {"model": name, "repo": folder.replace("__", "/"), "revision": (MODELS_DIR / f"{folder}.sha").read_text().strip(), "params_m": round(params / 1e6, 1), "dim": int(D.shape[1]),
            "weights_mb": round(weights / 1e6), "query_prefix": qp, "document_prefix": dp, "max_tokens": m.max_seq_length, **score(top, ids, qids, rel),
            "index_docs_per_s": round(len(text) / sec), "index_seconds": round(sec, 1), "gpu_peak_mib": round(torch.cuda.max_memory_allocated() / 2**20),
            "query_ms_p50_gpu": round(st.median(lat), 2)}
    # one question at a time on the processor, eight threads: what a server without a video card would see
    del D, Q
    m = SentenceTransformer(str(path), device="cpu", model_kwargs={"dtype": torch.float32}, trust_remote_code=False)
    m.max_seq_length = min(MAXLEN, m.max_seq_length or MAXLEN)
    torch.set_num_threads(8)
    one = lambda s: m.encode([qp + s], normalize_embeddings=True, show_progress_bar=False, prompt="")
    [one(s) for s in qs[:10]]
    lat = []
    for s in qs[:100]:
        t = time.perf_counter()
        one(s)
        lat.append(1000 * (time.perf_counter() - t))
    info["query_ms_p50_cpu8"] = round(st.median(lat), 1)
    t = time.perf_counter()
    m.encode([dp + s for s in text[:512]], batch_size=32, normalize_embeddings=True, show_progress_bar=False, prompt="")
    info["index_docs_per_s_cpu8"] = round(512 / (time.perf_counter() - t), 1)
    info["stack"] = f"torch {torch.__version__}, transformers {transformers.__version__}, sentence-transformers {stv}, fp16 on GPU, fp32 on CPU"
    info["gpu"] = torch.cuda.get_device_name(0)
    save(name, info, top)


if __name__ == "__main__":
    ids, text, qids, qs, rel = load()
    print(f"documents {len(ids)}, questions {len(qids)}, mean relevant per question {np.mean([len(rel[q]) for q in qids]):.2f}, mean symbols per document {np.mean([len(t) for t in text]):.0f}, python {platform.python_version()}", flush=True)
    want = sys.argv[1:] or ["bm25"] + list(MODELS)
    for n in want:
        if n == "bm25":
            bm25(ids, text, qids, qs, rel)
        else:
            dense(n, ids, text, qids, qs, rel)
