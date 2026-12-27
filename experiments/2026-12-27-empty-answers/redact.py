#!/usr/bin/env python3
"""Prepares the raw files for publication. Standard library only.

    python3 redact.py RAW_DIR SPOILED_DIR OUT_DIR > redaction.txt

1. Only the files of the list below are published. A file that is not on the list, or a missing one, stops the script.
2. The same replacements go through every file, the damaged one included. They work on bytes, so broken text is no obstacle.
3. The check reads the files again after they are written: nothing forbidden is left, and a file without
   replacements is the same byte for byte as the original.
"""
import hashlib, os, re, sys
RAW, SPOILED, OUT = sys.argv[1:4]
ALLOW = {(RAW, "empty-response.json"): "empty-response.json", (SPOILED, "qwen3-4b-2048-first.jsonl"): "not-counted/qwen3-4b-2048-first.jsonl"}
for name, new in (("llama-server", "llama-server-1"), ("llama-server-check", "llama-server-2"), ("llama-server-2048", "llama-server-3"),
                  ("basalt-server", "basalt-shipped"), ("basalt-server-noroom", "basalt-noroom")): ALLOW[(RAW, name + ".log")] = f"logs/{new}.log"
for name in ("qwen3-4b-512", "qwen3-4b-1024", "qwen3-4b-2048", "qwen3-4b-4096", "qwen3-4b-full-8192", "qwen3-4b-1024-budget512", "qwen3-4b-1024-nothink",
             "qwen4-35b-noroom-512", "qwen4-35b-noroom-1024", "qwen4-35b-noroom-2048", "qwen4-35b-noroom-4096", "qwen4-35b-noroom-full-8192",
             "qwen4-35b-full-8192", "qwen4-35b-1024", "qwen4-35b-1024-budget512", "qwen4-35b-1024-low", "qwen4-35b-1024-nothink"): ALLOW[(RAW, name + ".jsonl")] = name + ".jsonl"
RULES = [(re.compile(rb"/home/[^/\s'\"]+(?:/[^/\s'\"]+)*/models/"), b"models/"), (re.compile(rb"/home/[^/\s'\"]+"), b"~")]
FORBIDDEN = re.compile(rb"/home/|/Users/|192\.168\.|(?<![0-9.])10\.[0-9]+\.[0-9]+\.[0-9]+")

found = {(d, n) for d in (RAW, SPOILED) for n in os.listdir(d)}
if found != set(ALLOW): sys.exit(f"not on the list: {sorted(n for _, n in found - set(ALLOW))}, missing: {sorted(n for _, n in set(ALLOW) - found)}")
if os.path.isdir(OUT) and os.listdir(OUT): sys.exit("the output folder is not empty")

done = {}
for (folder, name), new in ALLOW.items():
    data = open(os.path.join(folder, name), "rb").read(); clean = data; n = 0
    for rx, to in RULES: clean, k = rx.subn(to, clean); n += k
    dst = os.path.join(OUT, new); os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "wb") as f: f.write(clean)
    done[new] = (name, n, hashlib.sha256(data).hexdigest())

written = {os.path.relpath(os.path.join(d, n), OUT).replace(os.sep, "/") for d, _, names in os.walk(OUT) for n in names}
if written != set(done): sys.exit("the output folder does not match the list")
print(f"{'published file':42} {'original name':32} replacements  sha256 of the published file, read back from the disk")
for new in sorted(done):
    data = open(os.path.join(OUT, new), "rb").read(); name, n, before = done[new]; after = hashlib.sha256(data).hexdigest()
    if FORBIDDEN.search(data): sys.exit(f"something forbidden is left in {new}")
    if (n == 0) != (before == after): sys.exit(f"{new}: replacements {n}, but the bytes say otherwise")
    print(f"{new:42} {name:32} {n:12}  {after}" + ("  unchanged" if n == 0 else ""))
print(f"{len(done)} files, {sum(n == 0 for _, n, _ in done.values())} unchanged, {sum(n for _, n, _ in done.values())} replacements, nothing forbidden left")
