#!/usr/bin/env python3
"""Команды со страницы слово в слово: тот же текст стоит в статье, сборщик статьи берёт его из page-commands.sh.
    python3 page_commands.py [main] [drafter]      без имён обе
Команда идёт через bash из папки с моделями: адрес и порт по умолчанию, уровень размышлений задаёт только флаг сервера,
в запросах его нет. Пять вопросов на заполненном окне и 20 бытовых заданий при температуре 0. Пишет my-raw/page/<имя>/."""
import json
import sys
import time

import check
import stand
from stand import CARD, HERE, RAW, long, post, step

stand.BASE = "http://127.0.0.1:9931"                       # порт этой сборки по умолчанию (common/common.h), в старых был 8080
COMMANDS = dict(x.lstrip("# ").split("\n", 1) for x in (HERE / "page-commands.sh").read_text(encoding="utf-8").strip().split("\n\n"))
MODEL = {"main": "iq3", "drafter": "iq2"}


def work(n):
    def run(s, out):
        msg = [{"role": "user", "content": stand.Q_SHORT}]
        out["шаблон_тот_же"] = post("/apply-template", {"messages": msg})["prompt"] == post("/apply-template", {"messages": msg, "chat_template_kwargs": {"reasoning_effort": "low"}})["prompt"]
        print("   флаг сервера и уровень в запросе дают один и тот же текст для модели:", out["шаблон_тот_же"], flush=True)
        long(n, None)(s, out)
        spec = json.loads((HERE / "tasks.json").read_text(encoding="utf-8"))
        kept = total = calls = 0
        out["ответы"] = []
        for t in spec["tasks"]:
            body = {"messages": [{"role": "system", "content": spec["system"]}, {"role": "user", "content": t["prompt"]}], **CARD, "temperature": 0, "seed": 0, "max_tokens": 16000}
            if t["kind"] == "tool":
                body["tools"] = spec["tools"]
            t0 = time.time()
            r = post("/v1/chat/completions", body, 1800)
            m = r["choices"][0]["message"]
            res = check.judge(t, m, spec["tools"])
            kept, total = kept + sum(res.values()), total + len(res)
            calls += sum(res[x["id"]] for x in t["rules"] if x["type"] == "tool_schema")
            out["ответы"].append({"task": t["id"], "всего_с": round(time.time() - t0, 2), "токенов": r["usage"]["completion_tokens"], "message": m, "rules": res})
        out["задания"] = {"rules_passed": kept, "rules_total": total, "вызовы_верны": calls, "tool_tasks": sum(t["kind"] == "tool" for t in spec["tasks"])}
        print("   задания:", out["задания"], flush=True)
    return run


for name in sys.argv[1:] or COMMANDS:
    line = COMMANDS[name]
    window = int(line.split(" -c ")[1].split()[0])
    step(RAW / "page" / name, MODEL[name], [], work(window), line)
