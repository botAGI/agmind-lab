#!/usr/bin/env python3
"""Do our numbers agree with the public board of ArmBench-TextEmbed?

  python board_check.py [names]

The board (space Metric-AI/ArmBench-TextEmbed, file model_results.json, a copy lies in data/armbench-board) gives two numbers we
can count as well: nDCG@10 on Belebele in Armenian and the share of right passages found in the first twenty on its own gold set.
We count both with the prefixes of the model card and without any prefix. Output: out/board_check.json
"""
import json
import sys

import numpy as np

import armbench
from bench_languages import H, MODELS, lang_data, load_model, metrics, ranks

BOARD = {"multilingual-e5-base": "intfloat/multilingual-e5-base", "multilingual-e5-large": "intfloat/multilingual-e5-large",
         "armenian-text-embeddings-1": "Metric-AI/armenian-text-embeddings-1", "armenian-text-embeddings-2-base": "Metric-AI/armenian-text-embeddings-2-base",
         "armenian-text-embeddings-2-large": "Metric-AI/armenian-text-embeddings-2-large", "Qwen3-Embedding-0.6B": "Qwen/Qwen3-Embedding-0.6B",
         "snowflake-arctic-embed-l-v2.0": "Snowflake/snowflake-arctic-embed-l-v2.0"}

if __name__ == "__main__":
    import torch
    board = {m["model_name"]: m["results"] for m in json.load(open(H / "data/armbench-board/model_results.json"))}
    hy = lang_data("hye_Armn")
    docs, q, tr, rel = armbench.data()
    p = H / "out/board_check.json"
    out = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    for name, repo in BOARD.items():
        if sys.argv[1:] and name not in sys.argv[1:]:
            continue
        folder, qp, dp = MODELS[name]
        m = load_model(folder)
        b = board[repo]
        r = {"board": {"belebele ndcg@10": b["mteb_detailed"]["BelebeleRetrieval_test"], "gold top20": b["retrieval_top20"], "gold top20, latin letters": b["retrieval_translit_top20"]}}
        enc = lambda x, pre: m.encode([pre + s for s in x], batch_size=16, normalize_embeddings=True, convert_to_tensor=True, show_progress_bar=False, prompt="").float()
        for way, (a, d) in {"prefixes of the card": (qp, dp), "no prefixes": ("", "")}.items():
            D = enc(docs, d)
            found = lambda qs: (enc(qs, a) @ D.T).topk(20).indices.cpu().numpy()
            share = lambda top: round(sum(len(set(t.tolist()) & g) for t, g in zip(top, rel)) / sum(len(g) for g in rel), 4)
            r[way] = {"belebele ndcg@10": metrics(ranks(m, a, d, *hy))["ndcg@10"], "gold top20": share(found(q)), "gold top20, latin letters": share(found(tr))}
        out[name] = r
        print(f"{name:34s}", json.dumps(r, ensure_ascii=False), flush=True)
        del m
        torch.cuda.empty_cache()
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
