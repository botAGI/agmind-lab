#!/usr/bin/env python3
"""Контроль перед публикацией: флаги команды со страницы и повтор двух шагов без закачки в фоне.
    python3 control.py
Пишет my-raw/control/. Уровень размышлений здесь задаёт только флаг сервера, в запросах его нет."""
import json, sys, time
import stand
from stand import KV, Q_SHORT, RAW, long, post, step

PAGE = ["-ngl", "99", "-np", "1", "-c", "114688", "--reasoning-effort", "low"]


def page(s, out):
    msg = [{"role": "user", "content": Q_SHORT}]
    out["шаблон_с_флагом_сервера"] = post("/apply-template", {"messages": msg})["prompt"][:900]
    out["ответы"] = []
    for i, extra in enumerate(({}, {}, {"chat_template_kwargs": {"reasoning_effort": "xhigh"}})):
        t0 = time.time()
        r = post("/v1/chat/completions", {"messages": msg, "temperature": 0, "max_tokens": 6000, **extra})
        m, t = r["choices"][0]["message"], r["timings"]
        thought = len(post("/tokenize", {"content": m.get("reasoning_content") or "", "add_special": False})["tokens"])
        out["ответы"].append({"добавка_в_запросе": extra, "всего_с": round(time.time() - t0, 2), "токенов": t["predicted_n"], "размышления": thought,
                              "ток/с": round(t["predicted_per_second"], 2), "ответ": m["content"]})
        print(f"   запрос {i + 1} {extra or 'без уровня'}: {out['ответы'][-1]['всего_с']} с, токенов {t['predicted_n']} (думала {thought}), {t['predicted_per_second']:.1f} т/с", flush=True)
    r = post("/v1/chat/completions", {"messages": msg, "temperature": 0, "max_tokens": 200})
    out["карта_МиБ"] = stand.smi()[0]


step(RAW / "control/page-command", "iq3", PAGE, page)
for kv in ("f16", "q8"):
    step(RAW / f"control/iq3-{kv}-65536", "iq3", ["-ngl", "99", "-fit", "off", "-np", "1", "-c", "65536", *KV[kv]], long(65536))
