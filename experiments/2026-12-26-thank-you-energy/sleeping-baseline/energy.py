#!/usr/bin/env python3
"""What one "thank you" costs a local model, by the energy counter inside the video card.

  python energy.py --server <llama-server> --model <file.gguf> --name qwen3-4b

The earlier version of this experiment (17 December 2026) sampled power ten times a second and dated the samples wrongly.
Here no clock has to be matched: NVML keeps a running total of energy in millijoules, we read it before the request and
after it. The counter is refreshed about ten times a second, so the reading after a reply waits for the card to settle,
and the same stretch of idling, measured before the talks, is subtracted.
"""
import argparse
import ctypes
import json
import statistics as st
import subprocess
import time
import urllib.request
from pathlib import Path

H = Path(__file__).resolve().parent
ASKS = ["Сколько минут варить яйцо всмятку?", "Как быстро разморозить мясо?", "Чем оттереть чай с кружки?",
        "Сколько воды нужно на стакан гречки?", "Как понять, что арбуз спелый?"]
THANKS = "Спасибо!"
TALKS, SETTLE, IDLE = 20, 3.0, 30


class Card:
    def __init__(self):
        self.n = ctypes.CDLL("libnvidia-ml.so.1")
        self.n.nvmlInit_v2()
        self.h = ctypes.c_void_p()
        self.n.nvmlDeviceGetHandleByIndex_v2(0, ctypes.byref(self.h))

    def joules(self):
        x = ctypes.c_ulonglong()
        if self.n.nvmlDeviceGetTotalEnergyConsumption(self.h, ctypes.byref(x)):
            raise SystemExit("the card has no energy counter")
        return x.value / 1000

    def temp(self):
        x = ctypes.c_uint()
        self.n.nvmlDeviceGetTemperature(self.h, 0, ctypes.byref(x))
        return x.value


def post(url, body, timeout=300):
    r = urllib.request.Request(url + "/v1/chat/completions", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=timeout) as f:
        return json.load(f)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--server", required=True)
    a.add_argument("--model", required=True)
    a.add_argument("--name", required=True)
    a.add_argument("--port", type=int, default=8097)
    a.add_argument("--talks", type=int, default=TALKS)
    o = a.parse_args()
    out = H / "out/energy"
    out.mkdir(parents=True, exist_ok=True)
    card, url = Card(), f"http://127.0.0.1:{o.port}"
    log = open(out / f"{o.name}.server.log", "w")
    srv = subprocess.Popen([o.server, "-m", o.model, "-ngl", "99", "-c", "4096", "-np", "1", "-fa", "on", "--jinja", "--host", "127.0.0.1", "--port", str(o.port)], stdout=log, stderr=log, stdin=subprocess.DEVNULL)
    try:
        for _ in range(240):
            try:
                urllib.request.urlopen(url + "/health", timeout=2).read()
                break
            except Exception:
                time.sleep(0.5)
        ask = lambda msgs, seed, cap: post(url, {"messages": msgs, "seed": seed, "max_tokens": cap, "temperature": 0.7, "chat_template_kwargs": {"enable_thinking": False}, "cache_prompt": True})
        ask([{"role": "user", "content": "Скажи: да"}], 1, 8)
        time.sleep(15)
        e, t = card.joules(), time.perf_counter()
        time.sleep(IDLE)
        idle = (card.joules() - e) / (time.perf_counter() - t)

        def measured(msgs, seed, cap):
            time.sleep(SETTLE)
            t0, e0 = time.perf_counter(), card.joules()
            d = ask(msgs, seed, cap)
            t1 = time.perf_counter()
            time.sleep(SETTLE)
            e1, t2 = card.joules(), time.perf_counter()
            m = d["choices"][0]["message"].get("content") or ""
            return {"tokens": d["usage"]["completion_tokens"], "prompt_tokens": d["usage"]["prompt_tokens"], "finish": d["choices"][0]["finish_reason"], "seconds": round(t1 - t0, 3),
                    "joules_above_idle": round(e1 - e0 - idle * (t2 - t0), 2), "joules_total": round(e1 - e0, 2), "window_s": round(t2 - t0, 3), "temp_c": card.temp(), "text": m.strip()}

        talks = []
        for k in range(o.talks):
            q = ASKS[k % len(ASKS)]
            first = measured([{"role": "user", "content": q}], 100 + k, 400)
            second = measured([{"role": "user", "content": q}, {"role": "assistant", "content": first["text"]}, {"role": "user", "content": THANKS}], 500 + k, 200)
            talks.append({"k": k, "question": q, "answer": first, "thanks": second})
        # a check of the method: the same window without any request must give about zero
        zero = []
        for _ in range(10):
            time.sleep(SETTLE)
            t0, e0 = time.perf_counter(), card.joules()
            time.sleep(1 + SETTLE)
            zero.append(round(card.joules() - e0 - idle * (time.perf_counter() - t0), 2))
    finally:
        srv.terminate()
        srv.wait(20)
        log.close()
    f = lambda what, key: [t[what][key] for t in talks]
    res = {"name": o.name, "model_file": Path(o.model).name, "date": time.strftime("%Y-%m-%d"), "idle_watts": round(idle, 2), "zero_check_joules": zero,
           "summary": {w: {"joules_mean": round(st.mean(f(w, "joules_above_idle")), 1), "joules_min": min(f(w, "joules_above_idle")), "joules_max": max(f(w, "joules_above_idle")),
                           "joules_sd": round(st.stdev(f(w, "joules_above_idle")), 1), "tokens_mean": round(st.mean(f(w, "tokens")), 1), "seconds_mean": round(st.mean(f(w, "seconds")), 2)} for w in ("answer", "thanks")}, "talks": talks}
    (out / f"{o.name}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(o.name, "| idle W", res["idle_watts"], "| zero check, J", zero, "|", json.dumps(res["summary"]), "|", talks[0]["thanks"]["text"][:120])


if __name__ == "__main__":
    main()
