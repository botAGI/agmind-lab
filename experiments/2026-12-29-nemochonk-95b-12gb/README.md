# Can Mistral 5 Nano (NemoChonk 95B) run on a 12 GB graphics card with 32 GB of RAM?

Raw data of a measurement by AGmind Systems Lab, 29 December 2026. Two guides tell people with such a card and 32 GB of RAM to pick a smaller model. We started the 26.8 GB file on such a laptop and gave it the work that 26 smaller models did on the same card.

Write-up: https://agmind.ai/reports/mistral-5-nano-nemochonk-95b-12gb-gpu/ (EN), https://agmind.ai/ru/reports/mistral-5-nano-nemochonk-95b-12gb-gpu/ (RU).

**Status: exploratory, one laptop, one build, one file of the model.** It is not a methodology-v1 result and not part of the agmind.ai claim registry.

## What was known before us

- [Unsloth](https://unsloth.ai/docs/models/mistral-5-nemochonk), who made the file, suggest exactly it for 32 GB, "with a shorter context", without numbers for speed. By [their own check](https://unsloth.ai/docs/models/mistral-5-nemochonk) this file picks the same next token as their lossless 8-bit file in 81.84% of cases on average, in 91.7% on mathematics and in 77.6% on their Chinese, Japanese, French and multilingual sets; "multilingual chat is the hardest at 2-bit and 3-bit". Russian is not named.
- [Local AI Master](https://localaimaster.com/blog/mistral-5-nano-local-setup) and [Botmonster](https://botmonster.com/ai/mistral-5-nano-runs-on-an-old-gaming-gpu-plus-64-gb-of-ram/) say to take a smaller model with 32 GB of RAM; the first says so for cards of 8 to 16 GB and adds that it has not run this one. [Atomic Chat](https://atomic.chat/blog/guides/how-to-run-mistral-5-nano-locally) (22 December 2026) names its own IQ2_XXS for such a computer, with the experts in RAM, and says: "We haven't measured speeds for this setup".
- [TernaryNet](https://huggingface.co/TernaryNet/T-NemoChonk-Nano-95B-A7B-Preview-GGUF), who make a neighbouring build, tested this very file next to their own on six benchmarks of reasoning, coding, knowledge and instruction following: 89.4% correct on average, the original model 93.6%, at the thinking level `high` and with up to 131,072 tokens for an answer.
- Others ran the model on 12 GB cards. Two examples with 64 GB of RAM and a 4-bit file are [on an RTX 4070](https://carteakey.dev/blog/local-inference/nemochonk-95b-on-an-rtx-4070/) and [on an RTX 3060](https://news.ycombinator.com/item?id=51093085). The same 12 GB and 32 GB stand in the README of [nemochonk-5070](https://github.com/IlyaasK/nemochonk-5070), an engine for several models, this one among them: a desktop RTX 5070, weights packed in its own format, 76 tok/s on average by its author's measurement, 44 to 54 with a text of 86,000 tokens. Our file, converted for the engine Basalt-Ada, wrote 87 and 72 tok/s in two requests, of 91,462 and 92,375 tokens, [on an RTX 4070 with 48 GB of RAM](https://github.com/KurrynDev13/Basalt-Ada/issues/114). Both engines guess words ahead; llama.cpp did not do so in our runs. In plain llama.cpp the owner of an RTX 5070 Ti with 16 GB and of 32 GB of RAM [got 60 tok/s](https://huggingface.co/jesdga/Mistral-5-Nano-Basalt/discussions/5#6b2665e4e478f40de4138a8b) from an IQ2_XXS build with a window of 256k tokens (19 December 2026) and was not satisfied: "even gemma 4 12b is smarter compared to the 2bit quant". Whose build it was, that message does not say. Of Unsloth's 2-bit one, compared with other 2-bit ones, the same person wrote [in another thread](https://huggingface.co/unsloth/NemoChonk-Nano-95B-A7B-Preview-GGUF/discussions/5#6b2664a83a77d69f400e8f07): "better, yes, but not really usable".
- Mistral 5 Nano, run through Mistral's own service, is in the [table of RuQualBench](https://huggingface.co/spaces/kristaller486/RuQualBench), where a neural network counts errors in Russian answers: 8.7 per 1,000 tokens, weighted, against 7.0 of Gemma 4 12B (read on 29 December 2026). Per answer it is 4.1 against 7.1, because its answers are half as long. How the weights are stored there, the table does not say. So the two bits may not be the only reason for its errors.

A measurement of plain llama.cpp with 12 GB on the card and 32 GB of RAM we did not find (last look: 30 December 2026). `--moe-cache-fit` is a part of llama.cpp, described in its `docs/moe-cache.md`.

## What ran

| | |
|---|---|
| Laptop | AMD Ryzen 9 9955HX, 31,237 MiB of RAM, of which the system and other open programs held 6 to 7 GiB, NVIDIA GeForce RTX 5070 Ti Laptop GPU with 12,227 MiB, the screen runs on the integrated graphics; the model file lies on an NVMe drive (`machine.json`) |
| Engine | llama.cpp `b13747`, commit `6a1e889f728c662bff50916d71152465b059c69f`, own build with CUDA 13.5. The program itself says "build 0, commit unknown", because it was built from the archive of the tag; what ties it to this commit is in `machine.json` |
| Model | `NemoChonk-Nano-95B-A7B-Preview-UD-IQ2_XXS.gguf`, 26,760,020,512 bytes, sha256 `72a642e0b534291b6af359d08813d31d674d33cd0c5312ee035c0dc081b55839`, [pinned version](https://huggingface.co/unsloth/NemoChonk-Nano-95B-A7B-Preview-GGUF/tree/230bd63684ec5070de38c6feecec8ce2767de429) |

95 billion weights, about 7 billion of them at work for each token: 10 of 512 experts in a layer. That is why a file more than twice the size of the card can still be quick.

## What was measured

| Folder | Question | How |
|---|---|---|
| `raw/asis`, `raw/auto`, `raw/cache` | Does it start, how fast is it, how much memory does it take | without a flag; with the window only, `-c N`; with `--moe-cache-fit -c N`. In each run two short questions; in `raw/auto` and `raw/cache` then a part of "War and Peace" that leaves 4,096 tokens of the window free, with a code word hidden in the middle: find it, retell the text, list 25 characters. Temperature 0 |
| `raw/again`, `raw/more` | How much do the runs differ | the window of 32,768 four times more, both ways |
| `raw/tune`, `raw/tuned`, `raw/share` | Can the cache be made faster | `scripts/moe-cache-tune.py` of llama.cpp, given a command with `-cmoe -ub 8192 -b 8192` (`--moe-cache-fit` reads in pieces of 8,192 tokens too); the same five questions with these flags and with the size and the share it advised, where the long document found no room on the card any more; then, three times, with `--moe-cache-fit` and only the share |
| `raw/terms` | Does it find the answer in a whole document | 84 plain questions to the Russian terms of eight services: name three passages. Temperature 0, one run |
| `raw/tasks`, `raw/think` | Does it keep to conditions, and does more thinking help | 14 everyday tasks and 6 tool calls, three seeds, thinking `low` and `high` |
| `raw/texts`, `raw/texts2` | How clean is the Russian | ten texts, three seeds, thinking `low`; about 250 or 300 words were asked for, all 30 are counted, they have 170 to 311 |
| `raw/work` | Which way is quicker in real work | the everyday tasks and the documents once more, started with `--moe-cache-fit` |
| `cold/`, `half/` | Does a lower temperature make its Russian cleaner, as 0.1 did with most of the smaller models | the texts and the everyday tasks once more, with `--temp 0.1` and with `--temp 0.5`. Both folders are laid out like `raw/`, each has its own readings and its own list of errors |
| `raw/ram.csv`, `raw/io.csv` | What is left of the memory, how much is read from the disk, how much of the model file is in memory | every two and every five seconds from `/proc`, the last one with `fincore` |

The documents, the tasks and the texts run with the command that needed less time for the five questions of the window of 32,768 in its first run. The rule was written down before the runs (`prediction.md`); it chose `-c 32768`. Later runs showed that one run is too few to compare the two ways, hence `raw/more` and `raw/work`.

The documents, the tasks and the texts, their checks and the way the errors are counted are those of the [comparison of 26 models](https://github.com/botAGI/agmind-lab/tree/main/experiments/2026-12-29-russian-12gb-models). Its README explains them, its tables are the ones to compare with.

The texts of this model were proofread after those of the comparison, by the same proofreader (ChatGPT, GPT-6.2) and in the same way: twice, blind, only what both readings marked counts. To see whether it judged this model by the same measure, 30 texts of the comparison were read again in the same packs: 89 errors then, 99 now, 85 of them in the same places (`control.txt`). So this time it was about a tenth stricter. An AI assistant (Claude) went through all 76 errors once more: 65 are right, 9 disputable, 2 wrong (`checked.tsv`). The count was not corrected for it.

The texts at 0.1 and at 0.5 were read later on the same day, each time together with 30 other texts of the comparison: 65 errors then, 69 now, 62 of them in the same places with those at 0.1 (`cold/control.txt`); 78, 77 and 69 with those at 0.5 (`half/control.txt`). Claude went through all errors of these texts too. At 0.1, of 23: 21 right, 2 disputable, 0 wrong (`cold/checked.tsv`). At 0.5, of 25: 21, 4 and 0 (`half/checked.tsv`); `half/errors.tsv` lists two more, in a text that ran into the limit of tokens and is not counted.

`against.py` asks whether the difference in Russian between this model and Gemma 4 12B, or Qwen4-35B-A3B in four bits, is larger than chance; the texts of the others lie in their own folders. What it printed is `against.txt`: at 1.0 NemoChonk makes more errors than Gemma 4 12B, at 0.5 and at 0.1 the difference can be chance.

## Results

Everything below is printed by `python3 count.py` from the raw files; Python 3.9, 3.12 and 3.14 print the same.

### How it was started and how fast it is

Temperature 0, thinking low. The first short question comes right after the start. "No answer": the limit of tokens (2,000 for the retelling, 3,500 for the list) went into the thinking. "Error": the server answered "Compute error": the last piece of the long document found no room on the card any more, see server.log of that step.

| started with | window it got | run | start, s | peak on the card, MiB | short question: first word of the answer, s | the same question again: first word, s | writing, tok/s | long document: tokens read | reading, tok/s | code word: first word of the answer, s | code word found | next question to the document: tokens the server had to read, the question included | retelling: first word, s | writing, tok/s | list of 25: first word, s | writing, tok/s | all five answers, s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| no flag at all | 4,096 | 1 | 9.3 | 10,526 | 41.1 | 8.9 | 46.6 |  |  |  |  |  |  |  |  |  |  |
| -c | 8,192 | 1 | 8.0 | 10,630 | 34.4 | 9.2 | 52.5 | 4,166 | 152 | 28.2 | yes | 517 | 8.4 | 57.5 | 47.2 | 54.8 | 179.0 |
| -c | 32,768 | 1 | 5.8 | 10,906 | 16.8 | 6.8 | 62.3 | 28,661 | 713 | 41.7 | yes | 517 | 16.8 | 56.6 | 9.5 | 56.7 | 147.5 |
| -c | 32,768 | 2 | 5.5 | 10,906 | 13.4 | 6.7 | 61.7 | 28,661 | 761 | 39.0 | yes | 517 | 16.6 | 56.6 | 9.4 | 56.4 | 141.4 |
| -c | 32,768 | 3 | 5.0 | 10,906 | 10.0 | 7.2 | 60.4 | 28,661 | 778 | 38.3 | yes | 517 | 17.1 | 55.7 | 9.6 | 55.4 | 138.2 |
| -c | 32,768 | 4 | 4.8 | 10,906 | 8.7 | 6.9 | 61.0 | 28,661 | 763 | 38.9 | yes | 517 | 16.8 | 55.8 | 9.7 | 54.5 | 138.2 |
| -c | 32,768 | 5 | 4.8 | 10,906 | 9.6 | 7.0 | 61.4 | 28,661 | 785 | 37.9 | yes | 517 | 16.3 | 57.5 | 9.4 | 56.7 | 135.3 |
| -c | 131,072 | 1 | 4.8 | 10,668 | 7.6 | 6.5 | 54.6 | 127,052 | 675 | 190.5 | yes | 517 | 18.7 | 50.5 | 13.1 | 49.4 | 297.6 |
| --moe-cache-fit -c | 8,192 | 1 | 7.0 | 10,964 | 58.8 | 7.0 | 53.8 | 4,166 | 153 | 28.9 | yes | 4,167 | 11.8 | 63.3 | no answer | 60.0 | 206.2 |
| --moe-cache-fit -c | 32,768 | 1 | 5.6 | 11,372 | 29.8 | 4.8 | 68.9 | 28,661 | 702 | 42.3 | yes | 8,193 | no answer | 82.7 | 23.6 | 64.5 | 177.1 |
| --moe-cache-fit -c | 32,768 | 2 | 4.5 | 11,372 | 7.3 | 4.7 | 69.2 | 28,661 | 1447 | 21.0 | yes | 8,193 | 19.6 | 69.0 | 21.5 | 68.5 | 116.1 |
| --moe-cache-fit -c | 32,768 | 3 | 3.8 | 11,372 | 8.9 | 5.5 | 65.2 | 28,661 | 1447 | 21.0 | yes | 8,193 | 19.6 | 69.2 | 21.0 | 69.6 | 121.1 |
| --moe-cache-fit -c | 32,768 | 4 | 3.5 | 11,372 | 5.9 | 4.6 | 69.6 | 28,661 | 1114 | 27.1 | yes | 8,193 | 20.5 | 67.4 | 22.1 | 66.5 | 122.7 |
| --moe-cache-fit -c | 32,768 | 5 | 3.6 | 11,372 | 8.3 | 5.1 | 67.4 | 28,661 | 1465 | 20.8 | yes | 8,193 | no answer | 84.2 | 20.9 | 69.6 | 124.3 |
| --moe-cache-fit -c | 131,072 | 1 | 4.0 | 11,206 | 9.0 | 5.3 | 64.3 | 127,052 | 1112 | 117.5 | yes | 4,097 | 24.9 | 54.0 | 15.5 | 54.7 | 228.7 |
| --moe-cache-fit --moe-cache-cpu-share 0.8 -c | 32,768 | 1 | 4.1 | 11,378 | 10.7 | 5.8 | 67.7 | 28,661 | 1434 | 21.2 | yes | 8,193 | 12.6 | 72.1 | 35.6 | 75.5 | 127.5 |
| --moe-cache-fit --moe-cache-cpu-share 0.8 -c | 32,768 | 2 | 3.8 | 11,378 | 6.1 | 4.4 | 78.1 | 28,661 | 1587 | 19.3 | yes | 8,193 | 12.1 | 75.1 | 39.4 | 75.1 | 114.7 |
| --moe-cache-fit --moe-cache-cpu-share 0.8 -c | 32,768 | 3 | 3.8 | 11,378 | 8.6 | 5.6 | 70.5 | 28,661 | 1567 | 19.5 | yes | 8,193 | 12.1 | 75.3 | 27.8 | 75.7 | 114.3 |
| size and share of the cache as moe-cache-tune.py advises | 32,768 | 1 | 2.3 | 11,818 | 9.9 | 6.2 | 70.4 |  |  | error |  |  | error |  | error |  |  |

### Memory of the computer in the same runs

Every two seconds from /proc. The pages of the file count as free memory: the system takes them back when another program needs the room, and then they are read from the disk again. The last column was added during the runs, so the first ones do not have it.

| started with | window | run | own memory of the server, MiB | pages of the model file in it, MiB | held by everything else on the computer, MiB (median) | least memory the system could still give, MiB | read from the disk by the end, MiB |
|---|---|---|---|---|---|---|---|
| no flag at all | 4,096 | 1 | 966 | 11,887 | 6,272 | 23,853 |  |
| -c | 8,192 | 1 | 1,293 | 20,155 | 6,536 | 23,354 |  |
| -c | 32,768 | 1 | 1,226 | 19,548 | 6,188 | 23,806 |  |
| -c | 32,768 | 2 | 1,224 | 21,416 | 6,370 | 23,580 | 11,837 |
| -c | 32,768 | 3 | 1,216 | 22,780 | 6,328 | 23,599 | 3,933 |
| -c | 32,768 | 4 | 1,221 | 22,790 | 6,308 | 23,495 | 4,080 |
| -c | 32,768 | 5 | 1,221 | 22,795 | 6,337 | 23,668 | 1,693 |
| -c | 131,072 | 1 | 1,412 | 23,148 | 6,383 | 23,437 | 7,446 |
| --moe-cache-fit -c | 8,192 | 1 | 1,607 | 19,324 | 6,459 | 23,096 |  |
| --moe-cache-fit -c | 32,768 | 1 | 2,154 | 22,538 | 6,257 | 22,804 |  |
| --moe-cache-fit -c | 32,768 | 2 | 2,157 | 22,720 | 6,316 | 22,689 | 14,978 |
| --moe-cache-fit -c | 32,768 | 3 | 2,157 | 22,824 | 6,319 | 22,696 | 13,319 |
| --moe-cache-fit -c | 32,768 | 4 | 2,157 | 22,839 | 6,370 | 22,641 | 1,939 |
| --moe-cache-fit -c | 32,768 | 5 | 2,157 | 22,800 | 6,283 | 22,756 | 9,689 |
| --moe-cache-fit -c | 131,072 | 1 | 2,570 | 22,080 | 6,117 | 22,528 | 18,681 |
| --moe-cache-fit --moe-cache-cpu-share 0.8 -c | 32,768 | 1 | 2,280 | 22,406 | 6,339 | 22,515 | 17,151 |
| --moe-cache-fit --moe-cache-cpu-share 0.8 -c | 32,768 | 2 | 2,280 | 22,876 | 6,245 | 22,628 | 3,438 |
| --moe-cache-fit --moe-cache-cpu-share 0.8 -c | 32,768 | 3 | 2,280 | 22,978 | 6,213 | 22,720 | 6,229 |
| size and share of the cache as moe-cache-tune.py advises | 32,768 | 1 | 2,069 | 22,269 | 6,278 | 22,853 | 8,487 |

### How it ran in the work below

The questions to the documents (`terms`) were asked at temperature 0. The tasks and the texts took temperature, top_p and min_p from the model file and top_k from the defaults of llama.cpp; only the temperature of `half/` and `cold/` is ours. For these two the memory of the computer was not written down. `work/` is the same work started with `--moe-cache-fit`.

| folder | flags | thinking | window | sampling | peak on the card, MiB | own memory of the server, MiB | held by everything else on the computer, MiB (median) | least memory the system could still give, MiB |
|---|---|---|---|---|---|---|---|---|
| terms | `-c 32768` | low | 32,768 | temperature 0 | 10,912 | 3,033 | 6,566 | 21,160 |
| tasks | `-c 32768` | low | 32,768 | temperature 1, top_k 40, top_p 1, min_p 0.005 | 10,910 | 2,780 | 7,111 | 21,222 |
| texts | `-c 32768` | low | 32,768 | temperature 1, top_k 40, top_p 1, min_p 0.005 | 10,880 | 2,056 | 6,365 | 22,731 |
| texts2 | `-c 32768` | low | 32,768 | temperature 1, top_k 40, top_p 1, min_p 0.005 | 10,880 | 3,364 | 6,357 | 21,338 |
| think | `-c 32768` | high | 32,768 | temperature 1, top_k 40, top_p 1, min_p 0.005 | 10,910 | 4,102 | 6,472 | 20,320 |
| work/tasks | `--moe-cache-fit -c 32768` | low | 32,768 | temperature 1, top_k 40, top_p 1, min_p 0.005 | 10,854 | 4,636 | 6,298 | 20,151 |
| work/terms | `--moe-cache-fit -c 32768` | low | 32,768 | temperature 0 | 11,230 | 4,032 | 6,498 | 20,555 |
| half/tasks | `-c 32768 --temp 0.5` | low | 32,768 | temperature 0.5, top_k 40, top_p 1, min_p 0.005 | 10,910 |  |  |  |
| half/texts | `-c 32768 --temp 0.5` | low | 32,768 | temperature 0.5, top_k 40, top_p 1, min_p 0.005 | 10,880 |  |  |  |
| half/texts2 | `-c 32768 --temp 0.5` | low | 32,768 | temperature 0.5, top_k 40, top_p 1, min_p 0.005 | 10,880 |  |  |  |
| cold/tasks | `-c 32768 --temp 0.1` | low | 32,768 | temperature 0.1, top_k 40, top_p 1, min_p 0.005 | 10,916 |  |  |  |
| cold/texts | `-c 32768 --temp 0.1` | low | 32,768 | temperature 0.1, top_k 40, top_p 1, min_p 0.005 | 10,880 |  |  |  |
| cold/texts2 | `-c 32768 --temp 0.1` | low | 32,768 | temperature 0.1, top_k 40, top_p 1, min_p 0.005 | 10,880 |  |  |  |

### Documents: 84 plain questions to the Russian terms of eight services

| right passage first | right passage among the three | answers cut at 8,000 tokens | tokens in the prompt | first answer on the longest document, s | slowest of the eight first answers, s | next question, s (median) |
|---|---|---|---|---|---|---|
| 72 | 80 | 0 | 5,014 to 18,803 | 35.8 | 35.8 | 5.1 |

### Everyday tasks in Russian, three runs

The words are counted without the task that asks for a translation into English.

| thinking | conditions met of 192 | whole tasks of 60 | tool calls of 18 | answer, s (median) | tokens of an answer (median) | writing, tok/s | answers cut | Russian words in the answers | foreign insertions |
|---|---|---|---|---|---|---|---|---|---|
| low | 191 | 59 | 18 | 4.0 | 194 | 56.6 | 0 | 597 | 0 |
| high | 185 | 57 | 18 | 5.4 | 302 | 57.8 | 2 | 603 | 0 |

### Two ways of starting it in real work

The same tasks and questions with a window of 32,768. 24 of the 60 answers to the tasks are the same to the letter. The next questions are the 76 that were not the first to their document.

| started with | conditions met of 192 | an everyday task, s (median) | all 60 tasks, s | writing, tok/s | right passage among the three, of 84 | first answer on the longest document, s | slowest of the eight first answers, s | next question, s (median) | tokens the server had to read before the next answer, the question included: least, median, most | all 84 questions, s |
|---|---|---|---|---|---|---|---|---|---|---|
| -c | 191 | 4.0 | 369 | 56.6 | 80 | 35.8 | 35.8 | 5.1 | 508, 515, 521 | 634 |
| --moe-cache-fit -c | 189 | 3.3 | 281 | 65.3 | 80 | 14.5 | 23.6 | 8.5 | 5,014, 8,188, 8,197 | 831 |

### The thirty texts, checked by programs

Ten tasks, three seeds; about 250 or 300 words were asked for, the last column but two shows how many came. A word that is repeated in one text counts once.

| texts | Russian words | words that do not exist | per 1,000 words | foreign insertions | left out: endless, empty or without a Russian word | words in a text: shortest, median, longest | one text, s (median) | writing, tok/s |
|---|---|---|---|---|---|---|---|---|
| 30 | 6,800 | 8 | 1.2 | 17 | 0 | 170, 216, 311 | 30.1 | 58.8 |

### Language errors in the same texts

Marked by a proofreader (ChatGPT, GPT-6.2) in both of two blind readings, plus the words that do not exist from the dictionary check. How the list is made: join.py.

| errors | per 1,000 words | lowest and highest of the seeds | word that does not exist or is misspelt | wrong form | wrong meaning | foreign word | texts without an error | left out: endless, empty or without a Russian word |
|---|---|---|---|---|---|---|---|---|
| 76 | 11.2 | 10.0 to 12.0 | 9 | 37 | 13 | 17 | 0 of 30 | 0 |

### A lower temperature than the usual 1.0

The same texts and tasks, thinking low, everything as above except `--temp`. An answer that never came: the model repeated itself until the limit of 16,000 tokens, in its thinking or in the text itself. The ranges: 95 of 100 differences in errors when the texts that both runs have are drawn again at random 4,000 times.

| temperature | texts written, of 30 | errors per 1,000 words (lowest and highest of the seeds) | the difference to 1.0 may lie between, texts drawn again | the same, whole tasks drawn | foreign words among them | texts without an error | one text, s (median) | word triples that two texts on one task share, % | conditions met of 192 | whole tasks of 60 | tool calls of 18 | a task, s (median) | all 60 tasks, s | answers that never came, of 90 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0, from the model file | 30 | 11.2 (10.0 to 12.0) |  |  | 17 | 0 | 30.1 | 1 | 191 | 59 | 18 | 4.0 | 369 | 0 |
| 0.5 | 28 | 3.8 (3.7 to 3.9) | -10.2 and -5.2 | -10.5 and -5.2 | 2 | 11 | 35.8 | 2 | 189 | 59 | 18 | 3.4 | 510 | 3 |
| 0.1 | 28 | 3.3 (2.8 to 3.7) | -11.2 and -5.6 | -10.9 and -5.6 | 3 | 13 | 37.8 | 3 | 175 | 53 | 18 | 3.5 | 1313 | 6 |

### Requests that lost an answer, and their other attempts

Every request was asked with three seeds. Those that got all three answers are not listed.

| temperature | request | seeds without an answer | seeds with one |
|---|---|---|---|
| 0.5 | t07_taxi_review | 2 | 1, 3 |
| 0.5 | x05_yard | 1, 3 | 2 |
| 0.1 | t01_shopping | 1, 2 | 3 |
| 0.1 | t04_greeting | 2 | 1, 3 |
| 0.1 | t11_gifts | 1 | 2, 3 |
| 0.1 | x02_grandpa_tv | 3 | 1, 2 |
| 0.1 | x03_lift_letter | 3 | 1, 2 |

### Where the weights lie

From the server's own log.

| started with | window | run | weights that stay on the card, MiB | weights in the memory of the computer, MiB | cache of experts on the card, MiB | experts found in the cache | piece of the prompt read at once, tokens |
|---|---|---|---|---|---|---|---|
| no flag at all | 4,096 | 1 | 8,922 | 16,580 |  |  | 512 |
| -c | 8,192 | 1 | 8,922 | 16,580 |  |  | 512 |
| -c | 32,768 | 1 | 8,922 | 16,580 |  |  | 512 |
| -c | 32,768 | 2 | 8,922 | 16,580 |  |  | 512 |
| -c | 32,768 | 3 | 8,922 | 16,580 |  |  | 512 |
| -c | 32,768 | 4 | 8,922 | 16,580 |  |  | 512 |
| -c | 32,768 | 5 | 8,922 | 16,580 |  |  | 512 |
| -c | 131,072 | 1 | 7,624 | 17,878 |  |  | 512 |
| --moe-cache-fit -c | 8,192 | 1 | 2,846 | 22,656 | 4,127 | 87% | 8192 |
| --moe-cache-fit -c | 32,768 | 1 | 2,846 | 22,656 | 3,500 | 89% | 8192 |
| --moe-cache-fit -c | 32,768 | 2 | 2,846 | 22,656 | 3,500 | 86% | 8192 |
| --moe-cache-fit -c | 32,768 | 3 | 2,846 | 22,656 | 3,500 | 86% | 8192 |
| --moe-cache-fit -c | 32,768 | 4 | 2,846 | 22,656 | 3,500 | 86% | 8192 |
| --moe-cache-fit -c | 32,768 | 5 | 2,846 | 22,656 | 3,500 | 89% | 8192 |
| --moe-cache-fit -c | 131,072 | 1 | 2,846 | 22,656 | 2,669 | 84% | 4096 |
| --moe-cache-fit --moe-cache-cpu-share 0.8 -c | 32,768 | 1 | 2,846 | 22,656 | 3,500 | 84% | 8192 |
| --moe-cache-fit --moe-cache-cpu-share 0.8 -c | 32,768 | 2 | 2,846 | 22,656 | 3,500 | 84% | 8192 |
| --moe-cache-fit --moe-cache-cpu-share 0.8 -c | 32,768 | 3 | 2,846 | 22,656 | 3,500 | 84% | 8192 |
| size and share of the cache as moe-cache-tune.py advises | 32,768 | 1 | 2,846 | 22,656 | 4,091 | 82% | 8192 |

## Limits

- One laptop, one build of llama.cpp, one 2-bit file. A 4-bit file needs more memory than this computer has and may write cleaner.
- The speed depends on the disk and on what else is open: while the memory is short, a part of the model is read from the disk again.
- The windows of 8,192 and 131,072 were run once with each way of starting, the window of 32,768 five times.
- During the fourth run of `--moe-cache-fit` with the window of 32,768 our own script was counting on the same computer for some seconds. That run read the document more slowly than the second, the third and the fifth.
- The questions to the documents were asked once, the everyday tasks three times. A difference of two or three documents, or of five conditions, means nothing.
- At the temperatures of 0.1 and 0.5 only the texts and the everyday tasks were asked, at the thinking level `low`. Other values were not tried. How often an answer never comes, 90 answers show only roughly.
- The model is a preview. Code, mathematics and long conversations were not measured, translation only with one sentence of the everyday tasks.

## Repeat it

1. Set the folder first: `export MUSE_STAND=~/muse-stand`, or another one. Build llama.cpp `b13747` so that `llama-server` lies in `$MUSE_STAND/src/llama.cpp-b13747/build-cuda/bin`.
2. Download the file of `fetch.tsv` into `$MUSE_STAND/models`: address, name, size and sha256.
3. The novel for the long documents: `mkdir -p $MUSE_STAND/texts && python3 make_haystack.py PAGES $MUSE_STAND/texts/voina-i-mir.txt`, where PAGES holds four pages from az.lib.ru named in the script. The file must come out with the sha256 `611f38f7364c10d09c487f682d50b4178ef5dc2bdab7f730add024d049c28f08`. The terms, for `raw/terms` and `raw/work/terms` only: save the eight pages of `terms-questions.json` as HTML under the names of the services (`ChatGPT.html`, `WhatsApp.html` and so on, see the top of `prepare_terms.py`), then `python3 prepare_terms.py PAGES $MUSE_STAND/terms`.
4. Run it:

```sh
bash repeat.sh quick     # one start with a window of 8,192 and the everyday tasks
bash repeat.sh all       # every run behind the tables above
```

Which of the two ways of starting is faster on your machine, `choose.py` writes to `my-raw/chosen-here.json`. The documents, the tasks and the texts run with our choice, `-c 32768`, all the same, so that they can be compared with ours.

`repeat.sh quick` was run from a fresh copy of an earlier state of this folder on the same laptop on 29 December at 21:42 (UTC+2), eleven hours after our run. The counts came out the same: 191 of 192 conditions, 59 of 60 whole tasks, 18 of 18 calls. The median answer took 3.7 s against 4.0. Letter for letter, 58 of the 60 answers are ours. The other two are greetings of exactly twelve words, with seeds 1 and 2: the thoughts before them go apart after more than six thousand characters, so a long answer of this model need not repeat itself even with the same seed. Its answers to the tasks are in `repeats/`, and `python3 repeats.py` compares them with `raw/`; what it printed is `repeats.txt`. The other runs of the work were not repeated. `python3 repeats.py my-raw` does the same with yours, for the texts, the tasks and the questions to documents. Of an answer to a document `measure.py` keeps the first 300 characters, so only they are compared. "X of Y" counts every question that our file or yours holds: a missing answer lowers the result, and a question that was asked twice agrees only if every answer to it does. Whatever differs, is missing, was asked twice or is not among ours is named. Files of ours that your folder does not have do not enter the total. They are named at the end: one by one, or the whole folder if you repeated nothing of it.

`command.sh` is the command of the page. `command_check.py` started it word for word (`command-check.json`): the model gets the same prompt as in our runs, with the thinking level `low`, and the first text is the same, letter for letter, as in `raw/texts`. The same file describes the laptop. `machine.py` wrote `machine.json`: the laptop and the drive with the model file; the source folder is the archive of the tag file by file, the archive names the commit, the libraries that the server loads were compiled in that folder before the first run, and no connector of the NVIDIA card is in use. It was written after the runs, at the time that stands in it.

The results go to a new folder, `my-raw/`; our files in `raw/` stay as they are, and a step whose result is already there is not run again. `words.py` and `agreement.py` need pymorphy3, everything else is the standard library. The comments in the measuring scripts are in Russian.

`count.py` recounts our own files as they are, without a graphics card. Two more scripts look into the folders next to this one:

```sh
python3 control.py ../2026-12-29-russian-12gb-models
python3 against.py ../2026-12-29-russian-12gb-models ../2026-12-29-qwen4-russian-fixes
```

## Licenses

Data and documentation: CC BY 4.0. Scripts: MIT. The model has its own license, a modified MIT license of its authors.

## What was changed before publication

See `REDACTION.md`. `redact.py` prepared `raw/`, `cold/`, `half/` and `repeats/`, nothing was edited by hand; the `redaction.txt` of each is what it printed.
