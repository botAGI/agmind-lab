#!/usr/bin/env python3
"""Strizh in llama.cpp on a processor: which flags break it. A subset of RuBQ, one server start per row.

  python gguf_check.py <llama-server> <file.gguf>
"""
import json
import random
import statistics as st
import subprocess
import sys
import time
import urllib.error
import urllib.request

import numpy as np

import bench_embed as B

SERVER, GGUF, PORT = sys.argv[1], sys.argv[2], 8098
URL = f"http://127.0.0.1:{PORT}"


def post(texts):
    r = urllib.request.Request(URL + "/v1/embeddings", data=json.dumps({"input": texts}).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=300) as f:
        d = json.load(f)["data"]
    return np.array([x["embedding"] for x in sorted(d, key=lambda x: x["index"])], np.float32)


def start(flags):
    p = subprocess.Popen([SERVER, "-m", GGUF, "--embedding", "--host", "127.0.0.1", "--port", str(PORT), "-t", "8", *flags], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
    for _ in range(100):
        try:
            urllib.request.urlopen(URL + "/health", timeout=2).read()
            return p
        except Exception:
            time.sleep(0.2)
    p.kill()
    raise SystemExit("the server did not start: " + " ".join(flags))


ids, text, qids, qs, rel = B.load()
rng = random.Random(3)
pick = rng.sample(range(len(qs)), 400)
need = {d for i in pick for d in rel[qids[i]]}
pos = {d: i for i, d in enumerate(ids)}
sub = [pos[d] for d in sorted(need)]
rest = [i for i in range(len(ids)) if ids[i] not in need]
sub += rng.sample(rest, 4000)
S_ids, S_text, S_q, S_qid = [ids[i] for i in sub], [text[i] for i in sub], [qs[i] for i in pick], [qids[i] for i in pick]
print(f"questions {len(S_q)}, passages {len(S_text)}, symbols per passage {np.mean([len(t) for t in S_text]):.0f}")
keep = {}
for name, flags in (("pooling mean", ["--pooling", "mean", "-c", "65536", "-b", "8192", "-ub", "8192", "-np", "8"]),
                    ("pooling not given", ["-c", "65536", "-b", "8192", "-ub", "8192", "-np", "8"]),
                    ("pooling cls", ["--pooling", "cls", "-c", "65536", "-b", "8192", "-ub", "8192", "-np", "8"])):
    p = start(flags)
    try:
        post(S_text[:32])
        t = time.perf_counter()
        D = np.concatenate([post(S_text[i:i + 64]) for i in range(0, len(S_text), 64)])
        sec = time.perf_counter() - t
        lat = []
        Q = []
        for s in S_q:
            t = time.perf_counter()
            Q.append(post([s])[0])
            lat.append(1000 * (time.perf_counter() - t))
        Q = np.array(Q)
        n = lambda x: x / np.linalg.norm(x, axis=1, keepdims=True)
        top = np.argsort(-(n(Q) @ n(D).T), axis=1)[:, :50]
        keep[name] = (n(Q), n(D))
        print(f"{name:20} {B.score(top, S_ids, S_qid, rel)} | passages per second {len(S_text) / sec:.0f}, one question {st.median(lat):.1f} ms, dim {D.shape[1]}", flush=True)
    finally:
        p.terminate(); p.wait(20)
# the same texts through the original weights
import torch
from sentence_transformers import SentenceTransformer
torch.set_num_threads(8)
m = SentenceTransformer(str(B.MODELS_DIR / "AGmind__strizh-ru-retriever"), device="cpu", model_kwargs={"dtype": torch.float32})
m.max_seq_length = 8192
o = m.encode(S_text, normalize_embeddings=True, batch_size=32, show_progress_bar=False)
oq = m.encode(S_q, normalize_embeddings=True, batch_size=32, show_progress_bar=False)
top = np.argsort(-(oq @ o.T), axis=1)[:, :50]
print(f"{'original weights':20} {B.score(top, S_ids, S_qid, rel)}")
c = (o * keep["pooling mean"][1]).sum(1)
print(f"cosine between the original and Q8_0, all passages: mean {c.mean():.4f}, min {c.min():.4f}")
# a long input
long = " ".join(S_text)[:60000]
for flags in (["-c", "8192"], ["-c", "8192", "-ub", "8192", "-b", "8192"], ["-c", "8192", "-ub", "8192", "-b", "8192", "-np", "8"], ["-c", "65536", "-ub", "8192", "-b", "8192", "-np", "8"]):
    p = start(["--pooling", "mean", *flags])
    try:
        res = []
        for size in (1200, 4000, 16000, 30000):
            try:
                post([long[:size]]); res.append(f"{size} symbols: ok")
            except urllib.error.HTTPError as e:
                res.append(f"{size} symbols: HTTP {e.code} {json.loads(e.read())['error']['message'][:110]}")
        print(" ".join(flags), "|", "; ".join(res), flush=True)
    finally:
        p.terminate(); p.wait(20)
