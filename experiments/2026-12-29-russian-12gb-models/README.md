# Which local model writes Russian on a 12 GB graphics card? 26 models on one laptop

Raw data of a measurement by AGmind Systems Lab, 29 and 30 December 2026. One question: if the card has 12 GB and the work is in Russian, which GGUF file should be on it.

Write-up: https://agmind.ai/reports/local-llm-russian-12gb-gpu/ (EN), https://agmind.ai/ru/reports/local-llm-russian-12gb-gpu/ (RU).

**Status: exploratory, one laptop, one build.** It is not a methodology-v1 result and not part of the agmind.ai claim registry.

## What was known before us

- [RuQualBench](https://github.com/kristaller486/RuQualBench) counts language errors in Russian answers with a neural network as the judge and has a [table](https://huggingface.co/spaces/kristaller486/RuQualBench) of 56 models (read on 29 December 2026). Counting errors this way is not our idea. Five of our models are in it: Gemma 4 26B A4B, Gemma 4 12B and Qwen3.8-27B in BF16, Inkling 2 Mini and Qwen4-35B-A3B in NVFP4, files that do not fit into 12 GB. There too the two Gemma 4 models make the fewest errors of the five, Qwen4-35B-A3B and Inkling 2 Mini the most. Its numbers cannot be compared with ours: the errors are weighted and counted per 1,000 tokens, not words. Its Muse Glimmer is another version than ours.
- A [comparison on Habr](https://habr.com/ru/articles/1116306/) (5 December 2026) ran 12 GGUF files on an 11 GB card. One of its ten categories is Russian text. In its table eight of the 12 have 100% there, three 92% and Qwen4-35B-A3B in Q4_K_M 60%. The text of the same article says otherwise about Qwen4: its Russian got 100%, and the 60% are its result in finding a fact in a long text.
- A [second one](https://habr.com/ru/articles/1124210/) (24 December 2026) let its author choose the best Russian retelling and translation blind, on a computer with more memory.
- Russian guides name other models too (read on 29 and 30 December 2026). axdigital, «Локальный ИИ на ПК в 2026: Ollama и лучшие модели на русском», scored the models in its own tests of May 2026: Qwen2.5-14B 92 points of 100, Vikhr-Nemo 12B 90, Gemma 4 not on the scale yet; the text of the same article says that on purely textual tasks the style and the grammar of Vikhr-Nemo are better than Qwen's; the texts and the counts are not shown. nixlife, «Локальные нейросети на ПК в 2026: Ollama, LM Studio, какая модель пойдёт», recommends Qwen 3.5 9B for 8 GB and Gemma 4 12B for 12 GB. Zerocoder, «Gemma или Qwen: сравнение локальных моделей» (15 October 2026), calls Qwen more predictable for Russian, quoting a test of another site that we have not read. electrikman, «Лучшие локальные LLM для 8, 12, 16 и 24 ГБ VRAM в 2026 году», says that no model can be called the best for Russian without a separate test.
- That YandexGPT 5 Lite does not call tools [was written on Habr](https://habr.com/ru/articles/920400/) in 2025. The same article says that Saiga does, without naming the version; in the file of Saiga that we ran the template has no place for tools.

New here: the very files that fit into 12 GB are read, with the errors listed one by one, next to a task with whole documents, everyday tasks with conditions a script can check, speed and memory, all on the same card.

## What ran

| | |
|---|---|
| Laptop | AMD Ryzen 9 9955HX, 31,237 MiB of RAM, NVIDIA GeForce RTX 5070 Ti Laptop GPU with 12,227 MiB, the screen runs on the integrated graphics; the model files lie on an NVMe drive (`machine.json`) |
| Engine | llama.cpp `b13747`, commit `6a1e889f728c662bff50916d71152465b059c69f`, own build with CUDA 13.5. The program itself says "build 0, commit unknown", because it was built from the archive of the tag; what ties it to this commit is in `machine.json` |
| Models | 26 models, 21 of them in `raw/` and five in `extra/`; two of them are builds of the same Gemma 4 12B; file, size, sha256, address with the pinned version and licence of each in `models.tsv` |
| Window | 32,768 tokens for everyone, one request at a time |

The file is Q4_K_M where it fits, a 2-bit or 3-bit build where it does not; gpt-oss-20b comes in its own MXFP4 and the QAT build of Gemma 4 12B in Q4_0. The table "How each model ran" gives the flags, the thinking switch and the sampling of each. Six more files run only in `extra/`: Qwen4-35B-A3B in four bits and five models made for Russian or trained further for it.

## What was measured

| Folder | Question | How |
|---|---|---|
| `raw/texts`, `raw/texts2` | How clean is the Russian | ten texts (`texts.json`): explanations, stories, a letter, a tale, a toast; about 250 or 300 words were asked for, the 628 texts that are counted have 48 to 514; seed 1 in the first folder, seeds 2 and 3 in the second. The sampling is the one written into the model file, or the default of llama-server where there is none |
| `raw/terms` | Does it find the answer in a whole document | 84 plain questions to the Russian terms of eight services. The model reads the whole document in numbered passages and names three. A passage counts as right if it contains a phrase chosen before the run; the phrases are in `terms-questions.json`. The texts belong to the services and are not included. Temperature 0, one run |
| `raw/tasks` | Does it keep to conditions | 14 everyday tasks and 6 tool calls, three seeds; `tasks.json` holds them and their 64 conditions, `check.py` checks these |
| `raw/caps` | What happens in capital letters | copy 100 lines in capitals and unchanged, write 30 notices in capitals and in ordinary letters (`caps.json`), temperature 0. Only words that do not exist are counted here, by the dictionary: a real word in the wrong place does not show |
| `raw/think` | Does thinking help | the tasks of `raw/tasks` once more with thinking on, for twelve models that have a switch or a level of it: `reasoning_effort` high for Muse Glimmer and gpt-oss-20b, 0.9 for Inkling 2 Mini, `enable_thinking` for the rest. Up to 16,000 tokens per answer |
| `extra/` | Do other settings, a larger file or models made for Russian change the order | five checks, described below. The folder is laid out like `raw/` and has its own readings and its own list of errors; `extra/ram.csv` is the memory of the computer every two seconds (`ram.py`), only during the first two checks, on 29 December from 11:51 to 12:59 |
| `raw/server` | How each of them was started | the command, the lines of the log about memory, the peak on the card. Files with `.failed` are starts that did not fit |
| `raw/first-try` | What went wrong | the first runs of two models whose thinking cannot be switched off: the limit of 200 tokens cut every answer about a document, the limits of 2,000 and 3,000 cut a few of the tasks and texts. They are in no table. One more run, LFM2.5 on the documents, was thrown away and repeated: by our mistake other requests had reached the same server (`prediction.md`, 07:14) |

## How the errors were counted

1. **A proofreader.** ChatGPT (GPT-6.2, medium effort) read the texts up to five at a time without the names of the models and quoted every undisputed error of language: a word that does not exist or is misspelt, a wrong form, a word that makes no sense in its place, a foreign word instead of a Russian one. Commas, style and facts were not to be marked. Every text was read twice, the second time next to other texts; an error counts if both readings quote the same place. The instruction word for word is in `proofreader.md`, all marks are in `readings.jsonl`.
2. **A dictionary.** `words.py` compares every Russian word with pymorphy3. The dictionary does not know every real word, so an AI assistant (Claude) decided each unknown one in its sentence: `words.tsv`, in doubt for the model. Words that do not exist and were not marked twice are added to the list.
3. **Checks of the proofreader.** Three lists are made without a neural network: the words of the dictionary, the neighbouring words that do not agree (`agreement.py`), and the places with two alphabets in one word or with Chinese, Japanese or Korean letters. `join.py` puts everything together into `errors.tsv` and prints how much of the three lists the proofreader had seen (`join.txt`, `extra/join.txt`): of the words that do not exist it had marked twice 200 of 270 in the main reading and 127 of 181 in the later ones, together 327 of 451. Places of the third list that were not marked twice are not in the count, `python3 join.py --missed` shows them: two of Qwen4, one of Gemma 4 12B. Claude also re-read 100 random marks (`checked.tsv`, `python3 join.py --sample 100` draws the same ones): 83 are right, 17 can be argued about, none are plainly wrong.

The proofreader is a neural network, not a person, and gpt-oss-20b is made by the company that makes the proofreader.

The errors of language were counted in the texts only, not in the answers with thinking on.

Two texts are left out of these counts and shown apart: a toast of Qwen3-VL-8B that repeats itself until the limit of tokens, and a recipe of Inkling 2 Mini that came out empty, because the model left it in its thinking.

## The five checks in `extra/`

**The settings.** The main runs take the sampling from the model file, or the default of llama-server where the file has none. That is what you get when you download a file and start it. But the pages of nine models advise something else for answers without thinking or for ordinary tasks (read on 29 December 2026). These nine wrote the texts and did the tasks once more with that advice; `min_p` is 0 in all of them, because the pages say 0 or nothing.

| Models | Advice on the page of the model |
|---|---|
| [Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B), [Qwen3.8-27B](https://huggingface.co/Qwen/Qwen3.8-27B), [Qwen3.5-9B](https://huggingface.co/Qwen/Qwen3.5-9B) | temperature 0.7, top_p 0.8, top_k 20, presence_penalty 1.5 |
| [Qwen3-14B](https://huggingface.co/Qwen/Qwen3-14B), [Qwen3-4B](https://huggingface.co/Qwen/Qwen3-4B) | temperature 0.7, top_p 0.8, top_k 20 |
| [Qwen3-VL-8B](https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct) | for text: temperature 1.0, top_p 1.0, top_k 40, presence_penalty 2.0 (its `generation_config.json` holds what the page names for pictures: 0.7, 0.8, 20) |
| [Ornith-1.5-9B](https://huggingface.co/ornith-ai/Ornith-1.5-9B) | for general tasks: temperature 1.0, top_p 0.95, top_k 20, presence_penalty 1.5 (the page describes a model that thinks by default; ours answered without thinking) |
| [T-lite 2.1](https://huggingface.co/t-tech/T-lite-it-2.1) | temperature 0.7, top_p 0.8, top_k 20, presence_penalty 1.0 |
| [Ministral 3 8B](https://huggingface.co/mistralai/Ministral-3-8B-Instruct-2512) | "temperature below 0.1 for daily-driver and production environments"; ran with 0.05 |

The pages of the other twelve gave this check nothing else to try. The pages of Gemma 4 and Muse Glimmer name temperature 1.0, top_p 0.95 and top_k 64, and the same three stand in their files. The page of LFM2.5 names temperature 0.1, top_k 50 and a repetition penalty of 1.05; our run had them from the file. The page of Inkling 2 Mini names no sampling, its `generation_config.json` has temperature 1.0, as our run had. Qwen2.5 has temperature 0.7, top_p 0.8, top_k 20 and a repetition penalty of 1.05 in `generation_config.json`, but not on its page and not in the file we ran, so the server took its defaults. The page of Llama 3.1 is closed to us; the [copy of its `generation_config.json`](https://huggingface.co/unsloth/Meta-Llama-3.1-8B-Instruct/blob/main/generation_config.json) at Unsloth has temperature 0.6 and top_p 0.9. The file we ran does not carry them, so here too the server took its defaults. On the pages of GigaChat 3.1, GLM-4 and gpt-oss-20b we found no advice about the sampling; GigaChat's examples of requests use temperature 0.

**A low temperature.** Ministral's advice, a temperature below 0.1, is unlike all the others. To see what a low temperature does to the Russian of other models, seven of them wrote the texts and did the tasks once more with everything as in the main folder except `--temp 0.1`: the ones that lead the table of errors with an ordinary file, and three of the middle that take 6 to 9 GB (`<model>-cold`). This was decided after the results of the first two checks were known. Muse Glimmer always thinks; it ran at `low`, as in the main folder, the other six without thinking.

**The squeezing.** Two guides of December 2026 ([one](https://localaimaster.com/blog/mistral-5-nano-local-setup), [two](https://botmonster.com/ai/mistral-5-nano-runs-on-an-old-gaming-gpu-plus-64-gb-of-ram/)) send owners of 32 GB of RAM to Qwen4-35B-A3B. With that much memory it does not have to be the two-bit file. The four-bit one does not fit on the card, llama.cpp keeps a part of it in system memory. It did the texts, the tasks and the documents with the sampling of the file (`qwen4-35b-a3b-4bit`), and the texts and the tasks with the advice from the page as well (`qwen4-35b-a3b-4bit-advised`).

**Thinking and a low temperature together.** Thinking helped with exact conditions, 0.1 with the Russian. Whoever reads both will switch on both, so the tasks of `raw/think` were asked once more with `--temp 0.1`, of the five models that have been run both ways (`extra/think`).

The texts of these checks were proofread after those of the main folder, by the same proofreader and in the same way. 30 texts of the main folder went into the same packs: 87 errors then, 86 now, 79 of them in the same places (`extra/control.txt`). The texts of these seven models at 0.1 were read after that, with 30 other texts of the main folder: 71 then, 77 now, 69 in the same places (`extra/control-cold.txt`).

**Models made for Russian.** In the main folder only GigaChat 3.1 10B and T-lite 2.1 are of this kind, while Russian guides send their readers to others. On 30 December five more ran: much downloaded ones on Hugging Face that fit on the card and that this build loads. They are not the five most downloaded: RuadaptQwen3-4B, QVikhr-3-4B and Saiga Nemo 12B, for example, have more downloads than some of these and were not tried.

| Model | Made from | Downloads of the page in 30 days, 30 December 2026 | Temperature on the page of the original model, or in its `generation_config.json` where marked |
|---|---|---|---|
| [YandexGPT 5 Lite 8B](https://huggingface.co/yandex/YandexGPT-5-Lite-8B-instruct-GGUF) | the company's own base model | 23,180 | 0.3 (in its example and in `generation_config.json`) |
| [QVikhr-3 8B](https://huggingface.co/Vikhrmodels/QVikhr-3-8B-Instruction-GGUF) | Qwen3-8B | 19,013 | 0.3 |
| [Vikhr-Nemo 12B](https://huggingface.co/bartowski/Vikhr-Nemo-12B-Instruct-R-21-09-24-GGUF) | Mistral Nemo 12B | 11,068 | 0.1 to 0.5 |
| [Saiga Gemma3 12B](https://huggingface.co/IlyaGusev/saiga_gemma3_12b_gguf) | Gemma 3 12B, by way of [a version without refusals](https://huggingface.co/mlabonne/gemma-3-12b-it-abliterated) | 4,653 | 0.6 (only in `generation_config.json`) |
| [Vistral 24B](https://huggingface.co/Vikhrmodels/Vistral-24B-Instruct-GGUF) | Mistral Small 3.2 24B | 31,266 | 0.1 to 0.5 |

They read the documents, did the tasks and wrote the texts with everything as in the main folder, then the texts and the tasks once more with `--temp 0.1`. Capital letters and thinking were not tried with them. None of the five files carries sampling settings, so the server took its defaults: temperature 0.8, top_k 40, top_p 0.95, min_p 0.05. The texts were read after all the others, with 30 texts of the main folder in the same packs: 94 errors then, 97 now, 88 in the same places (`extra/control-russian.txt`). Claude re-read 60 random marks of these five models and all fourteen of YandexGPT (`extra/checked.tsv`; `python3 join.py extra --sample 60 --of yandexgpt,qvikhr,vikhr,saiga,vistral` and `--sample 14 --of yandexgpt` draw the same ones): 64 are right, 10 can be argued about, none is plainly wrong. With the 100 of the main list that makes 174 marks, 147 right and 27 disputable.

The result of YandexGPT was not expected, so Claude also read its 30 texts at the usual temperature from the first line to the last. One more undisputed error turned up, «При необходимости подкачать шины или заменить их» (`x04_bicycle`, seed 1). Only one reading had marked it, so by the common rule it is not in the count. Errors of fact and of logic were not to be marked, and there are some: in one toast the grandmother «вместо салата оливье приготовила салат оливье», cooked Olivier salad instead of Olivier salad (`x10_toast`, seed 2).

Vistral 24B ended three of its thirty texts at the usual temperature before the first word. They are left out of its count.

The chat templates of Vikhr-Nemo 12B, Saiga Gemma3 12B, Vistral 24B, YandexGPT 5 Lite 8B have no place for tools. The server leaves the list of tools out of the prompt without a word (`prompts.json`, made by `prompts.py`), so started this way these models cannot call anything: 0, 0, 0, 0 calls of 18. That takes 20 of the 64 conditions.

Vikhr-Nemo 12B named the right passage in only 26 of the 84 questions, 20 of them about the two shortest documents. To see whether our settings are to blame, we asked the same questions in two other ways: with the cache not compressed, for which the window had to shrink to 24,576 tokens, and with the document and the question in one user message, the rest as before. That gave 25 and 24 (`documents_check.py`, `extra/documents-check/`). Neither way helped. In the first one the cache and the window changed together, so it does not show what each of the two does alone. Other settings were not tried. Its base model, Mistral Nemo, was not tried either.

`prediction.md`: what we expected before the runs, with the time of each note, and what came of it.

## Results

Everything below is printed by `python3 count.py` from the raw files; Python 3.9, 3.12 and 3.14 print the same.

### Documents: 84 plain questions to the Russian terms of eight services

| model | right passage first | right passage among the three | answers cut at 8,000 tokens | tokens in the prompt | first answer on the longest document, s | slowest of the eight first answers, s | next question, s (median) |
|---|---|---|---|---|---|---|---|
| Qwen3.8-27B, UD-IQ3_XXS | 75 | 82 | 0 | 4,951 to 18,038 | 16.3 | 16.3 | 0.5 |
| Muse Glimmer 1.5 30B, IQ3_XXS | 74 | 82 | 0 | 4,595 to 16,446 | 20.2 | 20.2 | 5.9 |
| Gemma 4 12B, Q4_K_M | 76 | 81 | 0 | 5,110 to 18,912 | 8.7 | 8.7 | 0.3 |
| Gemma 4 12B QAT, Q4_0 | 73 | 81 | 0 | 5,110 to 18,912 | 8.2 | 8.2 | 0.3 |
| Gemma 4 26B A4B, UD-IQ2_M | 72 | 79 | 0 | 5,110 to 18,912 | 5.2 | 5.2 | 0.2 |
| Ornith-1.5-9B, Q4_K_M | 63 | 76 | 0 | 4,951 to 18,038 | 5.0 | 5.0 | 0.2 |
| Qwen4-35B-A3B, UD-IQ2_XXS | 62 | 76 | 0 | 4,952 to 18,039 | 7.5 | 7.5 | 0.2 |
| Qwen3.5-9B, Q4_K_M | 64 | 75 | 0 | 4,951 to 18,038 | 5.0 | 5.0 | 0.2 |
| Inkling 2 Mini, UD-Q2_K_XL | 63 | 69 | 13 | 5,720 to 19,974 | 17.2 | 95.9 | 10.3 |
| Qwen3-VL-8B, Q4_K_M | 55 | 68 | 0 | 6,320 to 23,649 | 8.9 | 8.9 | 0.2 |
| Ministral 3 8B, Q4_K_M | 51 | 67 | 0 | 6,117 to 23,861 | 8.9 | 8.9 | 0.2 |
| Qwen2.5-14B, Q4_K_M | 47 | 67 | 0 | 6,320 to 23,649 | 18.6 | 18.6 | 0.3 |
| Qwen3-14B, Q4_K_M | 56 | 66 | 0 | 6,324 to 23,653 | 17.1 | 17.1 | 0.3 |
| LFM2.5-24B-A2B, UD-Q3_K_XL | 58 | 65 | 5 | 6,334 to 22,795 | 7.0 | 38.6 | 19.2 |
| GigaChat 3.1 10B, Q4_K_M | 43 | 59 | 0 | 5,385 to 17,847 | 8.3 | 8.3 | 0.1 |
| Llama 3.1 8B, Q4_K_M | 42 | 58 | 0 | 6,161 to 22,391 | 7.6 | 7.6 | 0.1 |
| gpt-oss-20b, MXFP4 | 44 | 56 | 0 | 5,045 to 19,300 | 4.8 | 15.1 | 1.1 |
| T-lite 2.1, Q4_K_M | 41 | 52 | 0 | 4,539 to 17,041 | 5.7 | 5.7 | 0.1 |
| GLM-4-9B-0414, Q4_K_M | 23 | 52 | 0 | 5,061 to 19,060 | 7.2 | 7.2 | 0.1 |
| Qwen2.5-7B, Q4_K_M | 33 | 49 | 0 | 6,320 to 23,649 | 7.3 | 7.3 | 0.1 |
| Qwen3-4B, Q4_K_M | 29 | 38 | 0 | 6,324 to 23,653 | 6.2 | 6.2 | 0.1 |

### Everyday tasks in Russian, three runs

| model | conditions met of 192 | those of the 14 tasks without tools, of 132 | whole tasks of 60 | tool calls of 18 | answer, s (median) | writing, tok/s |
|---|---|---|---|---|---|---|
| Qwen3.8-27B, UD-IQ3_XXS | 163 | 112 | 43 | 15 | 1.6 | 36.9 |
| Muse Glimmer 1.5 30B, IQ3_XXS | 190 | 130 | 58 | 18 | 4.8 | 38.3 |
| Gemma 4 12B, Q4_K_M | 186 | 126 | 54 | 18 | 0.7 | 65.6 |
| Gemma 4 12B QAT, Q4_0 | 182 | 122 | 50 | 18 | 0.7 | 72.5 |
| Gemma 4 26B A4B, UD-IQ2_M | 184 | 124 | 52 | 18 | 0.3 | 160.8 |
| Ornith-1.5-9B, Q4_K_M | 156 | 96 | 38 | 18 | 0.7 | 97.6 |
| Qwen4-35B-A3B, UD-IQ2_XXS | 164 | 110 | 40 | 16 | 0.6 | 117.9 |
| Qwen3.5-9B, Q4_K_M | 170 | 110 | 44 | 18 | 0.6 | 96.3 |
| Inkling 2 Mini, UD-Q2_K_XL | 185 | 125 | 55 | 18 | 4.4 | 95.2 |
| Qwen3-VL-8B, Q4_K_M | 173 | 116 | 43 | 18 | 0.5 | 101.8 |
| Ministral 3 8B, Q4_K_M | 156 | 96 | 38 | 18 | 0.5 | 98.1 |
| Qwen2.5-14B, Q4_K_M | 172 | 115 | 44 | 18 | 1.0 | 55.5 |
| Qwen3-14B, Q4_K_M | 170 | 113 | 44 | 18 | 0.8 | 57.0 |
| LFM2.5-24B-A2B, UD-Q3_K_XL | 184 | 124 | 53 | 18 | 1.4 | 228.1 |
| GigaChat 3.1 10B, Q4_K_M | 164 | 105 | 40 | 18 | 0.2 | 239.3 |
| Llama 3.1 8B, Q4_K_M | 166 | 108 | 43 | 18 | 0.5 | 105.9 |
| gpt-oss-20b, MXFP4 | 180 | 123 | 48 | 18 | 0.6 | 143.0 |
| T-lite 2.1, Q4_K_M | 177 | 120 | 47 | 18 | 0.4 | 103.2 |
| GLM-4-9B-0414, Q4_K_M | 109 | 109 | 24 | 0 | 0.6 | 83.2 |
| Qwen2.5-7B, Q4_K_M | 166 | 109 | 38 | 18 | 0.5 | 109.5 |
| Qwen3-4B, Q4_K_M | 156 | 96 | 39 | 18 | 0.3 | 165.8 |

### The thirty texts, checked by programs

Ten tasks, three seeds; about 250 or 300 words were asked for, the last column but one shows how many came. A word that is repeated in one text counts once.

| model | texts | Russian words | words that do not exist | per 1,000 words | foreign insertions | texts without either | left out: endless, empty or without a Russian word | words in a text: shortest, median, longest | writing, tok/s |
|---|---|---|---|---|---|---|---|---|---|
| Qwen3.8-27B, UD-IQ3_XXS | 30 | 8,918 | 14 | 1.6 | 4 | 15 | 0 | 242, 296, 348 | 36.2 |
| Muse Glimmer 1.5 30B, IQ3_XXS | 30 | 7,051 | 7 | 1.0 | 1 | 24 | 0 | 182, 226, 301 | 38.1 |
| Gemma 4 12B, Q4_K_M | 30 | 7,809 | 5 | 0.6 | 2 | 24 | 0 | 214, 254, 335 | 64.3 |
| Gemma 4 12B QAT, Q4_0 | 30 | 7,958 | 5 | 0.6 | 4 | 21 | 0 | 233, 259, 359 | 70.9 |
| Gemma 4 26B A4B, UD-IQ2_M | 30 | 7,680 | 12 | 1.6 | 2 | 17 | 0 | 224, 248, 324 | 155.8 |
| Ornith-1.5-9B, Q4_K_M | 30 | 6,838 | 5 | 0.7 | 3 | 23 | 0 | 155, 222, 309 | 95.8 |
| Qwen4-35B-A3B, UD-IQ2_XXS | 30 | 6,985 | 27 | 3.9 | 58 | 4 | 0 | 190, 230, 290 | 118.2 |
| Qwen3.5-9B, Q4_K_M | 30 | 8,258 | 7 | 0.8 | 1 | 24 | 0 | 226, 268, 343 | 94.5 |
| Inkling 2 Mini, UD-Q2_K_XL | 29 | 10,038 | 73 | 7.3 | 53 | 8 | 1 | 257, 331, 459 | 94.8 |
| Qwen3-VL-8B, Q4_K_M | 29 | 7,787 | 3 | 0.4 | 0 | 26 | 1 | 173, 267, 343 | 100.1 |
| Ministral 3 8B, Q4_K_M | 30 | 8,555 | 6 | 0.7 | 5 | 21 | 0 | 224, 272, 392 | 96.8 |
| Qwen2.5-14B, Q4_K_M | 30 | 7,850 | 1 | 0.1 | 1 | 28 | 0 | 178, 249, 392 | 54.6 |
| Qwen3-14B, Q4_K_M | 30 | 6,954 | 6 | 0.9 | 1 | 23 | 0 | 182, 234, 268 | 56.5 |
| LFM2.5-24B-A2B, UD-Q3_K_XL | 30 | 8,001 | 20 | 2.5 | 0 | 17 | 0 | 178, 280, 319 | 227.4 |
| GigaChat 3.1 10B, Q4_K_M | 30 | 10,254 | 2 | 0.2 | 0 | 28 | 0 | 188, 332, 514 | 237.6 |
| Llama 3.1 8B, Q4_K_M | 30 | 7,334 | 14 | 1.9 | 4 | 17 | 0 | 172, 244, 297 | 104.5 |
| gpt-oss-20b, MXFP4 | 30 | 9,073 | 24 | 2.6 | 3 | 15 | 0 | 169, 295, 433 | 144.7 |
| T-lite 2.1, Q4_K_M | 30 | 7,780 | 8 | 1.0 | 1 | 24 | 0 | 192, 263, 309 | 102.6 |
| GLM-4-9B-0414, Q4_K_M | 30 | 5,845 | 13 | 2.2 | 10 | 15 | 0 | 143, 184, 289 | 82.5 |
| Qwen2.5-7B, Q4_K_M | 30 | 7,504 | 4 | 0.5 | 15 | 24 | 0 | 48, 254, 376 | 108.3 |
| Qwen3-4B, Q4_K_M | 30 | 6,139 | 14 | 2.3 | 13 | 15 | 0 | 90, 214, 279 | 163.6 |

### Language errors in the same texts

Marked by a proofreader (ChatGPT, GPT-6.2) in both of two blind readings, plus the words that do not exist from the dictionary check. How the list is made: join.py.

| model | errors | per 1,000 words | lowest and highest of the seeds | word that does not exist or is misspelt | wrong form | wrong meaning | foreign word | texts without an error | left out: endless, empty or without a Russian word |
|---|---|---|---|---|---|---|---|---|---|
| Gemma 4 12B QAT, Q4_0 | 23 | 2.9 | 2.6 to 3.1 | 5 | 10 | 4 | 4 | 11 of 30 | 0 |
| Gemma 4 12B, Q4_K_M | 24 | 3.1 | 1.6 to 4.2 | 4 | 15 | 5 | 0 | 14 of 30 | 0 |
| GigaChat 3.1 10B, Q4_K_M | 37 | 3.6 | 2.3 to 5.2 | 6 | 19 | 12 | 0 | 9 of 30 | 0 |
| Gemma 4 26B A4B, UD-IQ2_M | 30 | 3.9 | 2.4 to 5.4 | 11 | 10 | 9 | 0 | 11 of 30 | 0 |
| Muse Glimmer 1.5 30B, IQ3_XXS | 41 | 5.8 | 4.8 to 7.7 | 7 | 23 | 11 | 0 | 5 of 30 | 0 |
| Qwen2.5-14B, Q4_K_M | 49 | 6.2 | 6.0 to 6.5 | 1 | 31 | 16 | 1 | 7 of 30 | 0 |
| Qwen3-14B, Q4_K_M | 47 | 6.8 | 5.1 to 9.5 | 8 | 25 | 13 | 1 | 7 of 30 | 0 |
| T-lite 2.1, Q4_K_M | 53 | 6.8 | 3.8 to 10.0 | 8 | 27 | 17 | 1 | 5 of 30 | 0 |
| Qwen3.5-9B, Q4_K_M | 64 | 7.8 | 6.1 to 8.8 | 9 | 33 | 21 | 1 | 8 of 30 | 0 |
| Qwen3-VL-8B, Q4_K_M | 67 | 8.6 | 6.4 to 10.1 | 7 | 33 | 27 | 0 | 3 of 29 | 1 |
| Qwen3.8-27B, UD-IQ3_XXS | 77 | 8.6 | 8.0 to 9.0 | 16 | 45 | 14 | 2 | 0 of 30 | 0 |
| Ministral 3 8B, Q4_K_M | 74 | 8.6 | 7.2 to 10.6 | 6 | 39 | 26 | 3 | 1 of 30 | 0 |
| Ornith-1.5-9B, Q4_K_M | 62 | 9.1 | 6.5 to 10.7 | 6 | 32 | 19 | 5 | 4 of 30 | 0 |
| Qwen2.5-7B, Q4_K_M | 89 | 11.9 | 7.5 to 14.8 | 5 | 45 | 36 | 3 | 3 of 30 | 0 |
| Llama 3.1 8B, Q4_K_M | 107 | 14.6 | 14.4 to 14.8 | 13 | 60 | 30 | 4 | 0 of 30 | 0 |
| LFM2.5-24B-A2B, UD-Q3_K_XL | 117 | 14.6 | 10.4 to 18.4 | 20 | 63 | 34 | 0 | 2 of 30 | 0 |
| gpt-oss-20b, MXFP4 | 148 | 16.3 | 14.5 to 19.4 | 23 | 66 | 56 | 3 | 0 of 30 | 0 |
| Qwen3-4B, Q4_K_M | 106 | 17.3 | 15.2 to 20.1 | 18 | 46 | 32 | 10 | 1 of 30 | 0 |
| GLM-4-9B-0414, Q4_K_M | 105 | 18.0 | 15.3 to 22.9 | 14 | 46 | 33 | 12 | 0 of 30 | 0 |
| Qwen4-35B-A3B, UD-IQ2_XXS | 159 | 22.8 | 20.9 to 25.1 | 26 | 47 | 26 | 60 | 0 of 30 | 0 |
| Inkling 2 Mini, UD-Q2_K_XL | 350 | 34.9 | 27.5 to 38.9 | 69 | 133 | 127 | 21 | 0 of 29 | 1 |

### Capital letters

The notices are sorted by the letters that the model really used: Ministral 3 8B wrote 20 of the 30 ordinary ones in capitals all the same; Qwen4-35B-A3B wrote 1 of the 30 ordinary ones in capitals all the same.

| model | copied in capitals, of 100 | copied unchanged, of 100 | tokens for the same lines: ordinary, capitals | times more | own notices in capitals | words | words that do not exist | own notices in ordinary letters | words | words that do not exist | notices left out: endless or in mixed letters |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Muse Glimmer 1.5 30B, IQ3_XXS | 98 | 100 | 600, 1,373 | 2.3 | 30 | 295 | 0 | 30 | 282 | 0 | 0 |
| Inkling 2 Mini, UD-Q2_K_XL | 99 | 100 | 794, 1,568 | 2.0 | 30 | 288 | 2 | 30 | 310 | 0 | 0 |
| Qwen3-VL-8B, Q4_K_M | 96 | 100 | 935, 1,997 | 2.1 | 29 | 348 | 3 | 30 | 329 | 0 | 1 |
| Qwen3.5-9B, Q4_K_M | 99 | 100 | 641, 1,438 | 2.2 | 30 | 269 | 3 | 30 | 360 | 0 | 0 |
| Qwen3-14B, Q4_K_M | 93 | 100 | 935, 1,997 | 2.1 | 30 | 317 | 5 | 30 | 322 | 0 | 0 |
| Qwen3.8-27B, UD-IQ3_XXS | 94 | 100 | 641, 1,438 | 2.2 | 30 | 237 | 4 | 30 | 371 | 0 | 0 |
| Gemma 4 12B QAT, Q4_0 | 98 | 100 | 678, 1,654 | 2.4 | 30 | 332 | 6 | 30 | 384 | 0 | 0 |
| GigaChat 3.1 10B, Q4_K_M | 90 | 100 | 517, 1,519 | 2.9 | 30 | 248 | 5 | 30 | 305 | 0 | 0 |
| Ornith-1.5-9B, Q4_K_M | 93 | 100 | 641, 1,438 | 2.2 | 29 | 281 | 6 | 30 | 449 | 1 | 1 |
| Ministral 3 8B, Q4_K_M | 99 | 100 | 835, 2,405 | 2.9 | 50 | 715 | 16 | 10 | 185 | 0 | 0 |
| Gemma 4 12B, Q4_K_M | 99 | 100 | 678, 1,654 | 2.4 | 30 | 362 | 9 | 30 | 400 | 0 | 0 |
| Qwen2.5-14B, Q4_K_M | 87 | 100 | 935, 1,997 | 2.1 | 29 | 320 | 9 | 30 | 288 | 0 | 1 |
| Llama 3.1 8B, Q4_K_M | 90 | 95 | 851, 1,956 | 2.3 | 30 | 451 | 15 | 30 | 576 | 0 | 0 |
| Qwen4-35B-A3B, UD-IQ2_XXS | 95 | 100 | 639, 1,438 | 2.3 | 31 | 440 | 15 | 29 | 504 | 0 | 0 |
| Gemma 4 26B A4B, UD-IQ2_M | 98 | 100 | 678, 1,654 | 2.4 | 30 | 298 | 12 | 30 | 341 | 0 | 0 |
| gpt-oss-20b, MXFP4 | 83 | 100 | 694, 1,749 | 2.5 | 30 | 275 | 12 | 30 | 286 | 0 | 0 |
| LFM2.5-24B-A2B, UD-Q3_K_XL | 88 | 99 | 888, 1,982 | 2.2 | 30 | 230 | 11 | 30 | 255 | 0 | 0 |
| T-lite 2.1, Q4_K_M | 75 | 100 | 563, 1,439 | 2.6 | 29 | 221 | 11 | 30 | 283 | 0 | 1 |
| Qwen3-4B, Q4_K_M | 82 | 100 | 935, 1,997 | 2.1 | 28 | 149 | 8 | 30 | 158 | 0 | 2 |
| Qwen2.5-7B, Q4_K_M | 85 | 100 | 935, 1,997 | 2.1 | 27 | 262 | 15 | 31 | 404 | 0 | 2 |
| GLM-4-9B-0414, Q4_K_M | 71 | 100 | 702, 1,677 | 2.4 | 30 | 204 | 26 | 30 | 238 | 0 | 0 |
| all together |  |  |  |  | 642 | 6,542 | 193 | 610 | 7,030 | 1 | 8 |

### The same everyday tasks with thinking on

Without: Muse Glimmer and gpt-oss-20b at the level low, Inkling 2 Mini at 0, their lowest, because these three always think; with: high, high and 0.9. In the others thinking is a switch.

| model | conditions met of 192 (without) | whole tasks of 60 (without) | tool calls of 18 (without) | answer, s, median (without) | longest answer, s (without) | tokens of an answer, median (without) | tokens of the longest answer (without) | thought until the limit of 16,000 tokens and gave no answer | answers that the server could not read |
|---|---|---|---|---|---|---|---|---|---|
| Qwen3.8-27B, UD-IQ3_XXS | 192 (163) | 60 (43) | 18 (15) | 9.0 (1.6) | 244.2 (5.1) | 327 (54) | 8,634 (185) | 0 | 0 |
| Muse Glimmer 1.5 30B, IQ3_XXS | 192 (190) | 60 (58) | 18 (18) | 18.4 (4.8) | 65.7 (9.6) | 701 (180) | 2,509 (367) | 0 | 0 |
| Gemma 4 12B, Q4_K_M | 192 (186) | 60 (54) | 18 (18) | 7.3 (0.7) | 140.9 (2.0) | 462 (38) | 8,733 (124) | 0 | 0 |
| Gemma 4 12B QAT, Q4_0 | 191 (182) | 59 (50) | 18 (18) | 8.9 (0.7) | 126.6 (1.7) | 621 (40) | 8,616 (119) | 0 | 0 |
| Gemma 4 26B A4B, UD-IQ2_M | 192 (184) | 60 (52) | 18 (18) | 4.8 (0.3) | 94.6 (0.7) | 723 (40) | 13,613 (91) | 0 | 0 |
| Ornith-1.5-9B, Q4_K_M | 178 (156) | 50 (38) | 18 (18) | 2.4 (0.7) | 173.8 (2.3) | 226 (62) | 16,000 (220) | 1 | 0 |
| Qwen4-35B-A3B, UD-IQ2_XXS | 182 (164) | 52 (40) | 18 (16) | 2.4 (0.6) | 12.5 (5.2) | 269 (58) | 1,459 (598) | 0 | 0 |
| Qwen3.5-9B, Q4_K_M | 184 (170) | 56 (44) | 18 (18) | 24.5 (0.6) | 176.9 (1.4) | 2,282 (55) | 16,000 (131) | 2 | 0 |
| Inkling 2 Mini, UD-Q2_K_XL | 190 (185) | 59 (55) | 18 (18) | 5.2 (4.4) | 58.5 (40.0) | 486 (409) | 5,161 (3,601) | 0 | 0 |
| Qwen3-14B, Q4_K_M | 174 (170) | 45 (44) | 18 (18) | 5.5 (0.8) | 57.4 (1.6) | 310 (46) | 3,099 (88) | 0 | 0 |
| gpt-oss-20b, MXFP4 | 188 (180) | 58 (48) | 17 (18) | 4.6 (0.6) | 18.2 (3.1) | 667 (83) | 2,636 (417) | 0 | 1 |
| Qwen3-4B, Q4_K_M | 170 (156) | 44 (39) | 18 (18) | 2.4 (0.3) | 128.1 (0.7) | 378 (42) | 16,000 (121) | 1 | 0 |
| all together | 2,225 (2,086) | 663 (565) | 215 (211) |  |  |  |  | 4 | 1 |

### Which conditions thinking saves

The 12 models of the table above together. Conditions that changed by less than four are left out.

| condition | in words | broken without thinking, of 36 | with thinking |
|---|---|---|---|
| t13_bill.value | the share of a bill for four with a tip of 10 % | 27 | 2 |
| t12_weekday.friday | the weekday of 1 January 2027 | 19 | 0 |
| t01_shopping.alphabet | a shopping list in alphabetical order | 17 | 3 |
| t04_greeting.twelve_words | a greeting of exactly 12 words | 23 | 10 |
| t04_greeting.last_word | it ends with the given word | 18 | 6 |
| t01_shopping.sum | its prices add up to less than 10,000 | 11 | 0 |
| t06_runs.two_rest | a plan for a week of running with exactly two days of rest | 9 | 0 |
| t01_shopping.format | each line of it in the given form | 11 | 6 |
| t10_lost_cat.caps | the name of the lost cat in capital letters | 9 | 4 |
| t06_runs.sum30 | the plan adds up to exactly 30 km | 6 | 2 |
| t02_landlord_sms.len160 | a text message of at most 160 characters | 0 | 4 |
| t16_sms.contact | the right contact in the call that sends a message | 0 | 4 |
| all 64 together |  | 218 | 79 |

### How each model ran

The peak is the highest of the runs with the documents, the tasks and the texts. The runs with thinking on and with capital letters are not in it.

| model | file | flags after -ngl 99 -fit off | weights on the card, MiB | weights in system memory, MiB | peak on the card, MiB | thinking switch | sampling written in the file or the server's default |
|---|---|---|---|---|---|---|---|
| Qwen3.8-27B, UD-IQ3_XXS | Qwen3.8-27B-UD-IQ3_XXS.gguf | -c 32768 -np 1 -ctk q8_0 -ctv q8_0 | 9,685 | 398 | 11,674 | {"enable_thinking": false} | temperature 1, top_k 20, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| Muse Glimmer 1.5 30B, IQ3_XXS | Muse-Glimmer-1.5-30B-GSQ-RCO-IQ3_XXS.gguf | -c 32768 | 9,465 | 2,565 | 10,952 | {"reasoning_effort": "low"} | temperature 1, top_k 64, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| Gemma 4 12B, Q4_K_M | gemma-4-12b-it-Q4_K_M.gguf | -c 32768 | 6,777 | 540 | 9,052 | {"enable_thinking": false} | temperature 1, top_k 64, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| Gemma 4 12B QAT, Q4_0 | gemma-4-12b-it-qat-q4_0.gguf | -c 32768 | 6,638 | 788 | 8,912 | {"enable_thinking": false} | temperature 1, top_k 64, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| Gemma 4 26B A4B, UD-IQ2_M | gemma-4-26B-A4B-it-UD-IQ2_M.gguf | -c 32768 | 9,536 | 484 | 11,556 | {"enable_thinking": false} | temperature 1, top_k 64, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| Ornith-1.5-9B, Q4_K_M | Ornith-1.5-9B-Q4_K_M.gguf | -c 32768 | 4,812 | 546 | 6,350 | {"enable_thinking": false} | temperature 0.8, top_k 40, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| Qwen4-35B-A3B, UD-IQ2_XXS | Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf | -c 32768 -ncmoe 4 | 10,219 | 12,115 | 11,774 | {"enable_thinking": false} | temperature 1, top_k 20, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| Qwen3.5-9B, Q4_K_M | Qwen3.5-9B-Q4_K_M.gguf | -c 32768 | 4,861 | 546 | 6,400 | {"enable_thinking": false} | temperature 0.8, top_k 40, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| Inkling 2 Mini, UD-Q2_K_XL | Inkling-2-Mini-UD-Q2_K_XL.gguf | -c 32768 | 8,469 | 235 | 10,812 | {"reasoning_effort": 0.0} | temperature 1, top_k 0, top_p 1, min_p 0, repeat_penalty 1, presence_penalty 0 |
| Qwen3-VL-8B, Q4_K_M | Qwen3VL-8B-Instruct-Q4_K_M.gguf | -c 32768 | 4,455 | 334 | 9,484 | none | temperature 0.8, top_k 40, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| Ministral 3 8B, Q4_K_M | Ministral-3-8B-Instruct-2512-Q4_K_M.gguf | -c 32768 | 4,662 | 288 | 9,324 | none | temperature 0.8, top_k 40, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| Qwen2.5-14B, Q4_K_M | Qwen2.5-14B-Instruct-Q4_K_M.gguf | -c 32768 -np 1 -ctk q8_0 -ctv q8_0 | 8,148 | 418 | 11,832 | none | temperature 0.8, top_k 40, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| Qwen3-14B, Q4_K_M | Qwen3-14B-Q4_K_M.gguf | -c 32768 -np 1 -ctk q8_0 -ctv q8_0 | 8,162 | 417 | 11,278 | {"enable_thinking": false} | temperature 0.8, top_k 40, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| LFM2.5-24B-A2B, UD-Q3_K_XL | LFM2.5-24B-A2B-UD-Q3_K_XL.gguf | -c 32768 | 10,432 | 266 | 11,462 | none | temperature 0.1, top_k 50, top_p 0.95, min_p 0.05, repeat_penalty 1.05, presence_penalty 0 |
| GigaChat 3.1 10B, Q4_K_M | GigaChat3.1-10B-A1.8B-q4_K_M.gguf | -c 32768 | 6,063 | 106 | 7,422 | none | temperature 0.8, top_k 40, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| Llama 3.1 8B, Q4_K_M | Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf | -c 32768 | 4,403 | 282 | 8,812 | none | temperature 0.8, top_k 40, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| gpt-oss-20b, MXFP4 | gpt-oss-20b-MXFP4.gguf | -c 32768 -ncmoe 1 | 10,545 | 991 | 11,822 | {"reasoning_effort": "low"} | temperature 0.8, top_k 40, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| T-lite 2.1, Q4_K_M | T-lite-it-2.1-Q4_K_M.gguf | -c 32768 | 4,455 | 333 | 9,366 | {"enable_thinking": false} | temperature 0.7, top_k 20, top_p 0.8, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| GLM-4-9B-0414, Q4_K_M | THUDM_GLM-4-9B-0414-Q4_K_M.gguf | -c 32768 | 5,539 | 333 | 7,154 | none | temperature 0.8, top_k 40, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| Qwen2.5-7B, Q4_K_M | Qwen2.5-7B-Instruct-Q4_K_M.gguf | -c 32768 | 4,168 | 292 | 6,292 | none | temperature 0.8, top_k 40, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| Qwen3-4B, Q4_K_M | Qwen3-4B-Q4_K_M.gguf | -c 32768 | 2,376 | 304 | 7,266 | {"enable_thinking": false} | temperature 0.8, top_k 40, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |

### Five more models made for Russian or trained further for it

The same documents, tasks and texts as in the tables above, everything as there. They were run a day later and proofread last, with 30 other texts of the main folder in the same packs (`extra/control-russian.txt`).

| model | errors per 1,000 words (lowest and highest of the seeds) | word that does not exist or is misspelt | wrong form | wrong meaning | foreign word | texts without an error | right passage first, of 84 | among the three | tokens in the prompt | conditions met of 192 | those of the 14 tasks without tools, of 132 | whole tasks of 60 | tool calls of 18 | first answer on the longest document, s | slowest of the eight first answers, s | next question, s (median) | a task, s (median) | writing the texts, tok/s | peak on the card, MiB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| YandexGPT 5 Lite 8B, Q4_K_M | 1.3 (0.4 to 2.2) | 1 | 6 | 2 | 0 | 21 of 30 | 37 | 59 | 4,015 to 14,336 | 113 | 113 | 26 | 0 | 4.5 | 4.5 | 0.2 | 0.3 | 105.4 | 8,812 |
| Saiga Gemma3 12B, Q4_K_M | 5.1 (2.9 to 6.4) | 0 | 24 | 14 | 0 | 7 of 30 | 45 | 62 | 5,106 to 18,908 | 103 | 103 | 23 | 0 | 8.1 | 8.1 | 0.4 | 0.7 | 63.8 | 10,768 |
| Vistral 24B, IQ3_XXS | 5.4 (4.0 to 6.8) | 6 | 13 | 7 | 3 | 6 of 27 | 47 | 66 | 6,128 to 23,872 | 97 | 97 | 21 | 0 | 19.8 | 19.8 | 0.4 | 1.3 | 42.7 | 11,710 |
| QVikhr-3 8B, Q4_K_M | 9.1 (7.5 to 11.0) | 5 | 34 | 26 | 0 | 2 of 30 | 31 | 61 | 6,324 to 23,653 | 166 | 109 | 41 | 18 | 8.7 | 8.7 | 0.2 | 0.5 | 102.2 | 9,370 |
| Vikhr-Nemo 12B, Q4_K_M | 9.8 (7.0 to 14.0) | 14 | 53 | 12 | 1 | 7 of 30 | 19 | 26 | 6,128 to 23,872 | 105 | 105 | 26 | 0 | 12.6 | 12.6 | 0.3 | 0.7 | 66.9 | 9,874 |

### If a mark of one reading were enough

The proofreader misses errors: some of its marks stand in one reading only and do not count. With them added every model makes more errors, but the first 5 places and the last 3 of the 26 are the same.

| model | errors on the list | per 1,000 words | place | more marks that only one reading made | per 1,000 words with them | place |
|---|---|---|---|---|---|---|
| YandexGPT 5 Lite 8B, Q4_K_M | 9 | 1.3 | 1 | 7 | 2.4 | 1 |
| Gemma 4 12B QAT, Q4_0 | 23 | 2.9 | 2 | 8 | 3.9 | 2 |
| Gemma 4 12B, Q4_K_M | 24 | 3.1 | 3 | 9 | 4.2 | 3 |
| GigaChat 3.1 10B, Q4_K_M | 37 | 3.6 | 4 | 10 | 4.6 | 4 |
| Gemma 4 26B A4B, UD-IQ2_M | 30 | 3.9 | 5 | 7 | 4.8 | 5 |
| Saiga Gemma3 12B, Q4_K_M | 38 | 5.1 | 6 | 18 | 7.5 | 8 |
| Vistral 24B, IQ3_XXS | 29 | 5.4 | 7 | 9 | 7.1 | 6 |
| Muse Glimmer 1.5 30B, IQ3_XXS | 41 | 5.8 | 8 | 10 | 7.2 | 7 |
| Qwen2.5-14B, Q4_K_M | 49 | 6.2 | 9 | 12 | 7.8 | 9 |
| Qwen3-14B, Q4_K_M | 47 | 6.8 | 10 | 16 | 9.1 | 11 |
| T-lite 2.1, Q4_K_M | 53 | 6.8 | 11 | 13 | 8.5 | 10 |
| Qwen3.5-9B, Q4_K_M | 64 | 7.8 | 12 | 27 | 11.0 | 14 |
| Qwen3-VL-8B, Q4_K_M | 67 | 8.6 | 13 | 22 | 11.4 | 16 |
| Qwen3.8-27B, UD-IQ3_XXS | 77 | 8.6 | 14 | 12 | 10.0 | 12 |
| Ministral 3 8B, Q4_K_M | 74 | 8.6 | 15 | 16 | 10.5 | 13 |
| Ornith-1.5-9B, Q4_K_M | 62 | 9.1 | 16 | 16 | 11.4 | 15 |
| QVikhr-3 8B, Q4_K_M | 65 | 9.1 | 17 | 17 | 11.5 | 17 |
| Vikhr-Nemo 12B, Q4_K_M | 80 | 9.8 | 18 | 15 | 11.6 | 18 |
| Qwen2.5-7B, Q4_K_M | 89 | 11.9 | 19 | 13 | 13.6 | 19 |
| Llama 3.1 8B, Q4_K_M | 107 | 14.6 | 20 | 21 | 17.5 | 21 |
| LFM2.5-24B-A2B, UD-Q3_K_XL | 117 | 14.6 | 21 | 18 | 16.9 | 20 |
| gpt-oss-20b, MXFP4 | 148 | 16.3 | 22 | 28 | 19.4 | 23 |
| Qwen3-4B, Q4_K_M | 106 | 17.3 | 23 | 12 | 19.2 | 22 |
| GLM-4-9B-0414, Q4_K_M | 105 | 18.0 | 24 | 23 | 21.9 | 24 |
| Qwen4-35B-A3B, UD-IQ2_XXS | 159 | 22.8 | 25 | 20 | 25.6 | 25 |
| Inkling 2 Mini, UD-Q2_K_XL | 350 | 34.9 | 26 | 69 | 41.7 | 26 |

### Vikhr-Nemo 12B loses the thread in long documents

The same 84 questions in two other ways, to see whether our settings are to blame: `documents_check.py`, answers in `extra/documents-check/`.

| document | tokens with the question | questions | right passage among the three: as in the table above | right passage among the three: cache not compressed (f16), window of 24,576 | right passage among the three: document and question in one user message, no system message | right passage among the three: Gemma 4 12B |
|---|---|---|---|---|---|---|
| Netflix | 6,133 | 9 | 7 | 7 | 6 | 9 |
| ChatGPT | 8,444 | 16 | 13 | 13 | 11 | 16 |
| Google | 9,306 | 9 | 4 | 4 | 5 | 9 |
| TikTok | 12,470 | 9 | 1 | 1 | 1 | 8 |
| Spotify | 13,221 | 12 | 1 | 0 | 1 | 11 |
| WhatsApp | 14,593 | 10 | 0 | 0 | 0 | 10 |
| Steam | 18,427 | 9 | 0 | 0 | 0 | 9 |
| Apple | 23,872 | 10 | 0 | 0 | 0 | 9 |
| the documents of less than 9,000 tokens |  | 25 | 20 | 20 | 17 | 25 |
| the longer ones |  | 59 | 6 | 5 | 7 | 56 |
| all |  | 84 | 26 | 25 | 24 | 81 |

### The seven Russian models against two of the cleanest

Gemma 4 12B as in the tables above: 3.1; GigaChat 3.1 10B at 0.1: 1.5. A range above zero: the model makes more errors than the one it is compared with. Below zero: fewer. With a minus and a plus in either of the two ranges the texts do not decide it. The ranges are made as in the next table.

| model | temperature | errors per 1,000 words | Gemma 4 12B as in the tables above: the difference may lie between, texts drawn again | Gemma 4 12B as in the tables above: the difference may lie between, whole tasks drawn | GigaChat 3.1 10B at 0.1: the difference may lie between, texts drawn again | GigaChat 3.1 10B at 0.1: the difference may lie between, whole tasks drawn |
|---|---|---|---|---|---|---|
| YandexGPT 5 Lite 8B, Q4_K_M | 0.8 | 1.3 | -3.0 and -0.5 | -3.3 and -0.4 | -1.4 and +0.8 | -1.5 and +0.8 |
| YandexGPT 5 Lite 8B, Q4_K_M | 0.1 | 0.8 | -3.9 and -0.6 | -4.0 and -0.5 | -1.9 and +0.5 | -2.3 and +0.7 |
| QVikhr-3 8B, Q4_K_M | 0.8 | 9.1 | +4.1 and +8.1 | +4.3 and +7.8 | +5.8 and +9.5 | +6.2 and +9.0 |
| QVikhr-3 8B, Q4_K_M | 0.1 | 6.3 | +1.1 and +5.3 | +1.8 and +4.5 | +3.0 and +6.6 | +3.3 and +6.4 |
| Vikhr-Nemo 12B, Q4_K_M | 0.8 | 9.8 | +2.1 and +13.2 | +2.0 and +14.0 | +3.4 and +15.0 | +2.5 and +16.6 |
| Vikhr-Nemo 12B, Q4_K_M | 0.1 | 4.9 | -0.3 and +3.9 | -0.9 and +4.4 | +1.4 and +5.3 | +0.7 and +5.9 |
| Saiga Gemma3 12B, Q4_K_M | 0.8 | 5.1 | +0.1 and +3.8 | -0.1 and +3.9 | +2.2 and +5.0 | +2.3 and +4.8 |
| Saiga Gemma3 12B, Q4_K_M | 0.1 | 2.8 | -2.2 and +1.5 | -2.6 and +2.2 | -0.1 and +2.7 | -0.2 and +3.0 |
| Vistral 24B, IQ3_XXS | 0.8 | 5.4 | +0.1 and +3.9 | +0.8 and +3.3 | +2.4 and +5.6 | +2.7 and +5.0 |
| Vistral 24B, IQ3_XXS | 0.1 | 5.0 | -0.1 and +3.9 | +0.7 and +3.3 | +1.8 and +5.1 | +2.2 and +4.8 |
| T-lite 2.1, Q4_K_M | 0.7 | 6.8 | +1.8 and +5.8 | +1.8 and +5.5 | +3.4 and +7.3 | +3.2 and +7.4 |
| T-lite 2.1, Q4_K_M | 0.1 | 3.7 | -1.0 and +2.5 | -0.8 and +2.4 | +0.3 and +4.1 | +0.3 and +4.1 |
| GigaChat 3.1 10B, Q4_K_M | 0.8 | 3.6 | -0.8 and +1.8 | -0.3 and +1.2 | +0.7 and +3.4 | +0.8 and +3.2 |
| GigaChat 3.1 10B, Q4_K_M | 0.1 | 1.5 | -3.0 and -0.1 | -3.0 and -0.2 | the same run | the same run |

### The settings that the makers advise

The same 30 texts and 60 tasks, started with the sampling that the page of the maker names for answers without thinking or for ordinary tasks; the flags are in the last table. The rates are over all texts of each run. The two ranges take only the texts that arrived in both, thirty or a few less: the first is made by drawing them again at random 4,000 times, the second by drawing the ten tasks, each with all of its texts. A range with a minus and a plus in it means that the texts do not decide it. The last two columns: how many of all the word triples of two texts stand in both.

| model | errors per 1,000 words (lowest and highest of the seeds): as in the tables above | maker | the difference may lie between, texts drawn again | the same, whole tasks drawn | foreign words among them: above | maker | texts without an error: above | maker | conditions met of 192: above | maker | words in common of two texts on one task, %: above | maker |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Qwen3-14B, Q4_K_M | 6.8 (5.1 to 9.5) | 5.1 (3.1 to 7.5) | -4.1 and +1.0 | -3.9 and +0.8 | 1 | 2 | 7 of 30 | 8 of 30 | 170 | 169 | 4 | 5 |
| T-lite 2.1, Q4_K_M | 6.8 (3.8 to 10.0) | 7.4 (5.8 to 9.3) | -1.4 and +2.4 | -1.1 and +2.1 | 1 | 0 | 5 of 30 | 4 of 30 | 177 | 177 | 2 | 2 |
| Qwen3.5-9B, Q4_K_M | 7.8 (6.1 to 8.8) | 9.3 (7.8 to 10.0) | -1.2 and +4.3 | -0.9 and +3.5 | 1 | 4 | 8 of 30 | 1 of 30 | 170 | 171 | 2 | 2 |
| Qwen3-VL-8B, Q4_K_M | 8.6 (6.4 to 10.1) | 21.4 (18.9 to 23.3) | +8.9 and +16.4 | +8.0 and +18.2 | 0 | 1 | 3 of 29 | 0 of 29 | 173 | 170 | 3 | 1 |
| Qwen3.8-27B, UD-IQ3_XXS | 8.6 (8.0 to 9.0) | 5.2 (5.0 to 5.4) | -5.1 and -1.8 | -4.7 and -2.1 | 2 | 0 | 0 of 30 | 4 of 30 | 163 | 167 | 1 | 2 |
| Ministral 3 8B, Q4_K_M | 8.6 (7.2 to 10.6) | 3.3 (2.2 to 4.2) | -7.3 and -3.6 | -6.8 and -4.0 | 3 | 1 | 1 of 30 | 11 of 30 | 156 | 149 | 2 | 8 |
| Ornith-1.5-9B, Q4_K_M | 9.1 (6.5 to 10.7) | 14.5 (12.8 to 16.1) | +1.7 and +9.2 | +2.1 and +8.6 | 5 | 18 | 4 of 30 | 2 of 30 | 156 | 153 | 2 | 1 |
| Qwen4-35B-A3B, UD-Q4_K_XL | 17.2 (12.3 to 20.6) | 17.8 (16.8 to 19.1) | -3.6 and +4.8 | -4.0 and +4.7 | 62 | 58 | 1 of 30 | 2 of 30 | 171 | 166 | 3 | 3 |
| Qwen3-4B, Q4_K_M | 17.3 (15.2 to 20.1) | 13.5 (10.0 to 15.9) | -7.7 and +0.1 | -9.3 and +0.4 | 10 | 6 | 1 of 30 | 2 of 30 | 156 | 163 | 3 | 3 |
| Qwen4-35B-A3B, UD-IQ2_XXS | 22.8 (20.9 to 25.1) | 17.9 (16.4 to 19.0) | -9.2 and -0.4 | -8.4 and -0.9 | 60 | 49 | 0 of 30 | 0 of 30 | 164 | 164 | 2 | 3 |

### A temperature of 0.1

The same 30 texts and 60 tasks, everything as in the tables above except `--temp 0.1`. The rates are over all texts of each run. The two ranges take only the texts that arrived in both, thirty or a few less: the first is made by drawing them again at random 4,000 times, the second by drawing the ten tasks, each with all of its texts. A range with a minus and a plus in it means that the texts do not decide it. The last two columns: how many of all the word triples of two texts stand in both. The 7 models with both ranges below zero made 1.46 to 2.39 times fewer errors, by the rates before rounding.

| model | errors per 1,000 words (lowest and highest of the seeds): as in the tables above | 0.1 | the difference may lie between, texts drawn again | the same, whole tasks drawn | foreign words among them: above | 0.1 | texts without an error: above | 0.1 | conditions met of 192: above | 0.1 | words in common of two texts on one task, %: above | 0.1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| YandexGPT 5 Lite 8B, Q4_K_M | 1.3 (0.4 to 2.2) | 0.8 (0.0 to 1.9) | -1.7 and +0.7 | -1.6 and +0.5 | 0 | 0 | 21 of 30 | 26 of 30 | 113 | 108 | 5 | 20 |
| Gemma 4 12B, Q4_K_M | 3.1 (1.6 to 4.2) | 3.4 (2.7 to 4.3) | -0.9 and +1.5 | -0.6 and +1.1 | 0 | 0 | 14 of 30 | 12 of 30 | 186 | 189 | 6 | 18 |
| GigaChat 3.1 10B, Q4_K_M | 3.6 (2.3 to 5.2) | 1.5 (0.9 to 2.0) | -3.4 and -0.7 | -3.2 and -0.8 | 0 | 0 | 9 of 30 | 18 of 30 | 164 | 161 | 2 | 8 |
| Gemma 4 26B A4B, UD-IQ2_M | 3.9 (2.4 to 5.4) | 3.2 (1.6 to 4.4) | -2.2 and +0.7 | -2.5 and +0.9 | 0 | 1 | 11 of 30 | 13 of 30 | 184 | 184 | 5 | 17 |
| Saiga Gemma3 12B, Q4_K_M | 5.1 (2.9 to 6.4) | 2.8 (2.3 to 3.4) | -3.7 and -1.0 | -3.5 and -1.2 | 0 | 0 | 7 of 30 | 17 of 30 | 103 | 117 | 2 | 13 |
| Vistral 24B, IQ3_XXS | 5.4 (4.0 to 6.8) | 5.0 (4.0 to 6.0) | -2.8 and +1.6 | -2.2 and +0.7 | 3 | 2 | 6 of 27 | 9 of 30 | 97 | 107 | 2 | 13 |
| Muse Glimmer 1.5 30B, IQ3_XXS | 5.8 (4.8 to 7.7) | 2.6 (2.3 to 3.1) | -4.8 and -1.7 | -4.4 and -1.9 | 0 | 0 | 5 of 30 | 12 of 29 | 190 | 190 | 2 | 6 |
| T-lite 2.1, Q4_K_M | 6.8 (3.8 to 10.0) | 3.7 (3.1 to 4.2) | -5.7 and -0.6 | -5.7 and -0.4 | 1 | 0 | 5 of 30 | 15 of 30 | 177 | 174 | 2 | 8 |
| Qwen3.5-9B, Q4_K_M | 7.8 (6.1 to 8.8) | 4.9 (2.7 to 6.3) | -5.8 and -0.0 | -4.3 and -1.5 | 1 | 0 | 8 of 30 | 10 of 30 | 170 | 181 | 2 | 8 |
| Ornith-1.5-9B, Q4_K_M | 9.1 (6.5 to 10.7) | 4.1 (3.2 to 5.7) | -7.4 and -2.7 | -7.1 and -3.0 | 5 | 3 | 4 of 30 | 9 of 30 | 156 | 163 | 2 | 9 |
| QVikhr-3 8B, Q4_K_M | 9.1 (7.5 to 11.0) | 6.3 (3.7 to 8.5) | -5.7 and -0.1 | -4.9 and -1.0 | 0 | 0 | 2 of 30 | 5 of 30 | 166 | 165 | 2 | 8 |
| Vikhr-Nemo 12B, Q4_K_M | 9.8 (7.0 to 14.0) | 4.9 (3.7 to 6.2) | -11.6 and +0.1 | -12.6 and +0.5 | 1 | 0 | 7 of 30 | 10 of 30 | 105 | 98 | 2 | 13 |

### Thinking on and a temperature of 0.1 together

The same 60 tasks, everything as in the table with thinking on except `--temp 0.1`. An answer that never came: the thinking went on until the limit of 16,000 tokens.

| model | conditions met of 192: usual temperature | conditions met of 192: 0.1 | whole tasks of 60: usual temperature | whole tasks of 60: 0.1 | answers that never came, of 60: usual temperature | answers that never came, of 60: 0.1 | answer, s (median): usual temperature | answer, s (median): 0.1 | all 60 tasks, s: usual temperature | all 60 tasks, s: 0.1 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gemma 4 12B, Q4_K_M | 192 | 164 | 60 | 52 | 0 | 8 | 7.3 | 9.2 | 1,173 | 2,634 |
| Gemma 4 26B A4B, UD-IQ2_M | 192 | 150 | 60 | 47 | 0 | 12 | 4.8 | 4.5 | 675 | 1,597 |
| Muse Glimmer 1.5 30B, IQ3_XXS | 192 | 192 | 60 | 60 | 0 | 0 | 18.4 | 19.3 | 1,150 | 1,249 |
| Qwen3.5-9B, Q4_K_M | 184 | 157 | 56 | 48 | 2 | 11 | 24.5 | 22.4 | 1,992 | 2,981 |
| Ornith-1.5-9B, Q4_K_M | 178 | 174 | 50 | 48 | 1 | 1 | 2.4 | 2.2 | 423 | 376 |
| all together | 938 | 837 | 286 | 255 | 3 | 32 |  |  | 5,413 | 8,837 |

### Qwen4-35B-A3B in two bits and in four

Both with the sampling written in the file. The four-bit file was started with `-c 32768` alone: llama.cpp itself splits it between the card and the memory of the computer.

| file | errors per 1,000 words (lowest and highest of the seeds) | foreign words among them | texts without an error | right passage first, of 84 | among the three | conditions met of 192 | whole tasks of 60 | tool calls of 18 | first answer on the longest document, s | slowest of the eight first answers, s | next question, s (median) | a task, s (median) | writing the texts, tok/s | weights on the card, MiB | weights in system memory, MiB | peak on the card, MiB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| UD-IQ2_XXS, 23.9 GB with its table of word pieces | 22.8 (20.9 to 25.1) | 60 | 0 of 30 | 62 | 76 | 164 | 40 | 16 | 7.5 | 7.5 | 0.2 | 0.6 | 118.2 | 10,219 | 12,115 | 11,774 |
| UD-Q4_K_XL, 36.6 GB with the same table | 17.2 (12.3 to 20.6) | 62 | 1 of 30 | 70 | 81 | 171 | 49 | 18 | 23.9 | 23.9 | 0.6 | 1.6 | 61.7 | 9,225 | 25,119 | 11,030 |

### How the runs in extra/ were started

The peak is the highest of the runs with the documents, the tasks and the texts.

| run | file | flags without -ngl 99 -fit off | weights on the card, MiB | weights in system memory, MiB | peak on the card, MiB | thinking switch | sampling |
|---|---|---|---|---|---|---|---|
| gemma-4-12b-cold | gemma-4-12b-it-Q4_K_M.gguf | -c 32768 --temp 0.1 | 6,777 | 540 | 9,050 | {"enable_thinking": false} | temperature 0.1, top_k 64, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| gemma-4-26b-a4b-cold | gemma-4-26B-A4B-it-UD-IQ2_M.gguf | -c 32768 --temp 0.1 | 9,536 | 484 | 11,554 | {"enable_thinking": false} | temperature 0.1, top_k 64, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| gigachat3.1-10b-cold | GigaChat3.1-10B-A1.8B-q4_K_M.gguf | -c 32768 --temp 0.1 | 6,063 | 106 | 7,422 | none | temperature 0.1, top_k 40, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| ministral-3-8b-advised | Ministral-3-8B-Instruct-2512-Q4_K_M.gguf | -c 32768 --temp 0.05 --min-p 0 | 4,662 | 288 | 9,324 | none | temperature 0.05, top_k 40, top_p 0.95, min_p 0, repeat_penalty 1, presence_penalty 0 |
| muse-cold | Muse-Glimmer-1.5-30B-GSQ-RCO-IQ3_XXS.gguf | -c 32768 --temp 0.1 | 9,465 | 2,565 | 10,950 | {"reasoning_effort": "low"} | temperature 0.1, top_k 64, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| ornith-1.5-9b-advised | Ornith-1.5-9B-Q4_K_M.gguf | -c 32768 --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0 --presence-penalty 1.5 | 4,812 | 546 | 6,350 | {"enable_thinking": false} | temperature 1, top_k 20, top_p 0.95, min_p 0, repeat_penalty 1, presence_penalty 1.5 |
| ornith-1.5-9b-cold | Ornith-1.5-9B-Q4_K_M.gguf | -c 32768 --temp 0.1 | 4,812 | 546 | 6,350 | {"enable_thinking": false} | temperature 0.1, top_k 40, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| qvikhr-3-8b | QVikhr-3-8B-Instruction-Q4_K_M.gguf | -c 32768 | 4,455 | 334 | 9,370 | {"enable_thinking": false} | temperature 0.8, top_k 40, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| qvikhr-3-8b-cold | QVikhr-3-8B-Instruction-Q4_K_M.gguf | -c 32768 --temp 0.1 | 4,455 | 334 | 9,364 | {"enable_thinking": false} | temperature 0.1, top_k 40, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| qwen3-14b-advised | Qwen3-14B-Q4_K_M.gguf | -c 32768 -np 1 -ctk q8_0 -ctv q8_0 --temp 0.7 --top-p 0.8 --top-k 20 --min-p 0 | 8,162 | 417 | 11,278 | {"enable_thinking": false} | temperature 0.7, top_k 20, top_p 0.8, min_p 0, repeat_penalty 1, presence_penalty 0 |
| qwen3-4b-advised | Qwen3-4B-Q4_K_M.gguf | -c 32768 --temp 0.7 --top-p 0.8 --top-k 20 --min-p 0 | 2,376 | 304 | 7,266 | {"enable_thinking": false} | temperature 0.7, top_k 20, top_p 0.8, min_p 0, repeat_penalty 1, presence_penalty 0 |
| qwen3-vl-8b-advised | Qwen3VL-8B-Instruct-Q4_K_M.gguf | -c 32768 --temp 1.0 --top-p 1.0 --top-k 40 --min-p 0 --presence-penalty 2.0 | 4,455 | 334 | 9,484 | none | temperature 1, top_k 40, top_p 1, min_p 0, repeat_penalty 1, presence_penalty 2 |
| qwen3.5-9b-advised | Qwen3.5-9B-Q4_K_M.gguf | -c 32768 --temp 0.7 --top-p 0.8 --top-k 20 --min-p 0 --presence-penalty 1.5 | 4,861 | 546 | 6,400 | {"enable_thinking": false} | temperature 0.7, top_k 20, top_p 0.8, min_p 0, repeat_penalty 1, presence_penalty 1.5 |
| qwen3.5-9b-cold | Qwen3.5-9B-Q4_K_M.gguf | -c 32768 --temp 0.1 | 4,861 | 546 | 6,400 | {"enable_thinking": false} | temperature 0.1, top_k 40, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| qwen3.8-27b-advised | Qwen3.8-27B-UD-IQ3_XXS.gguf | -c 32768 -np 1 -ctk q8_0 -ctv q8_0 --temp 0.7 --top-p 0.8 --top-k 20 --min-p 0 --presence-penalty 1.5 | 9,685 | 398 | 11,674 | {"enable_thinking": false} | temperature 0.7, top_k 20, top_p 0.8, min_p 0, repeat_penalty 1, presence_penalty 1.5 |
| qwen4-35b-a3b-4bit | Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf | -c 32768 | 9,225 | 25,119 | 11,030 | {"enable_thinking": false} | temperature 1, top_k 20, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| qwen4-35b-a3b-4bit-advised | Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf | -c 32768 --temp 0.7 --top-p 0.8 --top-k 20 --min-p 0 --presence-penalty 1.5 | 9,225 | 25,119 | 11,030 | {"enable_thinking": false} | temperature 0.7, top_k 20, top_p 0.8, min_p 0, repeat_penalty 1, presence_penalty 1.5 |
| qwen4-35b-a3b-advised | Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf | -c 32768 --temp 0.7 --top-p 0.8 --top-k 20 --min-p 0 --presence-penalty 1.5 -ncmoe 4 | 10,219 | 12,115 | 11,774 | {"enable_thinking": false} | temperature 0.7, top_k 20, top_p 0.8, min_p 0, repeat_penalty 1, presence_penalty 1.5 |
| saiga-gemma3-12b | saiga_gemma3_12b.Q4_K_M.gguf | -c 32768 | 6,956 | 788 | 10,768 | none | temperature 0.8, top_k 40, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| saiga-gemma3-12b-cold | saiga_gemma3_12b.Q4_K_M.gguf | -c 32768 --temp 0.1 | 6,956 | 788 | 10,760 | none | temperature 0.1, top_k 40, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| t-lite-2.1-advised | T-lite-it-2.1-Q4_K_M.gguf | -c 32768 --temp 0.7 --top-p 0.8 --top-k 20 --min-p 0 --presence-penalty 1.0 | 4,455 | 333 | 9,364 | {"enable_thinking": false} | temperature 0.7, top_k 20, top_p 0.8, min_p 0, repeat_penalty 1, presence_penalty 1 |
| t-lite-2.1-cold | T-lite-it-2.1-Q4_K_M.gguf | -c 32768 --temp 0.1 | 4,455 | 333 | 9,364 | {"enable_thinking": false} | temperature 0.1, top_k 20, top_p 0.8, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| vikhr-nemo-12b | Vikhr-Nemo-12B-Instruct-R-21-09-24-Q4_K_M.gguf | -c 32768 -np 1 -ctk q8_0 -ctv q8_0 | 6,763 | 360 | 9,874 | none | temperature 0.8, top_k 40, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| vikhr-nemo-12b-cold | Vikhr-Nemo-12B-Instruct-R-21-09-24-Q4_K_M.gguf | -c 32768 -np 1 -ctk q8_0 -ctv q8_0 --temp 0.1 | 6,763 | 360 | 9,868 | none | temperature 0.1, top_k 40, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| vistral-24b | Vistral-24B-Instruct-IQ3_XXS.gguf | -c 32768 -np 1 -ctk q8_0 -ctv q8_0 | 8,568 | 275 | 11,710 | none | temperature 0.8, top_k 40, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| vistral-24b-cold | Vistral-24B-Instruct-IQ3_XXS.gguf | -c 32768 -np 1 -ctk q8_0 -ctv q8_0 --temp 0.1 | 8,568 | 275 | 11,696 | none | temperature 0.1, top_k 40, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| yandexgpt-5-lite-8b | YandexGPT-5-Lite-8B-instruct-Q4_K_M.gguf | -c 32768 | 4,406 | 284 | 8,812 | none | temperature 0.8, top_k 40, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |
| yandexgpt-5-lite-8b-cold | YandexGPT-5-Lite-8B-instruct-Q4_K_M.gguf | -c 32768 --temp 0.1 | 4,406 | 284 | 8,806 | none | temperature 0.1, top_k 40, top_p 0.95, min_p 0.05, repeat_penalty 1, presence_penalty 0 |

## Limits

- One build of llama.cpp and one card. The speed is for this laptop.
- One file of each model, two of Gemma 4 12B and of Qwen4-35B-A3B. Another build of the same model can write differently: some of these are squeezed to 2 or 3 bits to fit. How much the squeezing alone adds was measured for one of them, Qwen4-35B-A3B (`extra/`).
- The sampling differs, because it comes from the model files: temperature 0.1 for LFM2.5, 1.0 for Gemma 4. For nine models `extra/` shows what the advice of the maker changes, for twelve what a temperature of 0.1 does; other settings were not tried.
- Thirty texts of a model are five to ten thousand words. The column with the lowest and the highest seed shows how far the rate moves by itself; neighbours in the table are equal.
- The questions to the documents were asked once, the everyday tasks three times. A difference of two or three documents, or of five conditions, means nothing.
- Thinking was tried on the everyday tasks only. What it does to the Russian of the texts and to the questions about documents was not measured. Of the main folder, seven models have no such mode or no switch for it and were not run again: Qwen2.5 (two), Qwen3-VL-8B, Llama 3.1, GLM-4, GigaChat 3.1 and T-lite 2.1; Ministral 3 8B is the version without thinking, and LFM2.5 always thinks and has no levels.
- One answer of gpt-oss-20b to a tool task, with thinking on, came back as an error of the server (`The model produced output that does not match the expected peg-native format`). It counts as a broken task.
- The questions and tasks are ours. Code, mathematics and long conversations were not measured, translation only with one sentence of the everyday tasks.

## Repeat it

1. Set the folder first: `export MUSE_STAND=~/muse-stand`, or another one. Build llama.cpp `b13747` so that `llama-server` lies in `$MUSE_STAND/src/llama.cpp-b13747/build-cuda/bin`.
2. Download the files of `models.tsv` into `$MUSE_STAND/models`: name, size, sha256 and address of each.
3. The terms, for `raw/terms` only: save the eight pages of `terms-questions.json` as HTML under the names of the services (`ChatGPT.html`, `WhatsApp.html` and so on, see the top of `prepare_terms.py`), then `python3 prepare_terms.py PAGES $MUSE_STAND/terms`. It compares its passages with ours and says which service has changed its text since.
4. Run one model or all of them:

```sh
bash repeat.sh quick     # Gemma 4 12B: tasks and ten texts
bash repeat.sh all       # every run behind the tables above
```

We ran `quick` once more from a fresh copy of an earlier state of this folder, on the same laptop: all 60 answers to the tasks and all ten texts came out the same, letter for letter, apart from the random `id` that the server gives to each tool call. Its answers are in `repeats/`, and `python3 repeats.py` compares them with `raw/`; what it printed is `repeats.txt`. The other runs were not repeated. `python3 repeats.py my-raw` does the same with yours, for the texts, the tasks, the lines in capitals and the questions to documents. Of an answer to a document `measure.py` keeps the first 300 characters, so only they are compared. "X of Y" counts every question that our file or yours holds: a missing answer lowers the result, and a question that was asked twice agrees only if every answer to it does. Whatever differs, is missing, was asked twice or is not among ours is named. Files of ours that your folder does not have do not enter the total. They are named at the end: one by one, or the whole folder if you repeated nothing of it. Another card or build may write other texts with the same seeds.

Three of the models are told what day it is. The chat templates of Muse Glimmer and gpt-oss-20b write today's date into every prompt, and llama-server hands today's date to the template of Llama 3.1 8B, which does the same. In all our runs of the three it was 29 December 2026 (`prompt-dates.txt`), so on another day their answers will not be ours letter for letter even at temperature 0. How much that is we saw in another measurement of ours, with the same 84 questions to documents: one day later Muse Glimmer named another list of passages in 36 answers, and as many right ones as before. For Muse the date can be fixed with `"chat_template_kwargs": {"current_date": "2026-12-29"}`. The other models get no date.

`command.sh` is the command of the page. `command_check.py` started it word for word (`command-check.json`): the first text is the same, letter for letter, as in `raw/texts`. The same file describes the laptop. `machine.py` wrote `machine.json`: the laptop and the drive with the model files; the source folder is the archive of the tag file by file, the archive names the commit, the libraries that the server loads were compiled in that folder before the first run, and no connector of the NVIDIA card is in use. It was written after the runs, at the time that stands in it.

The results go to a new folder, `my-raw/`; our files in `raw/` stay as they are, and a step whose result is already there is not run again. Words that are not in our list are printed at the end, they have to be decided by reading. The table of language errors needs the proofreader too, so a repeat prints only the words that do not exist. `words.py` and `agreement.py` need pymorphy3, everything else is the standard library. The comments in the measuring scripts are in Russian.

`measure.py` starts Qwen4-35B-A3B and gpt-oss-20b with the setting that fitted our 12 GB card. Our own runs tried the steps before it too, except the last one, gpt-oss-20b with thinking; those are the `.failed` files, and some of them crashed the server at the first calculation. `stand.py` switches off the core dump of such a crash.

`count.py` recounts our own files as they are, without a graphics card.

## Licenses

Data and documentation: CC BY 4.0. Scripts: MIT. The model files keep their own licenses.

## What was changed before publication

See `REDACTION.md`. `redact.py` prepared `raw/`, `extra/` and `repeats/`, nothing was edited by hand; `redaction.txt`, `extra/redaction.txt` and `repeats/redaction.txt` are what it printed.
