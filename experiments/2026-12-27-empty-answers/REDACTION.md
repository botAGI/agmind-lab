# What was shortened before publication

The runs were made on a private laptop. `redact.py` prepared `results/`, nothing was edited by hand.

- It publishes only the 24 files of a closed list. A file outside the list, or a missing one, stops it.
- The same replacements go through every file, byte by byte, the damaged one included.
- It then reads every published file back from the disk, looks for home folders and network addresses, and compares it with the original. `redaction.txt` is what it printed: the original name, the number of replacements and the sha256 of each published file.

| Files | What changed |
|---|---|
| `results/logs/*.log`, five files | one replacement in each: the home folder of the user in front of the model file or of the engine's cache is cut off. The logs were also renamed, the list is in `redact.py` |
| `results/empty-response.json` | the same replacement in the field `model` |
| `results/*.jsonl`, 17 files | nothing, the bytes are the same |
| `results/not-counted/qwen3-4b-2048-first.jsonl` | nothing, the bytes are the same: the file is published as damaged as it is |

Withheld: the engine's own debug log of Basalt. It has been growing since 10 December and holds the speeds and the cache work of every request, other work included. The warning about an empty reply is not in it, and nothing from it is quoted.

The requests are our own public test set and hold no personal data. The names in the replies are invented by the models.
