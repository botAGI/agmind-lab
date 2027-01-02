# What was changed before publication

The runs were made on a private laptop. `redact.py` prepared `raw/`, `cold/`, `half/` and `repeats/`, nothing was edited by hand.

- It publishes only the 78 files of a closed list. A file outside the list, or a missing one, stops it.
- In every file the home folder in front of a path is replaced by `~`, 210 times in all.
- The JSON files about the server were written with Russian keys. `translate_keys.py` puts English ones in their place, 1,720 times in all, and translates a few service phrases of our own in the values, such as the names of the five questions. The answers of the model are not touched. The names, telephone numbers and e-mail addresses in them were made up by the model, or by us for the tasks.
- `ram.csv` and `env.json` are cut to the lines of this model.
- The log of a server is published without lines of 2,000 characters or more: the measuring script cuts them when a run ends.
- Then it reads every published file back from the disk and compares it with the original, value by value. `redaction.txt` is what it printed.

`cold/` and `half/` were prepared by the same script from a closed list of their own: 7 files each, the home folder cut 90 and 90 times, 27 and 27 keys translated (`cold/redaction.txt`, `half/redaction.txt`). `repeats/`, the answers of our own repeat, has 2 files of a third list: the home folder cut 60 times, 9 keys translated (`repeats/redaction.txt`).

The measuring scripts are the ones that ran. Paths and names of our own folders were replaced or taken out, and so were remarks for ourselves and lines that only served our own set-up. What the scripts ask, how they measure and how they count is unchanged.

`readings.jsonl` holds the marks for the texts of this model, `control-readings.jsonl` those for 30 texts of other models from the comparison, which were read again in the same packs as a control; the proofreader saw only a random number. `control.py` compares the marks then and now. The marks keep the four Russian labels the proofreader was given: «слово» (word), «форма» (form), «значение» (meaning), «чужое» (foreign). `pack` is the number of the reading, a dash, and the pack in it.
