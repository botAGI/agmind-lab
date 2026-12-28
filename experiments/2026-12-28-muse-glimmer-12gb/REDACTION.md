# What was changed before publication

The runs were made on a private laptop. `redact.py` prepared `raw/`, nothing was edited by hand.

- It publishes only the 168 files of a closed list. A file outside the list, or a missing one, stops it. Measurements that belong to a later write-up are named in the script and left out.
- Then it reads every published file back from the disk, looks for home folders and compares it with the original, value by value. `redaction.txt` is what it printed: the number of replacements and the sha256 of each published file.

| Files | What changed |
|---|---|
| `raw/**/step.json` of the llama.cpp runs, `raw/fit/*.json`, `raw/terms/*.jsonl`, `raw/repeat/terms-qwen4-off.jsonl`, `raw/interview.jsonl`, `raw/book-tokens.json`, `raw/env.json` | our own JSON keys are Russian; the script translates them into English, 8,970 keys, together with 121 service phrases such as the unit MiB (`translate_keys.py`). The answers of the models are not touched |
| `raw/tasks/*.jsonl`, eight files of ten | the home folder in front of the model file is cut off, 500 times. The two files of Qwen4 are unchanged |
| `raw/fit/*.json`, `raw/starts/*.log`, `raw/qwen4-ladder/**`, `raw/control/qwen4-*/**`, `raw/repeat/*.jsonl` | the same cut, 55, 40, 71, 56 and 20 times. In `raw/qwen4-ladder/card.txt` the folder of our own project in front of the script's name goes as well |
| `gpu.csv` everywhere, `server.log` of the llama.cpp runs, `raw/ram*.csv`, `raw/repeat/count.txt` | nothing, the bytes are the same |

`raw/env.json` lists only the model files of this write-up; the laptop holds others. In `raw/starts` the llama-server logs are cut at the moment when the server waits for its first request; what follows there is the timing of every request, and the same timings are in `raw/tasks` and `raw/terms`. The three logs of Basalt in that folder are short and published whole, with 80, 20 and 84 finished requests.

Withheld: the texts of the eight terms of service, because they belong to the services, and the novel, which anyone can download. `terms-questions.json` has the addresses; `prepare_terms.py` and `make_haystack.py` build both files again.

The server logs of llama.cpp print the chat template of the model. The instructions inside it are addressed to the model, not to the reader.

One task asks for a made-up phone number, so the numbers in the answers are inventions of the models. The names of people come from the tasks, where they are made up, from the novel, or from the models.
