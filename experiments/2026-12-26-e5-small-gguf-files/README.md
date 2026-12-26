# Ready GGUF files of multilingual-e5-small in llama.cpp

Twelve repositories on Hugging Face, one file from each, against the original weights. Some load without an error and return vectors that are useless for search.

Article: https://agmind.ai/reports/multilingual-e5-small-gguf-llama-cpp/

- 26 December 2026, llama.cpp commit `1f1e6cb`. The list: every GGUF repository of multilingual-e5-small with at least 150 downloads in 30 days, revisions and sums are in `results/list.json` and `results/heads.json`. Q8_0 where the repository has it.
- Test: [Belebele](https://huggingface.co/datasets/facebook/belebele), 900 questions and 488 paragraphs in each of 17 languages, prefixes `query: ` and `passage: `. Reference: sentence-transformers 6.3.0, float32.
- Control: our own conversion with `to_gguf.py`. About 5% of the sample texts get other tokens even in the healthy files: they end with a space, and llama.cpp drops it.
- `paraphrase-multilingual-MiniLM-L12-v2` has the same build (a BERT with the tokenizer of XLM-RoBERTa) and is checked the same way.

| File | What it does |
|---|---|
| `e5gguf_list.py` | asks Hugging Face for the repositories, their files and downloads |
| `e5gguf_heads.py` | reads the header of each file without downloading the weights: tokenizer type, position table |
| `e5gguf_get.py` | downloads the files and checks the sha256 |
| `e5gguf_test.py` | starts llama-server with each file and compares tokens, vectors and search |
| `e5gguf_limit.py` | sends 510, 511 and 512 tokens to a file with 511 rows of positions and to one with 512 |
| `e5gguf_why.py` | paraphrase-multilingual-MiniLM-L12-v2: the original with and without its limit of 128 tokens, the files with the very tokens the original read |
| `results/heads.json` | headers of the twelve files; `heads_own.json` for our own conversion, `heads_base_large.json` and `heads_paraphrase.json` for the neighbours |
| `results/e5ready.json`, `results/paraphrase_ready.json` | the table of the article, language by language |
| `results/paraphrase_why.json` | why the files of the neighbour score a little lower |
| `count.py` | prints the tables of the article from these results, no packages needed |

The `llama` files are made for [CrispEmbed](https://github.com/CrispStrobe/CrispEmbed), as their card says. milimyname/multilingual-e5-small-Q8_0-GGUF stops the server on the processor and on the card alike: its position table is quantized too, and llama.cpp has no such addition (`binary_op: unsupported types`).

The cause is known to the llama.cpp project: issue [#27277](https://github.com/ggml-org/llama.cpp/issues/27277), pull request [#35696](https://github.com/ggml-org/llama.cpp/pull/35696), open on the day of the test. The author of [janusz-bit/multilingual-e5-small-gguf](https://huggingface.co/janusz-bit/multilingual-e5-small-gguf) describes both traps in the model card.

Authors may replace their files at any time. The numbers belong to the revisions listed here.
