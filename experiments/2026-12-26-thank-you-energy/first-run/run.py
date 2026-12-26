#!/usr/bin/env python3
"""Во сколько обходится «спасибо»: энергия чипа на ответ вежливости, сверх простоя.

  python3 run.py            → out/thanks.json

Нужен работающий сервер модели (LLM_URL) и powermetrics через sudo без пароля. Запускать, когда на Маке больше ничего не считает.
"""
import json
import os
import re
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
URL = os.environ.get("LLM_URL", "http://127.0.0.1:8089")
TALKS, STEP_MS, IDLE_S, KETTLE_W = 20, 100, 20, 2000
ASKS = ["Сколько минут варить яйцо всмятку?", "Как быстро разморозить мясо?", "Чем оттереть чай с кружки?",
        "Сколько воды нужно на стакан гречки?", "Как понять, что арбуз спелый?"]
THANKS = "Спасибо!"


def post(body, timeout=900):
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


class Meter:
    """powermetrics пишет мощность чипа в файл; время каждого замера ставим сами по моменту чтения строки."""

    def __init__(self, path):
        self.path = path
        self.proc = subprocess.Popen(["sudo", "-n", "powermetrics", "--samplers", "cpu_power", "-i", str(STEP_MS)],
                                     stdout=open(path, "w"), stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
        self.t0 = time.time()

    def stop(self):
        subprocess.run(["sudo", "-n", "kill", str(self.proc.pid)], stdin=subprocess.DEVNULL)
        self.proc.wait(timeout=10)

    def samples(self):
        """[(длина замера в секундах, мВт)]: длина из шапки замера, мощность из строки Combined Power."""
        out, span = [], None
        for line in open(self.path, encoding="utf-8", errors="replace"):
            m = re.search(r"Sampled system activity \(.+?\) \(([\d.]+)ms elapsed\)", line)
            if m:
                span = float(m.group(1)) / 1000
                continue
            m = re.search(r"Combined Power \(CPU \+ GPU \+ ANE\): (\d+) mW", line)
            if m and span:
                out.append((span, int(m.group(1))))
        return out


def main():
    off = think_off()
    (HERE / "out").mkdir(exist_ok=True)
    raw = HERE / "out" / "powermetrics.txt"
    meter = Meter(str(raw))
    marks = []
    time.sleep(2)
    marks.append({"what": "idle", "a": time.time(), "b": time.time() + IDLE_S})
    time.sleep(IDLE_S + 1)
    for k in range(TALKS):
        ask = ASKS[k % len(ASKS)]
        a = time.time()
        d1 = post({"messages": [{"role": "user", "content": ask}], "seed": 100 + k, "max_tokens": 400, "reasoning_effort": off})
        b = time.time()
        ans = (d1["choices"][0]["message"].get("content") or "").strip()
        marks.append({"what": "answer", "k": k, "a": a, "b": b, "tokens": (d1.get("usage") or {}).get("completion_tokens"), "text": ans})
        time.sleep(2)
        a = time.time()
        d2 = post({"messages": [{"role": "user", "content": ask}, {"role": "assistant", "content": ans}, {"role": "user", "content": THANKS}],
                   "seed": 500 + k, "max_tokens": 200, "reasoning_effort": off})
        b = time.time()
        marks.append({"what": "thanks", "k": k, "a": a, "b": b, "tokens": (d2.get("usage") or {}).get("completion_tokens"),
                      "text": (d2["choices"][0]["message"].get("content") or "").strip()})
        time.sleep(2)
    time.sleep(1)
    meter.stop()
    # powermetrics держит шаг неточно (просили 100 мс, выходит 105–110): время каждого замера считаем от конца записи по его длине
    samples = meter.samples()
    timed, t = [], time.time() - 1
    for span, mw in reversed(samples):
        timed.append((t, span, mw))
        t -= span
    timed.reverse()

    def window(a, b):
        return [(span, mw) for t, span, mw in timed if a <= t <= b]

    idle = window(marks[0]["a"], marks[0]["b"])
    idle_w = sum(span * mw for span, mw in idle) / sum(span for span, _ in idle) / 1000
    for m in marks[1:]:
        w = window(m["a"], m["b"])
        m["seconds"] = round(m["b"] - m["a"], 3)
        m["mean_w"] = round(sum(span * mw for span, mw in w) / sum(span for span, _ in w) / 1000, 2) if w else None
        m["joules_above_idle"] = round(sum((mw / 1000 - idle_w) * span for span, mw in w), 2) if w else None
        m["joules_total"] = round(sum(mw / 1000 * span for span, mw in w), 2) if w else None

    def brief(kind):
        xs = [m for m in marks if m["what"] == kind and m["joules_above_idle"] is not None]
        j = sorted(m["joules_above_idle"] for m in xs)
        mean = sum(j) / len(j)
        return {"n": len(xs), "joules_mean": round(mean, 2), "joules_min": j[0], "joules_max": j[-1], "wh_mean": round(mean / 3600, 5),
                "kettle_seconds": round(mean / KETTLE_W, 4), "tokens_mean": round(sum(m["tokens"] or 0 for m in xs) / len(xs), 1),
                "seconds_mean": round(sum(m["seconds"] for m in xs) / len(xs), 2), "watts_mean": round(sum(m["mean_w"] for m in xs) / len(xs), 1)}

    for m in marks:
        m.pop("a", None)
        m.pop("b", None)
    out = {"date": time.strftime("%Y-%m-%d"), "talks": TALKS, "thanks": THANKS, "asks": ASKS,
           "conditions": {"reasoning_off": off, "step_ms": STEP_MS, "samples": len(samples), "idle_watts": round(idle_w, 2), "kettle_watts": KETTLE_W,
                          "meter": "powermetrics, Combined Power (CPU + GPU + ANE): мощность чипа, не розетки"},
           "answer": brief("answer"), "thanks_reply": brief("thanks"), "marks": marks[1:]}
    (HERE / "out" / "thanks.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    raw.unlink()
    print("простой, Вт:", out["conditions"]["idle_watts"], "| ответ на вопрос:", out["answer"], "| ответ на спасибо:", out["thanks_reply"])


if __name__ == "__main__":
    main()
