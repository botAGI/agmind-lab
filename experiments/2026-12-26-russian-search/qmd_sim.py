#!/usr/bin/env python3
"""Does query expansion help Russian search in qmd? The first stage of qmd, rebuilt from its source, on RuBQ.

  python qmd_sim.py fts                                  the keyword half alone, no models
  python qmd_sim.py expand <llama-server> <gguf> <name>  1 692 questions → out/qmd/<name>.jsonl
  python qmd_sim.py embed <llama-server> <gguf>          paragraphs and every query with qmd's default embedding model
  python qmd_sim.py score                                the table

What is taken from github.com/tobi/qmd (src/llm.ts, src/store.ts, main branch, 26 December 2026): the prompt, the grammar, sampling
(temperature 0.7, top-k 20, top-p 0.8, presence penalty 0.5 over 64 tokens, 600 tokens at most), SQLite FTS5 with the
tokenizer `porter unicode61`, all words of a query joined with AND, a prefix match for every word, 20 results per list,
reciprocal rank fusion with k = 60, weight 2 for the lists of the original question, a bonus for the first three places.
Left out: the reranker and the shortcut that skips expansion when one keyword hit is far ahead.
"""
import concurrent.futures as cf
import json
import re
import sqlite3
import subprocess
import sys
import time
import urllib.request

import numpy as np

import bench_embed as B

OUT = B.H / "out/qmd"
PORT = 8099
URL = f"http://127.0.0.1:{PORT}"
GRAMMAR = 'root ::= line+\nline ::= type ": " content "\\n"\ntype ::= "lex" | "vec" | "hyde"\ncontent ::= [^\\n]+\n'
SEP = re.compile(r"[^\w']+", re.U)
LIMIT = 20


def fts_query(q):
    """buildFTS5Query for texts without Chinese, Japanese or Korean characters."""
    pos, neg, i, s = [], [], 0, q.strip()
    while i < len(s):
        while i < len(s) and s[i].isspace():
            i += 1
        if i >= len(s):
            break
        no = s[i] == "-"
        i += no
        if i < len(s) and s[i] == '"':
            j = s.find('"', i + 1)
            j = len(s) if j < 0 else j
            p = " ".join(x for x in (re.sub(r"[^\w']", "", w).lower() for w in SEP.split(s[i + 1:j])) if x)
            i = j + 1
            t = f'"{p}"' if p else None
        else:
            m = re.match(r'[^\s"]*', s[i:])
            i += len(m[0])
            parts = [x for x in (re.sub(r"[^\w']", "", w).lower() for w in SEP.split(m[0])) if x]
            t = (f'"{" ".join(parts)}"' if len(parts) > 1 else f'"{parts[0]}"*') if parts else None
            if not m[0]:
                i += 1
        if t:
            (neg if no else pos).append(t)
    if not pos:
        return None
    return " AND ".join(pos) + "".join(f" NOT {x}" for x in neg)


class Keyword:
    def __init__(self, text):
        self.db = sqlite3.connect(":memory:")
        self.db.execute("CREATE VIRTUAL TABLE d USING fts5(filepath, title, body, tokenize='porter unicode61')")
        self.db.executemany("INSERT INTO d(rowid, filepath, title, body) VALUES (?, '', '', ?)", ((i, t) for i, t in enumerate(text)))

    def find(self, q):
        f = fts_query(q)
        if not f:
            return []
        try:
            return [r[0] for r in self.db.execute(f"SELECT rowid, bm25(d, 1.5, 4.0, 1.0) s FROM d WHERE d MATCH ? ORDER BY s, rowid LIMIT {LIMIT}", (f,))]
        except sqlite3.OperationalError:
            return []


def fuse(lists, weights, depth=100):
    s, best = {}, {}
    for l, w in zip(lists, weights):
        for r, j in enumerate(l):
            s[j] = s.get(j, 0) + w / (60 + r + 1)
            best[j] = min(best.get(j, 99), r)
    for j in s:
        s[j] += 0.05 if best[j] == 0 else 0.02 if best[j] <= 2 else 0
    return sorted(s, key=lambda j: (-s[j], j))[:depth]


