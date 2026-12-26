#!/usr/bin/env python3
"""Ready GGUF copies of multilingual-e5-small in llama.cpp against the original weights: are the tokens the same, how far are the vectors, how often is the right paragraph still first.

  python e5gguf_test.py <llama-server> [--ngl 99] [--langs eng_Latn,rus_Cyrl] [--only janusz-bit] [--family paraphrase]
Reads gguf/ready/*.gguf (e5gguf_get.py) and gguf/own/multilingual-e5-small.Q8_0.gguf (our own conversion, the control). Writes out/gguf/e5ready.json
Belebele: 900 questions and 488 paragraphs in every language, prefixes as in the model card.
"""
import argparse
import hashlib
import json
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
PORT = 8098
URL = f"http://127.0.0.1:{PORT}"
LANGS = "eng_Latn,rus_Cyrl,deu_Latn,fra_Latn,spa_Latn,tur_Latn,vie_Latn,uzn_Latn,kaz_Cyrl,hye_Armn,kat_Geor,arb_Arab,hin_Deva,tha_Thai,zho_Hans,jpn_Jpan,kor_Hang"


def call(path, body, timeout=120):
    r = urllib.request.Request(URL + path, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=timeout) as f:
        return json.load(f)


def embed(texts):
    """Vectors of all texts; a text the server refuses becomes a row of zeros."""
    out, refused = [], 0
    for i in range(0, len(texts), 32):
        part = texts[i:i + 32]
        try:
            d = call("/v1/embeddings", {"input": part})["data"]
            out += [x["embedding"] for x in sorted(d, key=lambda x: x["index"])]
        except urllib.error.HTTPError:
            for t in part:
                try:
                    out.append(call("/v1/embeddings", {"input": [t]})["data"][0]["embedding"])
                except urllib.error.HTTPError:
                    out.append([0.0] * 384)
                    refused += 1
    x = np.array(out, np.float32)
    return x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-9), refused


FAMILY = {"e5": ("intfloat__multilingual-e5-small", "query: ", "passage: ", "heads.json", "e5ready.json"),
          "paraphrase": ("sentence-transformers__paraphrase-multilingual-MiniLM-L12-v2", "", "", "heads_paraphrase.json", "paraphrase_ready.json")}


def original(langs, folder, qp, pp):
    from bench_languages import lang_data
    d = H / "work/ready" / folder
    d.mkdir(parents=True, exist_ok=True)
    todo = [l for l in langs if not (d / f"{l}.npz").exists()]
    if todo:
        import torch
        from sentence_transformers import SentenceTransformer
        m = SentenceTransformer(str(H / "models" / folder), device="cuda" if torch.cuda.is_available() else "cpu", model_kwargs={"dtype": torch.float32})
        for l in todo:
            p, q, gold = lang_data(l)
            np.savez(d / f"{l}.npz", q=m.encode([qp + x for x in q], normalize_embeddings=True, batch_size=64), p=m.encode([pp + x for x in p], normalize_embeddings=True, batch_size=64), gold=gold)
    return {l: np.load(d / f"{l}.npz") for l in langs}


