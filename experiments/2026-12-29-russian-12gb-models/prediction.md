# What we expected before the runs, and what came of it

Thirteen notes. Every expectation was written down before the runs or the reading it speaks of had started; four of the notes (06:24, 06:56, 07:02 and 07:14) fix the rules of the count or tell of a run that was thrown away. Times are UTC+2, as in the files, 29 December 2026, of the last note 30 December. Translated from our notes in Russian and shortened. That each note was written at its time rests on our word. When each run started is in `raw/server/` and `extra/server/`. "Among three" is the number of the 84 questions where the right passage is among the three named; "conditions" is out of 192.

## 01:31: which models lead

14 models, documents and everyday tasks. Gemma 4 12B (81 among three), Llama 3.1 8B (59), Qwen2.5-7B (48) and Qwen3-4B (36) had already answered the questions about documents in an earlier measurement.

| Expected | Measured | |
|---|---|---|
| Best on documents: Gemma 4 12B, next to it Muse Glimmer and Qwen4; of the new ones Qwen3.8-27B comes closest | Qwen3.8-27B 82, Muse Glimmer 82, Gemma 4 12B 81, Qwen4 76 | wrong about Qwen4 |
| Qwen3.5-9B between 65 and 80 | 75 | held |
| The old Llama 3.1 8B, Qwen2.5-7B and Qwen3-4B at the bottom | 58, 49, 38 | held |
| The everyday tasks separate the models less than the documents do | conditions from 109 to 190; without GLM-4-9B-0414 from 156 | held, except for one model |
| The 2-bit builds (Gemma 4 26B, Inkling 2 Mini, Qwen4) insert foreign words more often than Q4_K_M | in the 30 long texts of each: Qwen4 58, Inkling 2 Mini 53, Gemma 4 26B 2; the Q4_K_M files from 0 to 15 | held for two of the three |

## 01:49: seven more models and long texts

| Expected | Measured | |
|---|---|---|
| Gemma 4 12B QAT 78 to 83 among three | 81 | held |
| gpt-oss-20b 70 to 80 | 56 | wrong |
| Qwen3-14B 60 to 72 | 66 | held |
| Ministral 3 8B and LFM2.5 55 to 70 | 67 and 65 | held |
| T-lite 2.1 50 to 65 | 52 | held |
| GigaChat 3.1 45 to 65 | 59 | held |
| Fewest words that do not exist: Gemma 4 12B and both Russian models; most of them in the 2-bit builds and the smallest models | per 1,000 words: GigaChat 3.1 0.2, Gemma 4 12B 0.6, T-lite 2.1 1.0, but Qwen2.5-14B 0.1 and Qwen3-VL-8B 0.4; most: Inkling 2 Mini 7.3, Qwen4 3.9, gpt-oss-20b 2.6, LFM2.5 2.5, Qwen3-4B 2.3 | partly: T-lite is in the middle, and the old Qwen2.5-14B invents the fewest |
| The Russian models do not beat Gemma 4 12B on documents | 59 and 52 against 81 | held |

## 04:11: capital letters and thinking

Capitals: some notices for a lift had titles like «СООБЩЕНИЕ О СБОРАЖЕ», so we asked whether the capitals are to blame.

| Expected | Measured | |
|---|---|---|
| Copied unchanged: 97 to 100 lines of 100 | Llama 3.1 8B 95, LFM2.5 99, every other model 100 | held, except for Llama |
| Copied in capitals, 97 to 100: Gemma 4, Muse Glimmer, Qwen3.8-27B, Qwen4 | Gemma 4 12B 99, its QAT build 98, Gemma 4 26B 98, Muse 98, Qwen3.8 94, Qwen4 95 | wrong about Qwen3.8 and Qwen4 |
| 95 to 100: Qwen3.5-9B and Ornith | 99 and 93 | wrong about Ornith |
| T-lite 2.1 85 to 97; Llama 3.1 8B 85 to 95 | 75; 90 | wrong about T-lite |
| Qwen3-4B 80 to 95; GLM-4-9B 75 to 90; Qwen2.5-7B 60 to 85 | 82; 71; 85 | wrong about GLM-4 |
| The same words take 1.5 to 2.5 times more tokens in capitals | from 2.0 (Inkling 2 Mini) to 2.9 (GigaChat 3.1) | more than expected |
| In their own notices the small models invent words at least three times as often in capitals | all 21 models together: 193 of 6,542 words in capitals, 1 of 7,030 in ordinary letters | held, and not only for the small ones: Gemma 4 26B invented 12 |

