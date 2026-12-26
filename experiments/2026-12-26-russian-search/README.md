# Russian search: keywords, embeddings, rerankers and query expansion

One set of questions, one laptop, every ranked list saved.

Articles: [BM25 or embeddings](https://agmind.ai/reports/bm25-or-embeddings-russian-search/), [rerankers](https://agmind.ai/reports/russian-rerankers-test/), [qmd on Russian texts](https://agmind.ai/reports/qmd-russian-search/), [why qmd expansion is slow](https://agmind.ai/reports/qmd-query-expansion-600-tokens/).

## Conditions

- 26 December 2026. Questions, paragraphs and human labels: [mteb/RuBQRetrieval](https://huggingface.co/datasets/mteb/RuBQRetrieval), CC BY-SA 4.0: 1,692 questions, 56,826 paragraphs of Russian Wikipedia, 1.7 right paragraphs per question.
- Laptop: RTX 5070 Ti Laptop GPU with 12 GB, Ryzen 9 9955HX. Models in fp16 on the card and fp32 on eight processor threads. Repository and revision of every model are in its `result.json`.
- Exact search over all paragraphs, no approximate index. Inputs cut at 512 tokens, prefixes as in the model cards.
- Rerankers: every model scored the same pairs, the union of the first fifty paragraphs of three searches. Four of them also reordered the first twenty of two stronger searches, three of them the first forty of the qmd vectors.
- EmbeddingGemma-300M ran as the Q8 GGUF file that qmd uses, in llama.cpp `1f1e6cb`.
- qmd: the first stage was rebuilt from its source (prompt, grammar, sampling, SQLite FTS5 query, fusion). qmd itself was not run.

## Files

- `bench_embed.py`: BM25 and dense models. `fuse.py`, `fuse_weights.py`: two lists into one. `bm25_fair.py`: other settings of BM25.
- `bench_rerank.py`: rerankers. `rerank_large.py`: the same rerankers after other searches.
- `qmd_sim.py`, `qmd_fix.py`, `qmd_time.py`: query expansion with the grammar of qmd and with a corrected one, its result and its time. `qmd_blend.py`: how qmd mixes the score of a reranker with the place. `qmd_blend_order.py`: how often a result that is worse in both numbers ends up higher, and the same data with one weight for every place. `gemma.py`: the embedder of qmd.
- `results/embed/*/top100.npz`: the first hundred paragraphs for every question. `results/rerank/*/scores.npz`: the score of every pair. `results/second-stage/*.npz`: the same for the other searches. `results/qmd/*.jsonl`: every expansion as the model wrote it.
- `right.json`: the numbers of the right paragraphs, from the labels of the dataset.
- `downloads.json`: how often each reranker was downloaded in the 30 days before the test.
- `count.py`: counts the published tables again, needs only numpy.

The expansions contain the questions of RuBQ, so `results/qmd` and `right.json` are under CC BY-SA 4.0. Everything else is under CC BY 4.0, as the rest of the repository.
