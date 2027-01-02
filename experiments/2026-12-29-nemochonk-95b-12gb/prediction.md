# What we expected before the runs, and what came of it

Seven notes, each written down before the runs it speaks of were started. Times are UTC+2, as in the files, 29 December 2026. Translated from our notes in Russian and shortened. That each note was written at its time rests on our word.

A first attempt the same morning is not valid and is not published: another server still held the port, so a different model answered the questions. Nothing was taken from it. Since then the measuring script refuses a port that is in use and checks the model file behind the address before it asks.

## 07:14, before the first answer of this model

| Expected | Measured | |
|---|---|---|
| Starts without a flag and with `-c 32768`: about 10 GiB of weights on the card, 15 to 16 GiB in the memory of the computer, 6 to 9 GiB left to the system | it starts both ways. With `-c 32768` 8.7 GiB of weights lie on the card and 16.2 GiB in the memory of the computer. The system could still give at least 22.9 GiB in the 5 runs of the speed table and 19.8 GiB in the work after them, because the pages of the model file count as free memory | held, but the memory left was thought of wrongly |
| Writes 15 to 35 tok/s | 55 to 62 tok/s in the runs with this window | wrong, faster |
| Reads 300 to 800 tok/s; the first answer on the longest contract after 40 to 90 seconds | 713 to 785 tok/s; 36 seconds | held for the reading, faster for the wait |
| A window of 131,072 starts, but is clearly slower, because its cache pushes weights off the card | it starts; the document of 127,052 tokens is read at 675 tok/s, writing 55 tok/s against 61 | held |
| Documents: 74 to 81 of 84 among the three named; not better than the best of the smaller models, Qwen3.8-27B and Muse Glimmer with 82 | 80 of 84 | held |
| Everyday tasks at `low`: 180 to 189 conditions of 192 | 191 of 192 | better than expected |
| Russian: 4 to 10 errors per 1,000 words, worse than Gemma 4, better than the 2-bit Qwen4 | 11.2; Gemma 4 12B 3.1, Qwen4 22.8 | wrong, worse |
| `high` against `low`: within five conditions, and 3 to 10 times longer to wait | 185 of 192 against 191; an answer usually takes 5.4 seconds against 4.0, but 2 of the 60 thought until the limit of 16,000 tokens and gave no answer | wrong, worse for the conditions, wrong, hardly longer for the wait |

## 07:18, also before the first answer: two ways of starting

`--moe-cache-fit` was found in the documentation of llama.cpp. The rule for the work after the first runs was written down here: the documents, the tasks and the texts go with the command that needs less time for the five questions of the window of 32,768 together.

| Expected | Measured | |
|---|---|---|
| With `--moe-cache-fit` writing is 20 to 60% faster | in the first run 11% faster: 69 tok/s against 62 | wrong, the gain is smaller |
| Reading is 1.5 to 3 times faster | in the first run 702 tok/s against 713, in the second 1,447 against 761 | wrong in the first run, held in the second |

By the rule the plain start was taken: 147 seconds against 177. How it looks after five runs of each: the note of 10:23 below.

## 10:15: a second run and the advice of llama.cpp itself

The log of `--moe-cache-fit` says that a share of the work given to the processor "may be faster on this machine" and names a script that measures it. Added between the other runs; the command for the documents, tasks and texts was not changed any more.

| Expected | Measured | |
|---|---|---|
| The sum of the five answers differs by no more than 10% between two runs | plain start 147 and 141 seconds, `--moe-cache-fit` 177 and 116 | held for the plain start, wrong for the other |
| The script advises to leave between a half and 95% of the misses to the processor | `--moe-cache-mib 4096 --moe-cache-cpu-share 0.8` | held |
| With this advice writing is 10 to 30% faster, reading does not change, and the sum of the five answers does not beat the plain start | short questions: writing 70 tok/s against 65 to 70 in runs 2 to 5 of `--moe-cache-fit` alone. The document of 28,661 tokens: "Compute error" all three times. The last piece needed 3,811 MiB for its buffers instead of the 3,622 reserved at the start, and 3,705 MiB were free | writing: wrong; the rest: wrong, no long document can be read |

At the same time `io.py` was started, which writes down how much of the model file is read from the disk while the server works.

## 10:23: three more runs of each way, and the same work with the second one

