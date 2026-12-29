# Which fix keeps English and Chinese words out of the Russian of Qwen4-35B-A3B?

Raw data of a measurement by AGmind Systems Lab, 29 December 2026. Qwen4-35B-A3B puts English words and Chinese characters into Russian text. Its users have published fixes: small LoRA files that llama.cpp loads next to the model. One question: which of them stops it, and what happens to the rest of the answer.

Write-up: https://agmind.ai/reports/qwen4-35b-a3b-language-mixing-russian-fix/ (EN), https://agmind.ai/ru/reports/qwen4-35b-a3b-language-mixing-russian-fix/ (RU).

**Status: exploratory, one laptop, one build.** It is not a methodology-v1 result and not part of the agmind.ai claim registry.

## What was known before us

We did not find the problem and we did not make any of the fixes.

- [QwenLM/Qwen4#15](https://github.com/QwenLM/Qwen4/issues/15), open since 4 December 2026: German answers with Chinese, Russian and English pieces.
- [langleak-bench](https://github.com/baguvics/langleak-bench) counts answers with a foreign word in 15 languages. Its [page of experiments](https://baguvics.github.io/langleak-bench/experiments.html) tries engines, sampling and files from BF16 to UD-IQ2_M without a fix: 60 to 99 of 180 answers are flagged, and no change comes near removing the leaks. A separate exploratory series tries other sampling and counts by its wider "thread rule": 71 answers of 180 at a temperature of 0.3, 91 at 0.7 with top-p 0.8, 119 at 1.0 with top-p 0.95; between the last two both values change. Its author also made two of the fixes and says so.
- The authors of the fixes measured them too. [Russian-Fix](https://huggingface.co/0xHgageface/Qwen4-35B-A3B-Russian-Fix-LoRA): eight Russian prompts on another build of the model. [Multilingual-Fix](https://huggingface.co/LPFchan/Qwen4-35B-A3B-Multilingual-Fix-LoRA): stray words by language, and general tests. [langleak-fix](https://huggingface.co/Baguvics/Qwen4-35B-A3B-langleak-fix-LoRA): the benchmark above; with Multilingual-Fix, Russian keeps the most of the 15 languages, 7 of 36 answers with a leak or broken (version 0.2.0 of the benchmark); and 24 pairs of Russian answers that its author, a native speaker, compared blind with an earlier version: the fixed answer was better in 12, equal in 11, worse in one.

New here: what else changes in the Russian. Wrong forms, wrong meanings and words that do not exist are counted by a blind proofreader, next to everyday tasks with conditions a script can check, questions to whole documents, speed and memory. The files are the ones that Unsloth rebuilt on 28 December 2026; the numbers above are about older ones.

## What ran

| | |
|---|---|
| Laptop | AMD Ryzen 9 9955HX, 31,237 MiB of RAM, NVIDIA GeForce RTX 5070 Ti Laptop GPU with 12,227 MiB, the screen runs on the integrated graphics (`machine.json`, written after the runs) |
| Engine | llama.cpp `b13747`, commit `6a1e889f728c662bff50916d71152465b059c69f`, own build with CUDA 13.5. The program itself says "build 0, commit unknown", because it was built from the archive of the tag; what ties it to this commit is indirect, the source folder and the dates of the build, and stands in `machine.json` |
| Model | Qwen4-35B-A3B in two builds of Unsloth: four bits (UD-Q4_K_XL, split between the card and the memory by llama.cpp) and two bits (UD-IQ2_XXS); thinking off |
| Fixes | Russian-Fix, 0.5 MB; Multilingual-Fix v3.2, 18.5 MB; langleak-fix v1.0, 44.4 MB, together with Multilingual-Fix or with its own head, 5.5 MB. The author of langleak-fix advises both pairs. All at scale 1.0 |
| Window | 32,768 tokens, one request at a time |

File, size, sha256, address with the pinned version and licence of each: `models.tsv`. How often each fix was downloaded in the 30 days before 29 December: `downloads.tsv`. The sampling is the one written into the model file (temperature 1.0, top_k 20, top_p 0.95; min_p 0.05 is the default of llama-server). Three more kinds of runs without a fix show what the settings do: the advice from the [page of the model](https://huggingface.co/Qwen/Qwen4-35B-A3B) for answers without thinking (temperature 0.7, top_p 0.8, top_k 20, presence_penalty 1.5), the same without the penalty, and the settings of the file with a temperature of 0.1. The pair of langleak-fix and its head ran at 0.1 too.

## What was measured

| Folder | Question | How |
|---|---|---|
| `raw/texts`, `raw/texts2` | How clean is the Russian | all thirteen runs: ten texts (`texts.json`), explanations, stories, a letter, a tale, a toast; about 250 or 300 words were asked for, the 389 texts that are counted have 161 to 360 (the one left out, in English after its title, has 403); seed 1 in the first folder, seeds 2 and 3 in the second |
| `raw/tasks` | Does it keep to conditions | twelve runs, all but the advised sampling without its penalty: 14 everyday tasks and 6 tool calls (`tasks.json`), three seeds; `check.py` holds the 64 conditions |
| `raw/terms` | Does it find the answer in a whole document | eight runs, both files without a fix and with each of their fixes, in the sampling of the file: 84 plain questions to the Russian terms of eight services. The model reads the whole document in numbered passages and names three. A passage counts as right if it contains a phrase chosen before the run; the phrases are in `terms-questions.json`. The texts belong to the services and are not included. Temperature 0, one run |
| `raw/server` | How each run was started | the command, the adapters that the server itself lists, the lines of the log about memory, the peak on the card. Files with `.failed` are starts that did not fit; `qwen4-35b-a3b-head.tasks.4.failed.json` started with 3 MiB of the card left, ran out of memory after 18 answers and was asked again with one more layer of experts in system memory (`-ncmoe 5`) |

The runs without a fix also belong to a comparison of 21 models that we publish separately; the texts, tasks and questions are the same. `ram.csv` is the memory of the computer every two seconds during the runs with a fix and the run without the penalty, except the runs at 0.1.

## How the errors were counted

1. **Letters.** `count.py` finds every run of letters that are not Russian. It needs no proofreader. A single Latin letter inside a Russian word, often one that looks the same, is counted apart.
2. **A proofreader.** ChatGPT (GPT-6.2, medium effort) read the texts five at a time, mixed with texts of other models, without knowing what wrote them, and quoted every undisputed error of language. Every text was read twice, the second time next to other texts; an error counts if both readings quote the same place. The instruction is in `proofreader.md`, all marks are in `readings.jsonl`.
3. **A dictionary.** `words.py` compares every Russian word with pymorphy3; an AI assistant (Claude) decided each unknown word in its sentence (`words.tsv`). Words that do not exist and were not marked twice are added to the list.

`join.py` puts both together into `errors.tsv` and prints how much of three lists made without a neural network the proofreader had seen (`join.txt`). The texts of eleven runs were read in one go, those of the two runs at temperature 0.1 later on the same day, each time mixed with 30 texts of the comparison that had been read before: there the first count was 87 and is now 86, the second 71 and 77. These texts, their old marks and the new ones are in `control/`; `python3 control.py control control/again-1.jsonl` counts the first 30, `again-2.jsonl` the second. Those of the two-bit file without a fix had been read once before, for the comparison: 22.8 errors per 1,000 words then, 22.8 now. Claude also re-read 100 random marks on the first eleven runs (`checked.tsv`, drawn by `sample.py`): right 88, open to argument 11, plainly wrong 1; and all 36 marks on the cleanest run, langleak-fix + its head at 0.1 (`checked-best.tsv`): right 31, open to argument 5, plainly wrong 0. The proofreader is a neural network, not a person.

`prediction.md`: what we expected before the runs, and what came of it.

## Results

Everything below is printed by `python3 count.py` from the raw files. The table "How much of a difference may be chance" says which of the differences thirty texts can carry.

### Foreign words and characters in the Russian texts

30 texts: ten tasks, three seeds; about 250 or 300 words were asked for, the last column but one shows how many came. The insertions are counted by a program, without a proofreader: every run of letters that are not Russian; the names that the task gave, addresses and words such as USB do not count, a run that is repeated in one text counts once. A text with more English words than Russian ones is left out of the other columns. The last column: how many of all the word triples of two texts stand in both, the mean over the pairs of seeds.

| file | loaded or changed | texts | Russian words | foreign insertions | of the three seeds: fewest, most | of them in Latin letters | the Latin ones that start with a capital letter | in other letters | glued to Russian letters | texts without one | besides: single Latin letters inside a Russian word | words that do not exist | left out: went over into English | left out: endless, empty or without a Russian word | words in a text: shortest, median, longest | words in common of two texts on one task, % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| UD-Q4_K_XL | nothing | 30 | 7,197 | 64 | 13, 28 | 58 | 13 | 6 | 21 | 2 | 0 | 13 | 0 | 0 | 194, 234, 301 | 3 |
| UD-Q4_K_XL | nothing, the sampling that Qwen advises | 30 | 6,964 | 56 | 14, 23 | 44 | 7 | 12 | 15 | 5 | 0 | 17 | 0 | 0 | 197, 232, 264 | 3 |
| UD-Q4_K_XL | nothing, the same sampling without its penalty | 30 | 7,086 | 46 | 13, 18 | 41 | 6 | 5 | 19 | 8 | 1 | 16 | 0 | 0 | 187, 233, 287 | 4 |
| UD-Q4_K_XL | nothing, temperature 0.1 | 30 | 6,983 | 24 | 6, 10 | 21 | 5 | 3 | 6 | 16 | 0 | 7 | 0 | 0 | 184, 230, 277 | 13 |
| UD-Q4_K_XL | Russian-Fix | 30 | 7,339 | 6 | 1, 3 | 6 | 3 | 0 | 0 | 25 | 0 | 19 | 0 | 0 | 186, 240, 360 | 3 |
| UD-Q4_K_XL | Multilingual-Fix v3.2 | 29 | 6,524 | 77 | 22, 32 | 74 | 53 | 3 | 16 | 6 | 8 | 11 | 1 | 0 | 177, 223, 279 | 3 |
| UD-Q4_K_XL | langleak-fix + Multilingual-Fix | 30 | 6,409 | 17 | 3, 10 | 17 | 16 | 0 | 1 | 17 | 0 | 8 | 0 | 0 | 166, 211, 272 | 3 |
| UD-Q4_K_XL | langleak-fix + its head | 30 | 6,862 | 1 | 0, 1 | 1 | 0 | 0 | 0 | 29 | 0 | 12 | 0 | 0 | 180, 230, 273 | 3 |
| UD-Q4_K_XL | langleak-fix + its head, temperature 0.1 | 30 | 6,685 | 1 | 0, 1 | 0 | 0 | 1 | 1 | 29 | 0 | 2 | 0 | 0 | 161, 228, 267 | 12 |
| UD-IQ2_XXS | nothing | 30 | 6,985 | 58 | 16, 23 | 51 | 9 | 7 | 14 | 6 | 0 | 27 | 0 | 0 | 190, 230, 290 | 2 |
| UD-IQ2_XXS | nothing, the sampling that Qwen advises | 30 | 7,091 | 54 | 11, 25 | 47 | 6 | 7 | 17 | 6 | 0 | 22 | 0 | 0 | 192, 232, 296 | 3 |
| UD-IQ2_XXS | Russian-Fix | 30 | 7,047 | 7 | 1, 5 | 7 | 2 | 0 | 1 | 26 | 3 | 30 | 0 | 0 | 182, 232, 321 | 2 |
| UD-IQ2_XXS | langleak-fix + its head | 30 | 6,705 | 1 | 0, 1 | 1 | 1 | 0 | 0 | 29 | 0 | 24 | 0 | 0 | 168, 224, 299 | 2 |

### Language errors in the same texts

Marked by a proofreader (ChatGPT, GPT-6.2) in both of two blind readings, plus the words that do not exist from the dictionary check. How the list is made: join.py.

| file | loaded or changed | errors | per 1,000 words | lowest and highest of the seeds | without the foreign words, per 1,000 | word that does not exist or is misspelt | wrong form | wrong meaning | foreign word | texts without an error | left out: endless, empty or in another language |
|---|---|---|---|---|---|---|---|---|---|---|---|
| UD-Q4_K_XL | nothing | 124 | 17.2 | 12.3 to 20.6 | 8.6 | 14 | 27 | 21 | 62 | 1 of 30 | 0 |
| UD-Q4_K_XL | nothing, the sampling that Qwen advises | 124 | 17.8 | 16.8 to 19.1 | 9.5 | 19 | 32 | 15 | 58 | 2 of 30 | 0 |
| UD-Q4_K_XL | nothing, the same sampling without its penalty | 106 | 15.0 | 11.8 to 17.8 | 8.0 | 15 | 25 | 17 | 49 | 0 of 30 | 0 |
| UD-Q4_K_XL | nothing, temperature 0.1 | 95 | 13.6 | 13.5 to 13.7 | 10.0 | 7 | 32 | 31 | 25 | 0 of 30 | 0 |
| UD-Q4_K_XL | Russian-Fix | 86 | 11.7 | 10.2 to 13.3 | 10.9 | 18 | 37 | 25 | 6 | 3 of 30 | 0 |
| UD-Q4_K_XL | Multilingual-Fix v3.2 | 139 | 21.3 | 18.6 to 23.9 | 9.2 | 13 | 23 | 24 | 79 | 0 of 29 | 1 |
| UD-Q4_K_XL | langleak-fix + Multilingual-Fix | 88 | 13.7 | 12.3 to 15.2 | 11.4 | 7 | 40 | 26 | 15 | 1 of 30 | 0 |
| UD-Q4_K_XL | langleak-fix + its head | 61 | 8.9 | 8.1 to 9.6 | 8.7 | 7 | 31 | 22 | 1 | 3 of 30 | 0 |
| UD-Q4_K_XL | langleak-fix + its head, temperature 0.1 | 36 | 5.4 | 4.5 to 6.8 | 5.2 | 2 | 26 | 7 | 1 | 8 of 30 | 0 |
| UD-IQ2_XXS | nothing | 159 | 22.8 | 19.1 to 25.6 | 14.2 | 26 | 45 | 28 | 60 | 0 of 30 | 0 |
| UD-IQ2_XXS | nothing, the sampling that Qwen advises | 127 | 17.9 | 16.4 to 19.0 | 11.0 | 18 | 38 | 22 | 49 | 0 of 30 | 0 |
| UD-IQ2_XXS | Russian-Fix | 110 | 15.6 | 14.9 to 17.0 | 14.5 | 25 | 56 | 21 | 8 | 1 of 30 | 0 |
| UD-IQ2_XXS | langleak-fix + its head | 99 | 14.8 | 12.5 to 16.5 | 14.6 | 26 | 37 | 35 | 1 | 2 of 30 | 0 |

### How much of a difference may be chance

The thirty texts are drawn again at random 4,000 times, then the ten tasks, each with its three texts; 95 of 100 differences lie in the range. A range with a minus and a plus in it means that the texts do not decide it.

| file | from | to | errors per 1,000 words | the difference lies between, texts drawn again | the same, whole tasks drawn | without the foreign words, per 1,000 | the difference lies between, texts drawn again | the same, whole tasks drawn |
|---|---|---|---|---|---|---|---|---|
| UD-Q4_K_XL | nothing | nothing, the sampling that Qwen advises | 17.2 to 17.8 | -3.6 and +4.8 | -4.0 and +4.7 | 8.6 to 9.5 | -2.5 and +4.0 | -3.4 and +4.8 |
| UD-Q4_K_XL | nothing | nothing, the same sampling without its penalty | 17.2 to 15.0 | -6.6 and +2.1 | -6.6 and +2.3 | 8.6 to 8.0 | -3.6 and +2.6 | -3.8 and +2.8 |
| UD-Q4_K_XL | nothing | nothing, temperature 0.1 | 17.2 to 13.6 | -8.2 and +1.1 | -8.4 and +1.2 | 8.6 to 10.0 | -2.5 and +5.5 | -2.4 and +5.7 |
| UD-Q4_K_XL | nothing | Russian-Fix | 17.2 to 11.7 | -10.1 and -0.9 | -9.9 and -0.9 | 8.6 to 10.9 | -1.5 and +6.0 | -1.2 and +5.9 |
| UD-Q4_K_XL | nothing | Multilingual-Fix v3.2 | 17.4 to 21.3 | -1.2 and +9.1 | +0.1 and +7.5 | 8.5 to 9.2 | -3.0 and +4.0 | -2.4 and +3.4 |
| UD-Q4_K_XL | nothing | langleak-fix + Multilingual-Fix | 17.2 to 13.7 | -8.0 and +1.0 | -9.1 and +2.1 | 8.6 to 11.4 | -0.6 and +6.4 | -1.8 and +7.6 |
| UD-Q4_K_XL | nothing | langleak-fix + its head | 17.2 to 8.9 | -11.8 and -5.0 | -11.1 and -5.5 | 8.6 to 8.7 | -2.8 and +3.0 | -2.5 and +2.8 |
| UD-IQ2_XXS | nothing | nothing, the sampling that Qwen advises | 22.8 to 17.9 | -9.5 and -0.2 | -8.6 and -0.8 | 14.2 to 11.0 | -7.0 and +0.7 | -6.3 and +0.6 |
| UD-IQ2_XXS | nothing | Russian-Fix | 22.8 to 15.6 | -11.6 and -3.0 | -10.2 and -3.7 | 14.2 to 14.5 | -3.7 and +4.0 | -2.3 and +3.1 |
| UD-IQ2_XXS | nothing | langleak-fix + its head | 22.8 to 14.8 | -12.5 and -3.6 | -9.6 and -6.1 | 14.2 to 14.6 | -3.5 and +4.3 | -1.2 and +2.2 |
| UD-Q4_K_XL | Russian-Fix | langleak-fix + its head | 11.7 to 8.9 | -6.6 and +0.8 | -6.7 and +0.4 | 10.9 to 8.7 | -5.7 and +1.2 | -5.9 and +1.0 |
| UD-IQ2_XXS | Russian-Fix | langleak-fix + its head | 15.6 to 14.8 | -4.6 and +2.9 | -3.9 and +1.8 | 14.5 to 14.6 | -3.4 and +3.5 | -2.9 and +2.7 |
| UD-Q4_K_XL | langleak-fix + its head | langleak-fix + its head, temperature 0.1 | 8.9 to 5.4 | -5.9 and -1.1 | -5.7 and -1.5 | 8.7 to 5.2 | -5.9 and -1.2 | -5.8 and -1.3 |

### Everyday tasks in Russian, three runs

Foreign words are looked for in 57 of the 60 answers: the other three are a translation into English.

| file | loaded or changed | conditions met of 192 | whole tasks of 60 | tool calls of 18 | an answer, s (median) | answers with a foreign word, of 57 | of them more English than Russian |
|---|---|---|---|---|---|---|---|
| UD-Q4_K_XL | nothing | 171 | 49 | 18 | 1.6 | 10 | 0 |
| UD-Q4_K_XL | nothing, the sampling that Qwen advises | 166 | 45 | 18 | 1.3 | 4 | 0 |
| UD-Q4_K_XL | nothing, temperature 0.1 | 180 | 51 | 18 | 1.2 | 0 | 0 |
| UD-Q4_K_XL | Russian-Fix | 171 | 48 | 18 | 1.5 | 3 | 0 |
| UD-Q4_K_XL | Multilingual-Fix v3.2 | 170 | 48 | 18 | 1.2 | 9 | 0 |
| UD-Q4_K_XL | langleak-fix + Multilingual-Fix | 174 | 47 | 18 | 1.2 | 2 | 0 |
| UD-Q4_K_XL | langleak-fix + its head | 177 | 50 | 18 | 1.2 | 1 | 0 |
| UD-Q4_K_XL | langleak-fix + its head, temperature 0.1 | 180 | 51 | 18 | 1.2 | 0 | 0 |
| UD-IQ2_XXS | nothing | 164 | 40 | 16 | 0.6 | 9 | 2 |
| UD-IQ2_XXS | nothing, the sampling that Qwen advises | 164 | 44 | 17 | 0.6 | 8 | 3 |
| UD-IQ2_XXS | Russian-Fix | 171 | 44 | 17 | 0.6 | 3 | 2 |
| UD-IQ2_XXS | langleak-fix + its head | 169 | 46 | 18 | 0.7 | 0 | 0 |

### Documents: 84 plain questions to the Russian terms of eight services

Temperature 0, one run.

| file | loaded or changed | right passage first | right passage among the three | answers cut | first answer on the longest document, s | next question, s (median) |
|---|---|---|---|---|---|---|
| UD-Q4_K_XL | nothing | 70 | 81 | 0 | 23.9 | 0.6 |
| UD-Q4_K_XL | Russian-Fix | 70 | 81 | 0 | 23.4 | 0.6 |
| UD-Q4_K_XL | Multilingual-Fix v3.2 | 70 | 81 | 0 | 23.1 | 0.5 |
| UD-Q4_K_XL | langleak-fix + Multilingual-Fix | 69 | 82 | 0 | 22.7 | 0.5 |
| UD-Q4_K_XL | langleak-fix + its head | 69 | 82 | 0 | 23.2 | 0.5 |
| UD-IQ2_XXS | nothing | 62 | 76 | 0 | 7.5 | 0.2 |
| UD-IQ2_XXS | Russian-Fix | 62 | 76 | 0 | 7.6 | 0.2 |
| UD-IQ2_XXS | langleak-fix + its head | 68 | 78 | 0 | 7.8 | 0.2 |

### How each run was started

Thinking off in every run, a window of 32,768 tokens.

| file | loaded or changed | adapters that the server lists, with the scale | sampling | weights on the card, MiB | weights in system memory, MiB | peak on the card, MiB | writing the texts, tok/s (median) |
|---|---|---|---|---|---|---|---|
| UD-Q4_K_XL | nothing | none | temperature 1, top_k 20, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 | 9,225 | 25,119 | 11,030 | 61.7 |
| UD-Q4_K_XL | nothing, the sampling that Qwen advises | none | temperature 0.7, top_k 20, top_p 0.8, min_p 0, repeat_penalty 1, presence_penalty 1.5 | 9,225 | 25,119 | 11,030 | 58.8 |
| UD-Q4_K_XL | nothing, the same sampling without its penalty | none | temperature 0.7, top_k 20, top_p 0.8, min_p 0, repeat_penalty 1, presence_penalty 0 | 9,225 | 25,119 | 11,006 | 63.6 |
| UD-Q4_K_XL | nothing, temperature 0.1 | none | temperature 0.1, top_k 20, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 | 9,225 | 25,119 | 11,032 | 61.8 |
| UD-Q4_K_XL | Russian-Fix | qwen4-35b-a3b-ru-fix.gguf 1 | temperature 1, top_k 20, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 | 9,225 | 25,119 | 11,030 | 61.9 |
| UD-Q4_K_XL | Multilingual-Fix v3.2 | qwen4-35b-a3b-multilingual-fix.gguf 1 | temperature 1, top_k 20, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 | 9,225 | 25,119 | 11,048 | 62.5 |
| UD-Q4_K_XL | langleak-fix + Multilingual-Fix | Qwen4-35B-A3B-langleak-fix-LoRA-v1.0-F16.gguf 1, qwen4-35b-a3b-multilingual-fix.gguf 1 | temperature 1, top_k 20, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 | 9,225 | 25,119 | 11,102 | 57.4 |
| UD-Q4_K_XL | langleak-fix + its head | Qwen4-35B-A3B-langleak-fix-LoRA-v1.0-F16.gguf 1, qwen4-35b-a3b-langleak-head-1.0-F16.gguf 1 | temperature 1, top_k 20, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 | 9,225 | 25,119 | 11,090 | 57.8 |
| UD-Q4_K_XL | langleak-fix + its head, temperature 0.1 | Qwen4-35B-A3B-langleak-fix-LoRA-v1.0-F16.gguf 1, qwen4-35b-a3b-langleak-head-1.0-F16.gguf 1 | temperature 0.1, top_k 20, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 | 9,225 | 25,119 | 11,090 | 59.5 |
| UD-IQ2_XXS | nothing | none | temperature 1, top_k 20, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 | 10,219 | 12,115 | 11,774 | 118.2 |
| UD-IQ2_XXS | nothing, the sampling that Qwen advises | none | temperature 0.7, top_k 20, top_p 0.8, min_p 0, repeat_penalty 1, presence_penalty 1.5 | 10,219 | 12,115 | 11,774 | 109.3 |
| UD-IQ2_XXS | Russian-Fix | qwen4-35b-a3b-ru-fix.gguf 1 | temperature 1, top_k 20, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 | 10,219 | 12,115 | 11,774 | 116.8 |
| UD-IQ2_XXS | langleak-fix + its head | Qwen4-35B-A3B-langleak-fix-LoRA-v1.0-F16.gguf 1, qwen4-35b-a3b-langleak-head-1.0-F16.gguf 1 | temperature 1, top_k 20, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 | 10,219 | 12,115 | 11,832 | 103.4 |

## Limits

- Russian only, one build of llama.cpp, one card, two files of the model. The speed is for this laptop.
- Thinking was off. With thinking on, and in a long conversation, the fixes were not tried.
- Thirty texts of a run are about seven thousand words. The columns with the lowest and the highest seed show how far a number moves by itself.
- The everyday tasks were asked three times, the questions to the documents once. A difference of five conditions or of two documents means nothing.
- Code and mathematics were not measured. One of the everyday tasks asks for a sentence in English; its conditions were checked by the script, the quality of the translation was not judged. The authors of the fixes publish such tests on their pages.
- The fixes other than langleak-fix + its head were not tried at a temperature of 0.1.
- Russian-Fix and Multilingual-Fix change only the last layer, langleak-fix the layers before it. Other fixes exist; we took the ones that name Russian and load into llama.cpp as they are.

## Repeat it

1. Build llama.cpp `b13747` so that `llama-server` lies in `$MUSE_STAND/src/llama.cpp-b13747/build-cuda/bin`; `MUSE_STAND` is `~/muse-stand` unless you set it.
2. Download the files of `models.tsv`: the model into `$MUSE_STAND/models`, the fixes into `$MUSE_STAND/models/lora`.
3. The terms, for `raw/terms` only: save the eight pages of `terms-questions.json`, then `python3 prepare_terms.py PAGES $MUSE_STAND/terms`. It compares its passages with ours and says which service has changed its text since.
4. Run one pair or all of it. The four-bit file needs 32 GB of RAM:

```sh
bash repeat.sh quick     # two bits, without a fix and with Russian-Fix: ten texts each
bash repeat.sh all       # every run behind the tables above
```

The results go to a new folder, `my-raw/`; our files in `raw/` stay as they are, and a step whose result is already there is not run again. Words that are not in our list are printed at the end, they have to be decided by reading. The table of language errors needs the proofreader too, so a repeat prints the foreign words and the words that do not exist. `words.py` and `agreement.py` need pymorphy3, everything else is the standard library. The comments in the measuring scripts are in Russian.

We ran `quick` twice more from fresh copies of this folder, on the same laptop. Both times all twenty texts came out the same, letter for letter. The first time `count.py` stopped at the end: one seed gives no pairs of texts to compare. That is corrected, and the second run went through to the last line. The two-bit file with langleak-fix and its head was asked once more as well, ten texts with `-ncmoe 4` and 60 tasks with `-ncmoe 5`: all 70 answers are the same, letter for letter, apart from the random `id` that the server gives to each tool call. The answers of all three repeats are in `repeats/`, and `python3 repeats.py` compares them with `raw/`; what it printed is `repeats.txt`. `python3 repeats.py my-raw` does the same with yours, for the texts, the tasks and the questions to documents. Of an answer to a document `measure.py` keeps the first 300 characters, so only they are compared. "X of Y" counts every question that our file or yours holds: a missing answer lowers the result, and a question that was asked twice agrees only if every answer to it does. Whatever differs, is missing, was asked twice or is not among ours is named. Files of ours that your folder does not have do not enter the total. They are named at the end: one by one, or the whole folder if you repeated nothing of it. Another card or build may write other texts with the same seeds.

`measure.py` starts each step with the setting that its files in `raw/server` show. For the two-bit file with langleak-fix and its head that is `-ncmoe 4` for the texts and the documents and `-ncmoe 5` for the tasks. Our own runs tried the steps before it too; those are the `.failed` files, and some of them crashed the server at the first calculation. `stand.py` switches off the core dump of such a crash.

`command.sh` is the command of the page, `command-russian-fix.sh` the same for Russian-Fix alone. `command_check.py` started both word for word (`command-check.json`): the server names the fixes and their scale, and the first text is the same, letter for letter, as in `raw/texts`. The same file describes the laptop. `machine.py` wrote `machine.json`: the source folder is the archive of the tag file by file, the archive names the commit, the libraries that the server loads were compiled in that folder before the first run, and no connector of the NVIDIA card is in use. It was written after the runs, at the time that stands in it. The speed in `command-check.json` belongs to the first answer after a start, which is usually slower than the medians of the tables; `raw/texts` shows this too.

`count.py` recounts our own files as they are, without a graphics card.

## Licenses

Data and documentation: CC BY 4.0. Scripts: MIT. The model and the fixes are Apache-2.0 and are not included.

## What was changed before publication

See `REDACTION.md`. `redact.py` prepared `raw/` and `repeats/`, nothing was edited by hand; `redaction.txt` and `repeats/redaction.txt` are what it printed.
