#!/usr/bin/env python3
"""Те же 20 заданий на Qwen4-35B-A3B (движок Basalt 0.7.2), тот же ноутбук: что брать на 12 ГБ.
    python3 qwen4_tasks.py <уровень: low|default> <зёрна> [--control]"""
import json
import os
import signal
import subprocess
import sys
import time

import stand

E = os.path.expanduser("~/basalt/engine/basalt-v0.7.2-linux-x64")
MODEL = os.path.expanduser("~/basalt/models/Qwen4-35B-A3B-NVFP4.basalt")
CARD = {"temperature": 1.0, "top_p": 0.95, "top_k": 20}
effort, seeds, control = sys.argv[1], sys.argv[2], "--control" in sys.argv
stand.BASE = "http://127.0.0.1:8097"
label = f"qwen4-{effort}"
out = stand.RAW / "tasks" / f"{label}.jsonl"
out.parent.mkdir(parents=True, exist_ok=True)
done = set()
if out.exists():
    with open(out, encoding="utf-8", newline="\n") as f:
        done = {(r["task"], r["seed"]) for r in map(json.loads, f) if "response" in r}
spec = json.loads((stand.HERE / "tasks.json").read_text(encoding="utf-8"))
runs = [(int(x), 1.0) for x in seeds.split(",") if x] + ([(0, 0.0)] if control else [])
todo = [(s, t, x) for s, t in runs for x in spec["tasks"] if (x["id"], s) not in done]
if not todo:
    raise SystemExit(f"есть {out.name}")
cmd = [E + "/bin/basalt", "serve", MODEL, "--kv", "int8", "--max-context", "32768", "--drafter", "mtp", "--port", "8097"]
env = {**os.environ, "LD_LIBRARY_PATH": E + "/.venv/lib/python3.14/site-packages/nvidia/cu13/lib"}
log = open(stand.STAND / "out" / f"{label}.log", "wb")
p = subprocess.Popen(cmd, cwd=E, env=env, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
try:
    for _ in range(300):
        try:
            if stand.get("/health", 5).get("loaded"):
                break
        except (OSError, ValueError):
            if p.poll() is not None:
                raise SystemExit(f"сервер Basalt вышел с кодом {p.returncode}, журнал: out/{label}.log")
        time.sleep(1)
    print(f"== {label}: загружена, на карте {stand.smi()[0]} МиБ", flush=True)
    with open(out, "a", encoding="utf-8") as f:
        for seed, temp, t in todo:
            body = {"model": "basalt", "messages": [{"role": "system", "content": spec["system"]}, {"role": "user", "content": t["prompt"]}], **CARD,
                    "temperature": temp, "seed": seed, "max_tokens": 16000}
            if effort != "default":
                body["chat_template_kwargs"] = {"reasoning_effort": effort}
            if t["kind"] == "tool":
                body["tools"] = spec["tools"]
            rec, t0 = {"model": label, "task": t["id"], "seed": seed, "temperature": temp, "effort": effort}, time.time()
            try:
                rec["response"] = stand.post("/v1/chat/completions", body, 1800)
                u = rec["response"].get("usage") or {}
                rec["think_tokens"] = (u.get("completion_tokens_details") or {}).get("reasoning_tokens", 0)
            except Exception as e:
                rec["error"] = repr(e)
            rec["wall_s"] = round(time.time() - t0, 2)
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            f.flush()
            x = (rec.get("response") or {}).get("timings") or {}
            print(f"   {label} {seed} {t['id']}: {rec['wall_s']} с, токенов {x.get('predicted_n')} по {x.get('predicted_per_second')} (думала {rec.get('think_tokens')}) {rec.get('error', '')}", flush=True)
finally:
    if p.poll() is None:
        os.killpg(p.pid, signal.SIGINT)
        try:
            p.wait(60)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
    log.close()
