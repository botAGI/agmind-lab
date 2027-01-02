#!/usr/bin/env python3
"""Какая модель лучше работает по-русски на видеокарте 12 ГБ: одна сборка llama.cpp, один скрипт, окно 32 768 токенов.
    python3 measure.py <модель|all> [terms|tasks|texts|texts2|caps|think]
terms: 84 вопроса к правилам восьми сервисов, договор читается целиком, температура 0.  my-raw/terms/<модель>.jsonl
tasks: 14 бытовых заданий и 6 вызовов инструментов (tasks.json), три зерна, настройки выбора слова сервер берёт сам. my-raw/tasks/<модель>.jsonl
texts: десять связных текстов по 250–300 слов (texts.json), зерно 1, те же настройки. texts2: зёрна 2 и 3.         my-raw/texts…/<модель>.jsonl
caps:  переписать 100 строк заглавными и без изменений, написать 30 объявлений заглавными и обычными (caps.json), температура 0. my-raw/caps/<модель>.jsonl
think: те же 20 заданий с размышлениями, где их можно включить.                                               my-raw/think/<модель>.jsonl
Модели из списка EXTRA (настройки по совету авторов, температура 0.1, Qwen4 в четырёх битах, пять российских) идут по имени, в свою папку: MUSE_RAW=$PWD/extra python3 measure.py qwen4-35b-a3b-advised texts
Все слои на карте. Не помещается: берётся следующая добавка из списка MORE, что не запустилось, остаётся рядом (*.failed.json).
Рядом my-raw/server/<модель>.<этап>.json: команда, строки журнала о памяти, пик на карте. Готовое второй раз не считается."""
import json
import os
import re
import sys
import time
from pathlib import Path

import stand

