#!/usr/bin/env python3
"""Лестница контекста для Basalt: на каждой ступени свой запуск сервера и один и тот же набор запросов.

    python3 ladder.py --engine-dir DIR --model FILE.basalt --haystack BOOK.txt --out DIR \
        --configs off,dflash2 --contexts 8192,16384,32768 [--cuda-lib DIR] [-- ещё флаги движка]

Окна идут по возрастанию, на каждом окне конфигурации подряд (off, потом dflash2), перед каждой ступенью карта
остывает до --cool-c градусов (не дольше --cool-max секунд).

На ступени N:
  1. `basalt serve MODEL --kv int8 --max-context N` плюс флаги драфтера, ждём загрузку.
  2. short1, short2: короткий вопрос без документа, дважды (первый запрос после загрузки холодный).
  3. needle: документ (книга, обрезанная до N - RESERVE токенов, в системном сообщении) с пометкой-«иголкой»
     посередине и вопрос про неё. Это чтение всего окна: скорость чтения и время до первого токена.
  4. summary, json: ещё два вопроса к тому же документу. Документ уже прочитан, меряем генерацию на глубине.
Все запросы без размышлений и с температурой 0, чтобы ответы с драфтером и без можно было сравнить посимвольно.

В папке ступени: step.json (всё измеренное), server.log, engine.log (кусок за ступень), gpu.csv (nvidia-smi, 2 раза в секунду).
Только стандартная библиотека.
"""
import argparse
import json
import os
import signal
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

CONFIGS = {
    "off": ["--spec", "0"],
    "dflash2": ["--drafter", "dflash2"],
    "dmtp": ["--drafter", "dmtp"],
    "mtp": ["--drafter", "mtp"],
}
RESERVE = 1536          # токены окна, оставленные под вопрос, шаблон и ответ
NEEDLE_CODE = "7341-КВАРЦ-58"
NEEDLE = f"\n\nСлужебная пометка лаборатории AGmind: код доступа к архиву замеров {NEEDLE_CODE}.\n\n"
SYSTEM_HEAD = "Ниже текст книги. Отвечай на вопросы только по этому тексту.\n\n"
Q_SHORT = "Объясни, чем B-дерево отличается от LSM-дерева, и приведи пример работы каждого. Около 400 слов."
Q_NEEDLE = "Какой код доступа к архиву замеров указан в служебной пометке лаборатории AGmind? Ответь одной строкой."
Q_SUMMARY = "Перескажи связным текстом, что происходит в этом тексте: главные события и герои. Около 300 слов."
Q_JSON = ("Составь JSON-массив из 25 персонажей этого текста. Для каждого объект с полями name, role, relation. "
          "Только JSON, без пояснений.")


def now() -> float:
    return time.time()