The second run of `--moe-cache-fit` had read the document at 1,447 tok/s, the first one at 702. The plain start had repeated itself: 713 and 761. Our guess: `--moe-cache-fit` takes all the experts from the memory of the computer, the plain start only those that do not fit on the card, so the first way depends more on how much of the file is already in that memory. One run of each was too few to compare them.

| Expected | Measured | |
|---|---|---|
| In three more runs `--moe-cache-fit` reads at 1,200 to 1,600 tok/s, the plain start at 700 to 800 | 1,114 to 1,465 tok/s and 763 to 785 tok/s | wrong for `--moe-cache-fit`, held for the plain start |
| The five answers together take less time with `--moe-cache-fit` than with the plain start | 121 to 124 seconds against 135 to 138 | held |
| The everyday tasks go 10 to 25% faster with it | all 60 in 281 seconds against 369: 31% faster | wrong |
| The next question to the same contract takes longer, because 8,193 tokens are read again instead of 513 (a slip in our note: the runs before it had read 517) | 8.5 seconds against 5.1 (median); 8,188 tokens read before the next answer, the question included, against 515 (median of the 76 next questions) | held |

The documents, the tasks and the texts of the main tables stayed with `-c 32768`: the rule of 07:18 had chosen it by the first run.

## 10:53: the share from the advice, the size of the cache from `--moe-cache-fit`

The advice of the script had failed on the long document. The script times only writing and leaves 512 MiB of the card free, `--moe-cache-fit` leaves 1,024. So one more way was added, three runs: `--moe-cache-fit --moe-cache-cpu-share 0.8 -c 32768`.

| Expected | Measured | |
|---|---|---|
| The document is read without an error, at 1,200 to 1,600 tok/s | no error; 1,434 to 1,587 tok/s | held |
| Writes 70 to 80 tok/s | 68 to 78 tok/s | wrong |
| The five answers together take 5 to 15% less time than with `--moe-cache-fit` alone | 114 to 127 seconds against 116 to 124 in runs 2 to 5 without the share | held by the median, 6% less, not by the mean, 2% less |

## 17:19: a temperature of 0.1

In the comparison a temperature of 0.1 made the Russian of five smaller models out of seven cleaner, 1.6 to 2.4 times. Russian is the weak side of this model, so it was asked for the texts and the tasks once more, with `--temp 0.1` instead of the 1.0 from its file.

| Expected | Measured | |
|---|---|---|
| 5 to 9 errors per 1,000 words instead of 11.2 | 3.3 in the 28 texts that came | wrong, fewer |
| 3 to 12 foreign words instead of 17 | 3 | held |
| 186 to 192 conditions of the everyday tasks instead of 191 | 175 of 192 | wrong, fewer |
| It thinks as long as before: the usual text takes within 20% of the former time | 37.8 seconds against 30.1 (median of the texts that came) | wrong, longer |

Not expected: in 6 of the 90 answers the thinking went in circles until the limit of 16,000 tokens, and no answer came. At 1.0 and the same level `low` this did not happen once in 90.

## 18:47: a temperature of 0.5

At 0.1 the Russian is clean, but every fifteenth answer is lost. At 1.0 none is lost, but the Russian is not clean. One value between them was tried, no other. The rule for the advice was written down too: if at most one answer of 90 is lost and there are fewer than seven errors per 1,000 words, we advise 0.5; if not, 1.0 for tasks, and 0.1 only for texts.

| Expected | Measured | |
|---|---|---|
| 4 to 7 errors per 1,000 words | 3.8 in the 28 texts that came | wrong, fewer |
| 3 to 10 foreign words | 2 | wrong, fewer |
| None to two of the 90 answers never come | 3 | wrong, more |
| 186 to 192 conditions of the everyday tasks | 189 of 192 | held |

By that rule: 1.0 for tasks, and 0.1 only for texts.

The page advises 0.5 for texts all the same. That is not what the rule says: the choice was made after the run, and the page says so.

Of the 3 lost answers two are texts, `x05_yard` with seeds 1 and 3: one began well, both then repeated a single sentence until the limit. The third, `t07_taxi_review` with seed 2, went in circles in its thinking. For the texts the two values came out level: 3.8 in the 28 texts that came at 0.5, 3.3 in the 28 texts that came at 0.1, two of 30 lost with each. In the tasks the model got stuck once at 0.5 and four times at 0.1.
