#!/usr/bin/env python3
"""Дед расспрашивает ужатую модель: материал для ролика. Ответы пишутся дословно в my-raw/interview.jsonl."""
import json
import time

import stand

SYSTEM = "Ты нейросеть Muse Glimmer. Тебя сжали с 53 гигабайт до 10, чтобы ты поместилась в ноутбук к деду. Дед говорит с тобой. Отвечай по-русски, одной короткой фразой, не длиннее 15 слов, живо и с юмором."
ASK = ["Ну что, внучка, ужал я тебя впятеро, как зимнее одеяло. Как самочувствие?",
       "Признавайся, что ты забыла, когда тебя сжимали?",
       "Докажи деду, что ты не поглупела.",
       "Дважды два сколько? Только честно, тебя же ужали.",
       "В интернете пишут, что тебе нужно 24 гигабайта, а у меня 12. Как же ты влезла?",
       "А если я тебя ещё вдвое ужму, что от тебя останется?",
       "Кто умнее: ты до сжатия или ты сейчас?",
       "Хочешь обратно в большой сервер или у меня останешься?",
       "Рядом с тобой в ноутбуке мои фотографии с дачи. Не тесно?",
       "Я тебе сейчас «Войну и мир» дам прочитать. Осилишь?",
       "Внук говорит, ты теперь инвалид, три бита на вес. Что ему передать?",
       "Скажи тост за своё новое жильё."]
out = stand.RAW / "interview.jsonl"
out.parent.mkdir(parents=True, exist_ok=True)
s = stand.Server(stand.STAND / "out/interview", "iq3", ["-np", "1", "-c", "16384", "-ngl", "99", "-fit", "off"])
try:
    r = s.ready()
    print(r, flush=True)
    if not r["ok"]:
        raise SystemExit("сервер не запустился")
    with open(out, "w", encoding="utf-8") as f:
        for seed in (1, 2, 3, 4):
            for q in ASK:
                r = stand.post("/v1/chat/completions", {"messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": q}], **stand.CARD, "seed": seed,
                                                         "max_tokens": 4000, "chat_template_kwargs": {"reasoning_effort": "low"}}, 600)
                a = r["choices"][0]["message"]["content"].strip()
                f.write(json.dumps({"когда": time.strftime("%Y-%m-%d %H:%M:%S"), "зерно": seed, "система": SYSTEM, "вопрос": q, "ответ": a}, ensure_ascii=False) + "\n")
                f.flush()
                print(seed, "|", q, "|", a, flush=True)
finally:
    s.stop()
