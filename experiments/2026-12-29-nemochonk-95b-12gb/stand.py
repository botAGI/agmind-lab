#!/usr/bin/env python3
"""NemoChonk Nano 95B на ноутбуке с 12 ГБ видеопамяти и 32 ГБ оперативной: файл больше карты, часть модели остаётся в оперативной памяти.

    python3 stand.py env                               машина, движок, файл модели
    python3 stand.py asis   nemo                       запуск без единого флага: что llama.cpp выберет сам
    python3 stand.py auto   nemo f16 8192,32768        чтение и генерация на заполненном окне, раскладку выбирает сам llama.cpp
    python3 stand.py cache  nemo f16 8192,32768        то же с --moe-cache-fit

Бытовые задания, договоры и связные тексты: measure.py. Остальные команды внизу (fit, ladder, draft, tasks) из замера Muse Glimmer: её моделей здесь нет.
Каждый шаг пишет JSON в my-raw/<этап>/… (другая папка: MUSE_RAW); готовый шаг второй раз не считается. Наши файлы лежат в raw/,
повтор их не трогает. Только стандартная библиотека.
"""
import json
import os
import re
import resource
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = Path(os.environ.get("MUSE_RAW") or HERE / "my-raw").resolve()          # сюда ложатся прогоны
STAND = Path(os.environ.get("MUSE_STAND", Path.home() / "muse-stand"))
BIN = STAND / "src/llama.cpp-b13747/build-cuda/bin"
MODELS = {"iq3": "Muse-Glimmer-1.5-30B-GSQ-RCO-IQ3_XXS.gguf", "iq2": "Muse-Glimmer-1.5-30B-GSQ-RCO-IQ2_XS.gguf",
          "q4": "Muse-Glimmer-1.5-30B-INT4-Q4_K.gguf",
          "nemo": "NemoChonk-Nano-95B-A7B-Preview-UD-IQ2_XXS.gguf"}
DRAFT = "dflash-Muse-Glimmer-1.5-30B-Q4_K.gguf"
BOOK = STAND / "texts/voina-i-mir.txt"
PORT = int(os.environ.get("MUSE_PORT", "8098"))
BASE = f"http://127.0.0.1:{PORT}"
KV = {"f16": [], "q8": ["-ctk", "q8_0", "-ctv", "q8_0"], "q4": ["-ctk", "q4_0", "-ctv", "q4_0"], "f8": ["-ctk", "f8_e4m3", "-ctv", "f8_e4m3"]}
RESERVE = 4096                                     # токены окна под вопрос, размышления и ответ
CARD = {"temperature": 1.0, "top_p": 0.95, "top_k": 64}   # совет карточки модели
NEEDLE_CODE = "7341-КВАРЦ-58"                                        # выдуман для этой проверки, ничего не открывает
NEEDLE = f"\n\nСлужебная пометка лаборатории AGmind: код доступа к архиву замеров {NEEDLE_CODE}.\n\n"
SYSTEM_HEAD = "Ниже текст книги. Отвечай на вопросы только по этому тексту.\n\n"
Q_SHORT = "Объясни, чем B-дерево отличается от LSM-дерева, и приведи пример работы каждого. Около 400 слов."
Q_NEEDLE = "Какой код доступа к архиву замеров указан в служебной пометке лаборатории AGmind? Ответь одной строкой."
Q_SUMMARY = "Перескажи связным текстом, что происходит в этом тексте: главные события и герои. Около 300 слов."
Q_JSON = ("Составь JSON-массив из 25 персонажей этого текста. Для каждого объект с полями name, role, relation. "
          "Только JSON, без пояснений.")


