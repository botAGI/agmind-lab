#!/usr/bin/env python3
"""Какой из двух способов запуска берём для заданий: у кого пять вопросов окна 32 768 (два коротких ответа, поиск пометки, пересказ, список) вместе заняли меньше времени.
Правило записано до прогонов (prediction.md). Пишет my-raw/chosen.json."""
import json
import stand

total = {}
for how in ("auto", "cache"):
    p = stand.RAW / how / "nemo-f16-32768/step.json"
    d = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    q = d.get("вопросы") or []
    if d.get("запуск", {}).get("ok") and len(q) == 5 and all(x["ok"] for x in q):
        total[how] = round(sum(x["всего_с"] for x in q), 1)
assert total, "ни один способ не дал пяти ответов"
best = min(total, key=total.get)
stand.save(stand.RAW / "chosen.json", {"секунд_на_пять_вопросов": total, "лучше": best, "flags": [*(["--moe-cache-fit"] if best == "cache" else []), "-c", "32768"]})
print("выбор:", total, best, flush=True)
