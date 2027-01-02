#!/usr/bin/env python3
"""Те же 84 вопроса к договорам, но по-другому: не наша ли настройка виновата, что модель не находит ответ в длинном договоре.
    MUSE_RAW=$PWD/extra python3 documents_check.py vikhr-nemo-12b f16     кэш без сжатия, окно 24 576
    MUSE_RAW=$PWD/extra python3 documents_check.py vikhr-nemo-12b user    договор и вопрос в одном сообщении пользователя, системного сообщения нет
Пишет documents-check/<модель>.<вид>.jsonl, а команду и память на карте в server/<модель>.<вид>.documents-check.json. Готовое второй раз не считается."""
import json
import re
import sys
import time

import stand
import measure as run

model, kind = sys.argv[1:3]
file, flags, how = {**run.MODELS, **run.EXTRA}[model]
line = ["-ngl", "99", "-fit", "off", "-c", "32768", *flags]
if kind == "f16":                                                     # тот же один слот, только кэш не сжат; 32 768 с ним на карту не помещается, самый длинный договор в 24 576 входит
    line = ["-ngl", "99", "-fit", "off", "-c", "24576", "-np", "1"]
else:
    assert kind == "user", kind
to = stand.RAW / "documents-check" / f"{model}.{kind}.jsonl"
if to.exists():
    sys.exit(f"есть {to.name}")
s = stand.Server(stand.STAND / "out" / f"russian12-{model}-documents-{kind}", model, line)
note = {"model": model, "kind": kind, "file": file, "command": " ".join(["llama-server", "-m", file, *line]), "template": how, "started": time.strftime("%Y-%m-%d %H:%M:%S"), "ready": s.ready()}
if kind == "user":                                                    # то же, что в замере, только всё одним сообщением
    ask = run.call
    run.call = lambda body: ask({**body, "messages": [{"role": "user", "content": "\n\n".join(m["content"] for m in body["messages"])}]})
try:
    assert note["ready"]["ok"], note["ready"]
    note["window"] = stand.get("/props")["default_generation_settings"]["n_ctx"]
    rows, said = run.terms(model, how, None)
    note["card"] = s.gpu()
finally:
    s.stop()
run.keep(to, rows)
stand.save(stand.RAW / "server" / f"{model}.{kind}.documents-check.json", note)
long = [r for r in rows if r.get("prompt_tokens", 0) > 9000]
print(f"{time.strftime('%H:%M')} {model} {kind}: {said}; договоры длиннее 9000 токенов: в трёх {sum(r['in_three'] for r in long)} из {len(long)}; пик {note['card'].get('память_пик_МиБ')} МиБ", flush=True)
