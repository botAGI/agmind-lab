#!/usr/bin/env python3
"""Was keyword search given a fair chance? BM25 on RuBQ with other settings. Output: out/bm25_fair.json"""
import json
import re

import bm25s
import Stemmer

import bench_embed as B

ids, text, qids, qs, rel = B.load()
stem, res = Stemmer.Stemmer("russian"), {}
yo = lambda x: [t.replace("ё", "е").replace("Ё", "Е") for t in x]
short = lambda x: x
for name, stop, k1, b, prep in (("as in the table: k1 1.5, b 0.75", None, 1.5, 0.75, short), ("Russian stop words removed", "ru", 1.5, 0.75, short), ("k1 0.9, b 0.4", None, 0.9, 0.4, short),
                                ("k1 1.2, b 0.3, stop words removed", "ru", 1.2, 0.3, short), ("ё as е, stop words removed", "ru", 1.5, 0.75, yo)):
    ix = bm25s.BM25(k1=k1, b=b)
    ix.index(bm25s.tokenize(prep(text), stopwords=stop, stemmer=stem, show_progress=False), show_progress=False)
    top, _ = ix.retrieve(bm25s.tokenize(prep(qs), stopwords=stop, stemmer=stem, show_progress=False), k=100, show_progress=False, n_threads=4)
    res[name] = B.score(top, ids, qids, rel)
    print(name, res[name], flush=True)
(B.H / "out/bm25_fair.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