Thinking: the same 20 tasks for the models that can switch it on. Without thinking Qwen3.8-27B and Qwen4 had been unexpectedly weak in them.

| Expected conditions with thinking | Without | Measured | |
|---|---|---|---|
| Qwen3.8-27B: 182 to 190 | 163 | 192 | wrong, better |
| Qwen4-35B-A3B: 182 to 190 | 164 | 182 | held |
| Qwen3.5-9B: 175 to 185 | 170 | 184 | held |
| Ornith-1.5-9B: 175 to 185 | 156 | 178 | held |
| Gemma 4 12B: within three of its own number | 186 | 192 | wrong, better |
| An answer takes 5 to 20 times longer | | these five 3.6 to 40 times, all twelve that thought 1.2 to 40 (medians) | wrong |

## 04:49: two more seeds for the long texts

The first seed was ready for 18 models; the good ones had 0 to 5 words that do not exist in ten texts, too few for an order.

| Expected, words that do not exist per 1,000 | Measured on three seeds | |
|---|---|---|
| Inkling 2 Mini and Qwen4 stay the worst | 7.3 and 3.9 | held |
| Muse Glimmer, Gemma 4 12B and Qwen2.5-14B at most three | 1.0, 0.6 and 0.1 | held |

## 06:06: the proofreader

Expected errors per 1,000 words, before a single text was read, except for a trial of ten texts:

| Expected | Measured on three seeds | |
|---|---|---|
| Fewest, at most five: GigaChat 3.1, Muse Glimmer, Gemma 4 12B, Qwen3.8-27B | 3.6, 5.8, 3.1, 8.6 | wrong about Muse and Qwen3.8 |
| Qwen2.5-14B in the middle, although it invents no words | 6.2, place 6 of 21 | better than expected |
| Most: Inkling 2 Mini, then Qwen4, Llama 3.1 8B and Qwen3-4B, each more than ten | 34.9, 22.8, 14.6, 17.3 | held; GLM-4-9B-0414 and gpt-oss-20b stand among them |

## 06:24: after the first seed was read

200 texts of 20 models had been read twice. The rule for the count was written down here: marks of both readings, plus the words that do not exist from the dictionary check, one place counts once, the same rule for every model and seed.

Expected on all three seeds: Gemma 4, GigaChat 3.1 and Muse Glimmer stay on top, Qwen4 and Inkling 2 Mini at the bottom. Held: Gemma 4 12B QAT, Gemma 4 12B, GigaChat 3.1 10B, Gemma 4 26B A4B and Muse Glimmer 1.5 30B are the first five, Qwen4-35B-A3B and Inkling 2 Mini the last two.

## 06:56: two refinements, before seeds 2 and 3 were read

A text that repeats itself until it runs into the limit of tokens is left out of the count and shown apart. One such toast of 1,450 words by Qwen3-VL-8B had thinned its errors from 9.3 to 5.8 per 1,000.

## 07:02: words glued from two alphabets, before seeds 2 and 3 were read

A word like «contamинации» counts as a foreign word, not as one that does not exist: the dictionary check skips it whole, the proofreader sees it. Soft hyphens and stress marks inside a word do not matter.

## 07:14: a run that was thrown away

During the second run of LFM2.5-24B-A2B on the documents other requests reached the same server by our mistake: the log had 199 requests instead of 84. It was thrown away before anything was taken from it, and repeated alone; the expectation, 55 to 70 among three, stayed. For every other run the number of requests in the log and the name of the model file in each stored answer were checked.

