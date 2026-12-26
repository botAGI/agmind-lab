#!/usr/bin/env python3
"""Does a text of 510, 511 and 512 tokens fit into a file with 511 rows of positions and into one with 512.

  python e5gguf_limit.py <llama-server>
"""
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from tokenizers import Tokenizer

H = Path(__file__).resolve().parent
PORT = 8099
FILES = ("TwinSunsLLC__multilingual-e5-small-gguf", "janusz-bit__multilingual-e5-small-gguf")
tok = Tokenizer.from_file(str(H / "models/intfloat__multilingual-e5-small/tokenizer.json"))
tok.no_padding()
tok.no_truncation()


def size(t):
    return len(tok.encode(t).ids)


def text(n):
    """A text of exactly n tokens."""
    t = "passage:" + " дом" * n
    while size(t) > n:
        t = t[:-4]
    return t


def ask(t):
    r = urllib.request.Request(f"http://127.0.0.1:{PORT}/v1/embeddings", data=json.dumps({"input": [t]}).encode(), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(r, timeout=60) as f:
            return "ok", len(json.load(f)["data"][0]["embedding"])
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())["error"]["message"]


for name in FILES:
    server = subprocess.Popen([sys.argv[1], "-m", str(H / f"gguf/ready/{name}.gguf"), "--embedding", "--pooling", "mean", "--host", "127.0.0.1", "--port", str(PORT), "-c", "4096", "-b", "4096", "-ub", "4096", "-np", "4", "-t", "2"],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
    try:
        for _ in range(80):
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=1).read()
                break
            except Exception:
                time.sleep(0.2)
        for n in (510, 511, 512):
            t = text(n)
            print(name, size(t), "tokens:", *ask(t), flush=True)
    finally:
        server.terminate()
        server.wait(10)