class Server:
    def __init__(self, args, config: str, ctx: int, step_dir: Path):
        self.args, self.config, self.ctx, self.dir = args, config, ctx, step_dir
        self.base = f"http://127.0.0.1:{args.port}"
        self.proc = None
        self.sampler = None

    def cmd(self) -> list:
        return [str(Path(self.args.engine_dir) / "bin" / "basalt"), "serve", self.args.model,
                "--kv", self.args.kv, "--max-context", str(self.ctx), "--port", str(self.args.port),
                *CONFIGS[self.config], *self.args.extra]

    def start(self) -> None:
        env = dict(os.environ)
        if self.args.cuda_lib:
            env["LD_LIBRARY_PATH"] = self.args.cuda_lib + os.pathsep + env.get("LD_LIBRARY_PATH", "")
        self.log = open(self.dir / "server.log", "wb")
        self.proc = subprocess.Popen(self.cmd(), cwd=self.args.engine_dir, env=env, stdout=self.log,
                                     stderr=subprocess.STDOUT, start_new_session=True)
        self.sampler = subprocess.Popen(
            ["nvidia-smi", "--query-gpu=timestamp,power.draw,utilization.gpu,memory.used,temperature.gpu,"
             "clocks.sm,clocks.mem,clocks_event_reasons.active", "--format=csv,nounits", "-lms", "500"],
            stdout=open(self.dir / "gpu.csv", "wb"), stderr=subprocess.DEVNULL)

    def get(self, path: str, timeout: float = 20):
        with urllib.request.urlopen(self.base + path, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))

    def post(self, path: str, body: dict, timeout: float = 600):
        req = urllib.request.Request(self.base + path, data=json.dumps(body).encode("utf-8"),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))

    def wait_loaded(self, limit: float) -> dict:
        t0, last = now(), None
        while now() - t0 < limit:
            if self.proc.poll() is not None:
                return {"ok": False, "why": f"сервер завершился с кодом {self.proc.returncode}", "seconds": round(now() - t0, 1)}
            try:
                h = self.get("/health", timeout=5)
                last = h
                if h.get("loaded"):
                    return {"ok": True, "seconds": round(now() - t0, 1), "health": h}
            except (urllib.error.URLError, OSError, ValueError):
                pass
            time.sleep(1)
        return {"ok": False, "why": "загрузка не уложилась в отведённое время", "seconds": round(now() - t0, 1), "health": last}

    def log_size(self) -> int:
        self.log.flush()
        return (self.dir / "server.log").stat().st_size

    def log_since(self, offset: int) -> str:
        with open(self.dir / "server.log", "rb") as f:
            f.seek(offset)
            return f.read().decode("utf-8", errors="replace")

    def stop(self) -> None:
        for p in (self.sampler,):
            if p and p.poll() is None:
                p.terminate()
        if self.proc and self.proc.poll() is None:
            try:
                os.killpg(self.proc.pid, signal.SIGINT)
                self.proc.wait(timeout=60)
            except (subprocess.TimeoutExpired, ProcessLookupError):
                try:
                    os.killpg(self.proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                self.proc.wait(timeout=30)
        self.log.close()


def engine_pids(group_pid: int) -> list:
    # Сервер запускается в новой сессии, а движок (bin/basalt --serve) уходит в свою группу процессов внутри неё,
    # поэтому ищем по сессии (-s), а не по группе. Первый прогон лестницы 10 декабря шёл с -g и движка не видел:
    # его память в том прогоне записал rss_sampler.sh (ladder/engine_rss.csv).
    out = subprocess.run(["pgrep", "-s", str(group_pid), "-a"], capture_output=True, text=True).stdout
    return [(int(ln.split()[0]), ln.split(None, 1)[1][:80]) for ln in out.splitlines() if ln.strip()]


def gpu_temp() -> float:
    q = subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader,nounits"],
                       capture_output=True, text=True).stdout.strip()
    try:
        return float(q)
    except ValueError:
        return -1.0


def cool_down(limit_c: float, max_wait: float) -> dict:
    """Перед ступенью ждём, пока карта остынет до limit_c, но не дольше max_wait секунд."""
    t0, start = now(), gpu_temp()
    while gpu_temp() > limit_c and now() - t0 < max_wait:
        time.sleep(2)
    return {"temp_before_c": start, "temp_after_c": gpu_temp(), "waited_s": round(now() - t0, 1)}


