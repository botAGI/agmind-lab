# How many tokens does a thinking model need before it answers?

A thinking model writes its reasoning first, and those tokens count against `max_tokens`. When the limit ends inside the reasoning, the server returns HTTP 200 and an empty answer.

Sixteen everyday requests (eight in English, eight in Russian), three tries each, went to two models on one laptop with different values of `max_tokens`. We counted the replies that came back empty and the ones cut in the middle of the answer.

Data and method: https://agmind.ai/reports/max-tokens-reasoning-model/

## Results

| | Qwen3-4B | Qwen4-35B-A3B |
|---|---|---|
| Measured | 27 December 2026 | 27 December 2026 |
| Weights | `Qwen3-4B-Q4_K_M.gguf` | `Qwen4-35B-A3B-NVFP4.basalt` |
| Engine | llama.cpp `1f1e6cb`, CUDA | Basalt 0.7.2 |
| Flags | `-ngl 99 -c 40960 -np 4 --jinja` | `--kv int8 --max-context 16384 --drafter mtp --answer-room 0` |
| Card | RTX 5070 Ti Laptop, 12 GB | the same |
| Context for one request | 10,240 tokens | 16,384 tokens |
| Requests at a time | 4 | 1 |
| Sampling | temperature 0.6, top_p 0.95, top_k 20 | temperature 1.0, top_p 0.95, top_k 20 |
| Replies per limit | 48: 16 requests, seeds 1, 2, 3 | 48: the same requests and seeds |
| Longest reply, limit 8,192 | 4,045 tokens | 4,210 tokens |
| Thinking in one reply, limit 8,192 | median 545 tokens, from 208 to 3,590 | median 160 tokens, from 16 to 2,022 |

Replies out of 48 at each limit. "Read off" comes from the run with the limit of 8,192, "measured" from a run where the smaller limit was really set.

| `max_tokens` | Qwen3-4B, read off: whole / cut / empty | measured: cut / empty | Qwen4-35B-A3B, read off: whole / cut / empty | measured: cut / empty |
|---:|---:|---:|---:|---:|
| 512 | 18 / 5 / 25 | 9 / 24 | 24 / 6 / 18 | 1 / 21 |
| 1,024 | 30 / 12 / 6 | 12 / 7 | 26 / 14 / 8 | 11 / 11 |
| 2,048 | 43 / 2 / 3 | 3 / 1 | 36 / 12 / 0 | 15 / 1 |
| 3,072 | 45 / 2 / 1 | not run | 44 / 4 / 0 | not run |
| 4,096 | 48 / 0 / 0 | 0 / 0 | 47 / 1 / 0 | 0 / 0 |

Settings at `max_tokens` 1,024. "Answer starts" is the median moment when the first piece of the answer arrives, over the replies that have an answer.

| | Empty | Cut | Answer starts, s |
|---|---:|---:|---:|
| Qwen3-4B, thinking as it is | 7 | 12 | 3.29 (41 replies) |
| Qwen3-4B, `"thinking_budget_tokens": 512` | 0 | 16 | 3.50 (48) |
| Qwen3-4B, `"chat_template_kwargs": {"enable_thinking": false}` | 0 | 9 | 0.04 (48) |
| Qwen4-35B-A3B, `--answer-room 0` | 11 | 11 | 0.98 (37) |
| Qwen4-35B-A3B, Basalt as shipped | 0 | 20 | 1.18 (48) |

The two larger models of the report were measured in August 2026 on Strix Halo boxes (Beelink GTR9 Pro, AMD Ryzen AI Max+ 395, 128 GB): the same requests, llama.cpp b9049 on Vulkan, context 8,192, temperature 0, one request at a time. Their records are in [`runs/`](../../runs) of this repository, the run numbers in the claims.