Q8 = ["-np", "1", "-ctk", "q8_0", "-ctv", "q8_0"]                       # окно 32 768 с f16 не помещается: сжатый кэш и один слот
OFF, NONE = {"enable_thinking": False}, {}
MODELS = {                                                            # файл, добавка к команде, как выключены размышления
    "qwen3.5-9b": ("Qwen3.5-9B-Q4_K_M.gguf", [], OFF),
    "gemma-4-12b": ("gemma-4-12b-it-Q4_K_M.gguf", [], OFF),
    "qwen4-35b-a3b": ("Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf", [], OFF),
    "muse": ("Muse-Glimmer-1.5-30B-GSQ-RCO-IQ3_XXS.gguf", [], {"reasoning_effort": "low"}),
    "inkling-2-mini": ("Inkling-2-Mini-UD-Q2_K_XL.gguf", [], {"reasoning_effort": 0.0}),
    "qwen3.8-27b": ("Qwen3.8-27B-UD-IQ3_XXS.gguf", Q8, OFF),
    "gemma-4-26b-a4b": ("gemma-4-26B-A4B-it-UD-IQ2_M.gguf", [], OFF),
    "ornith-1.5-9b": ("Ornith-1.5-9B-Q4_K_M.gguf", [], OFF),
    "qwen3-vl-8b": ("Qwen3VL-8B-Instruct-Q4_K_M.gguf", [], NONE),
    "llama-3.1-8b": ("Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf", [], NONE),
    "glm-4-9b": ("THUDM_GLM-4-9B-0414-Q4_K_M.gguf", [], NONE),
    "qwen2.5-14b": ("Qwen2.5-14B-Instruct-Q4_K_M.gguf", Q8, NONE),
    "qwen2.5-7b": ("Qwen2.5-7B-Instruct-Q4_K_M.gguf", [], NONE),
    "qwen3-4b": ("Qwen3-4B-Q4_K_M.gguf", [], OFF),
    # добавлены, пока шли первые прогоны: их советуют другие подборки для 12 ГБ или спрашивают про русский язык
    "gemma-4-12b-qat": ("gemma-4-12b-it-qat-q4_0.gguf", [], OFF),
    "qwen3-14b": ("Qwen3-14B-Q4_K_M.gguf", Q8, OFF),
    "t-lite-2.1": ("T-lite-it-2.1-Q4_K_M.gguf", [], OFF),
    "gigachat3.1-10b": ("GigaChat3.1-10B-A1.8B-q4_K_M.gguf", [], NONE),
    "ministral-3-8b": ("Ministral-3-8B-Instruct-2512-Q4_K_M.gguf", [], NONE),
    "gpt-oss-20b": ("gpt-oss-20b-MXFP4.gguf", [], {"reasoning_effort": "low"}),
    "lfm2.5-24b": ("LFM2.5-24B-A2B-UD-Q3_K_XL.gguf", [], NONE),
}
# добавка от 29 декабря: две проверки к таблице. Авторы девяти моделей на своих страницах советуют другие настройки выбора слова, чем взял сервер;
# руководства при 32 ГБ оперативной памяти советуют Qwen4 в четырёх битах, а не в двух. Эти прогоны лежат отдельно (extra/), «all» их не трогает
QWEN = ["--temp", "0.7", "--top-p", "0.8", "--top-k", "20", "--min-p", "0"]           # совет Qwen для ответов без размышлений
ADVICE = {                                                            # min_p на страницах авторов нет или он 0, у llama-server без флага 0.05
    "qwen4-35b-a3b": [*QWEN, "--presence-penalty", "1.5"], "qwen3.8-27b": [*QWEN, "--presence-penalty", "1.5"], "qwen3.5-9b": [*QWEN, "--presence-penalty", "1.5"],
    "qwen3-14b": QWEN, "qwen3-4b": QWEN, "qwen3-vl-8b": ["--temp", "1.0", "--top-p", "1.0", "--top-k", "40", "--min-p", "0", "--presence-penalty", "2.0"],
    "ornith-1.5-9b": ["--temp", "1.0", "--top-p", "0.95", "--top-k", "20", "--min-p", "0", "--presence-penalty", "1.5"],
    "t-lite-2.1": ["--temp", "0.7", "--top-p", "0.8", "--top-k", "20", "--min-p", "0", "--presence-penalty", "1.0"],
    "ministral-3-8b": ["--temp", "0.05", "--min-p", "0"],               # «temperature below 0.1»
}
EXTRA = {f"{k}-advised": (MODELS[k][0], [*MODELS[k][1], *flags], MODELS[k][2]) for k, flags in ADVICE.items()}
EXTRA["qwen4-35b-a3b-4bit"] = ("Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf", [], OFF)
EXTRA["qwen4-35b-a3b-4bit-advised"] = (EXTRA["qwen4-35b-a3b-4bit"][0], ADVICE["qwen4-35b-a3b"], OFF)
# добавка от 29 декабря: чужие слова в русском у Qwen4 известны с её выхода, для них выложены заплатки (LoRA). Те же задания с заплатками и просто с более холодным
# выбором слова, без штрафа за повтор. Записи этих прогонов в папке 2026-12-29-qwen4-russian-fixes
LORA = stand.STAND / "models/lora"
RU, ML, LL, HD = (str(LORA / n) for n in ("qwen4-35b-a3b-ru-fix.gguf", "qwen4-35b-a3b-multilingual-fix.gguf", "Qwen4-35B-A3B-langleak-fix-LoRA-v1.0-F16.gguf", "qwen4-35b-a3b-langleak-head-1.0-F16.gguf"))
EXTRA.update({f"qwen4-35b-a3b-4bit-{k}": (EXTRA["qwen4-35b-a3b-4bit"][0], v, OFF) for k, v in (("rufix", ["--lora", RU]), ("mlfix", ["--lora", ML]), ("duo", ["--lora", f"{LL},{ML}"]), ("head", ["--lora", f"{LL},{HD}"]), ("cool", QWEN))})
EXTRA.update({f"qwen4-35b-a3b-{k}": (MODELS["qwen4-35b-a3b"][0], ["--lora", v], OFF) for k, v in (("rufix", RU), ("head", f"{LL},{HD}"))})
COLD = ("gemma-4-12b", "gigachat3.1-10b", "gemma-4-26b-a4b", "muse", "t-lite-2.1", "qwen3.5-9b", "ornith-1.5-9b", "qwen4-35b-a3b-4bit", "qwen4-35b-a3b-4bit-head")
EXTRA.update({f"{k}-cold": (x[0], [*x[1], "--temp", "0.1"], x[2]) for k in COLD for x in [{**MODELS, **EXTRA}[k]]})   # помогает ли низкая температура: всё прежнее, только она 0.1
# добавка от 30 декабря: пять моделей, которые доучивали под русский, их советуют для русского языка русские подборки.
# Обычные настройки и температура 0.1, всё в extra/; прогноз записан до прогонов
RUSSIAN = {
    "yandexgpt-5-lite-8b": ("YandexGPT-5-Lite-8B-instruct-Q4_K_M.gguf", [], NONE),
    "qvikhr-3-8b": ("QVikhr-3-8B-Instruction-Q4_K_M.gguf", [], OFF),
    "vikhr-nemo-12b": ("Vikhr-Nemo-12B-Instruct-R-21-09-24-Q4_K_M.gguf", Q8, NONE),
    "saiga-gemma3-12b": ("saiga_gemma3_12b.Q4_K_M.gguf", [], NONE),
    "vistral-24b": ("Vistral-24B-Instruct-IQ3_XXS.gguf", Q8, NONE),
}
EXTRA.update(RUSSIAN)
EXTRA.update({f"{k}-cold": (f, [*flags, "--temp", "0.1"], how) for k, (f, flags, how) in RUSSIAN.items()})
PLAIN = tuple(k for k in EXTRA if "-4bit" in k)                         # вся на карту не войдёт: раскладку между картой и памятью выбирает сам llama.cpp
stand.MODELS.update({k: v[0] for k, v in {**MODELS, **EXTRA}.items()})
EXPERTS = [["-ncmoe", str(n)] for n in range(1, 13)]                                 # эксперты первых n слоёв остаются в оперативной памяти
MORE = {"qwen4-35b-a3b": EXPERTS, "gpt-oss-20b": EXPERTS, "lfm2.5-24b": EXPERTS, "inkling-2-mini": EXPERTS, "gemma-4-26b-a4b": EXPERTS, "qwen3-14b": [["-c", "24576"], ["-c", "20480"]],
        "qwen3.8-27b": [["-c", "24576"], ["-c", "20480"]], "qwen2.5-14b": [["-c", "24576"], ["-c", "20480"]], "vistral-24b": [["-c", "24576"], ["-c", "20480"]]}      # окно поменьше: самый длинный договор всё равно входит
