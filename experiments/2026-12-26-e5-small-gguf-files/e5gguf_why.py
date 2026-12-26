#!/usr/bin/env python3
"""Why ready GGUF files of paraphrase-multilingual-MiniLM-L12-v2 score a little lower than the original.

  python e5gguf_why.py <llama-server> [--threads 6]
Two suspects, taken apart: the original in sentence-transformers reads only the first 128 tokens of a text, llama.cpp reads all of it;
and one file has add_space_prefix = false, so the first word of every text is cut in another way.
  original, first 128 tokens     as the library does it by default
  original, whole text           max_seq_length raised to 512
  <file>, same tokens            the server gets the very token numbers the original read (128 at most) instead of a text
Writes out/gguf/paraphrase_why.json
"""
import argparse
import json
import subprocess
import time
import urllib.request

import numpy as np

from e5gguf_test import FAMILY, H, LANGS, PORT, URL, call, original


def vectors(rows):
    out = []
    for i in range(0, len(rows), 32):
        d = call("/v1/embeddings", {"input": rows[i:i + 32]})["data"]
        out += [x["embedding"] for x in sorted(d, key=lambda x: x["index"])]
    x = np.array(out, np.float32)
    return x / np.linalg.norm(x, axis=1, keepdims=True)


def main():
    import torch
    from sentence_transformers import SentenceTransformer
    from tokenizers import Tokenizer
    from bench_languages import lang_data
    a = argparse.ArgumentParser(); a.add_argument("server"); a.add_argument("--threads", default="6"); a = a.parse_args()
    folder, *_ = FAMILY["paraphrase"]
    langs = LANGS.split(",")
    ref = original(langs, folder, "", "")
    hit = lambda u, v, g: round(float(np.mean((u @ v.T).argmax(1) == g)), 6)
    res = {l: {"original, first 128 tokens": hit(ref[l]["q"], ref[l]["p"], ref[l]["gold"])} for l in langs}
    m = SentenceTransformer(str(H / "models" / folder), device="cpu", model_kwargs={"dtype": torch.float32})
    limit, m.max_seq_length = m.max_seq_length, 512
    for l in langs:
        p, q, gold = lang_data(l)
        P = m.encode(p, normalize_embeddings=True, batch_size=32)
        res[l]["original, whole text"] = hit(ref[l]["q"], P, gold)
        res[l]["passages longer than the limit"] = sum(len(x) > limit for x in m.tokenizer(p, truncation=False)["input_ids"])
    tok = Tokenizer.from_file(str(H / "models" / folder / "tokenizer.json")); tok.no_padding(); tok.enable_truncation(limit)
    for f in ("mykor", "RecMind"):
        path = next((H / "gguf/ready").glob(f"{f}__paraphrase*.gguf"))
        s = subprocess.Popen([a.server, "-m", str(path), "--embedding", "--pooling", "mean", "--host", "127.0.0.1", "--port", str(PORT), "-ngl", "0", "-c", "4096", "-b", "4096", "-ub", "4096", "-np", "8", "-t", a.threads],
                             stdout=subprocess.DEVNULL, stderr=open(H / "logs/e5ready_server.log", "w"), stdin=subprocess.DEVNULL)
        try:
            for _ in range(300):
                try:
                    urllib.request.urlopen(URL + "/health", timeout=2).read(); break
                except Exception:
                    time.sleep(0.2)
            for l in langs:
                p, q, gold = lang_data(l)
                Q, P = (vectors([tok.encode(t).ids for t in x]) for x in (q, p))
                c = np.concatenate([(Q * ref[l]["q"]).sum(1), (P * ref[l]["p"]).sum(1)])
                res[l][f"{f}, same tokens"] = {"hit@1": hit(Q, P, gold), "cosine": round(float(c.mean()), 5), "cosine min": round(float(c.min()), 5)}
        finally:
            s.terminate(); s.wait(20)
    (H / "out/gguf/paraphrase_why.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for l, v in res.items():
        print(l[:3], v)
    for k in ("original, first 128 tokens", "original, whole text"):
        print(k, round(np.mean([v[k] for v in res.values()]), 4))
    for f in ("mykor", "RecMind"):
        print(f, "same tokens", round(np.mean([v[f"{f}, same tokens"]["hit@1"] for v in res.values()]), 4), "cosine", round(np.mean([v[f"{f}, same tokens"]["cosine"] for v in res.values()]), 5), "min", min(v[f"{f}, same tokens"]["cosine min"] for v in res.values()))


if __name__ == "__main__":
    main()
