#!/usr/bin/env python3
"""NemoChonk Nano 95B теми же вопросами, что и сравнение моделей на 12 ГБ (папка 2026-12-29-russian-12gb-models): договоры, бытовые задания, связные тексты.
    python3 measure.py nemochonk terms|tasks|texts|texts2|think      уровень размышлений low, think = high; раскладку между картой и оперативной памятью выбирает сам llama.cpp
Пишет my-raw/<этап>/nemochonk.jsonl и my-raw/server/nemochonk.<этап>.json (другая папка: MUSE_RAW)."""
import json
import os
import re
import sys
import time

import stand

Q8 = ["-np", "1", "-ctk", "q8_0", "-ctv", "q8_0"]                       # окно 32 768 с f16 не помещается: сжатый кэш и один слот
OFF, NONE = {"enable_thinking": False}, {}
MODELS = {"nemochonk": ("NemoChonk-Nano-95B-A7B-Preview-UD-IQ2_XXS.gguf", [], {"reasoning_effort": "low"})}
stand.MODELS.update({k: v[0] for k, v in MODELS.items()})
MORE, THINK = {}, {"nemochonk": {"reasoning_effort": "high"}}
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
    file, flags, how = MODELS[model]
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
    for n, more in enumerate([[]] + MORE.get(model, [])):
        rest = stand.cool()
        line = [*json.loads((stand.RAW / "chosen.json").read_text(encoding="utf-8"))["flags"], *flags]        # команду выбрал choose.py
        if more[:1] == ["-c"]:
            line[line.index("-c") + 1] = more[1]
        else:
            line += more
        s = stand.Server(stand.STAND / "out" / f"nemo-{stage}", model, line)
        note = {"model": model, "file": file, "command": " ".join(["llama-server", "-m", file, *line]), "template": how, "started": time.strftime("%Y-%m-%d %H:%M:%S"), "cooled": rest, "ready": s.ready()}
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
