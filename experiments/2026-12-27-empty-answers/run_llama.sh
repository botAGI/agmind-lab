#!/usr/bin/env bash
# Qwen3-4B on llama.cpp: one server, 48 requests per setting, four at a time.
#   ./run_llama.sh LLAMA_SERVER MODEL.gguf OUT_DIR
set -u
W=$(cd "$(dirname "$0")" && pwd); SERVER=$1; MODEL=$2; OUT=$3; URL=http://127.0.0.1:8197; mkdir -p "$OUT"
"$SERVER" -m "$MODEL" -ngl 99 -c 40960 -np 4 --jinja --host 127.0.0.1 --port 8197 > "$OUT/llama-server.log" 2>&1 &
srv=$!; trap 'kill $srv 2>/dev/null' EXIT
for _ in $(seq 1 90); do curl -s -m 2 $URL/health | grep -q '"ok"' && break; sleep 1; done
run() { name=$1; shift
  python3 "$W/empty_answers.py" $URL "$W/corpus.jsonl" "$OUT/qwen3-4b-$name.jsonl" --parallel 4 --temperature 0.6 "$@"
  python3 "$W/count_thinking.py" $URL "$OUT/qwen3-4b-$name.jsonl"; }
run full-8192      --max-tokens 8192 --body '{"top_k": 20}'
run 1024           --max-tokens 1024 --body '{"top_k": 20}'
run 1024-budget512 --max-tokens 1024 --body '{"top_k": 20, "thinking_budget_tokens": 512}'
run 1024-nothink   --max-tokens 1024 --body '{"top_k": 20, "chat_template_kwargs": {"enable_thinking": false}}'
for limit in 512 2048 4096; do run $limit --max-tokens $limit --body '{"top_k": 20}'; done
