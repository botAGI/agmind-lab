#!/usr/bin/env python3
"""84 простых вопроса к настоящим правилам восьми сервисов: находит ли модель нужный пункт, прочитав правила целиком.
    python3 terms_quiz.py <iq3|iq2|q4|qwen4> [уровень=low]
Вопросы и верные места: experiments/2026-12-28-chto-ty-podpisal/voprosy.json, куски: punkty.json (тексты сервисов, в открытые данные не кладём).
Температура 0. Пишет my-raw/terms/<файл>-<уровень>.jsonl: номера верных кусков, ответ, время."""
import json, os, re, signal, subprocess, sys, time
import stand

model, effort = sys.argv[1], (sys.argv[2:] or ["low"])[0]
T = stand.STAND / "terms"
D, Q = (json.loads((T / n).read_text(encoding="utf-8")) for n in ("punkty.json", "voprosy.json"))
out = stand.RAW / "terms" / f"{model}-{effort}.jsonl"
out.parent.mkdir(parents=True, exist_ok=True)
done = set()
if out.exists():
    with open(out, encoding="utf-8", newline="\n") as f:
        done = {(r["сервис"], r["вопрос"]) for r in map(json.loads, f) if "ответ" in r}
if all((d["imya"], q) in done for d in D for q in Q[d["imya"]]):
    raise SystemExit(f"есть {out.name}")
HEAD = "Ниже правила сервиса, разбитые на пронумерованные куски. Отвечай только по ним.\n\n"
ASK = "\n\nНазови три номера кусков, в которых есть ответ, начиная с самого подходящего. Ответь одной строкой: три числа через запятую, без пояснений."


def start_basalt():
    e = os.path.expanduser("~/basalt/engine/basalt-v0.7.2-linux-x64")
    stand.BASE = "http://127.0.0.1:8097"
    cmd = [e + "/bin/basalt", "serve", os.path.expanduser("~/basalt/models/Qwen4-35B-A3B-NVFP4.basalt"), "--kv", "int8", "--max-context", "32768", "--drafter", "mtp", "--port", "8097"]
    p = subprocess.Popen(cmd, cwd=e, env={**os.environ, "LD_LIBRARY_PATH": e + "/.venv/lib/python3.14/site-packages/nvidia/cu13/lib"},
                         stdout=open(stand.STAND / f"out/terms-qwen4-{effort}.log", "wb"), stderr=subprocess.STDOUT, start_new_session=True)
    for _ in range(300):
        try:
            if stand.get("/health", 5).get("loaded"):
                break
        except (OSError, ValueError):
            if p.poll() is not None:
                raise SystemExit(f"сервер Basalt вышел с кодом {p.returncode}, журнал: out/terms-qwen4-{effort}.log")
        time.sleep(1)
    return p


def stop_basalt(p):
    os.killpg(p.pid, signal.SIGINT)
    try:
        p.wait(60)
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)


if model == "qwen4":
    srv = start_basalt()
    stop = lambda: stop_basalt(srv)
else:
    srv = stand.Server(stand.STAND / "out" / f"terms-{model}", model, ["-np", "1", "-c", "32768"] + ([] if model == "q4" else ["-ngl", "99", "-fit", "off"]))
    stop = srv.stop
    r = srv.ready()
    print(r, flush=True)
    if not r["ok"]:
        stop()
        raise SystemExit("сервер не запустился")
try:
    with open(out, "a", encoding="utf-8") as f:
        for d in D:
            clean = [" ".join(p["f"]) for p in d["punkty"]]
            text = [(p.get("nad", "") + " " + c).strip() for p, c in zip(d["punkty"], clean)]
            sys_ = HEAD + "\n".join(f"[{i + 1}] {t}" for i, t in enumerate(text))
            for q, rx in Q[d["imya"]].items():
                if (d["imya"], q) in done:
                    continue
                gold = [i + 1 for i, t in enumerate(clean) if re.search(rx, t)]
                rec, t0 = {"сервис": d["imya"], "вопрос": q, "кусков": len(text), "верные": gold}, time.time()
                try:
                    r = stand.post("/v1/chat/completions", {"model": "m", "messages": [{"role": "system", "content": sys_}, {"role": "user", "content": q + ASK}],
                                                            "temperature": 0, "max_tokens": 8000, "chat_template_kwargs": {"reasoning_effort": effort}}, 1200)
                    m, u = r["choices"][0]["message"], r.get("usage") or {}
                    nums = [int(x) for x in re.findall(r"\d+", m["content"] or "")][:3]
                    rec.update(ответ=(m["content"] or "").strip()[:300], номера=nums, первым=bool(nums) and nums[0] in gold, в_трёх=any(x in gold for x in nums),
                               токенов=u.get("completion_tokens"), прочитано=u.get("prompt_tokens"), конец=r["choices"][0].get("finish_reason"))
                except Exception as e:
                    rec["error"] = repr(e)[:300]
                rec["сек"] = round(time.time() - t0, 2)
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                f.flush()
                print(f"   {model} {d['imya']}: {q} -> {rec.get('ответ', rec.get('error'))!r} верно {gold} {'+' if rec.get('первым') else '(в трёх)' if rec.get('в_трёх') else 'МИМО'} {rec['сек']} с", flush=True)
finally:
    stop()
with open(out, encoding="utf-8", newline="\n") as f:
    R = [r for r in map(json.loads, f) if "ответ" in r]
sec = sorted(r["сек"] for r in R)
print(f"ИТОГ {model}-{effort}: первым {sum(r['первым'] for r in R)}, в трёх {sum(r['в_трёх'] for r in R)} из {len(R)}; середина {sec[len(sec) // 2]} с, самый долгий {sec[-1]} с", flush=True)
