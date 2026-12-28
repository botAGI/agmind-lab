# Muse Glimmer 1.5 30B on a laptop GPU with 12 GB, and Qwen4-35B-A3B next to it

Raw data of a measurement by AGmind Systems Lab, 28 December 2026. Two questions from many people: does Muse Glimmer 1.5 fit into 12 GB, and is it the one to run there, or is Qwen4-35B-A3B better.

Write-ups:

- Muse Glimmer 1.5 30B on 12 GB: https://agmind.ai/reports/muse-glimmer-1-5-30b-12gb-gpu/ (EN), https://agmind.ai/ru/reports/muse-glimmer-1-5-30b-12gb-gpu/ (RU)
- Muse Glimmer 1.5 or Qwen4-35B-A3B: https://agmind.ai/reports/muse-glimmer-or-qwen4-35b-12gb-gpu/ (EN), https://agmind.ai/ru/reports/muse-glimmer-or-qwen4-35b-12gb-gpu/ (RU)

**Status: exploratory, one laptop, one build of each engine.** It is not a methodology-v1 result and not part of the agmind.ai claim registry.

## What ran

| | |
|---|---|
| Laptop | AMD Ryzen 9 9955HX, 31,237 MiB of RAM, NVIDIA GeForce RTX 5070 Ti Laptop GPU with 12,227 MiB, up to 140 W |
| System | Arch Linux, kernel 7.3.10-4, NVIDIA driver 620.85.02, on mains, power profile `performance`. The screen runs on the built-in graphics: the card was empty before every start |
| Engine | llama.cpp `b13747`, commit `6a1e889f728c662bff50916d71152465b059c69f`, built from the release archive with CUDA 13.5. The archive has no git history, so the version line in the logs reads "build 0, commit unknown" |
| Second engine | [Basalt](https://github.com/jesdga95/basalt) 0.7.2, release archive linux-x64, sha256 `2fea0afddfc95f6860628905c8001d6bb1e65e4514ff6e923c8cc241346aa04d`. It serves [Qwen4-35B-A3B-NVFP4.basalt](https://huggingface.co/jesdga/Qwen4-35B-A3B-Basalt), 34,384,266,513 bytes, sha256 `09bc931b1a7b8e2544fcc2b9d8c567f72e778fd4b4cbad0d7c21f7a74e3d07c0`: experts in NVFP4, dense layers in int8, KV cache int8, the drafter is the model's own MTP head |
| Model files | GSQ-RCO IQ3_XXS and IQ2_XS and the DFlash-2 drafter from https://huggingface.co/ISTA-DASLab/Muse-Glimmer-1.5-30B-GSQ-RCO-GGUF, the official INT4-Q4_K from https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B-GGUF. Pinned addresses, sizes and sha256: `raw/env.json` |

## What was measured

| Folder | Question | How |
|---|---|---|
| `raw/asis` | What happens with no flags at all | `llama-server -m FILE`: the window and the layers on the card llama.cpp chooses itself, two short questions |
| `raw/fit` | How large a window fits | `-ngl 99 -fit off -np 1`, steps of 8,192 tokens. A window counts if the server starts and answers a prompt of more than two thousand tokens |
| `raw/ladder` | Speed on a long text | Two short questions first, without the book. Then the window is filled with the beginning of *War and Peace* (public domain) and three questions follow: a code from a line hidden in the middle of the text, a retelling, a JSON list of 25 characters. 4,096 tokens of the window are set aside for the question, the thinking and the answer |
| `raw/draft`, `raw/draft-n`, `raw/tasks/iq2-low-draft*` | Does the drafter help | The DFlash-2 drafter from the authors of the files, 1.88 GB. The same questions with `--spec-type draft-dflash --spec-draft-n-max 15`, then 4 and 8. The everyday tasks with 15 and with 4. The largest window with the drafter, 40,960, was searched for at 15 and then checked at 4 |
| `raw/tasks` | Does it keep to instructions in Russian, and how long should it think | 20 everyday tasks with 64 written rules (`tasks.json`, checked by `check.py`), efforts low, medium, high, xhigh. Three runs at temperature 1.0 and one control run at temperature 0 for low; the window is 32,768. Which rules failed: `tasks-results.md`, in Russian |
| `raw/terms` | Can it read a contract | 84 plain questions to the terms of eight services. The model gets the whole document in numbered passages and names three. The window is 32,768. A passage counts as right if it contains a phrase chosen before the run; the phrases are in `terms-questions.json`. The texts belong to the services and are not included. For scale, the same questions answered by an embedding search: `search-baseline.txt` |
| `raw/control` | Is the background download visible in the numbers, and does the speed of Qwen4 hold | Two steps of Muse Glimmer repeated after the downloads, plus one question three times with the flags of the main command of the write-up. Two steps of Qwen4 repeated twice in the evening |
| `raw/repeat` | Can someone else run this folder | What `repeat.sh quick` gave from a fresh copy of the folder: its tables, `count.txt`, and the answers that can be compared with ours |
| `raw/page` | Do the two commands of the write-up work as printed | `page-commands.sh` holds them word for word, `page_commands.py` runs each through bash as it stands, at the default port, with the level only in the server's flag. All we set besides is a variable for a more detailed log. The five questions with a full window, then the 20 tasks once at temperature 0 |
| `raw/qwen4-ladder` | Speed of Qwen4 on a long text | The same novel, the same five questions, windows of 8,192 to 262,144 tokens, thinking off (`qwen4_ladder.py`, the script of our Basalt measurement of 10 December). It fills the window more tightly: 1,536 tokens are set aside, not 4,096 |
| `raw/tasks/qwen4-*`, `raw/terms/qwen4-*` | The same tasks and contracts for Qwen4 | Effort low in both, plus the default effort for the tasks and thinking off for the contracts. Sampling from its model card: temperature 1.0, top_p 0.95, top_k 20; the contracts at temperature 0 |
| `raw/ram.csv`, `raw/ram-65536.csv`, `raw/memory` | How much system memory each server takes | `ram.py` reads `/proc` every two seconds. `raw/memory` holds two steps made for it: the flags of the main command and a full window, at 114,688 and at 65,536 tokens |
| `raw/starts` | How the servers behind the tasks and the contracts were loaded | Of each llama-server log the part before the first request: layers on the card, window, memory. For the official file it shows 36 layers of 53 at a window of 32,768. The three logs of Basalt are whole |
| `raw/interview.jsonl` | Material for a video | 48 one-line replies about being squeezed, used only to count invented words |

Some statements come from reading the answers, not from a script: contract questions where a model chose another passage than our phrase, invented words, mistakes in the retellings. They are listed in `reading-notes.md`. Behind the words stands a dictionary check of every Russian word, `words.py`, its output is `words.txt`. `words_check.py` is the script of [our measurement of 17 December](https://agmind.ai/reports/27b-ternary-model-6gb/), unchanged: it counts the answers that hold a word missing from the dictionary and skips the words of the tasks themselves. Its output for this measurement is `words-check.json`.

Speed questions run at temperature 0 and effort `low`. The tasks run as the model card advises: temperature 1.0, top_p 0.95, top_k 64. The terms run at temperature 0. The conditions were written down before the main runs; the first start and the search for the largest window came before that. The draft length of 4 was tried on the everyday tasks and at 32,768 tokens after it had come out ahead at 8,192.

## Results

![Speed of the answer by length of the text, three settings](speed.png)

Everything below is printed by `python3 count.py` from the raw files. "First token" is the first piece the server sends, thinking included; "first word" is the first piece of the answer itself. The tokens of a request include the instruction, the question and the line we hid. The next column says how many of them are the book: the script takes a round number of tokens and cuts the piece at the end of a line, so we counted what is left afterwards with the same tokenizer (`book_tokens.py`, `raw/book-tokens.json`). `document.tokens` in every `step.json` is the round number. In the everyday tasks the medians and the slowest answer are taken over the runs at temperature 1.0, while the number of answers and the tool calls include the control run at temperature 0.

System memory was read in two ways. In the table of Qwen4 it is the largest of three readings, after loading, after reading the text and after the last answer, with both processes of Basalt added up. In the last memory table it is the median of the last six readings of `ram.py` for the one process that holds the model. At a window of 65,536 the value of Qwen4 is the reading after its last answer; that of Muse Glimmer comes from the last twelve seconds of its last answer, while it was still writing, and all six readings are the same. Its value at 114,688 was read the same way.

### No flags at all: llama-server -m FILE

| file | layers on the card | window it chose | tok/s, 1st answer | tok/s, 2nd answer | first word, s | first word, s | peak VRAM, MiB |
|---|---|---|---|---|---|---|---|
| GSQ-RCO IQ3_XXS | 53/53 | 63,232 | 39.2 | 38.9 | 4.2 | 4.8 | 11342 |
| GSQ-RCO IQ2_XS | 53/53 | 176,128 | 43.1 | 43.1 | 4.5 | 3.9 | 11324 |
| official INT4 Q4_K | 37/53 | 4,096 | 10.4 | 10.4 | 20.3 | 16.7 | 10596 |

### Largest window with every layer on the card (steps of 8,192)

| file | cache |  | window | VRAM, MiB |
|---|---|---|---|---|
| GSQ-RCO IQ2_XS | f16 | with the drafter | 40,960 | 11670 |
| GSQ-RCO IQ2_XS | f16 |  | 229,376 | 11826 |
| GSQ-RCO IQ2_XS | q8 |  | 368,640 | 11794 |
| GSQ-RCO IQ3_XXS | f16 | with the drafter | 0 |  |
| GSQ-RCO IQ3_XXS | f16 |  | 114,688 | 11822 |
| GSQ-RCO IQ3_XXS | q8 |  | 188,416 | 11790 |

### The window filled with a novel

| file | cache | window | tokens of the request | of them the book | read, tok/s | first token, s | line found | no document, tok/s | retelling, tok/s | JSON, tok/s | peak VRAM, MiB |
|---|---|---|---|---|---|---|---|---|---|---|---|
| GSQ-RCO IQ2_XS | f16 | 8,192 | 4,180 | 3,962 | 1,232 | 3.5 | yes | 42.2 | 40.1 | 40.0 | 8804 |
| GSQ-RCO IQ2_XS | f16 | 32,768 | 28,826 | 28,608 | 1,203 | 24.1 | yes | 42.2 | 39.7 | 39.7 | 9140 |
| GSQ-RCO IQ2_XS | f16 | 65,536 | 61,622 | 61,404 | 1,127 | 54.9 | yes | 42.1 | 38.5 | 38.5 | 9590 |
| GSQ-RCO IQ2_XS | f16 | 131,072 | 127,184 | 126,966 | 996 | 127.9 | yes | 42.0 | 36.2 | 36.3 | 10488 |
| GSQ-RCO IQ2_XS | f16 | 229,376 | 225,403 | 225,185 | 849 | 266.0 | yes | 42.1 | 33.5 | 33.6 | 11828 |
| GSQ-RCO IQ3_XXS | f16 | 8,192 | 4,180 | 3,962 | 1,230 | 3.5 | yes | 38.7 | 36.9 | 36.8 | 10366 |
| GSQ-RCO IQ3_XXS | f16 | 32,768 | 28,826 | 28,608 | 1,197 | 24.2 | yes | 38.5 | 36.5 | 36.4 | 10702 |
| GSQ-RCO IQ3_XXS | f16 | 65,536 | 61,622 | 61,404 | 1,121 | 55.1 | yes | 38.4 | 35.4 | 35.4 | 11154 |
| GSQ-RCO IQ3_XXS | f16 | 114,688 | 110,647 | 110,429 | 1,021 | 108.6 | yes | 38.4 | 33.9 | 34.0 | 11824 |
| GSQ-RCO IQ3_XXS | q8 | 65,536 | 61,622 | 61,404 | 1,112 | 55.6 | yes | 37.9 | 28.7 | 28.7 | 10724 |
| GSQ-RCO IQ3_XXS | q8 | 131,072 | 127,184 | 126,966 | 982 | 129.8 | yes | 37.9 | 22.9 | 22.9 | 11296 |
| GSQ-RCO IQ3_XXS | q8 | 188,416 | 184,531 | 184,313 | 891 | 207.5 | yes | 37.9 | 19.7 | 19.7 | 11792 |

### The same with the DFlash-2 drafter

| file | cache | window | tokens of the request | of them the book | read, tok/s | first token, s | line found | no document, tok/s | retelling, tok/s | JSON, tok/s | peak VRAM, MiB |
|---|---|---|---|---|---|---|---|---|---|---|---|
| GSQ-RCO IQ2_XS | f16 | 8,192 | 4,180 | 3,962 | 1,209 | 3.5 | yes | 36.5 | 36.3 | 65.6 | 11358 |
| GSQ-RCO IQ2_XS | f16 | 32,768 | 28,826 | 28,608 | 1,185 | 24.4 | yes | 36.6 | 28.6 | 59.4 | 11670 |
| GSQ-RCO IQ2_XS | f16 | 40,960 | 37,019 | 36,801 | 1,166 | 31.9 | yes | 36.6 | 29.8 | 55.6 | 11774 |

### Two steps of Muse Glimmer run again after the downloads (raw/control)

| file | cache | window | tokens of the request | of them the book | read, tok/s | first token, s | line found | no document, tok/s | retelling, tok/s | JSON, tok/s | peak VRAM, MiB |
|---|---|---|---|---|---|---|---|---|---|---|---|
| GSQ-RCO IQ3_XXS | f16 | 65,536 | 61,622 | 61,404 | 1,117 | 55.3 | yes | 38.2 | 35.1 | 35.2 | 11152 |
| GSQ-RCO IQ3_XXS | q8 | 65,536 | 61,622 | 61,404 | 1,109 | 55.8 | yes | 37.8 | 28.5 | 28.5 | 10724 |

### Twenty everyday tasks in Russian, rules kept of 64

| model and effort | answers, the control included | rules kept, run by run, the control last | answers at temperature 1.0 | tokens per answer, median of these | of them thinking | seconds per answer, median of these | slowest of these, s | cut |
|---|---|---|---|---|---|---|---|---|
| iq2-low-draft | 80 | 64, 64, 63, 63 | 60 | 158 | 118 | 2.1 | 6.5 | 0 |
| iq2-low-draft4 | 80 | 64, 64, 63, 64 | 60 | 168 | 120 | 2.3 | 5.5 | 0 |
| iq2-low | 80 | 64, 64, 63, 64 | 60 | 172 | 122 | 4.2 | 24.4 | 0 |
| iq3-high | 20 | 64 | 20 | 698 | 636 | 18.5 | 64.8 | 0 |
| iq3-low | 80 | 63, 63, 64, 63 | 60 | 180 | 128 | 4.9 | 9.1 | 0 |
| iq3-medium | 20 | 63 | 20 | 328 | 280 | 8.7 | 20.1 | 0 |
| iq3-xhigh | 60 | 62, 64, 64 | 60 | 742 | 680 | 19.7 | 104.0 | 0 |
| q4-low | 80 | 64, 63, 63, 63 | 60 | 170 | 114 | 16.6 | 31.6 | 0 |
| qwen4-default | 20 | 57 | 20 | 218 | 152 | 1.2 | 3.7 | 0 |
| qwen4-low | 80 | 63, 62, 58, 60 | 60 | 104 | 42 | 0.7 | 2.7 | 0 |

### The same tasks added up

| model and effort | runs at temperature 1.0 | rules kept in these runs | tasks without a broken rule | valid tool calls, the control included | of |  |
|---|---|---|---|---|---|---|
| iq3-low | 3 | 190 of 192 | 58 of 60 | 24 | 24 |  |
| iq2-low | 3 | 191 of 192 | 59 of 60 | 24 | 24 |  |
| iq2-low-draft | 3 | 191 of 192 | 59 of 60 | 24 | 24 |  |
| iq2-low-draft4 | 3 | 191 of 192 | 59 of 60 | 24 | 24 |  |
| q4-low | 3 | 190 of 192 | 58 of 60 | 24 | 24 |  |
| iq3-medium | 1 | 63 of 64 | 19 of 20 | 6 | 6 |  |
| iq3-high | 1 | 64 of 64 | 20 of 20 | 6 | 6 |  |
| iq3-xhigh | 3 | 190 of 192 | 58 of 60 | 18 | 18 |  |
| qwen4-low | 3 | 183 of 192 | 53 of 60 | 24 | 24 |  |
| qwen4-default | 1 | 57 of 64 | 16 of 20 | 6 | 6 |  |
| the runs with the drafter |  |  |  | 48 | 48 |  |
| all runs of Muse Glimmer |  |  |  | 150 | 150 |  |

### The servers behind the tasks and the contracts (raw/starts)

| run | layers on the card | window | weights on the card, MiB |
|---|---|---|---|
| tasks-iq2-low-draft | 53/53 | 32,768 | 7,902 |
| tasks-iq2-low-draft4 | 53/53 | 32,768 | 7,902 |
| tasks-iq2-low | 53/53 | 32,768 | 7,902 |
| tasks-iq3-high | 53/53 | 32,768 | 9,465 |
| tasks-iq3-low | 53/53 | 32,768 | 9,465 |
| tasks-iq3-medium | 53/53 | 32,768 | 9,465 |
| tasks-iq3-xhigh | 53/53 | 32,768 | 9,465 |
| tasks-q4-low | 36/53 | 32,768 | 9,810 |
| terms-iq2-low | 53/53 | 32,768 | 7,902 |
| terms-iq3-low | 53/53 | 32,768 | 9,465 |
| terms-q4-low | 36/53 | 32,768 | 9,810 |

### The drafter on the everyday tasks

| run | answers | seconds for all | tool calls | tok/s | text answers | tok/s | draft tokens accepted, % |
|---|---|---|---|---|---|---|---|
| iq2-low | 80 | 372.8 | 24 | 41.4 | 56 | 42.2 |  |
| iq2-low-draft | 80 | 189.7 | 24 | 137.1 | 56 | 75.6 | 26.8 |
| iq2-low-draft4 | 80 | 208.2 | 24 | 90.6 | 56 | 72.6 | 60.9 |

### How many draft tokens at a time, IQ2_XS

| window | --spec-draft-n-max | no document, tok/s | retelling, tok/s | JSON, tok/s |
|---|---|---|---|---|
| 8,192 | 4 | 48.3 | 45.9 | 61.6 |
| 8,192 | 8 | 36.4 | 37.0 | 58.5 |
| 32,768 | 4 | 48.4 | 40.0 | 60.8 |
| 40,960 | 4 | 48.4 | 37.7 | 60.8 |

### 84 questions to the terms of eight services

| model and effort | questions | right passage named first | among the three named | seconds, median | first question to a document, s | all questions, s | tokens per answer, median | prompt, up to tokens |
|---|---|---|---|---|---|---|---|---|
| iq2-low | 84 | 73 | 82 | 6.6 | 9.8 to 19.9 | 662.8 | 247.0 | 16,446 |
| iq3-low | 84 | 73 | 82 | 6.4 | 8.6 to 23.9 | 637.0 | 222.5 | 16,446 |
| q4-low | 84 | 75 | 82 | 21.7 | 27.6 to 49.9 | 2,039.8 | 202.5 | 16,446 |
| qwen4-low | 84 | 76 | 83 | 0.7 | 1.3 to 2.8 | 70.2 | 109.0 | 18,038 |
| qwen4-off | 84 | 71 | 81 | 0.2 | 0.7 to 2.1 | 25.9 | 11.0 | 18,039 |

### The same questions, two runs side by side

| runs | same first passage | same outcome | both right first | only the first run | only the second | neither |
|---|---|---|---|---|---|---|
| iq3-low and iq2-low | 80 | 82 | 72 | 1 | 1 | 10 |
| iq3-low and q4-low | 79 | 80 | 72 | 1 | 3 | 8 |
| iq3-low and qwen4-low | 76 | 77 | 71 | 2 | 5 | 6 |
| qwen4-low and qwen4-off | 73 | 77 | 70 | 6 | 1 | 7 |

### Qwen4-35B-A3B in Basalt 0.7.2 with its MTP drafter, the same novel

| window | tokens read | read, tok/s | first token, s | line found | no document, tok/s | retelling, tok/s | JSON, tok/s | VRAM, MiB | memory of the server, GiB | free memory left, GiB |
|---|---|---|---|---|---|---|---|---|---|---|
| 8,192 | 6,635 | 7,422 | 0.9 | yes | 194.4 | 182.1 | 241.4 | 11024 | 15.0 | 5.9 |
| 32,768 | 31,266 | 6,379 | 4.9 | yes | 198.5 | 166.4 | 216.7 | 11022 | 18.9 | 3.0 |
| 65,536 | 64,104 | 8,841 | 7.3 | yes | 189.7 | 151.6 | 211.8 | 11022 | 19.5 | 2.5 |
| 131,072 | 129,588 | 9,220 | 14.2 | yes | 190.8 | 161.0 | 213.8 | 11022 | 20.9 | 2.8 |
| 262,144 | 260,337 | 8,431 | 31.1 | yes | 200.4 | 146.7 | 201.6 | 11022 | 20.7 | 2.5 |

### Two steps of Qwen4 run again in the evening (raw/control/qwen4-1, qwen4-2)

| repeat | window | tokens read | read, tok/s | first token, s | line found | no document, tok/s | retelling, tok/s | JSON, tok/s | VRAM, MiB | memory of the server, GiB | free memory left, GiB |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 8,192 | 6,635 | 7,616 | 0.9 | yes | 183.8 | 175.8 | 220.0 | 11024 | 15.0 | 6.1 |
| 2 | 8,192 | 6,635 | 7,488 | 0.9 | yes | 174.8 | 166.8 | 228.7 | 11024 | 15.0 | 6.1 |
| 1 | 65,536 | 64,104 | 9,156 | 7.1 | yes | 174.6 | 148.0 | 205.4 | 11022 | 19.2 | 2.8 |
| 2 | 65,536 | 64,104 | 9,152 | 7.1 | yes | 174.2 | 142.2 | 204.4 | 11022 | 18.9 | 3.0 |

### The same request a second time (raw/repeat): how many answers came out the same

| run | answers | the same to the letter | same first passage | right first in the repeat | among three in the repeat |
|---|---|---|---|---|---|
| tasks-iq2-low | 20 | 20 |  |  |  |
| tasks-qwen4-low | 20 | 10 |  |  |  |
| terms-qwen4-off | 84 | 73 | 83 | 71 | 80 |

### System memory of the server process, every two seconds (raw/ram*.csv)

| model file | window | at the end, GiB | of it its own, without pages of the model file, GiB | peak while loading included, GiB | free memory left, GiB | samples |
|---|---|---|---|---|---|---|
| Muse-Glimmer-1.5-30B-GSQ-RCO-IQ3_XXS.gguf | 65,536 | 4.9 | 2.2 | 7.6 | 18.9 | 80 |
| Muse-Glimmer-1.5-30B-INT4-Q4_K.gguf | 32,768 | 12.3 | 6.8 | 12.8 | 13.7 | 975 |
| Muse-Glimmer-1.5-30B-GSQ-RCO-IQ2_XS.gguf | 8,192 | 4.8 | 2.0 | 10.7 | 18.7 | 86 |
| Qwen4-35B-A3B-NVFP4.basalt | 32,768 | 17.6 | 17.3 | 18.6 | 2.7 | 94 |
| Qwen4-35B-A3B-NVFP4.basalt | 8,192 | 14.6 | 14.4 | 14.6 | 5.9 | 13 |
| Qwen4-35B-A3B-NVFP4.basalt | 65,536 | 19.2 | 18.0 | 19.2 | 2.5 | 18 |
| Qwen4-35B-A3B-NVFP4.basalt | 131,072 | 20.4 | 17.8 | 20.4 | 2.9 | 20 |
| Qwen4-35B-A3B-NVFP4.basalt | 262,144 | 20.3 | 18.1 | 20.4 | 2.5 | 29 |
| Muse-Glimmer-1.5-30B-GSQ-RCO-IQ3_XXS.gguf | 114,688 | 5.6 | 2.9 | 12.3 | 18.0 | 112 |

### The two commands of the write-up, word for word, a check of its own (page-commands.sh)

| command | file | layers on the card | window | same prompt as with the level in the request | tokens of the request | first token, s | line found | no document, tok/s | retelling, tok/s | JSON, tok/s | peak VRAM, MiB | rules kept, temperature 0 | valid tool calls |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| main | GSQ-RCO IQ3_XXS | 53/53 | 114,688 | yes | 110,647 | 108.3 | yes | 38.8 | 34.0 | 34.0 | 11826 | 63 of 64 | 6 of 6 |
| drafter | GSQ-RCO IQ2_XS | 53/53 | 40,960 | yes | 37,019 | 31.9 | yes | 48.3 | 37.6 | 60.8 | 11774 | 64 of 64 | 6 of 6 |

### Control: during the downloads / after them

| step | read, tok/s | no document, tok/s | retelling, tok/s | JSON, tok/s |
|---|---|---|---|---|
| iq3-f16-65536 | 1,121.2 / 1,117.3 | 38.4 / 38.2 | 35.4 / 35.1 | 35.4 / 35.2 |
| iq3-q8-65536 | 1,111.8 / 1,109.2 | 37.9 / 37.8 | 28.7 / 28.5 | 28.7 / 28.5 |

## Limits

- One laptop and one build of each engine. Another 12 GB card will have another speed; the window should be close.
- Muse Glimmer against Qwen4 is a comparison of two ready setups: different engines, different compression, different drafting. It does not tell the architectures apart.
- The efforts medium and high ran once, low and xhigh three times. A difference of one or two rules between them means nothing.
- 20 tasks and 84 questions check obedience, reading and Russian. They say nothing about code or mathematics.
- We wrote the 84 questions ourselves, for a search model on a page about terms of service, before this measurement.
- Downloads ran in the background during the first steps. `raw/control` shows what that changed.
- Images were not tried.

## Repeat it

1. Build llama.cpp `b13747` with CUDA so that `llama-server` lies in `$MUSE_STAND/src/llama.cpp-b13747/build-cuda/bin`; `MUSE_STAND` is `~/muse-stand` unless you set it. For the Qwen4 half unpack Basalt 0.7.2 into `~/basalt/engine/basalt-v0.7.2-linux-x64` and put its model file into `~/basalt/models`. Our Basalt takes CUDA from two Python packages, `nvidia-cublas` 13.1.0.3 and `nvidia-cuda-runtime` 13.0.96: they lie in a Python 3.14 environment, `.venv` inside the engine's folder, and the scripts look for them there.
2. Download the files of `fetch.tsv` into `$MUSE_STAND/models`: address, name, size and sha256 of each.
3. The novel: `python3 make_haystack.py PAGES ~/basalt/haystack/voina-i-mir.txt`, where PAGES holds four pages from az.lib.ru named in the script. The file must come out with the sha256 `611f38f7364c10d09c487f682d50b4178ef5dc2bdab7f730add024d049c28f08`.
4. The terms: save the eight pages of `terms-questions.json`, then `python3 prepare_terms.py PAGES $MUSE_STAND/terms`. It compares its passages with ours and says which service has changed its text since.
5. Run the list:

```sh
bash repeat.sh quick     # one short step of each kind: is everything in place
bash repeat.sh all       # every run of the two models behind the tables above, with our parameters
```

Every command is written out in `repeat.sh`. The results go to a new folder, `my-raw/`; our files in `raw/` stay as they are. A step whose result is already in `my-raw/` is not run again, so `all` can follow `quick` or go on after a stop; a step whose server did not start is tried again, except the search for the largest window (`my-raw/fit`), where that is a result. The scripts write Russian keys, `translate_keys.py` knows the English for them, so `python3 count.py my-raw` prints your tables in the shape of the tables above, and one more: your answers against ours, request by request. The comments in the measuring scripts are in Russian.

We tried the list ourselves: copied this folder to a new place on the same laptop and ran `repeat.sh quick` there. It went through from the first command to the tables in 16 minutes. `raw/repeat/count.txt` holds the tables `count.py my-raw` makes of that run.

- llama.cpp gave the same windows, and speeds within 2%. All 20 everyday answers of IQ2_XS came out the same to the letter, at temperature 1.0 with the same seed.
- Basalt does not repeat itself to the letter. Of 20 everyday answers 10 were the same. In the 84 contract questions with thinking off, at temperature 0, it named the same first passage 83 times: 71 right first and 80 among three, against 71 and 81 before.
- Basalt also wrote 3 to 14% slower in that window of 8,192. So we ran its steps at 8,192 and 65,536 twice more that evening. At 65,536 the retelling went at 148.0 and 142.2 tokens a second against 151.6 in the main run, and the first token came after 7.1 s against 7.3.

After that run the list learned to skip finished steps and to go on when a server does not start. We checked this part with stand-ins in place of both engines: a second `quick` over a finished folder started nothing, and `all` went through to the tables.

`count.py` and `check.py raw/tasks/*.jsonl` recount our own files as they are, without a graphics card.

## Licenses

Data and documentation: CC BY 4.0. Scripts: MIT. The model files keep their own licenses.

## What was changed before publication

See `REDACTION.md`. `redact.py` prepared `raw/`, nothing was edited by hand; `redaction.txt` is what it printed.

The texts of the eight terms of service are not here: they belong to the services. `terms-questions.json` gives the addresses, the questions, the numbers of the right passages and a few words by which each passage is found; `passages.py` is the script that cut a saved page into passages. The common address of Spotify opens the terms of the country you connect from, so the list gives the Russian edition: it has the same 116 passages.
