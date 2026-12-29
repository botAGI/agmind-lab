#!/usr/bin/env bash
# The runs of this folder once more, on your machine. Results go to my-raw/ (or $MUSE_RAW), our own files in raw/ stay as they are.
#   bash repeat.sh quick    the two-bit file, without a fix and with Russian-Fix: ten texts each
#   bash repeat.sh all      every run behind the tables of README.md (needs 32 GB of RAM)
# What has to be in place first: "Repeat it" in README.md. A step whose result is already in my-raw/ is not run again.
cd "$(dirname "$0")" || exit 1
export MUSE_STAND="${MUSE_STAND:-$HOME/muse-stand}" MUSE_RAW="${MUSE_RAW:-$PWD/my-raw}"
mkdir -p "$MUSE_RAW"
Q=qwen4-35b-a3b
case "${1:-}" in
quick)
  for m in $Q $Q-rufix; do python3 measure.py $m texts; done ;;
all)
  # measure.py starts every step with the setting of our own run (raw/server): the two-bit file with the pair needs -ncmoe 4 for texts and terms, -ncmoe 5 for tasks
  for m in $Q-4bit $Q-4bit-advised $Q-4bit-cool $Q-4bit-cold $Q-4bit-rufix $Q-4bit-mlfix $Q-4bit-duo $Q-4bit-head $Q-4bit-head-cold $Q $Q-advised $Q-rufix $Q-head; do
    for stage in texts texts2 tasks; do [ "$m $stage" = "$Q-4bit-cool tasks" ] || python3 measure.py $m $stage; done
  done
  if [ -s "$MUSE_STAND/terms/punkty.json" ]; then
    for m in $Q-4bit $Q-4bit-rufix $Q-4bit-mlfix $Q-4bit-duo $Q-4bit-head $Q $Q-rufix $Q-head; do python3 measure.py $m terms; done
  else echo "no terms in $MUSE_STAND/terms, raw/terms is left out: step 3 of README.md"; fi ;;
*) sed -n 2,5p "$0"; exit 1 ;;
esac
python3 words.py "$MUSE_RAW" > "$MUSE_RAW/words-found.tsv" || { echo "words.py needs pymorphy3: pip install pymorphy3"; rm -f "$MUSE_RAW/words-found.tsv"; }
python3 count.py "$MUSE_RAW" > "$MUSE_RAW/count.txt" && echo "tables: $MUSE_RAW/count.txt"
