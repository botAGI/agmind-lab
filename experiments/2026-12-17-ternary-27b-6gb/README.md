# A 27B model in 6 GB: Loyal 6GB against Qwen3.8-27B Q8_0

The same twenty everyday tasks in Russian, the same engine, two sizes of one model.

| | Original, Q8_0 | Ternary, 6 GB | Ternary with reasoning |
|---|---:|---:|---:|
| Format rules kept, median of three sampled runs, of 64 | 55 | 54 | 60 |
| Whole tasks done, median, of 20 | 14 | 12 | 17 |
| Answers with a word missing from the dictionary, of 80 | 4 | 26 | 20 |

Article: https://agmind.ai/reports/27b-ternary-model-6gb/

## Conditions

- 17 December 2026. Ternary model: `loyal-6gb.gguf`, 6,163,839,520 bytes, on a laptop with an RTX 5070 Ti Laptop GPU (12 GB) and a Ryzen 9 9955HX. Original: `Qwen3.8-27B-Q8_0.gguf`, 28,595,758,336 bytes, on a MacBook Pro M1 Max with 64 GB.
- One engine on both machines: llama.cpp at commit `1f1e6cb` with the vendor's patch, CUDA build on the laptop and Metal build on the Mac.
- Seeds 1, 2, 3 at temperature 1.0 and one control run at temperature 0. Reasoning off, except in the files with `think` in the name.
- The machines differ, so generation speed is given for each of them and never compared.

## Files

- `method.md`, `method-thinking.md`: what was fixed before the runs and what changed on the way (in Russian). The line for "reasoning repairs the words" was set in advance: 16 % of answers or less. It came out at 25 %.
- `tasks.json`: tasks, tools and rules. `run.py` sends them, `check.py` checks the rules, `words_check.py` looks words up in the pymorphy3 dictionary. The word check was invented after the answers had been read.
- `raw/`: every answer with timings, the word lists, power during the run. `hardware/`: `llama-bench` output and memory by context size.
- `count.py`: recounts the numbers above without any packages.
