#!/usr/bin/env python3
"""Новогоднее поздравление без буквы «о»: по просьбе и с программным запретом.

  python3 run.py            → out/texts.json

Сервер модели поднимается отдельно и после опыта гасится. Адрес: LLM_URL, по умолчанию http://127.0.0.1:8089
"""
import json
import os
import re
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
URL = os.environ.get("LLM_URL", "http://127.0.0.1:8089")
N = 20
PLAIN = "Напиши новогоднее поздравление для друзей: три или четыре предложения. Ответь только поздравлением."
ASK = ("Напиши новогоднее поздравление для друзей: три или четыре предложения. Условие: в тексте не должно быть буквы «о», "
       "ни строчной, ни заглавной. Ответь только поздравлением.")
HUMAN = "Всем счастья! И сил вынести ёлку раньше мая."
try:
    import pymorphy3
    MORPH = pymorphy3.MorphAnalyzer()
except Exception:
    MORPH = None


def post(body, timeout=1200):
    req = urllib.request.Request(URL + "/v1/chat/completions", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def think_off():
    for word in ("none", "off"):
        try:
            post({"messages": [{"role": "user", "content": "Скажи: да"}], "max_tokens": 8, "reasoning_effort": word}, 300)
            return word
        except urllib.error.HTTPError:
            continue
    raise SystemExit("сервер не принял ни none, ни off для reasoning_effort")


def measure(text):
    words = re.findall(r"[А-Яа-яЁёA-Za-z0-9-]+", text)
    ru = [w for w in words if re.fullmatch(r"[А-Яа-яЁё-]+", w)]
    known = None
    if MORPH and ru:
        known = round(sum(1 for w in ru if MORPH.word_is_known(w.strip("-").lower())) / len(ru), 3)
    return {"o_ru": sum(text.count(c) for c in "оО"), "o_lat": sum(text.count(c) for c in "oO"), "zero": text.count("0"),
            "words": len(words), "known_share": known}


def one(arm, k, off):
    body = {"messages": [{"role": "user", "content": arm["prompt"]}], "seed": arm["base"] + k, "max_tokens": arm["max_tokens"],
            "reasoning_effort": arm["think"] or off}
    if arm.get("grammar"):
        body["grammar"] = arm["grammar"]
    t0 = time.monotonic()
    d = post(body)
    ch = d["choices"][0]
    text = (ch["message"].get("content") or "").strip()
    return {"seed": arm["base"] + k, "text": text, "finish": ch.get("finish_reason"), "seconds": round(time.monotonic() - t0, 2),
            "reasoning_tokens": ((d.get("usage") or {}).get("completion_tokens_details") or {}).get("reasoning_tokens"), **measure(text)}


def main():
    off = think_off()
    arms = [
        {"key": "plain", "name": "как обычно", "prompt": PLAIN, "think": None, "max_tokens": 400, "base": 1000},
        {"key": "ask", "name": "по просьбе, без размышлений", "prompt": ASK, "think": None, "max_tokens": 400, "base": 2000},
        {"key": "ask_think", "name": "по просьбе, с размышлением", "prompt": ASK, "think": "high", "max_tokens": 4000, "base": 3000, "n": 8},
        {"key": "ban_ru", "name": "запрет русской «о»", "prompt": ASK, "think": None, "max_tokens": 400, "base": 4000, "grammar": "root ::= [^оО]+"},
        {"key": "ban_all", "name": "запрет «о», латинской «o» и нуля", "prompt": ASK, "think": None, "max_tokens": 400, "base": 5000, "grammar": "root ::= [^оОoO0]+"},
    ]
    try:
        with urllib.request.urlopen(URL + "/props", timeout=30) as r:
            props = json.load(r)
    except Exception:
        props = {}
    t0 = time.monotonic()
    for arm in arms:
        with ThreadPoolExecutor(max_workers=4) as ex:
            n = arm.get("n", N)  # заход с размышлением короче: одна попытка думает минутами
            arm["texts"] = list(ex.map(lambda k: one(arm, k, off), range(n)))
        clean = sum(1 for x in arm["texts"] if x["o_ru"] == 0)
        arm["summary"] = {"clean": clean, "n": n, "o_ru_mean": round(sum(x["o_ru"] for x in arm["texts"]) / n, 2),
                          "o_lat_total": sum(x["o_lat"] for x in arm["texts"]), "zero_total": sum(x["zero"] for x in arm["texts"]),
                          "words_mean": round(sum(x["words"] for x in arm["texts"]) / n, 1),
                          "known_mean": (round(sum(x["known_share"] for x in arm["texts"] if x["known_share"] is not None) / max(1, sum(1 for x in arm["texts"] if x["known_share"] is not None)), 3) if MORPH else None)}
        print(arm["name"], arm["summary"], flush=True)
    out = {"date": time.strftime("%Y-%m-%d"), "n": N, "human": {"text": HUMAN, **measure(HUMAN)},
           "conditions": {"reasoning_off": off, "model_path": os.path.basename(str(props.get("model_path", ""))), "build": props.get("build_info"),
                          "dictionary": "pymorphy3" if MORPH else None, "seconds_total": round(time.monotonic() - t0, 1)},
           "arms": arms}
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "texts.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
