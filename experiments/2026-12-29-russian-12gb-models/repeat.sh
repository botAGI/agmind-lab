#!/usr/bin/env bash
# The runs of this folder once more, on your machine. Results go to my-raw/ (or $MUSE_RAW), our own files in raw/ stay as they are.
#   bash repeat.sh quick    Gemma 4 12B: the everyday tasks and ten texts
#   bash repeat.sh all      every run behind the tables of README.md
# What has to be in place first: "Repeat it" in README.md. A step whose result is already in my-raw/ is not run again.
cd "$(dirname "$0")" || exit 1
export MUSE_STAND="${MUSE_STAND:-$HOME/muse-stand}" MUSE_RAW="${MUSE_RAW:-$PWD/my-raw}"
mkdir -p "$MUSE_RAW"
case "${1:-}" in
quick)
  python3 measure.py gemma-4-12b tasks
  python3 measure.py gemma-4-12b texts ;;
all)
  if [ -s "$MUSE_STAND/terms/punkty.json" ]; then python3 measure.py all terms; else echo "no terms in $MUSE_STAND/terms, raw/terms is left out: step 3 of README.md"; fi
  for stage in tasks texts texts2 caps think; do python3 measure.py all $stage; done
  # extra/: the settings that the makers advise, a temperature of 0.1, Qwen4-35B-A3B in four bits (needs 32 GB of RAM) and five more models made for Russian
  for m in qwen4-35b-a3b qwen3.8-27b qwen3.5-9b qwen3-14b qwen3-4b qwen3-vl-8b ornith-1.5-9b t-lite-2.1 ministral-3-8b qwen4-35b-a3b-4bit; do
    for stage in texts texts2 tasks; do MUSE_RAW="$MUSE_RAW/extra" python3 measure.py $m-advised $stage; done
  done
  for m in gemma-4-12b gigachat3.1-10b gemma-4-26b-a4b muse t-lite-2.1 qwen3.5-9b ornith-1.5-9b; do
    for stage in texts texts2 tasks; do MUSE_RAW="$MUSE_RAW/extra" python3 measure.py $m-cold $stage; done
  done
  for m in gemma-4-12b gemma-4-26b-a4b ornith-1.5-9b muse qwen3.5-9b; do MUSE_RAW="$MUSE_RAW/extra" python3 measure.py $m-cold think; done
  for stage in texts texts2 tasks; do MUSE_RAW="$MUSE_RAW/extra" python3 measure.py qwen4-35b-a3b-4bit $stage; done
  [ -s "$MUSE_STAND/terms/punkty.json" ] && MUSE_RAW="$MUSE_RAW/extra" python3 measure.py qwen4-35b-a3b-4bit terms
  for m in yandexgpt-5-lite-8b qvikhr-3-8b vikhr-nemo-12b saiga-gemma3-12b vistral-24b; do
    [ -s "$MUSE_STAND/terms/punkty.json" ] && MUSE_RAW="$MUSE_RAW/extra" python3 measure.py $m terms
    for stage in tasks texts texts2; do MUSE_RAW="$MUSE_RAW/extra" python3 measure.py $m $stage; done
    for stage in texts texts2 tasks; do MUSE_RAW="$MUSE_RAW/extra" python3 measure.py $m-cold $stage; done
  done
  [ -s "$MUSE_STAND/terms/punkty.json" ] && for kind in f16 user; do MUSE_RAW="$MUSE_RAW/extra" python3 documents_check.py vikhr-nemo-12b $kind; done ;;
*) sed -n 2,5p "$0"; exit 1 ;;
esac
for d in "$MUSE_RAW" "$MUSE_RAW/extra"; do
  [ -d "$d" ] || continue
  python3 words.py "$d" > "$d/words-found.tsv" || { echo "words.py needs pymorphy3: pip install pymorphy3"; rm -f "$d/words-found.tsv"; }
done
python3 count.py "$MUSE_RAW" > "$MUSE_RAW/count.txt" && echo "tables: $MUSE_RAW/count.txt"