def start(server, gguf, *flags):
    log = open(OUT / "server.log", "w")
    p = subprocess.Popen([server, "-m", gguf, "-ngl", "99", "--host", "127.0.0.1", "--port", str(PORT), *flags], stdout=log, stderr=log, stdin=subprocess.DEVNULL)
    for _ in range(240):
        try:
            urllib.request.urlopen(URL + "/health", timeout=2).read()
            return p
        except Exception:
            time.sleep(0.5)
    p.kill()
    raise SystemExit("the server did not start, see out/qmd/server.log")


def post(path, body, timeout=300):
    r = urllib.request.Request(URL + path, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=timeout) as f:
        return json.load(f)


def parse(raw, q):
    """expandQueryOnContext: lines of three kinds; an empty result falls back to the question itself."""
    terms = re.sub(r"[^a-z0-9\s]", " ", q.lower()).split()
    out = []
    for l in raw.strip().split("\n"):
        k, _, t = l.partition(":")
        k, t = k.strip(), t.strip()
        if k in ("lex", "vec", "hyde") and t and (not terms or any(x in t.lower() for x in terms)):
            out.append((k, t))
    return out or [("hyde", f"Information about {q}"), ("lex", q), ("vec", q)]


def expand(server, gguf, name, qids, qs):
    p = start(server, gguf, "-c", "16384", "-np", "8", "--jinja", "-fa", "on")
    try:
        def one(i):
            t = time.perf_counter()
            d = post("/v1/chat/completions", {"messages": [{"role": "user", "content": f"/no_think Expand this search query: {qs[i]}"}], "grammar": GRAMMAR, "max_tokens": 600, "temperature": 0.7,
                                              "top_k": 20, "top_p": 0.8, "min_p": 0.0, "presence_penalty": 0.5, "repeat_last_n": 64, "repeat_penalty": 1.0, "seed": 1000 + i, "chat_template_kwargs": {"enable_thinking": False}})
            m = d["choices"][0]
            return {"id": qids[i], "query": qs[i], "raw": m["message"].get("content") or "", "finish": m["finish_reason"], "tokens": d["usage"]["completion_tokens"], "seconds": round(time.perf_counter() - t, 3)}
        one(0)
        t = time.perf_counter()
        with cf.ThreadPoolExecutor(8) as ex:
            rows = list(ex.map(one, range(len(qs))))
        sec = time.perf_counter() - t
        lat = [one(i)["seconds"] for i in range(20)]  # one at a time, as qmd does
    finally:
        p.terminate(); p.wait(20)
    (OUT / f"{name}.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    print(name, "| questions", len(rows), "| seconds", round(sec), "| median tokens", int(np.median([r["tokens"] for r in rows])), "| cut at 600:", sum(r["finish"] == "length" for r in rows), "| one at a time, median s", round(float(np.median(lat)), 2))
    print("   ", rows[3]["query"], "→", rows[3]["raw"].replace("\n", " / ")[:500])


def names():
    return sorted(p.stem for p in OUT.glob("*.jsonl"))


def saved(n):
    with (OUT / f"{n}.jsonl").open(encoding="utf-8", newline="\n") as f:  # not splitlines(): the answers contain exotic line separators
        return [json.loads(l) for l in f]


def queries_to_embed(qs):
    out = list(qs)
    for n in names():
        for r in saved(n):
            out += [t for k, t in parse(r["raw"], r["query"]) if k != "lex"]
    return list(dict.fromkeys(out))


def embed(server, gguf, text, qs):
    p = start(server, gguf, "--embedding", "-c", "65536", "-b", "8192", "-ub", "8192", "-np", "16")
    try:
        def many(x):
            jobs = [x[i:i + 32] for i in range(0, len(x), 32)]
            f = lambda b: [np.array(d["embedding"], np.float32) for d in sorted(post("/v1/embeddings", {"input": b})["data"], key=lambda d: d["index"])]
            with cf.ThreadPoolExecutor(4) as ex:
                v = np.array([e for b in ex.map(f, jobs) for e in b])
            return v / np.linalg.norm(v, axis=1, keepdims=True)
        t = time.perf_counter()
        D = many([f"title: none | text: {x[:4000]}" for x in text])  # the model reads 2 048 tokens; 41 of 56 826 paragraphs are longer than 4 000 symbols
        print("paragraphs", D.shape, round(time.perf_counter() - t), "s", flush=True)
        uq = queries_to_embed(qs)
        Q = many([f"task: search result | query: {x[:4000]}" for x in uq])
    finally:
        p.terminate(); p.wait(20)
    np.savez(OUT / "vectors.npz", D=D.astype(np.float16), Q=Q.astype(np.float16))
    (OUT / "queries.json").write_text(json.dumps(uq, ensure_ascii=False), encoding="utf-8")
    print("queries", Q.shape)


def table(ids, text, qids, qs, rel):
    kw = Keyword(text)
    z = np.load(OUT / "vectors.npz")
    import torch
    D, Q = torch.from_numpy(z["D"]).cuda().float(), torch.from_numpy(z["Q"]).cuda().float()
    top = torch.cat([(Q[i:i + 512] @ D.T).topk(LIMIT).indices.cpu() for i in range(0, len(Q), 512)]).numpy()
    at = {q: i for i, q in enumerate(json.loads((OUT / "queries.json").read_text(encoding="utf-8")))}
    vec = lambda t: top[at[t]].tolist()
    base_f = [kw.find(q) for q in qs]
    base_v = [vec(q) for q in qs]
    pad = lambda x: np.array([(r + [-1] * 100)[:100] for r in x])
    ext = ids + ["-"]  # -1 points here: an empty place in a short list
    res = {}

    def put(name, rows):
        res[name] = B.score(pad(rows), ext, qids, rel)
        print(f"{name:38} hit@1 {res[name]['hit@1']:.3f} recall@10 {res[name]['recall@10']:.3f} ndcg@10 {res[name]['ndcg@10']:.3f}", flush=True)
    put("keywords, question only", base_f)
    put("vectors, question only", base_v)
    put("both, question only", [fuse([f, v], [2, 2]) for f, v in zip(base_f, base_v)])
    share = {"question only": round(float(np.mean([bool(f) for f in base_f])), 4)}
    for n in names():
        rows = saved(n)
        ex = [parse(r["raw"], r["query"]) for r in rows]
        lex = [[kw.find(t) for k, t in e if k == "lex"] for e in ex]
        sem = [[vec(t) for k, t in e if k != "lex"] for e in ex]
        share[n] = round(float(np.mean([bool(f) or any(l) for f, l in zip(base_f, lex)])), 4)
        put(f"keywords, + {n}", [fuse([f] + l, [2] + [1] * len(l)) for f, l in zip(base_f, lex)])
        put(f"vectors, + {n}", [fuse([v] + s, [2] + [1] * len(s)) for v, s in zip(base_v, sem)])
        put(f"both, + {n}", [fuse([f, v] + l + s, [2, 2] + [1] * (len(l) + len(s))) for f, v, l, s in zip(base_f, base_v, lex, sem)])
        cyr = lambda s: sum("а" <= c.lower() <= "я" or c.lower() == "ё" for c in s) / max(1, sum(c.isalpha() for c in s))
        kinds = [k for e in ex for k, _ in e]
        res[f"form of {n}"] = {"lines per question": round(len(kinds) / len(ex), 2), "lex": kinds.count("lex"), "vec": kinds.count("vec"), "hyde": kinds.count("hyde"), "answers at least 70 % Cyrillic": round(float(np.mean([cyr(" ".join(t for _, t in e)) >= .7 for e in ex])), 4),
                               "answers with the English template": round(float(np.mean([bool(re.search(r"is an important concept|provides functionality|use cases in software|relates to", r["raw"], re.I)) for r in rows])), 4),
                               "cut at 600 tokens": sum(r["finish"] == "length" for r in rows), "median tokens": int(np.median([r["tokens"] for r in rows]))}
        print("   ", res[f"form of {n}"])
    res["share of questions with any keyword hit"] = share
    print(share)
    (OUT / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    ids, text, qids, qs, rel = B.load()
    c = sys.argv[1]
    if c == "fts":
        kw = Keyword(text)
        t = time.perf_counter()
        f = [kw.find(q) for q in qs]
        print("questions with at least one keyword hit:", round(float(np.mean([bool(x) for x in f])), 4), "| ms per question", round(1000 * (time.perf_counter() - t) / len(qs), 1))
        print(B.score(np.array([(x + [-1] * 100)[:100] for x in f]), ids + ["-"], qids, rel))
        print([(q, len(x)) for q, x in list(zip(qs, f))[:8]], fts_query(qs[3]))
    elif c == "expand":
        expand(*sys.argv[2:5], qids, qs)
    elif c == "embed":
        embed(*sys.argv[2:4], text, qs)
    else:
        table(ids, text, qids, qs, rel)
