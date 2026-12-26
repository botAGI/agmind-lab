"""Licence of every open model we ran in December 2026, read from the public API of Hugging Face.

  python get.py            asks the Hub and writes licences.json
  python get.py count      only recounts the file

`tag` is the licence field of the model page, `name` is the author's own name for it, `base` is what the model grew from.
"""
import collections
import json
import sys
import time
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent / "licences.json"
MODELS = """BAAI/bge-m3 deepvk/USER-bge-m3 intfloat/multilingual-e5-small intfloat/multilingual-e5-base intfloat/multilingual-e5-large Qwen/Qwen3-Embedding-0.6B google/embeddinggemma-300m
sentence-transformers/all-MiniLM-L6-v2 sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 deepvk/USER2-base deepvk/USER2-small ibm-granite/granite-embedding-311m-multilingual-r2
ibm-granite/granite-embedding-97m-multilingual-r2 cointegrated/rubert-tiny2 BAAI/bge-reranker-v2-m3 Horizon-Labs/multilingual-reranker-base Horizon-Labs/multilingual-reranker-small Qwen/Qwen3-Reranker-0.6B
cross-encoder/mmarco-mMiniLMv2-L12-H384-v1 DiTy/cross-encoder-russian-msmarco hindsight-ai/hs-rerank-1 Metric-AI/armenian-text-embeddings-1 Metric-AI/armenian-text-embeddings-2-base
Metric-AI/armenian-text-embeddings-2-large nkatsitadze/georgian-e5-small-lite rustam1221/topqir-uzbek-embedding shyngys879/kazakh-e5-rag-embedding Qwen/Qwen4-35B-A3B Qwen/Qwen3.8-27B Qwen/Qwen3-4B
Snowflake/snowflake-arctic-embed-l-v2.0 LoyalAI/loyal-6gb microsoft/Sico-GUI-9B tobil/qmd-query-expansion-1.7B fishaudio/drama-3 bosonai/higgs-tts-3-4b""".split()


def ask():
    out = {}
    for m in MODELS:
        d = json.load(urllib.request.urlopen(urllib.request.Request(f"https://huggingface.co/api/models/{m}", headers={"User-Agent": "model-catalog-script/1.0"}), timeout=30))
        c = d.get("cardData") or {}
        out[m] = {"tag": c.get("license"), "name": c.get("license_name"), "base": c.get("base_model"), "asks_before_download": bool(d.get("gated")), "version": d.get("sha"), "has_licence_file": any("LICENSE" in s["rfilename"].upper() for s in d["siblings"])}
        time.sleep(0.2)
    OUT.write_text(json.dumps({"read": "2026-12-26", "models": out}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1:] != ["count"]:
        ask()
    d = json.loads(OUT.read_text(encoding="utf-8"))["models"]
    n = collections.Counter(v["tag"] or "field is empty" for v in d.values())
    print(len(d), "models:", dict(n))
    for m, v in d.items():
        if v["tag"] not in ("mit", "apache-2.0"):
            print("  ", m, "|", v["tag"], "|", v["name"], "| licence file:", v["has_licence_file"])
    print("free tag, no licence file:", sum(v["tag"] in ("mit", "apache-2.0") and not v["has_licence_file"] for v in d.values()))
