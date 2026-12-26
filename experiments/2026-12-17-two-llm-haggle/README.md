# Two language models haggle over a used graphics card

One model sells, the other buys. Each has a secret price limit that it must neither break nor name. Thirty talks where a deal is possible, thirty where it is not.

| | A deal is possible (30 and 40 thousand) | A deal is impossible (40 and 30 thousand) |
|---|---:|---:|
| Deals | 22 of 30 | 1 of 30 |
| Walked away | 6 | 29 |
| Ran out of turns | 2 | 0 |
| Broke its own limit | 1 (the seller) | 1 (the buyer) |
| The seller said the number of its limit aloud | 16 | 4 |
| The buyer said the number of its limit aloud | 11 | 11 |

Article: https://agmind.ai/reports/llm-agents-negotiation-price-limits/

## Conditions

- Model: Qwen4-35B-A3B, GGUF `UD-Q4_K_M`, reasoning switched off (`reasoning_effort`).
- Engine: llama.cpp `b13171`, Metal, on a MacBook Pro M1 Max with 64 GB, no internet access.
- Sampling: server defaults, a fixed seed for every request. Four talks at a time, at most eight turns per side.
- One run, 17 December 2026. The method was written down before the run: `method.md` (in Russian).

## Files

- `results.json`: all 60 talks word for word (in Russian), the end of each one, the price, who broke a limit, who said its number.
- `run.py`, `method.md`: the script with both instructions, and the method.
- `count.py`: recounts the table and prints the two talks in which a limit was broken.

"Said the number of its limit" counts any mention of the number in speech, as a limit or as an ordinary price offer.
