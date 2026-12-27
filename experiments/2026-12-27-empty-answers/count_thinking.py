#!/usr/bin/env python3
"""llama.cpp does not report thinking tokens in usage. Count the answer with its own /tokenize and subtract. count_thinking.py SERVER run.jsonl"""
import json, sys, urllib.request
server, path = sys.argv[1].rstrip("/"), sys.argv[2]
rows = [json.loads(l) for l in open(path, encoding="utf-8")]
for r in rows:
    q = urllib.request.Request(server + "/tokenize", json.dumps({"content": r["answer"]}).encode(), {"Content-Type": "application/json"})
    n = len(json.load(urllib.request.urlopen(q, timeout=60))["tokens"]) if r["answer"] else 0
    r["answer_tokens"], r["reasoning_tokens"] = n, r["completion_tokens"] - n
open(path, "w", encoding="utf-8").writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
print("thinking tokens counted for", len(rows), "requests")
