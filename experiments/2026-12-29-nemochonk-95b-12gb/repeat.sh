#!/usr/bin/env bash
# The runs of this folder once more, on your machine. Results go to my-raw/ (or $MUSE_RAW), our own files in raw/ stay as they are.
#   bash repeat.sh quick    one start with a window of 8,192 and the everyday tasks
#   bash repeat.sh all      every run behind the tables of README.md
# What has to be in place first: "Repeat it" in README.md. A step whose result is already in my-raw/ is not run again.
cd "$(dirname "$0")" || exit 1
export MUSE_STAND="${MUSE_STAND:-$HOME/muse-stand}" MUSE_RAW="${MUSE_RAW:-$PWD/my-raw}"
mkdir -p "$MUSE_RAW"
case "${1:-}" in quick|all) ;; *) sed -n 2,5p "$0"; exit 1 ;; esac
[ -s "$MUSE_STAND/models/NemoChonk-Nano-95B-A7B-Preview-UD-IQ2_XXS.gguf" ] || { echo "no model file in $MUSE_STAND/models: step 2 of README.md"; exit 1; }
[ -s "$MUSE_STAND/texts/voina-i-mir.txt" ] || { echo "no $MUSE_STAND/texts/voina-i-mir.txt: step 3 of README.md"; exit 1; }
python3 ram.py & A=$!; python3 io.py & B=$!; trap 'kill $A $B' EXIT          # the memory of the server every two and every five seconds
python3 stand.py env > /dev/null
if [ "$1" = quick ]; then
  python3 stand.py auto nemo f16 8192
  [ -s "$MUSE_RAW/chosen.json" ] || echo '{"flags": ["-c", "32768"]}' > "$MUSE_RAW/chosen.json"          # our choice
  python3 measure.py nemochonk tasks
else
  python3 stand.py asis nemo
  for n in 8192 32768 131072; do for how in auto cache; do python3 stand.py $how nemo f16 $n; done; done
  python3 choose.py && mv "$MUSE_RAW/chosen.json" "$MUSE_RAW/chosen-here.json" || exit 1                  # what is faster here
  echo '{"flags": ["-c", "32768"]}' > "$MUSE_RAW/chosen.json"                                             # our choice, so that the work below can be compared
  for s in again tune tuned; do python3 extra.py $s; done
  if [ -s "$MUSE_STAND/terms/punkty.json" ]; then python3 measure.py nemochonk terms; else echo "no terms in $MUSE_STAND/terms, raw/terms is left out: step 3 of README.md"; fi
  for stage in tasks texts texts2 think; do python3 measure.py nemochonk $stage; done
  for s in more share work cold half; do python3 extra.py $s; done
fi
python3 words.py "$MUSE_RAW" > "$MUSE_RAW/words-found.tsv" || { echo "words.py needs pymorphy3: pip install pymorphy3"; rm -f "$MUSE_RAW/words-found.tsv"; }
python3 count.py "$MUSE_RAW" > "$MUSE_RAW/count.txt" && echo "tables: $MUSE_RAW/count.txt"