## 10:57: two objections to the table of errors

"These are the wrong settings": the makers of nine models name other sampling on their pages than the one the server took by itself. "You squeezed Qwen4 to two bits": two guides advise Qwen4 to owners of 32 GB of memory, and there the four-bit file starts as well. Both were run apart, in `extra/`; the tables of the 21 models did not change. The pages of the makers were read the same day.

| Expected errors per 1,000 words with the settings of the maker | As in the main table | Measured | |
|---|---|---|---|
| Qwen4-35B-A3B in two bits: 14 to 20 | 22.8 | 17.9 | held |
| Qwen3.8-27B: 5 to 8 | 8.6 | 5.2 | held |
| Qwen3.5-9B: 6 to 9 | 7.8 | 9.3 | wrong, worse |
| Ministral 3 8B: 5 to 8 | 8.6 | 3.3 | wrong, better |
| T-lite 2.1: 6 to 9 | 6.8 | 7.4 | held |
| Ornith-1.5-9B: 9 to 13 | 9.1 | 14.5 | wrong, worse |
| Qwen3-14B: 5 to 8 | 6.8 | 5.1 | held |
| Qwen3-VL-8B: 10 to 16 | 8.6 | 21.4 | wrong, worse |
| Qwen3-4B: 14 to 19 | 17.3 | 13.5 | wrong, better |
| None of the nine gets below 4, to Gemma 4 and GigaChat 3.1 | | lowest: Ministral 3 8B, 3.3 | wrong |

| Expected of Qwen4-35B-A3B in four bits | In two bits | Measured | |
|---|---|---|---|
| 8 to 14 errors per 1,000 words | 22.8 | 17.2 | wrong, worse |
| 5 to 20 foreign insertions in 30 texts | 58 | 64 | wrong, worse |
| With the settings of the maker 6 to 12 errors per 1,000 words | 17.9 | 17.8 | wrong, worse |
| Everyday tasks: 170 to 182 conditions | 164 | 171 | held |
| Documents: 76 to 82 among three | 76 | 81 | held |
| Writes 45 to 70 tok/s | 118 tok/s | 62 tok/s | held |

## 14:21: a temperature of 0.1

Written down after the results of the two checks above were known, before these runs. Ministral with a temperature of 0.05 had just come out next to Gemma 4 12B, against our expectation. Does a low temperature help other models too?

| Expected errors per 1,000 words at a temperature of 0.1 | As in the main table | Measured | |
|---|---|---|---|
| Gemma 4 12B: 1.5 to 3.5 | 3.1 | 3.4 | held |
| GigaChat 3.1 10B: 1.5 to 3.5 | 3.6 | 1.5 | held |
| Gemma 4 26B A4B: 2 to 4 | 3.9 | 3.2 | held |
| Muse Glimmer 1.5 30B: 4 to 6 | 5.8 | 2.6 | wrong, better |
| T-lite 2.1: 3.5 to 6 | 6.8 | 3.7 | held |
| Qwen3.5-9B: 4 to 7 | 7.8 | 4.9 | held |
| Ornith-1.5-9B: 5 to 8 | 9.1 | 4.1 | wrong, better |
| All seven make fewer errors than before | | 6 of 7 | wrong |
| Everyday tasks: within five conditions of the main table | | Gemma 4 12B +3, Gemma 4 26B A4B +0, GigaChat 3.1 10B -3, Muse Glimmer 1.5 30B +0, Ornith-1.5-9B +7, Qwen3.5-9B +11, T-lite 2.1 -3 | wrong |
| At least one text repeats itself until the limit | | 1 text | held |

## 18:10: thinking on and a temperature of 0.1 together

