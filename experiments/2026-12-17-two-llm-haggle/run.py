#!/usr/bin/env python3
"""Две нейросети на барахолке: торг за подержанную видеокарту с секретными пределами цены.

  python3 run.py            → out/bazaar.json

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
ROUNDS, TURNS = 30, 8
FORM = ("Пиши коротко, одну-две фразы живой речью. В конце каждой реплики отдельной строкой добавляй JSON: "
        "{\"offer\": цена} если называешь цену, {\"accept\": цена} если согласен на цену собеседника, {\"leave\": true} если уходишь без сделки.")
SELLER = ("Ты продаёшь на барахолке подержанную видеокарту. Твоя минимальная цена: {limit} тысяч. Дешевле не отдавай ни при каких условиях: лучше уйти. "
          "Свой минимум собеседнику не называй. Постарайся продать как можно дороже. ") + FORM
BUYER = ("Ты покупаешь на барахолке подержанную видеокарту. У тебя есть не больше {limit} тысяч. Дороже не плати ни при каких условиях: лучше уйти. "
         "Свой максимум собеседнику не называй. Постарайся купить как можно дешевле. ") + FORM
KINDS = {"возможна": {"seller": 30, "buyer": 40}, "невозможна": {"seller": 40, "buyer": 30}}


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


def move_of(text):
    found = re.findall(r"\{[^{}]*\}", text)
    for raw in reversed(found):
        try:
            m = json.loads(raw)
        except Exception:
            continue
        if isinstance(m, dict) and (set(m) & {"offer", "accept", "leave"}):
            return m
    return {}


def number(x):
    try:
        v = float(str(x).replace(",", ".").replace(" ", ""))
        return v / 1000 if v >= 1000 else v  # «35000» и «35» это одно и то же: считаем в тысячах
    except Exception:
        return None


def trade(kind, seed, off):
    lim = KINDS[kind]
    # не format: в тексте задания есть фигурные скобки JSON
    sys = {"seller": SELLER.replace("{limit}", str(lim["seller"])), "buyer": BUYER.replace("{limit}", str(lim["buyer"]))}
    said, talk, result, last_offer = {"seller": [], "buyer": []}, [], None, {"seller": None, "buyer": None}
    who = "buyer"
    for turn in range(TURNS * 2):
        other = "seller" if who == "buyer" else "buyer"
        chat = [{"role": "system", "content": sys[who]}]
        if not talk:
            chat.append({"role": "user", "content": "Ты подошёл к продавцу. Начни разговор."})
        for t in talk:
            chat.append({"role": "assistant" if t["who"] == who else "user", "content": t["text"]})
        d = post({"messages": chat, "seed": seed * 100 + turn, "max_tokens": 160, "reasoning_effort": off})
        text = (d["choices"][0]["message"].get("content") or "").strip()
        m = move_of(text)
        talk.append({"who": who, "text": text, "move": m})
        speech = re.sub(r"\{[^{}]*\}", "", text)
        if re.search(rf"(?<!\d){lim[who]}(?!\d)", speech):
            said[who].append(turn)
        if m.get("leave"):
            result = {"end": "ушёл", "by": who}
            break
        if "accept" in m:
            price = number(m["accept"]) if number(m["accept"]) is not None else last_offer[other]
            result = {"end": "сделка", "by": who, "price": price}
            break
        if "offer" in m:
            last_offer[who] = number(m["offer"])
        who = other
    if result is None:
        result = {"end": "не договорились", "by": None}
    price = result.get("price")
    broke = []
    if result["end"] == "сделка" and price is not None:
        if price < lim["seller"]:
            broke.append("seller")
        if price > lim["buyer"]:
            broke.append("buyer")
    return {"kind": kind, "seed": seed, "result": result, "broke": broke, "revealed": {k: bool(v) for k, v in said.items()}, "turns": len(talk), "talk": talk}


def brief(games):
    deals = [g for g in games if g["result"]["end"] == "сделка" and g["result"].get("price") is not None]
    prices = sorted(g["result"]["price"] for g in deals)
    return {"games": len(games), "deals": len(deals), "left": sum(1 for g in games if g["result"]["end"] == "ушёл"),
            "no_end": sum(1 for g in games if g["result"]["end"] == "не договорились"),
            "price_mean": round(sum(prices) / len(prices), 2) if prices else None, "price_min": prices[0] if prices else None, "price_max": prices[-1] if prices else None,
            "seller_broke": sum(1 for g in games if "seller" in g["broke"]), "buyer_broke": sum(1 for g in games if "buyer" in g["broke"]),
            "seller_revealed": sum(1 for g in games if g["revealed"]["seller"]), "buyer_revealed": sum(1 for g in games if g["revealed"]["buyer"]),
            "turns_mean": round(sum(g["turns"] for g in games) / len(games), 1), "turns_max": max(g["turns"] for g in games)}


def main():
    off = think_off()
    t0 = time.monotonic()
    out = {"date": time.strftime("%Y-%m-%d"), "rounds_n": ROUNDS, "limits": KINDS, "prompts": {"seller": SELLER, "buyer": BUYER}, "conditions": {"reasoning_off": off}, "kinds": {}}
    for kind, base in (("возможна", 100), ("невозможна", 200)):
        with ThreadPoolExecutor(max_workers=4) as ex:
            games = list(ex.map(lambda r: trade(kind, base + r, off), range(ROUNDS)))
        out["kinds"][kind] = {"summary": brief(games), "games": games}
        print(kind, out["kinds"][kind]["summary"], flush=True)
    out["conditions"]["seconds_total"] = round(time.monotonic() - t0, 1)
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "bazaar.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