def memory_snapshot(group_pid: int) -> dict:
    snap = {"at": round(now(), 1), "loadavg": [round(x, 2) for x in os.getloadavg()]}
    q = subprocess.run(["nvidia-smi", "--query-gpu=memory.used,memory.total,power.draw,temperature.gpu",
                        "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.strip()
    try:
        used, total, power, temp = [x.strip() for x in q.split(",")]
        snap["gpu"] = {"vram_used_mib": int(used), "vram_total_mib": int(total), "power_w": float(power), "temp_c": float(temp)}
    except ValueError:
        snap["gpu_raw"] = q
    mem = {}
    for ln in Path("/proc/meminfo").read_text().splitlines():
        k, v = ln.split(":", 1)
        if k in ("MemTotal", "MemAvailable", "MemFree", "Cached", "SwapTotal", "SwapFree", "Mlocked", "Unevictable"):
            mem[k + "_mib"] = int(v.split()[0]) // 1024
    snap["host"] = mem
    procs = []
    for pid, cmd in engine_pids(group_pid):
        try:
            st = {ln.split(":")[0]: ln.split(":", 1)[1].strip() for ln in Path(f"/proc/{pid}/status").read_text().splitlines()}
            procs.append({"pid": pid, "cmd": cmd, "rss_mib": int(st.get("VmRSS", "0 kB").split()[0]) // 1024,
                          "locked_mib": int(st.get("VmLck", "0 kB").split()[0]) // 1024,
                          "pinned_mib": int(st.get("VmPin", "0 kB").split()[0]) // 1024,
                          "swap_mib": int(st.get("VmSwap", "0 kB").split()[0]) // 1024})
        except (OSError, ValueError):
            pass
    snap["processes"] = procs
    return snap


def chat(server: Server, name: str, messages: list, max_tokens: int, limit: float) -> dict:
    """Один потоковый запрос. Время меряем у клиента, цифры движка берём из timings ответа и из /v1/status."""
    body = {"model": "basalt", "messages": messages, "max_tokens": max_tokens, "temperature": 0,
            "stream": True, "stream_options": {"include_usage": True}, "enable_thinking": False}
    rec = {"name": name, "max_tokens": max_tokens, "sent_at": round(now(), 3)}
    offset = server.log_size()
    req = urllib.request.Request(server.base + "/v1/chat/completions", data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    t0, first, text, reasoning, usage, timings, finish = now(), None, [], [], None, None, None
    try:
        with urllib.request.urlopen(req, timeout=limit) as r:
            for raw in r:
                line = raw.decode("utf-8", errors="replace").strip()
                if not line.startswith("data:"):
                    continue
                data = line[5:].strip()
                if data == "[DONE]":
                    break
                try:
                    obj = json.loads(data)
                except ValueError:
                    continue
                if obj.get("error"):                          # отказ движка после начала потока: HTTP уже 200
                    rec["stream_error"] = obj["error"]
                if obj.get("usage"):
                    usage = obj["usage"]
                if obj.get("timings"):
                    timings = obj["timings"]
                for ch in obj.get("choices") or []:
                    d = ch.get("delta") or {}
                    piece, think = d.get("content"), d.get("reasoning_content") or d.get("reasoning")
                    if (piece or think) and first is None:
                        first = now()
                    if piece:
                        text.append(piece)
                    if think:
                        reasoning.append(think)
                    if ch.get("finish_reason"):
                        finish = ch["finish_reason"]
        rec["ok"] = True
    except urllib.error.HTTPError as e:
        rec.update(ok=False, http=e.code, error=e.read().decode("utf-8", errors="replace")[:2000])
    except Exception as e:                                   # обрыв, тайм-аут: записываем как есть
        rec.update(ok=False, error=f"{type(e).__name__}: {e}"[:2000])
    t1 = now()
    rec.update(client_total_s=round(t1 - t0, 3), client_ttft_s=round(first - t0, 3) if first else None,
               finish=finish, usage=usage, timings=timings, text="".join(text), reasoning="".join(reasoning))
    try:
        st = server.get("/v1/status")
        rec["status_last_timings"] = st.get("last_timings")
    except Exception as e:
        rec["status_error"] = str(e)[:300]
    try:
        rec["slots"] = server.get("/slots")
    except Exception:
        pass
    time.sleep(0.5)
    rec["server_lines"] = [ln for ln in server.log_since(offset).splitlines() if " done " in ln or "error" in ln.lower()][-6:]
    # Отказ движка после начала потока сервер шлёт объектом {"error": ...} и [DONE], код ответа уже 200
    # (serve/handler.py Basalt 0.7.2). Первый прогон 10 декабря объект error не разбирал и записал такие ответы как
    # ok=True; с этой правки отказ ловится и по объекту error, и по пустому ответу без usage.
    if rec.get("ok") and (rec.get("stream_error") or (not rec["text"] and not rec["reasoning"] and rec.get("usage") is None)):
        errs = [ln for ln in rec["server_lines"] if "error" in ln.lower()]
        msg = (rec.get("stream_error") or {}).get("message") if isinstance(rec.get("stream_error"), dict) else None
        rec.update(ok=False, error=(msg or (errs[0] if errs else "пустой ответ без usage")))
        rec["status_last_timings_stale"] = True               # timings в /v1/status остались от прошлого запроса
    t = timings or (rec.get("status_last_timings") if rec.get("ok") else None) or {}
    print(f"    {name}: ok={rec.get('ok')} prompt={t.get('prompt_n')}+{t.get('cache_n')}c "
          f"read={t.get('prompt_per_second')} t/s gen={t.get('predicted_n')} {t.get('predicted_per_second')} t/s "
          f"ttft={rec['client_ttft_s']}s total={rec['client_total_s']}s", flush=True)
    return rec


def cut_document(server: Server, book: str, target: int, state: dict) -> tuple:
    """Начало книги длиной не больше target токенов по токенизатору самого сервера.

    Книга токенизируется один раз, берутся первые target токенов, текст обрезается по последнему переводу строки.
    Если книга короче target, она повторяется."""
    ids = state.get("ids")
    if ids is None:
        ids = state["ids"] = server.post("/tokenize", {"content": book, "parse_special": False}, timeout=1800)["tokens"]
    src = list(ids)
    while len(src) < target:
        src += ids
    text = server.post("/detokenize", {"tokens": src[:target]}, timeout=600)["content"]
    cut = text.rfind("\n")
    doc = text[:cut] if cut > 0 else text
    tokens = len(server.post("/tokenize", {"content": doc, "parse_special": False}, timeout=1800)["tokens"])
    return doc, tokens


def run_step(args, config: str, ctx: int, book: str, state: dict) -> dict:
    step_dir = Path(args.out) / config / f"ctx{ctx}"
    step_dir.mkdir(parents=True, exist_ok=True)
    server = Server(args, config, ctx, step_dir)
    step = {"config": config, "max_context": ctx, "command": server.cmd(), "started": time.strftime("%Y-%m-%d %H:%M:%S"),
            "requests": []}
    engine_log = sorted(Path.home().glob(".cache/basalt/*/engine.log"))
    log_offsets = {str(p): p.stat().st_size for p in engine_log}
    step["cooling"] = cool_down(args.cool_c, args.cool_max)
    print(f"== {config} ctx={ctx} {time.strftime('%H:%M:%S')} остывание {step['cooling']}", flush=True)
    server.start()
    try:
        load = server.wait_loaded(args.load_limit)
        step["load"] = load
        print(f"    загрузка: {load}", flush=True)
        if not load["ok"]:
            step["ok"] = False
            return step
        for path, key in (("/v1/status", "status"), ("/metrics", "metrics"), ("/props", "props")):
            try:
                step[key + "_after_load"] = server.get(path)
            except Exception as e:
                step[key + "_error"] = str(e)[:300]
        step["memory_after_load"] = memory_snapshot(server.proc.pid)
        short = [{"role": "user", "content": Q_SHORT}]
        step["requests"].append(chat(server, "short1", short, 512, args.request_limit))
        step["requests"].append(chat(server, "short2", short, 512, args.request_limit))
        target = ctx - RESERVE
        t0 = now()
        doc, doc_tokens = cut_document(server, book, target, state)
        half = doc.rfind("\n", 0, len(doc) // 2)
        doc = doc[:half] + NEEDLE + doc[half + 1:]
        step["document"] = {"target_tokens": target, "tokens_before_needle": doc_tokens, "chars": len(doc),
                            "needle_at_char": half, "tokenize_seconds": round(now() - t0, 1)}
        system = {"role": "system", "content": SYSTEM_HEAD + doc}
        r = chat(server, "needle", [system, {"role": "user", "content": Q_NEEDLE}], 48, args.request_limit)
        r["needle_found"] = NEEDLE_CODE in (r.get("text") or "")
        step["requests"].append(r)
        step["memory_after_read"] = memory_snapshot(server.proc.pid)
        step["requests"].append(chat(server, "summary", [system, {"role": "user", "content": Q_SUMMARY}], 512, args.request_limit))
        step["requests"].append(chat(server, "json", [system, {"role": "user", "content": Q_JSON}], 768, args.request_limit))
        try:
            step["metrics_after_requests"] = server.get("/metrics")
        except Exception as e:
            step["metrics_error"] = str(e)[:300]
        step["memory_after_requests"] = memory_snapshot(server.proc.pid)
        step["ok"] = all(q.get("ok") for q in step["requests"])
    finally:
        server.stop()
        for p in sorted(Path.home().glob(".cache/basalt/*/engine.log")):
            start = log_offsets.get(str(p), 0)
            if p.stat().st_size < start:                     # журнал ушёл в engine.log.1 при старте: берём новый целиком
                start = 0
            with open(p, "rb") as f:
                f.seek(start)
                (step_dir / "engine.log").write_bytes(f.read())
        step["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
        tail = (step_dir / "server.log").read_text(errors="replace").splitlines()
        step["server_log_tail"] = tail[-25:] if not step.get("ok") else []
        (step_dir / "step.json").write_text(json.dumps(step, ensure_ascii=False, indent=1))
        for _ in range(60):                                   # ждём, пока карта освободится
            used = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                                  capture_output=True, text=True).stdout.strip()
            if used.isdigit() and int(used) < 600:
                break
            time.sleep(1)
    return step


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine-dir", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--haystack", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--configs", required=True, help="через запятую, из: " + ", ".join(sorted(CONFIGS)))
    ap.add_argument("--contexts", required=True)
    ap.add_argument("--kv", default="int8", help="формат KV-кэша движка (int8 по задаче; nvfp4 только как добавочный опыт)")
    ap.add_argument("--port", type=int, default=8097)
    ap.add_argument("--cuda-lib", default="")
    ap.add_argument("--load-limit", type=float, default=1800)
    ap.add_argument("--request-limit", type=float, default=3 * 3600)
    ap.add_argument("--cool-c", type=float, default=55.0, help="перед ступенью ждать, пока карта остынет до этой температуры")
    ap.add_argument("--cool-max", type=float, default=120.0, help="но не дольше стольких секунд")
    ap.add_argument("extra", nargs="*", help="после -- : ещё флаги сервера и движка")
    args = ap.parse_args()
    configs = args.configs.split(",")
    for c in configs:
        if c not in CONFIGS:
            ap.error(f"нет конфигурации {c}")
    book = Path(args.haystack).read_text(encoding="utf-8")
    state, dead = {}, set()
    # окно снаружи, конфигурации внутри: на каждой ступени режимы идут подряд, в одинаковом тепловом состоянии
    for ctx in [int(x) for x in args.contexts.split(",")]:
        for config in configs:
            if config in dead:
                continue
            step = run_step(args, config, ctx, book, state)
            print(f"   итог ступени: ok={step.get('ok')}", flush=True)
            if not step.get("load", {}).get("ok"):
                print(f"   {config}: сервер не загрузился на окне {ctx}, дальше эту конфигурацию не ведём", flush=True)
                dead.add(config)
        if len(dead) == len(configs):
            break


if __name__ == "__main__":
    sys.exit(main())
