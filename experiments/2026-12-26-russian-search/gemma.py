#!/usr/bin/env python3
"""EmbeddingGemma-300M as qmd uses it (Q8_0 file, llama.cpp) in the same table as the other search models.

  python gemma.py lists                              rank lists from the vectors of qmd_sim.py → out/embed/embeddinggemma-300m-q8
  python gemma.py speed <server CUDA> <server CPU> <gguf>    paragraphs a second and milliseconds per question, card and eight threads
"""
import concurrent.futures as cf
import json
import re
import statistics as st
import sys
import time

import numpy as np

import bench_embed as B
import qmd_sim as Q

NAME = "embeddinggemma-300m-q8"
D = lambda t: f"title: none | text: {t[:4000]}"
A = lambda t: f"task: search result | query: {t}"

ids, text, qids, qs, rel = B.load()
if sys.argv[1] == "lists":
    import torch
    z, at = np.load(Q.OUT / "vectors.npz"), {q: i for i, q in enumerate(json.loads((Q.OUT / "queries.json").read_text(encoding="utf-8")))}
    P, V = torch.from_numpy(z["D"]).cuda().float(), torch.from_numpy(z["Q"][[at[q] for q in qs]]).cuda().float()
    top = torch.cat([(V[i:i + 256] @ P.T).topk(100).indices.cpu() for i in range(0, len(qs), 256)]).numpy()
    B.save(NAME, {"model": NAME, "repo": "ggml-org/embeddinggemma-300M-GGUF", "params_m": 302.9, "dim": int(P.shape[1]), "query_prefix": "task: search result | query: ", "document_prefix": "title: none | text: ",
                  "max_tokens": 2048, **B.score(top, ids, qids, rel), "stack": "llama.cpp 1f1e6cb, Q8_0"}, top)
else:
    card, cpu, gguf = sys.argv[2:5]
    out = B.OUT / NAME / "result.json"
    info = json.loads(out.read_text(encoding="utf-8"))
    for key, server, docs, flags in (("card", card, text, ["-c", "65536", "-b", "8192", "-ub", "8192", "-np", "16"]), ("cpu8", cpu, text[:512], ["-ngl", "0", "-t", "8", "-tb", "8", "-c", "8192", "-b", "2048", "-ub", "2048", "-np", "4"])):
        p = Q.start(server, gguf, "--embedding", *flags)
        try:
            jobs = [docs[i:i + 32] for i in range(0, len(docs), 32)]
            f = lambda b: Q.post("/v1/embeddings", {"input": [D(x) for x in b]}, 600)
            f(jobs[0])
            t = time.perf_counter()
            with cf.ThreadPoolExecutor(4) as ex:
                list(ex.map(f, jobs))
            sec = time.perf_counter() - t
            lat = []
            for q in qs[:100]:
                t = time.perf_counter(); Q.post("/v1/embeddings", {"input": [A(q)]}); lat.append(1000 * (time.perf_counter() - t))
        finally:
            p.terminate(); p.wait(20)
        if key == "card":
            info["index_docs_per_s"], info["query_ms_p50_gpu"] = round(len(docs) / sec), round(st.median(lat), 2)
        else:
            info["index_docs_per_s_cpu8"], info["query_ms_p50_cpu8"] = round(len(docs) / sec, 1), round(st.median(lat), 1)
        m = re.search(r"model params\s*=\s*([\d.]+) M", (Q.OUT / "server.log").read_text(errors="replace"))
        if m:
            info["params_m"] = float(m[1])
    out.write_text(json.dumps(info, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(info, ensure_ascii=False))