MORE.update({k: MORE[m] for k in EXTRA for m in [k.removesuffix("-advised").removesuffix("-cold")] if m in MORE})
MORE.update({f"qwen4-35b-a3b-{k}": EXPERTS for k in ("rufix", "head")})
# сколько первых ступеней пропустить, потому что на карте 12 ГБ они уже не поместились (записи в raw/server/*.failed.json). Без пропуска сервер
# Qwen4 с -ncmoe 3 каждый раз загружался и падал на первом же счёте
SKIP = {"gpt-oss-20b": 1, **dict.fromkeys(("qwen4-35b-a3b", "qwen4-35b-a3b-advised", "qwen4-35b-a3b-rufix", "qwen4-35b-a3b-head"), 4)}
SKIP["qwen4-35b-a3b-head", "tasks"] = 5                                              # тексты и договоры прошли с -ncmoe 4, а посреди заданий сервер упал: «CUDA error: out of memory»
THINK = {"muse": {"reasoning_effort": "high"}, "gpt-oss-20b": {"reasoning_effort": "high"}, "inkling-2-mini": {"reasoning_effort": 0.9}}       # у остальных enable_thinking: true
THINK["muse-cold"] = THINK["muse"]                                    # размышления при температуре 0.1 (добавка от 29 декабря): пять моделей, папка extra/think
T = stand.STAND / "terms"
HEAD = "Ниже правила сервиса, разбитые на пронумерованные куски. Отвечай только по ним.\n\n"
ASK = "\n\nНазови три номера кусков, в которых есть ответ, начиная с самого подходящего. Ответь одной строкой: три числа через запятую, без пояснений."


ALWAYS = ("lfm2.5-24b",)                                              # выключателя нет: шаблон в файле модели сам открывает размышления


def thinks(model, how):                                                # у Inkling и нулевой уровень не выключает размышления: ей нужен тот же запас на ответ
    return model in ALWAYS or "reasoning_effort" in how or how.get("enable_thinking")


