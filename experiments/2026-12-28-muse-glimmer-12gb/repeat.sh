#!/usr/bin/env bash
# The runs of this folder once more, on your machine. Results go to my-raw/ (or $MUSE_RAW), our own files in raw/ stay as they are.
#   bash repeat.sh quick    one short step of each kind, to see that everything is in place
#   bash repeat.sh all      every run behind the tables of README.md, with our parameters
# What has to be in place first: "Repeat it" in README.md. A step whose result is already in my-raw/ is not run again,
# so "all" can follow "quick" or go on after a stop.
cd "$(dirname "$0")" || exit 1
export MUSE_STAND="${MUSE_STAND:-$HOME/muse-stand}" MUSE_RAW="${MUSE_RAW:-$PWD/my-raw}"
E=~/basalt/engine/basalt-v0.7.2-linux-x64
S="python3 -u stand.py"
ram() { python3 ram.py "$1" & RAM=$!; sleep 4; }                    # memory of the server process every two seconds
ramend() { sleep 4; kill "$RAM"; wait "$RAM" 2> /dev/null; }
ok() { python3 -c 'import json, sys; sys.exit(not json.load(open(sys.argv[1])).get("ok"))' "$1" 2> /dev/null; }
qwen() {                                                             # qwen FOLDER WINDOW...
  local to=$1 w; shift
  for w; do ok "$MUSE_RAW/$to/mtp/ctx$w/step.json" || python3 -u qwen4_ladder.py --engine-dir $E --cuda-lib $E/.venv/lib/python3.14/site-packages/nvidia/cu13/lib \
      --model ~/basalt/models/Qwen4-35B-A3B-NVFP4.basalt --haystack ~/basalt/haystack/voina-i-mir.txt --out "$MUSE_RAW/$to" --configs mtp --contexts "$w"; done
}

case "${1:-}" in
quick)
  [ -f "$MUSE_RAW/env.json" ] || $S env                              # what machine this is
  $S asis iq2
  $S fit iq2 f16
  $S ladder iq3 f16 8192
  $S draft iq2 f16 8192
  python3 -u draft_n.py 4 8192
  $S tasks iq2 low 1
  ram ram
  python3 -u memory_step.py 8192
  python3 -u qwen4_tasks.py low 1
  python3 -u terms_quiz.py qwen4 off
  qwen qwen4-ladder 8192
  ramend
  python3 -u page_commands.py drafter ;;
all)
  [ -f "$MUSE_RAW/env.json" ] || $S env                              # what machine this is
  $S asis iq3,iq2,q4
  $S fit iq3,iq2 f16,q8
  $S ladder iq3 f16 8192,32768,65536,max
  $S ladder iq3 q8 65536,131072,max
  $S ladder iq2 f16 8192,32768,65536,131072,max
  $S draft iq2 f16 8192,32768,max                                   # finds the largest window with the drafter first
  $S draft iq3 f16 max                                              # finds that it does not fit
  python3 -u draft_n.py 4,8 8192
  python3 -u draft_n.py 4 32768,40960
  $S tasks iq3 low 1,2,3 --control
  $S tasks iq3 medium 1
  $S tasks iq3 high 1
  $S tasks iq3 xhigh 1,2,3
  $S tasks iq2 low 1,2,3 --control
  $S tasks iq2 low 1,2,3 --control --draft
  python3 -u draft_n.py 4 tasks
  [ "$(cat "$MUSE_RAW/interview.jsonl" 2> /dev/null | wc -l)" -eq 48 ] || python3 -u interview.py
  for m in iq3 iq2 q4; do python3 -u terms_quiz.py $m low; done
  ram ram
  $S tasks q4 low 1,2,3 --control
  python3 -u qwen4_tasks.py low 1,2,3 --control
  python3 -u qwen4_tasks.py default 1
  python3 -u terms_quiz.py qwen4 low
  python3 -u terms_quiz.py qwen4 off
  qwen qwen4-ladder 8192 32768 65536 131072 262144
  python3 -u memory_step.py 114688
  ramend
  ram ram-65536
  python3 -u memory_step.py 65536
  ramend
  python3 -u control.py
  python3 -u page_commands.py
  for n in 1 2; do qwen control/qwen4-$n 8192 65536; done ;;
*)
  sed -n 2,5p "$0"; exit 1 ;;
esac
python3 -u book_tokens.py
python3 starts.py
python3 check.py "$MUSE_RAW"/tasks/*.jsonl
python3 count.py "$MUSE_RAW" > "$MUSE_RAW/count.txt" && echo "tables: $MUSE_RAW/count.txt"
