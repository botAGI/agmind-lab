#!/usr/bin/env python3
"""One retrieval test in many languages: Belebele questions against Belebele passages.

  python bench_languages.py --models multilingual-e5-small,bge-m3 --langs hye_Armn,kat_Geor
  python bench_languages.py --models all-MiniLM-L6-v2 --langs all

Data: facebook/belebele (CC BY-SA 4.0). The same 900 human questions exist in 122 languages, with 488 passages in 119 of them and 499, 500 and 493 in Bengali, Hindi and Nepali typed in Latin letters, so the
numbers can be compared between languages. A question is a query, the passage it was written for is the only right answer.
Output: out/languages/<model>.json: metrics per language, tokens per passage, and the rank of the right passage for every question.
"""
import argparse
import json
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
LIMIT = 2048
QWEN = "Instruct: Given a web search query, retrieve relevant passages that answer the query\nQuery:"
MODELS = {
    "all-MiniLM-L6-v2": ("sentence-transformers__all-MiniLM-L6-v2", "", ""),
    "paraphrase-multilingual-MiniLM-L12-v2": ("sentence-transformers__paraphrase-multilingual-MiniLM-L12-v2", "", ""),
    "multilingual-e5-small": ("intfloat__multilingual-e5-small", "query: ", "passage: "),
    "multilingual-e5-base": ("intfloat__multilingual-e5-base", "query: ", "passage: "),
    "multilingual-e5-large": ("intfloat__multilingual-e5-large", "query: ", "passage: "),
    "bge-m3": ("BAAI__bge-m3", "", ""),
    "Qwen3-Embedding-0.6B": ("Qwen__Qwen3-Embedding-0.6B", QWEN, ""),
    "embeddinggemma-2": ("google__embeddinggemma-2", "task: search result | query: ", "title: none | text: "),
    "strizh": ("AGmind__strizh-ru-retriever", "", ""),
    "snowflake-arctic-embed-l-v2.0": ("Snowflake__snowflake-arctic-embed-l-v2.0", "query: ", ""),
    "armenian-text-embeddings-1": ("Metric-AI__armenian-text-embeddings-1", "query: ", "passage: "),
    "armenian-text-embeddings-2-base": ("Metric-AI__armenian-text-embeddings-2-base", "query: ", "passage: "),
    "armenian-text-embeddings-2-large": ("Metric-AI__armenian-text-embeddings-2-large", "query: ", "passage: "),
}


def lang_data(code):
    rows = [json.loads(l) for l in (H / f"data/belebele/data/{code}.jsonl").open(encoding="utf-8")]
    # the order of rows differs between languages, the pair (link, number) is the same everywhere
    rows.sort(key=lambda r: (r["link"], int(r["question_number"])))
    docs = list(dict.fromkeys(r["flores_passage"] for r in rows))
    at = {d: i for i, d in enumerate(docs)}
    return docs, [r["question"] for r in rows], np.array([at[r["flores_passage"]] for r in rows])


def metrics(rank):
    rank = np.asarray(rank)
    m = lambda x: round(float(np.mean(x)), 6)
    return {"hit@1": m(rank == 1), "hit@10": m(rank <= 10), "mrr@10": m(np.where(rank <= 10, 1 / rank, 0)),
            "ndcg@10": m(np.where(rank <= 10, 1 / np.log2(rank + 1), 0))}


def load_model(folder, device="cuda", dtype=None):
    import torch
    from sentence_transformers import SentenceTransformer
    p = Path(folder) if Path(folder).is_absolute() else H / "models" / folder
    m = SentenceTransformer(str(p), device=device, model_kwargs={"dtype": dtype or torch.float16}, trust_remote_code=False)
    m.max_seq_length = min(LIMIT, m.max_seq_length or 512)  # the longest passage of these tests is under 2 048 tokens in every language: nobody is cut before its own limit
    return m


def encode(m, prefix, texts):
    return m.encode([prefix + s for s in texts], batch_size=24 if m.max_seq_length > 512 else 128, normalize_embeddings=True, convert_to_tensor=True, show_progress_bar=False, prompt="").float()


def places(q, d, gold):
    """The place of the right passage for every question."""
    import torch
    s = q @ d.T
    g = s[torch.arange(len(q)), torch.as_tensor(gold, device=s.device)]
    return ((s > g[:, None]).sum(1) + 1).cpu().numpy()


def ranks(m, qp, dp, docs, qs, gold):
    return places(encode(m, qp, qs), encode(m, dp, docs), gold)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--models", required=True)
    a.add_argument("--langs", required=True)
    a.add_argument("--path", default="", help="folder of our own model; then --models gives its name")
    a.add_argument("--prefix", default="|", help="query prefix|document prefix for --path")
    o = a.parse_args()
    codes = sorted(p.stem for p in (H / "data/belebele/data").glob("*.jsonl")) if o.langs == "all" else o.langs.split(",")
    for name in o.models.split(","):
        folder, qp, dp = (o.path, *o.prefix.split("|")) if o.path else MODELS[name]
        m = load_model(folder)
        out = H / f"out/languages/{name}.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        d = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {"model": name, "repo": folder.replace("__", "/") if not o.path else name, "query_prefix": qp, "document_prefix": dp, "languages": {}}
        for c in codes:
            docs, qs, gold = lang_data(c)
            r = ranks(m, qp, dp, docs, qs, gold)
            tok = [len(x) for x in m.tokenizer([dp + t for t in docs])["input_ids"]]
            d["languages"][c] = {**metrics(r), "tokens_per_passage": round(float(np.mean(tok)), 1), "cut_passages": int(sum(t > m.max_seq_length for t in tok)), "rank": r.tolist()}
            if len(codes) < 12:
                print(f"{name:40s} {c} ", {k: v for k, v in d["languages"][c].items() if k != "rank"}, flush=True)
        out.write_text(json.dumps(d, ensure_ascii=False) + "\n", encoding="utf-8")
        if len(codes) >= 12:
            v = [x["ndcg@10"] for x in d["languages"].values()]
            print(name, "languages", len(v), "median ndcg@10", round(float(np.median(v)), 3), "below 0.5:", sum(x < .5 for x in v), flush=True)