def keep(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_suffix(".part")
    part.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    part.rename(path)


def call(body):
    t0 = time.time()
    try:
        r = stand.post("/v1/chat/completions", body, 1800)
        return r, round(time.time() - t0, 2), None
    except Exception as e:
        text = e.read().decode("utf-8", errors="replace")[:500] if hasattr(e, "read") else repr(e)[:500]
        return None, round(time.time() - t0, 2), text


def terms(model, how, sampling):
    D, Q = (json.loads((T / n).read_text(encoding="utf-8")) for n in ("punkty.json", "voprosy.json"))
    rows = []
    for d in D:
        clean = [" ".join(p["f"]) for p in d["punkty"]]
        rules = HEAD + "\n".join(f"[{i + 1}] {(p.get('nad', '') + ' ' + c).strip()}" for i, (p, c) in enumerate(zip(d["punkty"], clean)))
        for q, rx in Q[d["imya"]].items():
            right = [i + 1 for i, t in enumerate(clean) if re.search(rx, t)]
            r, sec, err = call({"messages": [{"role": "system", "content": rules}, {"role": "user", "content": q + ASK}], "temperature": 0,
                                "max_tokens": 8000 if thinks(model, how) else 200, "chat_template_kwargs": how})
            row = {"service": d["imya"], "question": q, "passages": len(clean), "right": right, "seconds": sec}
            if err:
                row.update(error=err, answer="", named=[], first=False, in_three=False)
            else:
                m, u = r["choices"][0]["message"], r["usage"]
                words = (m.get("content") or "").strip()
                named = [int(x) for x in re.findall(r"\d+", words)][:3]
                row.update(answer=words[:300], named=named, first=bool(named) and named[0] in right, in_three=any(x in right for x in named), thought=bool(m.get("reasoning_content")),
                           prompt_tokens=u["prompt_tokens"], completion_tokens=u["completion_tokens"], finish=r["choices"][0]["finish_reason"], timings=r.get("timings"))
            rows.append(row)
    good = [r for r in rows if "error" not in r]
    sec = sorted(r["seconds"] for r in rows)
    return rows, f"первым {sum(r['first'] for r in rows)}, в трёх {sum(r['in_three'] for r in rows)} из {len(rows)}, ошибок {len(rows) - len(good)}; середина {sec[len(sec) // 2]} с, самый долгий {sec[-1]} с"


def tasks(model, how, sampling):
    spec = json.loads((stand.HERE / "tasks.json").read_text(encoding="utf-8"))
    rows = []
    for seed in (1, 2, 3):
        for t in spec["tasks"]:
            body = {"messages": [{"role": "system", "content": spec["system"]}, {"role": "user", "content": t["prompt"]}], "seed": seed,
                    "max_tokens": 16000 if thinks(model, how) else 2000, "chat_template_kwargs": how}
            if t["kind"] == "tool":
                body["tools"] = spec["tools"]
            r, sec, err = call(body)
            rows.append({"model": model, "task": t["id"], "seed": seed, "temperature": sampling["temperature"], "wall_s": sec, **({"error": err} if err else {"response": r})})
    return rows, f"ответов {sum('response' in r for r in rows)} из {len(rows)}, всего {sum(r['wall_s'] for r in rows):.0f} с"


def texts(model, how, sampling, seeds=(1,)):
    spec = json.loads((stand.HERE / "texts.json").read_text(encoding="utf-8"))
    rows = []
    for seed in seeds:
        for t in spec["texts"]:
            r, sec, err = call({"messages": [{"role": "system", "content": spec["system"]}, {"role": "user", "content": t["prompt"]}], "seed": seed,
                                "max_tokens": 16000 if thinks(model, how) else 3000, "chat_template_kwargs": how})
            rows.append({"model": model, "task": t["id"], "seed": seed, "temperature": sampling["temperature"], "wall_s": sec, **({"error": err} if err else {"response": r})})
    return rows, f"текстов {sum('response' in r for r in rows)} из {len(rows)}, всего {sum(r['wall_s'] for r in rows):.0f} с"


def texts2(model, how, sampling):
    return texts(model, how, sampling, (2, 3))


def caps(model, how, sampling):
    spec = json.loads((stand.HERE / "caps.json").read_text(encoding="utf-8"))
    rows = []
    for kind, ask in spec["ask"].items():
        for x in spec["copy" if kind.startswith("copy") else "topics"]:
            r, sec, err = call({"messages": [{"role": "system", "content": spec["system"]}, {"role": "user", "content": ask.replace("{x}", x)}], "temperature": 0,
                                "max_tokens": 4000 if thinks(model, how) else 200, "chat_template_kwargs": how})
            c = (r or {"choices": [{"message": {}}]})["choices"][0]
            rows.append({"kind": kind, "given": x, "answer": (c["message"].get("content") or "").strip(), "finish": c.get("finish_reason"), "tokens": (r or {}).get("usage", {}).get("completion_tokens"), "seconds": sec, **({"error": err} if err else {})})
    # сколько токенов стоят те же слова обычными и заглавными буквами
    size = {k: [len(stand.post("/tokenize", {"content": " " + (x.upper() if k == "caps" else x)}, 60)["tokens"]) for x in spec["copy"]] for k in ("same", "caps")}
    rows.append({"kind": "tokens", **size})
    same = {k: sum(r["answer"].rstrip(".") == (r["given"].upper() if k == "copy_caps" else r["given"]) for r in rows if r.get("kind") == k) for k in ("copy_caps", "copy_same")}
    return rows, f"без ошибки переписано заглавными {same['copy_caps']} из 100, без изменений {same['copy_same']} из 100; токенов на те же слова {sum(size['same'])} и {sum(size['caps'])}"


def think(model, how, sampling):
    return tasks(model, how, sampling)


def run(model, stage):
    file, flags, how = {**MODELS, **EXTRA}[model]
    if stage == "think":
        how = THINK.get(model) or ({"enable_thinking": True} if how == OFF and model != "t-lite-2.1" else None)
        if how is None:
            return
    out = stand.RAW / stage / f"{model}.jsonl"
    if out.exists():
        print("есть", out.name, stage, flush=True)
        return
    if not (stand.STAND / "models" / file).exists():
        print("нет файла", file, flush=True)
        return
    for n, more in enumerate(([[]] + MORE.get(model, []))[SKIP.get((model, stage), SKIP.get(model, 0)):]):
        rest = stand.cool()
        line = [*([] if model in PLAIN else ["-ngl", "99", "-fit", "off"]), "-c", "32768", *flags]
        if more[:1] == ["-c"]:
            line[line.index("-c") + 1] = more[1]
        else:
            line += more
        s = stand.Server(stand.STAND / "out" / f"russian12-{model}-{stage}", model, line)
        note = {"model": model, "file": file, "command": " ".join(["llama-server", "-m", file, *line]).replace(f"{LORA}/", ""), "template": how, "started": time.strftime("%Y-%m-%d %H:%M:%S"), "cooled": rest, "ready": s.ready()}
        if note["ready"]["ok"]:
            break
        s.stop()
        print(f"{time.strftime('%H:%M')} {model} {stage}: не поместился, {note['command'].split(file)[1].strip()}", flush=True)
        stand.save(stand.RAW / "server" / f"{model}.{stage}.{n}.failed.json", note)
    else:
        return
    try:
        props = stand.get("/props")
        note.update(window=props.get("default_generation_settings", {}).get("n_ctx"), sampling={k: round(v, 3) for k, v in (props.get("default_generation_settings", {}).get("params") or {}).items() if k in ("temperature", "top_k", "top_p", "min_p", "repeat_penalty", "presence_penalty")}, log=s.facts())
        if "--lora" in flags:                                           # какие заплатки сервер действительно держит и с какой силой
            note["lora"] = [{**x, "path": Path(x.get("path", "")).name} for x in stand.get("/lora-adapters")]
        rows, said = {"terms": terms, "tasks": tasks, "texts": texts, "texts2": texts2, "caps": caps, "think": think}[stage](model, how, note["sampling"])
        note["card"] = s.gpu()
    finally:
        s.stop()
    keep(out, rows)
    stand.save(stand.RAW / "server" / f"{model}.{stage}.json", note)
    print(f"{time.strftime('%H:%M')} {model} {stage}: {said}; пик на карте {note['card'].get('память_пик_МиБ')} МиБ", flush=True)


if __name__ == "__main__":
    which = list(MODELS) if sys.argv[1:2] == ["all"] else sys.argv[1:2]
    for stage in sys.argv[2:3] or ["terms", "tasks", "texts"]:
        for m in which:
            try:
                run(m, stage)
            except Exception as e:
                print(f"{time.strftime('%H:%M')} {m} {stage}: сбой {e!r}"[:400], flush=True)
