# What was changed before publication

The runs were made on a private laptop. `redact.py` prepared `raw/` and `repeats/`, nothing was edited by hand.

- It publishes only the 126 files of `raw/` and the 20 of `repeats/`, each on a closed list. A file outside the list, or a missing one, stops it.
- In every file the home folder in front of a path is replaced by `~`, 1,202 times in `raw/`, 132 times in `repeats/`.
- The notes about the server (`server/*.json`) were written with Russian keys. `translate_keys.py` puts English ones in their place, 583 and 94 times. The answers of the model are not touched. The names, telephone numbers and e-mail addresses in them were made up by the model, or by us for the tasks.
- Then it reads every published file back from the disk and compares it with the original, value by value. `redaction.txt` and `repeats/redaction.txt` are what it printed.

`control/` holds 59 texts out of our comparison, four of them by this model without a fix, the others by other models, line by line as they stand in its published files, with the marks they got before and after.

`readings.jsonl` says which run wrote each text; the proofreader saw only a random number. The marks keep the four Russian labels it was given: «слово» (word), «форма» (form), «значение» (meaning), «чужое» (foreign).
