# Forbid one letter: asking in the prompt against banning by a grammar

The task: a New Year greeting in Russian without the letter «о». Five arms: no condition, a request, a request with reasoning, a grammar that cannot produce the Cyrillic «о», and a grammar that also bans its look-alikes.

| Arm | Tries | No Cyrillic «о» | Slipped into another language | Finished, no «о», Russian only | …and every word is in the dictionary |
|---|---:|---:|---:|---:|---:|
| No condition | 20 | 0 | 5 | 0 | 0 |
| Asked in the prompt | 20 | 1 | 13 | 0 | 0 |
| Asked, reasoning on | 8 | 2 | 0 | 2 | 2 |
| Grammar bans Cyrillic «о» | 20 | 20 | 13 | 7 | 3 |
| Grammar bans «о», Latin «o» and zero | 20 | 20 | 14 | 6 | 1 |

Article: https://agmind.ai/reports/llm-letter-ban-prompt-vs-grammar/

**Corrections.** Our first count said "4 of 8" for the arm with reasoning. Two of these eight tries ran into the 4,000-token limit and returned an empty text, and an empty text has no letter «о» in it. The right number is 2 of 8. `count.py` leaves empty texts out.

We also called the 134 Latin «o» of the fourth arm substitutions. That was wrong. 98 of them stand in foreign words, nearly all English, because the model slipped into English. 21 are a letter on its own, where the model names it. Only 15 are in Russian words spelled with Latin letters: «dolzhno», «novyi god» and «Гod». `count.py` counts all three.

## Conditions

- Model: Qwen4-35B-A3B, GGUF `UD-Q4_K_M`, reasoning switched off (`reasoning_effort`) except in the arm with reasoning (`high`).
- Engine: llama.cpp `b13171`, Metal, on a MacBook Pro M1 Max with 64 GB, no internet access.
- Sampling: server defaults, a fixed seed for every request. Four requests at a time.
- One run, 17 December 2026. The method was written down before the run: `method.md` (in Russian).

## Files

- `results.json`: all 88 tries (86 texts, two came back empty) with seeds, times and marks. `run.py`, `method.md`: the script and the method.
- `count.py`: recounts the table. "Slipped" means a run of two or more Latin letters or any letter of a third script in the text. The dictionary is pymorphy3.
