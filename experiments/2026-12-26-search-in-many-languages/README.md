# Search models in 122 language variants

The same 900 questions in every language and 488 passages (499, 500 and 493 in Bengali, Hindi and Nepali typed in Latin letters), so the languages can be compared with each other.

Articles: [the table](https://agmind.ai/reports/embedding-models-122-languages/), [Armenian](https://agmind.ai/reports/armenian-embedding-model/), [Georgian](https://agmind.ai/reports/georgian-embedding-model/), [Kazakh](https://agmind.ai/reports/kazakh-embedding-model/), [Uzbek](https://agmind.ai/reports/uzbek-embedding-model/), [the prefixes of multilingual-e5](https://agmind.ai/reports/multilingual-e5-query-passage-prefix/).

## Conditions

- 26 December 2026. Data: [facebook/belebele](https://huggingface.co/datasets/facebook/belebele), CC BY-SA 4.0. A question is the query, the passage it was written for is the only right answer.
- Armenian also on the gold set of ArmBench, [Metric-AI/retrieval_dataset_hye](https://huggingface.co/datasets/Metric-AI/retrieval_dataset_hye), Apache-2.0: 184 questions with a right passage, 5,055 passages in the pool.
- Every text is read up to the limit of the model itself, at most 2,048 tokens: 512 for multilingual-e5, 256 and 128 for the two MiniLM models. `cut_passages` counts the texts that did not fit. Prefixes as in the model cards, fp16 on an RTX 5070 Ti Laptop GPU.
- The prefix test runs three sizes of multilingual-e5 in six ways: as the card asks, without prefixes, one prefix on both sides (two ways), a prefix forgotten on one side (two ways). Same texts, cut at 512 tokens, plus the Russian and the Armenian set of the other tests.
- "As people type" is made by a rule, `typed.py`: Armenian and Georgian in Latin letters, Kazakh with the letters of a Russian keyboard, Uzbek in Cyrillic. "Every writer in their own way" gives each of the 900 questions a random spelling out of the usual ones. Real messages will be messier. The Latin questions of ArmBench come from the set itself.
- A repeated run gives the same places. Other neighbours in a batch give slightly other vectors in half precision: when bge-m3 was run again with other batches, the number of first places changed by one question of 900 in 24 of 122 languages, and nDCG@10 moved by 0.0008 at most. The files here come from the second run. Qwen3-Embedding-0.6B still shows the same effect on English: 836 first places in `results/languages`, 835 in `results/cross`.

## Files

- `bench_languages.py`: one language after another. `cross.py`: questions in one language, passages in another, Uzbek in two alphabets. `armbench.py`: the Armenian gold set. `typed.py`: the spelling rules and the test with them.
- `results/languages/*.json`: for every language the place of the right passage for each of the 900 questions, tokens per passage, passages that were cut.
- `results/typed`, `results/cross`: every condition with its scores and `rank`, the place of the right passage for each of the 900 questions. `results/armbench`: the scores and, for each of the 184 questions, whether the first passage was right. `results/typed/words.json`: how many words a simple rule turns back exactly.
- `arm_rule.py`, `results/arm_rule.json`: the Latin questions of ArmBench turned back to Armenian letters by the rule of `typed.py` before the search, four models. The rule was written before this test and not tuned on it; it restores 594 of 1,364 words exactly.
- `prefixes.py`, `results/prefixes`: the prefix test. The `.npz` files hold the place of the right passage, language by question, one array for every way.
- `board_check.py`, `board_cut.py`: our numbers next to the public board of ArmBench. The board itself is not copied: `model_results.json` of the space [Metric-AI/ArmBench-TextEmbed](https://huggingface.co/spaces/Metric-AI/ArmBench-TextEmbed) goes into `data/armbench-board`.
- `count.py`: counts the table again, no packages needed. `python3 count.py kaz_Cyrl uzn_Latn` prints two languages, `python3 count.py prefixes` counts the prefix table (this one needs numpy). `python3 count.py page hy` prints the tables of the page about Armenian; `ka`, `kk` and `uz` work the same way.
