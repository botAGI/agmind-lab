#!/usr/bin/env python3
"""ArmBench gold set (Metric-AI/retrieval_dataset_hye, Apache-2.0): 184 questions written by people, passages from real sites.

  python armbench.py --models multilingual-e5-small,bge-m3
  python armbench.py --models our-name --path /abs/folder --prefix "query: |passage: "

Every question is searched in the pool of all passages of the set. The second line of results takes the same questions typed
in Latin letters, as people do on a phone (field translit_query of the set). Output: out/armbench/<model>.json
"""
import argparse
import json

import numpy as np
import pyarrow.parquet as pq

from bench_embed import score
from bench_languages import H, MODELS, load_model


def data():
    rows = pq.read_table(H / "data/retrieval_dataset_hye/data/train-00000-of-00001.parquet").to_pylist()
    docs, at, rel = [], {}, {}
    for i, r in enumerate(rows):
        for p, l in zip(r["passages"], r["labels"]):
            p = p.strip()
            if p and p not in at:
                at[p] = len(docs)
                docs.append(p)
            if p and int(l) == 1:
                rel.setdefault(i, set()).add(at[p])
    keep = [i for i in range(len(rows)) if i in rel]
    return docs, [rows[i]["query"] for i in keep], [rows[i]["translit_query"] for i in keep], [rel[i] for i in keep]


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--models", required=True)
    a.add_argument("--path", default="")
    a.add_argument("--prefix", default="|")
    a.add_argument("--device", default="cuda")
    o = a.parse_args()
    docs, q, tr, rel = data()
    print(f"questions {len(q)}, passages {len(docs)}, right passages per question {np.mean([len(x) for x in rel]):.2f}, symbols per passage {np.mean([len(x) for x in docs]):.0f}")
    for name in o.models.split(","):
        folder, qp, dp = (o.path, *o.prefix.split("|")) if o.path else MODELS[name]
        import torch
        m = load_model(folder, device=o.device, dtype=torch.float32 if o.device == "cpu" else None)
        enc = lambda x, p: m.encode([p + s for s in x], batch_size=32, normalize_embeddings=True, convert_to_tensor=True, show_progress_bar=False, prompt="").float()
        D, res = enc(docs, dp), {}
        for kind, qs in (("armenian letters", q), ("latin letters", tr)):
            top = (enc(qs, qp) @ D.T).topk(50).indices.cpu().numpy()
            res[kind] = {**score(top, list(range(len(docs))), list(range(len(qs))), dict(enumerate(rel))), "first_is_right": [int(int(t[0]) in rel[i]) for i, t in enumerate(top)]}
        tok = [len(x) for x in m.tokenizer([dp + t for t in docs])["input_ids"]]
        out = H / f"out/armbench/{name}.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        info = {"model": name, "questions": len(q), "passages": len(docs), "cut_passages": int(sum(t > m.max_seq_length for t in tok)), **res}
        out.write_text(json.dumps(info, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"{name:40s} cut {info['cut_passages']:4d} |", " | ".join(f"{k}: hit@1 {v['hit@1']:.3f} recall@10 {v['recall@10']:.3f} ndcg@10 {v['ndcg@10']:.3f}" for k, v in res.items()), flush=True)