| | `max_tokens` | Empty | Runs | Boxes | Claim |
|---|---:|---:|---:|---:|---|
| Qwen3.6-35B-A3B Q4_K_M | 1,024 | 56 of 96 | 6 | 2 | [page](https://agmind.ai/claims/strix.qwen36.interactive2.c1.answerless-1k/) |
| Qwen3.6-35B-A3B Q4_K_M | 4,096 | 1 of 96 | 6 | 2 | [page](https://agmind.ai/claims/strix.qwen36.interactive2.c1.answerless-4k/) |
| Gemma 4 26B-A4B Q4_0 | 1,024 | 4 of 48 | 3 | 1 | [page](https://agmind.ai/claims/strix.gemma4.interactive2.c1.answerless-default/) |

One request, the dinner for four (`en-mid-03`), came back empty at 1,024 every time. In August, on the Strix Halo boxes: 6 tries of 6 with Qwen3.6 and 3 of 3 with Gemma 4, 9 of 9 together. In December, on the laptop and with other sampling: 3 of 3 with Qwen3-4B.

`python3 count.py results` prints all of this again; its output is in `count.txt`. The August part needs the whole repository around the folder.

## What is counted

- **empty**: the server said 200, and there is no text after the thinking.
- **cut**: there is an answer, and the server stopped it at the limit (`finish_reason: "length"`).
- **read off one run**: with a limit of 8,192 nothing was cut, so that run holds the full length of every reply. A smaller limit would have returned an empty answer where the thinking alone is at least that long, and a cut one where thinking and answer together are longer.
- **measured**: the smaller limit was really set, in a separate run.

## Files

- `corpus.jsonl`: the requests. A copy of `interactive-assistant-v2` from [agmind-bench](https://github.com/botAGI/agmind-bench/tree/main/workloads/interactive-assistant-v2), sha256 `660eaad1…12942b0`.
- `empty_answers.py`: sends the requests to `/v1/chat/completions` and writes down every reply. Standard library only. We ran it against llama.cpp and Basalt.
- `count_thinking.py`: llama.cpp does not report thinking tokens in `usage`. This counts the answer with the server's own `/tokenize` and subtracts it.
- `results/*.jsonl`: every reply with its thinking, tokens and seconds. `results/empty-response.json`: one empty reply as llama.cpp returned it without streaming, with the request.
- `results/logs/`: the server logs. `results/not-counted/`: the damaged file of one run, see below.
- `count.py`, `count.txt`: every table counted again, and what it prints.
- `chart.py`: draws the picture (needs matplotlib).
- `ask.py`: a chat call that raises an error on an empty answer and asks again with the thinking capped.
- `run_llama.sh`, `run_basalt.sh`: the commands of all runs. `environment.txt`: models, engines, card.
- `redact.py`, `redaction.txt`, `REDACTION.md`: what was shortened before publication, with the sha256 of every published file of `results/`.

## Repeat it on your own server

```bash
python3 empty_answers.py http://127.0.0.1:8080 corpus.jsonl out.jsonl --max-tokens 8192
python3 count_thinking.py http://127.0.0.1:8080 out.jsonl   # llama.cpp only
```

Put your own requests in `corpus.jsonl`, one `{"id": "...", "prompt": "..."}` per line. The length of the thinking differs a lot from request to request: here from 208 to 3,590 tokens on one model.

## Good to know before you compare

- Qwen3-4B answered four requests at a time, Qwen4-35B-A3B one at a time. The seconds of the two models are therefore not comparable.
- The same seed does not give the same text when four requests run together, so the runs with different limits are different samples, not the same replies cut shorter.
- Qwen3-4B went through the limit of 2,048 twice. Our counting script rewrote the first file while the run was still adding lines to it. 46 of the 48 records are readable: 3 empty, 2 cut. The server log of that run has 5 replies that reached the limit, so the two lost records were whole. The tables use the second try: 1 empty, 3 cut.
- The thinking count for llama.cpp is off by a few tokens: with thinking off it shows from −1 to 3 instead of 0.
- Basalt keeps part of the limit for the answer by default. The files named `noroom` are the runs with that switched off (`--answer-room 0`). The long run as shipped, `qwen4-35b-full-8192.jsonl`, has a different setting and is not a repeat: its longest thinking took 2,442 tokens.
- Basalt wrote a warning for each of the 22 empty replies in `logs/basalt-noroom.log`, which covers the limits 512, 2,048 and 4,096. The log of the runs at 8,192 and 1,024 was overwritten by the next start of the server. llama.cpp, at its default log level, wrote nothing that marks an empty reply. The second llama.cpp log also holds ten requests of our own tests of `ask.py`.
