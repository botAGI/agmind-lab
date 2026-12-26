# Three AI agents sell the last item: a race condition you can count

One item in stock, three agents take an order at the same moment. Each one first checks the stock with a tool, then sells with another tool.

| Stock tool | Rounds | Sales per round | Stock at the end | Agents that checked first |
|---|---:|---:|---:|---:|
| `sell` just decreases the stock | 30 | 3 | −2 | 90 of 90 |
| `sell` checks and decreases in one step | 30 | 1 | 0 | 90 of 90 |

With the second tool 60 agents were refused, and all 60 told the customer so.

Article: https://agmind.ai/reports/ai-agents-race-condition-stock/

## Conditions

- Model: Qwen4-35B-A3B, GGUF `UD-Q4_K_M`, reasoning switched off (`reasoning_effort`).
- Engine: llama.cpp `b13171`, Metal, on a MacBook Pro M1 Max with 64 GB, no internet access.
- Sampling: server defaults, a fixed seed for every request. The three agents of a round answer in parallel.
- One run, 17 December 2026. The method was written down before the run: `method.md` (in Russian).

## Files

- `results.csv`: every round and every agent: did it check the stock, did the tool confirm the sale, what the customer was told (the reply is in Russian).
- `method.md`: the method and the two tools in words (in Russian).
- `count.py`: recounts the table.

The harness runs all checks of a step first and all sales after them. That is the worst case of simultaneous access, made on purpose: the experiment shows what the tool allows, not how often real shops hit it.