def main():
    from tokenizers import Tokenizer
    from bench_languages import lang_data
    a = argparse.ArgumentParser()
    a.add_argument("server"); a.add_argument("--ngl", default="99"); a.add_argument("--langs", default=LANGS); a.add_argument("--only", default=""); a.add_argument("--family", default="e5"); a.add_argument("--threads", default="4")
    a = a.parse_args()
    langs = a.langs.split(",")
    folder, qp, pp, heads, name = FAMILY[a.family]
    ref = original(langs, folder, qp, pp)
    tok = Tokenizer.from_file(str(H / "models" / folder / "tokenizer.json"))
    tok.no_padding(); tok.no_truncation()
    heads = {x["repo"].replace("/", "__"): x for x in json.loads((H / "e5gguf" / heads).read_text(encoding="utf-8")) if "error" not in x}
    files = [p for p in sorted((H / "gguf/ready").glob("*.gguf"), key=lambda p: -heads.get(p.stem, {"downloads": 0})["downloads"]) if p.stem in heads] + ([H / "gguf/own/multilingual-e5-small.Q8_0.gguf"] if a.family == "e5" else [])
    at = H / "out/gguf" / name
    res = json.loads(at.read_text(encoding="utf-8")) if at.exists() else {}
    seen = {}
    for f in files:
        if a.only and a.only not in f.name:
            continue
        x = heads.get(f.stem, {})
        about = {k: x.get(k) for k in ("repo", "file", "downloads", "sha", "created", "tokenizer", "context", "position table", "bos/eos")}
        same_file = hashlib.sha256(f.read_bytes()).hexdigest()
        if same_file in seen:  # some repositories hold the very same file
            res[f.name] = {**about, **{k: v for k, v in res[seen[same_file]].items() if k not in about}, "the same file as": res[seen[same_file]]["repo"]}
            at.write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print(f.name, "is the same file as", seen[same_file], flush=True)
            continue
        seen[same_file] = f.name
        s = subprocess.Popen([a.server, "-m", str(f), "--embedding", "--pooling", "mean", "--host", "127.0.0.1", "--port", str(PORT), "-ngl", a.ngl, "-c", "4096", "-b", "4096", "-ub", "4096", "-np", "8", "-t", a.threads],
                             stdout=subprocess.DEVNULL, stderr=open(H / "logs/e5ready_server.log", "w"), stdin=subprocess.DEVNULL)
        try:
            for _ in range(300):
                try:
                    urllib.request.urlopen(URL + "/health", timeout=2).read(); break
                except Exception:
                    time.sleep(0.2)
                    if s.poll() is not None:
                        break
            by = {}
            why = ""
            if s.poll() is not None:
                log = open(H / "logs/e5ready_server.log", encoding="utf-8", errors="replace").read().splitlines()
                why = next((l.split("error loading model:")[-1].strip() for l in log if "error loading model:" in l), "") or next((l[l.index("binary_op:"):].strip() for l in log if "binary_op:" in l), "stopped")
            unk = x.get("unknown") if x.get("unknown") is not None else 100 if x.get("tokenizer") == "bert" else 3  # llama.cpp takes token 100 for a WordPiece file that names none
            for l in langs if not why else []:
                p, q, gold = lang_data(l)
                Q, rq = embed([qp + t for t in q])
                P, rp = embed([pp + t for t in p])
                oq, op = ref[l]["q"], ref[l]["p"]
                sample = [qp + t for t in q[::18]] + [pp + t for t in p[::10]]
                same = total = unknown = 0
                for t in sample:
                    got, want = call("/tokenize", {"content": t, "add_special": True})["tokens"], tok.encode(t).ids
                    same += got == want; total += len(got); unknown += sum(i == unk for i in got)
                hit = lambda u, v: round(float(np.mean((u @ v.T).argmax(1) == gold)), 6)
                by[l] = {"hit@1": hit(Q, P), "hit@1 original": hit(oq, op), "cosine questions": round(float((Q * oq).sum(1).mean()), 5), "cosine passages": round(float((P * op).sum(1).mean()), 5), "cosine min": round(float(min((Q * oq).sum(1).min(), (P * op).sum(1).min())), 5),
                         "texts with the same tokens": round(same / len(sample), 4), "unknown tokens": round(unknown / total, 4), "refused": rq + rp}
        finally:
            s.terminate(); s.wait(20)
        res[f.name] = {**about, "sha256": same_file, "does not load": why, "languages": {**res.get(f.name, {}).get("languages", {}), **by}}
        at.write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"{f.name[:52]:52} {x.get('tokenizer')} {why}", " ".join(f"{l[:3]} {v['hit@1 original']:.3f}→{v['hit@1']:.3f} cos {v['cosine questions']:.3f} same {v['texts with the same tokens']:.2f} unk {v['unknown tokens']:.2f}{' refused ' + str(v['refused']) if v['refused'] else ''} |" for l, v in by.items()), flush=True)


if __name__ == "__main__":
    main()
