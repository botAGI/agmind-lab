# A small search model for one language, trained on a laptop

One script, four languages: Armenian, Georgian, Kazakh and Uzbek. Only the texts, the list of letters and the spelling rule change.

Article: https://agmind.ai/reports/train-search-model-any-language/

## The recipe

1. `prep`: open Wikipedia (2023-11-01, CC BY-SA 3.0) becomes 200,000 pairs of a query and its paragraph: a sentence taken out of the paragraph, a few of its words, or the title with the section heading.
2. `teach`: [BAAI/bge-m3](https://huggingface.co/BAAI/bge-m3) (MIT) reads every text once.
3. `trim`: [intfloat/multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small) (MIT) keeps only the word pieces that this language and Russian use.
4. `train`: six of the twelve layers stay, six epochs, batches of 256 (781 full batches an epoch, the last 64 pairs are left out). The student learns to order the paragraphs of a batch as the teacher does. Each query has a 35% chance to go in the way people type it (in Uzbek that means Cyrillic with a 60% chance and Latin letters without the apostrophes with a 40% chance); the dictionary of `trim` keeps the pieces such spellings need.
5. `dev`: 2,000 held-out pairs decide which variant to keep. Belebele and ArmBench are only for the final test.

## Files

- `train_lang.py`: all five steps. `typed.py`: how people type. `bench_languages.py`, `armbench.py`, `speed.py`: the tests.
- `results/*/train.json`: settings, steps, seconds, parameters. `results/*/log.txt`: the log with the scores.
- The scores of the finished models next to other models are in [search in many languages](../2026-12-26-search-in-many-languages), folders `results/typed`, `results/cross` and `results/armbench`.
- `results/speed`: passages a second and milliseconds per question on the card and on eight processor threads.
- `results/gguf`: the converted files against the weights, 900 questions and 488 passages of the test: cosine and the share of right first results. `results/card-examples.txt`: the example from every model card, run word for word.
- `count.py`: prints minutes, sizes, memory and speeds of the article from these records, no packages needed.

The clean version of the script, with downloads, a converter for llama.cpp and tests: [AGmind-ML/strizh-any-language](https://github.com/botAGI/AGmind-ML/tree/main/strizh-any-language). The weights, MIT: [Armenian](https://huggingface.co/AGmind/strizh-hy-retriever), [Georgian](https://huggingface.co/AGmind/strizh-ka-retriever), [Kazakh](https://huggingface.co/AGmind/strizh-kk-retriever), [Uzbek](https://huggingface.co/AGmind/strizh-uz-retriever).
