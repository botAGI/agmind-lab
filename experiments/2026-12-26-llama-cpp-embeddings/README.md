# llama-server and long texts for an embedding model

Which flags let llama.cpp embed a long text, and which one quietly spoils search.

Article: https://agmind.ai/reports/llama-cpp-embeddings-input-too-large/

- 26 December 2026, llama.cpp commit `1f1e6cb`, processor build, eight threads of a Ryzen 9 9955HX. Model: [AGmind/strizh-ru-retriever](https://huggingface.co/AGmind/strizh-ru-retriever), Q8_0.
- Search is checked on 400 questions of [mteb/RuBQRetrieval](https://huggingface.co/datasets/mteb/RuBQRetrieval) against 4,642 paragraphs: all right ones and 4,000 others, chosen with a fixed seed.
- `gguf_check.py` starts the server once per row and prints what it answers. It imports `bench_embed.py` from the [Russian search](../2026-12-26-russian-search) folder. `results/check.log` is its output: the scores, the speeds, the cosines and the answers of the server that the article quotes. The number of threads is in the script, the size of the file is the one Hugging Face shows.