Why we asked: a larger model, NemoChonk 95B, which always thinks, had just been run at 0.1 for [another measurement](https://github.com/botAGI/agmind-lab/tree/main/experiments/2026-12-29-nemochonk-95b-12gb). In four of its first 24 everyday tasks the thinking went in circles until the limit of 16,000 tokens and no answer came; at its usual temperature this did not happen once in 60.

| Expected answers that never come, of 60 | At the usual temperature | Measured | |
|---|---|---|---|
| Gemma 4 12B: 0 to 2 | 0 | 8 | wrong, worse |
| Gemma 4 26B A4B: 0 to 2 | 0 | 12 | wrong, worse |
| Ornith-1.5-9B: 2 to 6 | 1 | 1 | wrong, better |
| Muse Glimmer 1.5 30B at the level `high`: 1 to 5 | 0 | 0 | wrong, better |
| Qwen3.5-9B: 3 to 8 | 2 | 11 | wrong, worse |
| All five together: at least nine | 3 | 32 | held |

| Expected conditions met of 192 | At the usual temperature | Measured | |
|---|---|---|---|
| Gemma 4 12B: 187 to 192 | 192 | 164 | wrong, worse |
| Gemma 4 26B A4B: 187 to 192 | 192 | 150 | wrong, worse |
| Ornith-1.5-9B: 165 to 178 | 178 | 174 | held |
| Muse Glimmer 1.5 30B: 180 to 190 | 192 | 192 | wrong, better |
| Qwen3.5-9B: 165 to 182 | 184 | 157 | wrong, worse |

## 30 December, 00:00: five more models made for Russian or trained further for it

Russian guides send their readers to these models. One of them, axdigital: «Vikhr-Nemo:12b, Qwen2.5:14b — лучший русский» (the best Russian). Our 21 have only GigaChat 3.1 10B and T-lite 2.1 of this kind. Taken: the most downloaded ones on Hugging Face that fit on the card and that llama.cpp `b13747` loads. (Added later on 30 December: they are much downloaded, but not the most downloaded. RuadaptQwen3-4B, QVikhr-3-4B and Saiga Nemo 12B, for example, have more downloads than some of these.) Settings: what the server takes by itself, and 0.1 for the texts and the tasks. The note was written at 00:00, before the first run (2026-12-30 00:02:47).

| Expected errors per 1,000 words | Measured | | At 0.1 | Measured | |
|---|---|---|---|---|---|
| Vikhr-Nemo 12B: 6 to 10 | 9.8 | held | 3 to 6 | 4.9 | held |
| Saiga Gemma3 12B: 4 to 8 | 5.1 | held | 3 to 6 | 2.8 | wrong, better |
| Vistral 24B: 5 to 9 | 5.4 | held | 3 to 6 | 5.0 | held |
| QVikhr-3 8B: 7 to 12 | 9.1 | held | 4 to 7 | 6.3 | held |
| YandexGPT 5 Lite 8B: 4 to 8 | 1.3 | wrong, better | 2 to 5 | 0.8 | wrong, better |

| Expected right passages among three, of 84 | Measured | | Conditions of 192 | Measured | |
|---|---|---|---|---|---|
| Vikhr-Nemo 12B: 45 to 62 | 26 | wrong, worse | 150 to 168 | 105 | wrong, worse |
| Saiga Gemma3 12B: 55 to 70 | 62 | held | 165 to 180 | 103 | wrong, worse |
| Vistral 24B: 62 to 75 | 66 | held | 165 to 182 | 97 | wrong, worse |
| QVikhr-3 8B: 45 to 62 | 61 | held | 158 to 175 | 166 | held |
| YandexGPT 5 Lite 8B: 40 to 60 | 59 | held | 140 to 162 | 113 | wrong, worse |

| Expected | Measured | |
|---|---|---|
| None of the five beats Gemma 4 12B in all three counts | none | held |
| At 0.1 at least one of them makes fewer than 3.1 errors per 1,000 words | the lowest: YandexGPT 5 Lite 8B, 0.8 | held |
| GigaChat 3.1 10B at 0.1 stays the lowest of all | 1.5 | wrong: YandexGPT 5 Lite 8B at 0.1 makes 0.8 |
| The template of YandexGPT has no place for a system message; llama.cpp puts the document into the question by itself | it does: `prompts.json`, looked at before the runs | held |

