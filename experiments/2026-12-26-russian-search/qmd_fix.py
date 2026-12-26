#!/usr/bin/env python3
"""The same expansion with one change in the grammar: the last line may end without a line break.

qmd asks for   root ::= line+   line ::= type ": " content "\\n"
so the model may stop only after a line break. A model that learned to stop right after its last line cannot do it.
Here       root ::= line ("\\n" line)* "\\n"?   line ::= type ": " content

  python qmd_fix.py expand <llama-server> <gguf> <name>     1 692 Russian questions with the changed grammar → out/qmd/<name>.jsonl
  python qmd_fix.py english <llama-server> <gguf> <name>    200 English questions of Belebele with both grammars → out/qmd/english-<name>.json
  python qmd_fix.py embed <llama-server> <gguf>             vectors of the new queries, the paragraphs are taken from the first run
"""
import concurrent.futures as cf
import json
import random
import sys
import time

import numpy as np

import bench_embed as B
import qmd_sim as Q

FIXED = 'root ::= line ("\\n" line)* "\\n"?\nline ::= type ": " content\ntype ::= "lex" | "vec" | "hyde"\ncontent ::= [^\\n]+\n'


def english(server, gguf, name):
    from bench_languages import lang_data
    qs = random.Random(4).sample(lang_data("eng_Latn")[1], 200)
    res, was = {}, Q.GRAMMAR
    p = Q.start(server, gguf, "-c", "16384", "-np", "8", "--jinja", "-fa", "on")
    try:
        for label, g in (("grammar of qmd", was), ("line break optional at the end", FIXED)):
            def one(i):
                t = time.perf_counter()
                d = Q.post("/v1/chat/completions", {"messages": [{"role": "user", "content": f"/no_think Expand this search query: {qs[i]}"}], "grammar": g, "max_tokens": 600, "temperature": 0.7, "top_k": 20, "top_p": 0.8, "min_p": 0.0,
                                                    "presence_penalty": 0.5, "repeat_last_n": 64, "repeat_penalty": 1.0, "seed": 1000 + i, "chat_template_kwargs": {"enable_thinking": False}})
                return {"query": qs[i], "raw": d["choices"][0]["message"].get("content") or "", "finish": d["choices"][0]["finish_reason"], "tokens": d["usage"]["completion_tokens"], "seconds": round(time.perf_counter() - t, 3)}
            one(0)
            with cf.ThreadPoolExecutor(8) as ex:
                rows = list(ex.map(one, range(len(qs))))
            alone = [one(i)["seconds"] for i in range(20)]
            res[label] = {"cut at 600": sum(r["finish"] == "length" for r in rows), "of": len(rows), "median tokens": int(np.median([r["tokens"] for r in rows])), "one at a time, median s": round(float(np.median(alone)), 2), "rows": rows}
            print(name, "английский |", label, {k: v for k, v in res[label].items() if k != "rows"}, "|", rows[5]["raw"].replace("\n", " / ")[:400], flush=True)
    finally:
        p.terminate(); p.wait(20)
    (Q.OUT / f"english-{name}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def embed(server, gguf, text, qs):
    if not (Q.OUT / "queries.json").exists():
        return Q.embed(server, gguf, text, qs)
    old = json.loads((Q.OUT / "queries.json").read_text(encoding="utf-8"))
    z, have = np.load(Q.OUT / "vectors.npz"), set(old)
    new = [t for t in Q.queries_to_embed(qs) if t not in have]
    p = Q.start(server, gguf, "--embedding", "-c", "65536", "-b", "8192", "-ub", "8192", "-np", "16")
    try:
        jobs = [new[i:i + 32] for i in range(0, len(new), 32)]
        f = lambda b: [np.array(d["embedding"], np.float32) for d in sorted(Q.post("/v1/embeddings", {"input": [f"task: search result | query: {x[:4000]}" for x in b]})["data"], key=lambda d: d["index"])]
        with cf.ThreadPoolExecutor(4) as ex:
            v = np.array([e for b in ex.map(f, jobs) for e in b])
    finally:
        p.terminate(); p.wait(20)
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    np.savez(Q.OUT / "vectors.npz", D=z["D"], Q=np.concatenate([z["Q"], v.astype(np.float16)]))
    (Q.OUT / "queries.json").write_text(json.dumps(old + new, ensure_ascii=False), encoding="utf-8")
    print("new queries", len(new))


if __name__ == "__main__":
    ids, text, qids, qs, rel = B.load()
    c = sys.argv[1]
    if c == "expand":
        Q.GRAMMAR = FIXED
        Q.expand(*sys.argv[2:5], qids, qs)
    elif c == "english":
        english(*sys.argv[2:5])
    else:
        embed(*sys.argv[2:4], text, qs)
