#!/usr/bin/env python3
"""Журналы запуска серверов, на которых шли задания и договоры: python3 starts.py   пишет my-raw/starts/
Берём только те прогоны, ответы которых лежат в этой же папке: в $MUSE_STAND/out могли остаться журналы прежних.
У llama-server берём всё до первой строки «all slots are idle», дальше только время каждого запроса. У Basalt журнал короткий, берём целиком."""
from stand import RAW, STAND

OUT = STAND / "out"
TO = RAW / "starts"
TO.mkdir(parents=True, exist_ok=True)
ours = {f"{d}-{p.stem}" for d in ("tasks", "terms") for p in (RAW / d).glob("*.jsonl")}
for d in sorted(OUT.glob("tasks-*")) + sorted(OUT.glob("terms-*")):
    log = d / "server.log"
    if d.is_dir() and log.exists():
        name = d.name if d.name.startswith("tasks-") else d.name + "-low"
        if name not in ours:
            continue
        lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
        end = next((i for i, x in enumerate(lines) if "all slots are idle" in x), None)
        if end is None:                                   # сервер не запустился, ответов этого прогона нет
            continue
        (TO / f"{name}.log").write_text("\n".join(x for x in lines[:end + 1] if len(x) < 2000) + "\n", encoding="utf-8")
for a, b in (("qwen4-low", "tasks-qwen4-low"), ("qwen4-default", "tasks-qwen4-default"), ("terms-qwen4-low", "terms-qwen4-low"), ("terms-qwen4-off", "terms-qwen4-off")):
    if b in ours and (OUT / f"{a}.log").exists():
        (TO / f"{b}.log").write_bytes((OUT / f"{a}.log").read_bytes())
print("\n".join(f"{p.stat().st_size:8} {p.name}" for p in sorted(TO.iterdir())))
