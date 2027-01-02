# What was changed before publication

The runs were made on a private laptop. `redact.py` prepared `raw/`, `extra/` and `repeats/`, nothing was edited by hand.

- It publishes only the 275 files of a closed list. A file outside the list, or a missing one, stops it.
- In every file the home folder in front of a path is replaced by `~`, 2,823 times in all.
- The notes about the server (`*.json` in `raw/server` and `raw/first-try`) were written with Russian keys. `translate_keys.py` puts English ones in their place, 1,248 times in all, and translates a few service phrases of our own in the values, such as "server exited with code". The answers of the models are not touched. The names, telephone numbers and e-mail addresses in them were made up by the models, or by us for the tasks.
- Then it reads every published file back from the disk and compares it with the original, value by value. `redaction.txt` is what it printed.

`extra/` was prepared by the same script from a closed list of its own: 207 files, the home folder cut 2,853 times, 927 keys translated (`extra/redaction.txt`). 8 lines about a model of another folder were left out of `extra/ram.csv`. `repeats/` the same way: 4 files, 70 and 18 times (`repeats/redaction.txt`).

The measuring scripts are the ones that ran. Paths and names of our own folders were replaced or taken out, and so were remarks for ourselves and lines that only served our own set-up. What the scripts ask, how they measure and how they count is unchanged.

`readings.jsonl` says which model wrote each text; the proofreader saw only a random number. The marks keep the four Russian labels it was given: «слово» (word), «форма» (form), «значение» (meaning), «чужое» (foreign). `pack` is the number of the reading, a dash, and the pack in it.
