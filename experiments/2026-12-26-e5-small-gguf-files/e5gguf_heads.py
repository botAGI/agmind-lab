#!/usr/bin/env python3
"""The header of every ready GGUF copy of multilingual-e5-small, without downloading the weights: which tokenizer, how many rows in the position table.

  python e5gguf_heads.py        reads e5gguf/list.json, writes e5gguf/heads.json
"""
import json
import os
import struct
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

H = Path(__file__).resolve().parent
UA = "model-catalog-script/1.0"
HEAD = 9_000_000  # the vocabulary of 250,002 pieces and the character map lie in front of the list of tensors
SIZE = {0: ("B", 1), 1: ("b", 1), 2: ("H", 2), 3: ("h", 2), 4: ("I", 4), 5: ("i", 4), 6: ("f", 4), 7: ("?", 1), 10: ("Q", 8), 11: ("q", 8), 12: ("d", 8)}


class Head:
    def __init__(self, b):
        self.b, self.i = b, 0

    def n(self, f, k):
        v = struct.unpack_from("<" + f, self.b, self.i)[0]
        self.i += k
        return v

    def s(self):
        k = self.n("Q", 8)
        v = self.b[self.i:self.i + k]
        self.i += k
        return v.decode("utf-8", "replace")

    def value(self, t):
        if t in SIZE:
            return self.n(*SIZE[t])
        if t == 8:
            return self.s()
        assert t == 9, t
        e, k = self.n("I", 4), self.n("Q", 8)
        if e in SIZE:
            first = [struct.unpack_from("<" + SIZE[e][0], self.b, self.i + j * SIZE[e][1])[0] for j in range(min(k, 4))]
            self.i += k * SIZE[e][1]
            return {"count": k, "first": first}
        first = []
        for j in range(k):
            v = self.value(e)
            if j < 8:
                first.append(v)
        return {"count": k, "first": first}

    def read(self):
        assert self.b[:4] == b"GGUF"
        self.i = 4
        version, tensors, pairs = self.n("I", 4), self.n("Q", 8), self.n("Q", 8)
        kv = {}
        for _ in range(pairs):
            k = self.s()
            kv[k] = self.value(self.n("I", 4))
        t = {}
        for _ in range(tensors):
            name = self.s()
            dims = [self.n("Q", 8) for _ in range(self.n("I", 4))]
            t[name] = (dims, self.n("I", 4))
            self.i += 8
        return version, kv, t


def fetch(cmd):
    """The download command; THROUGH=<host> runs it on another computer with a faster line."""
    host = os.environ.get("THROUGH")
    return ["ssh", "-n", "-o", "ConnectTimeout=10", host, cmd] if host else ["sh", "-c", cmd]


def pick(files):
    for want in ("q8_0", "f16", "fp32", ""):
        for n, s in files:
            if want in n.lower():
                return n
    return files[0][0]


def one(r):
    n = pick(r["files"])
    p = H / "e5gguf/head" / (r["repo"].replace("/", "__") + ".bin")
    if not p.exists():
        d = subprocess.run(fetch(f"curl -sSfL -r 0-{HEAD - 1} -A {UA} 'https://huggingface.co/{r['repo']}/resolve/{r['sha']}/{n}'"), capture_output=True, check=True).stdout
        p.write_bytes(d)
    try:
        v, kv, t = Head(p.read_bytes()).read()
    except Exception as e:
        return {"repo": r["repo"], "file": n, "error": f"{type(e).__name__} {e}"}
    a = kv.get("general.architecture")
    pos = next((d for k, (d, _) in t.items() if "position_embd" in k or "position_embeddings" in k), None)
    return {"repo": r["repo"], "downloads": r["downloads"], "sha": r["sha"], "created": r["created"], "file": n, "architecture": a, "tokenizer": kv.get("tokenizer.ggml.model"), "context": kv.get(f"{a}.context_length"),
            "pooling": kv.get(f"{a}.pooling_type"), "position table": pos, "add_space_prefix": kv.get("tokenizer.ggml.add_space_prefix"), "tokens": (kv.get("tokenizer.ggml.tokens") or {}).get("count"), "first tokens": (kv.get("tokenizer.ggml.tokens") or {}).get("first"),
            "charsmap": (kv.get("tokenizer.ggml.precompiled_charsmap") or {}).get("count"), "tensors": len(t), "bos/eos": [kv.get("tokenizer.ggml.bos_token_id"), kv.get("tokenizer.ggml.eos_token_id")], "unknown": kv.get("tokenizer.ggml.unknown_token_id"), "token types": kv.get(f"{a}.token_type_count", kv.get("tokenizer.ggml.token_type_count")), "scores": (kv.get("tokenizer.ggml.scores") or {}).get("count"),
            "first tensors": list(t)[:3]}


if __name__ == "__main__":
    todo = [r for r in json.loads((H / "e5gguf/list.json").read_text(encoding="utf-8")) if "small" in r["repo"].lower()]
    with ThreadPoolExecutor(4) as ex:
        out = list(ex.map(one, todo))
    (H / "e5gguf/heads.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for x in out:
        print({k: v for k, v in x.items() if k not in ("sha", "created")})
