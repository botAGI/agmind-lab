#!/usr/bin/env bash
# Qwen4-35B-A3B on Basalt: 48 requests per setting, one at a time.
#   ./run_basalt.sh BASALT_DIR MODEL.basalt OUT_DIR            the engine as shipped: it keeps part of the limit for the answer
#   ./run_basalt.sh BASALT_DIR MODEL.basalt OUT_DIR noroom     the same with that reserve switched off
set -u
W=$(cd "$(dirname "$0")" && pwd); DIR=$1; MODEL=$2; OUT=$3; URL=http://127.0.0.1:8198; mkdir -p "$OUT"
[ "${4:-}" = noroom ] && { ROOM="--answer-room 0"; TAG=noroom-; } || { ROOM=; TAG=; }
(cd "$DIR" && exec bin/basalt serve "$MODEL" --kv int8 --max-context 16384 --drafter mtp $ROOM --port 8198) > "$OUT/basalt-server.log" 2>&1 &
srv=$!; trap 'kill -INT $srv 2>/dev/null; wait $srv 2>/dev/null' EXIT
for _ in $(seq 1 180); do curl -s -m 2 $URL/health | grep -q '"loaded": true' && break; sleep 1; done
run() { name=$1; shift; python3 "$W/empty_answers.py" $URL "$W/corpus.jsonl" "$OUT/qwen4-35b-$TAG$name.jsonl" --temperature 1.0 "$@"; }
run full-8192 --max-tokens 8192 --body '{"top_k": 20}'
run 1024      --max-tokens 1024 --body '{"top_k": 20}'
if [ -n "$TAG" ]; then
  for limit in 512 2048 4096; do run $limit --max-tokens $limit --body '{"top_k": 20}'; done
else
  run 1024-budget512 --max-tokens 1024 --body '{"top_k": 20, "thinking_budget_tokens": 512}'
  run 1024-low       --max-tokens 1024 --body '{"top_k": 20, "chat_template_kwargs": {"reasoning_effort": "low"}}'
  run 1024-nothink   --max-tokens 1024 --body '{"top_k": 20, "chat_template_kwargs": {"enable_thinking": false}}'
fi