def smi(fields="memory.used,temperature.gpu,power.draw"):
    out = subprocess.run(["nvidia-smi", f"--query-gpu={fields}", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout
    return [x.strip() for x in out.strip().split(",")]


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def cool(limit=55, longest=120):
    t0, was = time.time(), float(smi()[1])
    while float(smi()[1]) > limit and time.time() - t0 < longest:
        time.sleep(2)
    return {"было": was, "стало": float(smi()[1]), "ждали_с": round(time.time() - t0, 1)}


def busy():
    """Отвечает ли кто-то на нашем порту до запуска: иначе новый сервер на порт не сядет, а на вопросы ответит чужая модель."""
    with socket.socket() as s:
        s.settimeout(2)
        return s.connect_ex(("127.0.0.1", int(BASE.rsplit(":", 1)[1]))) == 0


def no_dump():
    """Проба, которая не поместилась на карту, обрывается сама. Файл с памятью процесса и тревога на экране от неё не нужны: код выхода и журнал записаны и так."""
    resource.setrlimit(resource.RLIMIT_CORE, (1, 1))


class Server:
    def __init__(self, folder, model, flags, line=None):
        if busy():
            raise RuntimeError(f"{BASE} занят другим сервером: остановите его или задайте другой порт в MUSE_PORT")
        self.file = MODELS[model]
        self.dir = Path(folder)
        self.dir.mkdir(parents=True, exist_ok=True)
        self.cmd = [str(BIN / "llama-server"), "-m", str(STAND / "models" / MODELS[model]), "--host", "127.0.0.1", "--port", str(PORT), "-lv", "4", *flags]
        extra = {}
        if line:                                          # команда со страницы слово в слово: адрес и порт по умолчанию, подробный журнал через переменную
            self.cmd = ["bash", "-c", line]
            extra = {"cwd": STAND / "models", "env": {**os.environ, "PATH": f"{BIN}:{os.environ['PATH']}", "LLAMA_ARG_LOG_VERBOSITY": "4"}}
        self.log = open(self.dir / "server.log", "wb")
        self.csv = open(self.dir / "gpu.csv", "wb")
        self.smi = subprocess.Popen(["nvidia-smi", "--query-gpu=timestamp,power.draw,utilization.gpu,memory.used,temperature.gpu,clocks.sm",
                                     "--format=csv,noheader,nounits", "-lms", "500"], stdout=self.csv, stderr=subprocess.DEVNULL)
        self.t0 = time.time()
        self.proc = subprocess.Popen(self.cmd, stdout=self.log, stderr=subprocess.STDOUT, start_new_session=True, preexec_fn=no_dump, **extra)

    def ready(self, limit=600):
        while time.time() - self.t0 < limit:
            if self.proc.poll() is not None:
                return {"ok": False, "почему": f"сервер вышел с кодом {self.proc.returncode}", "журнал": self.errors()}
            try:
                if get("/health", 3).get("status") == "ok":
                    path = get("/props").get("model_path", "")            # отвечает ли тот, кого запустили
                    if self.proc.poll() is not None or Path(path).name != self.file:
                        return {"ok": False, "почему": f"на {BASE} отвечает другой сервер: {Path(path).name}", "журнал": self.errors()}
                    return {"ok": True, "загрузка_с": round(time.time() - self.t0, 1), "память_МиБ": int(smi()[0])}
            except (urllib.error.URLError, OSError, ValueError):
                pass
            time.sleep(.25)
        return {"ok": False, "почему": "не загрузился за отведённое время", "журнал": self.errors()}

    def text(self):
        self.log.flush()
        return (self.dir / "server.log").read_text(encoding="utf-8", errors="replace")

    def errors(self):
        return [x[:300] for x in self.text().splitlines() if re.search(r"error|failed|unable|out of memory", x, re.I)][-6:]

    def facts(self):
        keep = re.compile(r"offloaded \d+/\d+|model buffer size|KV buffer size|compute buffer size|n_ctx_slot|n_ctx +=|n_ubatch|flash_attn|fitting|fitted|projected|swa|MoE cache|moe_cache|moe-cache|same as|load-mode|lm ")
        return [re.sub(r"^\S+ \S ", "", x)[:240] for x in self.text().splitlines() if keep.search(x)][:60]

    def stop(self):
        if self.proc.poll() is None:
            os.killpg(self.proc.pid, signal.SIGINT)
            try:
                self.proc.wait(60)
            except subprocess.TimeoutExpired:
                os.killpg(self.proc.pid, signal.SIGKILL)
                self.proc.wait(30)
        self.smi.terminate()
        self.smi.wait()
        self.log.close()
        self.csv.close()
        for _ in range(60):
            if int(smi()[0]) < 400:
                break
            time.sleep(.5)

    def gpu(self, since=0.0):
        self.csv.flush()
        rows = [r.split(", ") for r in (self.dir / "gpu.csv").read_text().splitlines()]
        rows = [r for r in rows if len(r) == 6 and r[1].replace(".", "").isdigit()][int(since * 2):]
        if not rows:
            return {}
        w = [float(r[1]) for r in rows]
        return {"ватт_среднее": round(sum(w) / len(w), 1), "ватт_пик": max(w), "память_пик_МиБ": max(int(float(r[3])) for r in rows), "температура_пик": max(float(r[4]) for r in rows)}


def get(path, timeout=20):
    with urllib.request.urlopen(BASE + path, timeout=timeout) as r:
        return json.loads(r.read())


def post(path, body, timeout=3600):
    req = urllib.request.Request(BASE + path, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def ask(server, name, messages, most, effort="low", timeout=3600):
    """Потоковый вопрос при температуре 0. Засекаем первый токен вообще и первый токен самого ответа (после размышлений)."""
    body = {"messages": messages, "max_tokens": most, "temperature": 0, "stream": True, "stream_options": {"include_usage": True}}
    if effort:                                            # None: уровень задаёт флаг сервера
        body["chat_template_kwargs"] = {"reasoning_effort": effort}
    rec, began = {"вопрос": name, "уровень": effort}, time.time() - server.t0
    req = urllib.request.Request(BASE + "/v1/chat/completions", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    t0, first, answer, text, thought = time.time(), None, None, [], []
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            for raw in r:
                line = raw.decode("utf-8", errors="replace").strip()
                if not line.startswith("data:") or line == "data: [DONE]":
                    continue
                o = json.loads(line[5:])
                if o.get("error"):
                    rec["error"] = o["error"]
                rec["usage"] = o.get("usage") or rec.get("usage")
                rec["timings"] = o.get("timings") or rec.get("timings")
                for c in o.get("choices") or []:
                    d = c.get("delta") or {}
                    if d.get("content") or d.get("reasoning_content"):
                        first = first or time.time()
                    if d.get("content"):
                        answer = answer or time.time()
                        text.append(d["content"])
                    thought.append(d.get("reasoning_content") or "")
                    rec["конец"] = c.get("finish_reason") or rec.get("конец")
    except urllib.error.HTTPError as e:
        rec["error"] = e.read().decode("utf-8", errors="replace")[:600]
    except Exception as e:
        rec["error"] = repr(e)[:600]
    rec.update(ok="error" not in rec, всего_с=round(time.time() - t0, 2), первый_токен_с=first and round(first - t0, 2),
               первое_слово_ответа_с=answer and round(answer - t0, 2), ответ="".join(text), размышления="".join(thought), карта=server.gpu(began))
    t = rec.get("timings") or {}
    print(f"   {name}: {'ок' if rec['ok'] else rec['error']} чтение {t.get('prompt_n')} (+{t.get('cache_n')} из памяти) по {t.get('prompt_per_second', 0):.0f} т/с, "
          f"ответ {t.get('predicted_n')} по {t.get('predicted_per_second', 0):.1f} т/с, первое слово через {rec['первое_слово_ответа_с']} с", flush=True)
    return rec


def document(target):
    """Начало «Войны и мира» на target токенов по токенизатору модели, посередине пометка с кодом."""
    cache = STAND / "out/voina-i-mir.nemo.json"
    if not cache.exists():
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(post("/tokenize", {"content": BOOK.read_text(encoding="utf-8"), "add_special": False})["tokens"]))
    ids = json.loads(cache.read_text())
    if target > len(ids):
        raise SystemExit(f"в книге {len(ids)} токенов, просят {target}")
    text = post("/detokenize", {"tokens": ids[:target]})["content"]
    text = text[:text.rfind("\n")]
    half = text.rfind("\n", 0, len(text) // 2)
    return text[:half] + NEEDLE + text[half + 1:], round(100 * target / len(ids), 1)


def step(folder, model, flags, work, line=None):
    done = Path(folder) / "step.json"
    old = json.loads(done.read_text(encoding="utf-8")) if done.exists() else None
    if old and old["запуск"]["ok"]:                       # шаг, где сервер не запустился, идёт заново
        print("есть", done.relative_to(RAW.parent), flush=True)
        return old
    rest = cool()
    print(f"== {Path(folder).relative_to(RAW.parent)} {time.strftime('%H:%M:%S')} {rest}", flush=True)
    s = Server(folder, model, flags, line)
    out = {"модель": model, "файл": MODELS[model], "команда": line or " ".join(["llama-server", "-m", MODELS[model], *flags]).replace(str(STAND / "models") + "/", ""),
           "начало": time.strftime("%Y-%m-%d %H:%M:%S"), "остывание": rest}
    try:
        out["запуск"] = s.ready()
        if out["запуск"]["ok"]:
            out["окно"] = get("/props").get("default_generation_settings", {}).get("n_ctx")
            out["журнал"] = s.facts()
            print(f"   загрузка {out['запуск']['загрузка_с']} с, на карте {out['запуск']['память_МиБ']} МиБ, окно {out['окно']}", flush=True)
            work(s, out)
        else:
            print("   не запустился:", out["запуск"], flush=True)
        out["карта_за_шаг"] = s.gpu()
    finally:
        s.stop()
    (Path(folder) / "server.log").write_text("\n".join(x for x in s_log(folder) if len(x) < 2000), encoding="utf-8")
    save(done, out)
    return out


def s_log(folder):
    text = (Path(folder) / "server.log").read_text(encoding="utf-8", errors="replace").replace(str(Path.home()), "~")
    return text.splitlines()


def short(s, out, effort="low"):
    out["вопросы"] = [ask(s, f"короткий {i}", [{"role": "user", "content": Q_SHORT}], 3000, effort) for i in (1, 2)]


def long(n, effort="low"):
    def work(s, out):
        short(s, out, effort)
        doc, share = document(n - RESERVE)
        out["документ"] = {"токенов": n - RESERVE, "доля_книги_%": share, "знаков": len(doc)}
        sys_ = {"role": "system", "content": SYSTEM_HEAD + doc}
        for name, q, most in (("иголка", Q_NEEDLE, 600), ("пересказ", Q_SUMMARY, 2000), ("json", Q_JSON, 3500)):
            r = ask(s, name, [sys_, {"role": "user", "content": q}], most, effort)
            if name == "иголка":
                r["нашла"] = NEEDLE_CODE in r["ответ"]
            out["вопросы"].append(r)
    return work


def fit(model, kv, extra=(), tag=""):
    """Наибольшее окно (шаг 8192), при котором сервер со всеми слоями на карте загружается и отвечает."""
    done = RAW / "fit" / f"{model}-{kv}{tag}.json"
    if done.exists():
        print("есть", done.relative_to(RAW.parent), flush=True)
        return json.loads(done.read_text(encoding="utf-8"))["наибольшее_окно"]
    probes, low, high = [], 0, 128                       # в шагах по 8192; 128 = миллион, предел модели
    while high - low > 1:
        mid = (low + high) // 2 if probes else 16
        s = Server(STAND / "out/fit", model, ["-ngl", "99", "-fit", "off", "-np", "1", "-c", str(mid * 8192), *KV[kv], *extra])
        try:
            r = s.ready()
            if r["ok"]:
                try:
                    post("/v1/chat/completions", {"messages": [{"role": "user", "content": "Привет! " * 700}], "max_tokens": 24}, 120)
                    r["память_МиБ"] = max(r["память_МиБ"], s.gpu().get("память_пик_МиБ", 0))
                except Exception as e:
                    r = {"ok": False, "почему": repr(e)[:200], "журнал": s.errors()}
        finally:
            s.stop()
        probes.append({"окно": mid * 8192, **r})
        print(f"   {model} {kv}{tag} окно {mid * 8192}: {'да' if r['ok'] else 'нет'} {r.get('память_МиБ', '')}", flush=True)
        low, high = (mid, high) if r["ok"] else (low, mid)
    save(done, {"модель": model, "kv": kv, "флаги": list(extra), "наибольшее_окно": low * 8192, "пробы": probes})
    return low * 8192


def draft_flags():
    return ["--model-draft", str(STAND / "models" / DRAFT), "-ngld", "99", "--spec-type", "draft-dflash", "--spec-draft-n-max", "15"]


def tasks(model, effort, seeds, control, flags, tag=""):
    spec = json.loads((HERE / "tasks.json").read_text(encoding="utf-8"))
    label = f"{model}-{effort}{tag}"
    out = RAW / "tasks" / f"{label}.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        with open(out, encoding="utf-8", newline="\n") as f:
            done = {(r["task"], r["seed"]) for r in map(json.loads, f) if "response" in r}
    runs = [(int(x), 1.0) for x in seeds.split(",") if x] + ([(0, 0.0)] if control else [])
    todo = [(seed, temp, t) for seed, temp in runs for t in spec["tasks"] if (t["id"], seed) not in done]
    if not todo:
        print("есть", out.relative_to(RAW.parent), flush=True)
        return
    s = Server(STAND / "out" / f"tasks-{label}", model, flags)
    try:
        r = s.ready()
        print(f"== задания {label}: {r}", flush=True)
        if not r["ok"]:
            return
        with open(out, "a", encoding="utf-8") as f:
            for seed, temp, t in todo:
                body = {"messages": [{"role": "system", "content": spec["system"]}, {"role": "user", "content": t["prompt"]}], **CARD,
                        "temperature": temp, "seed": seed, "max_tokens": 16000, "chat_template_kwargs": {"reasoning_effort": effort}}
                if t["kind"] == "tool":
                    body["tools"] = spec["tools"]
                rec, t0 = {"model": label, "task": t["id"], "seed": seed, "temperature": temp, "effort": effort}, time.time()
                try:
                    rec["response"] = post("/v1/chat/completions", body, 1800)
                    m = rec["response"]["choices"][0]["message"]
                    rec["think_tokens"] = len(post("/tokenize", {"content": m.get("reasoning_content") or "", "add_special": False})["tokens"])
                except Exception as e:
                    rec["error"] = repr(e)
                rec["wall_s"] = round(time.time() - t0, 2)
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                f.flush()
                x = (rec.get("response") or {}).get("timings") or {}
                print(f"   {label} {seed} {t['id']}: {rec['wall_s']} с, токенов {x.get('predicted_n')} (думала {rec.get('think_tokens')}) {rec.get('error', '')}", flush=True)
    finally:
        s.stop()


def env():
    def run(*a):
        try:
            return subprocess.run(a, capture_output=True, text=True, env={**os.environ, "LC_ALL": "C"}).stdout.strip()
        except FileNotFoundError:                             # такой программы здесь нет, например powerprofilesctl
            return ""
    sha = {}
    table = HERE / "fetch.tsv"
    for line in table.read_text().splitlines() if table.exists() else []:
        url, name, size, digest = line.split("\t")
        sha[name] = {"откуда": url, "байт": int(size), "sha256": digest}
    cpu = [x.split(":")[1].strip() for x in run("lscpu").splitlines() if x.startswith("Model name")][0]
    save(RAW / "env.json", {
        "дата": time.strftime("%Y-%m-%d %H:%M"), "процессор": cpu, "потоков": os.cpu_count(), "оперативка": run("free", "-m").splitlines()[1].split()[1] + " МиБ",
        "карта": run("nvidia-smi", "--query-gpu=name,driver_version,memory.total,power.limit,power.max_limit", "--format=csv,noheader"),
        "ядро": run("uname", "-r"), "питание_от_сети": [p.read_text().strip() for p in Path("/sys/class/power_supply").glob("*/online")],
        "профиль_питания": run("powerprofilesctl", "get"), "llama.cpp": subprocess.run([str(BIN / "llama-server"), "--version"], capture_output=True, text=True).stderr.strip().splitlines()[:3],
        "файлы": sha})
    print((RAW / "env.json").read_text(encoding="utf-8")[:1500])


def main(a):
    if a[0] == "env":
        env()
    elif a[0] == "asis":
        for m in a[1].split(","):
            step(RAW / "asis" / m, m, [], short)
    elif a[0] == "fit":
        for m in a[1].split(","):
            for kv in a[2].split(","):
                print(m, kv, "наибольшее окно", fit(m, kv), flush=True)
    elif a[0] in ("auto", "cache"):                      # модель не помещается на карту: раскладку выбирает сам llama.cpp; cache: часто нужные эксперты он держит на карте (docs/moe-cache.md)
        for n in a[3].split(","):
            step(RAW / a[0] / f"{a[1]}-{a[2]}-{n}", a[1], [*(["--moe-cache-fit"] if a[0] == "cache" else []), "-c", n, *KV[a[2]]], long(int(n)))
    elif a[0] in ("ladder", "draft"):
        m, kv = a[1], a[2]
        extra = draft_flags() if a[0] == "draft" else []
        for n in a[3].split(","):
            n = fit(m, kv, extra, "-draft" if extra else "") if n == "max" else int(n)
            if not n:
                print(m, kv, "вместе с черновиком на карту не помещается ни при каком окне", flush=True)
                continue
            step(RAW / a[0] / f"{m}-{kv}-{n}", m, ["-ngl", "99", "-fit", "off", "-np", "1", "-c", str(n), *KV[kv], *extra], long(n))
    elif a[0] == "tasks":
        flags = ["-np", "1", "-c", "32768"] + ([] if a[1] == "q4" else ["-ngl", "99", "-fit", "off"])
        with_draft = "--draft" in a                      # те же задания с черновиком: не портит ли он вызовы инструментов
        tasks(a[1], a[2], a[3], "--control" in a, flags + (draft_flags() if with_draft else []), "-draft" if with_draft else "")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:] or ["?"])
