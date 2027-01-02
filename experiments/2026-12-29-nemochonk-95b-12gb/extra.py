#!/usr/bin/env python3
"""Добавка к замеру NemoChonk: повтор двух способов запуска и третий способ, который llama.cpp сам советует в журнале.

    python3 extra.py again             ещё раз окно 32 768 обоими способами: насколько расходятся два прогона
    python3 extra.py tune              scripts/moe-cache-tune.py из llama.cpp: какую долю промахов отдать процессору
    python3 extra.py tuned             те же пять вопросов с тем, что посоветовал tune
    python3 extra.py more              ещё три раза обоими способами по очереди: второй прогон показал, что скорость зависит от того, сколько файла уже лежит в памяти
    python3 extra.py work              бытовые задания и договоры с --moe-cache-fit, чтобы сравнить способы на настоящей работе
    python3 extra.py share             --moe-cache-fit и доля из совета tune, а размер кэша выбирает сама программа: с размером из совета длинный документ не поместился (raw/tuned)
    python3 extra.py cold              те же тексты и бытовые задания с --temp 0.1: у моделей поменьше русский от этого стал чище
    python3 extra.py half              то же с --temp 0.5: при 0.1 русский чище, но каждый пятнадцатый ответ не приходит
Пишет my-raw/again/…, my-raw/tune/…, my-raw/tuned/…, my-raw/more/…, my-raw/work/…, my-raw/share/…, my-raw/cold/…, my-raw/half/… (другая папка: MUSE_RAW)."""
import json
import re
import subprocess
import sys

import stand

N = 32768
FILE = stand.MODELS["nemo"]
BASE = ["-cmoe", "-c", str(N), "-ub", "8192", "-b", "8192"]             # то же, что --moe-cache-fit выбрал сам: журнал шага cache/nemo-f16-32768, строка «same as»


def again():
    for how in ("auto", "cache"):
        stand.step(stand.RAW / "again" / f"{how}-{N}", "nemo", [*(["--moe-cache-fit"] if how == "cache" else []), "-c", str(N)], stand.long(N))


def tune():
    out = stand.RAW / "tune"
    if (out / "advice.json").exists():
        print("есть", out.relative_to(stand.RAW.parent), flush=True)
        return
    out.mkdir(parents=True, exist_ok=True)
    stand.cool()
    script = stand.STAND / "src/llama.cpp-b13747/scripts/moe-cache-tune.py"
    r = subprocess.run([sys.executable, str(script), "--markdown", "--out", str(stand.STAND / "out/moe-cache-tune"), "--", str(stand.BIN / "llama-server"), "-m", str(stand.STAND / "models" / FILE), *BASE],
                       capture_output=True, text=True, timeout=1800)
    (out / "tune.txt").write_text((r.stdout + "\n--- stderr\n" + r.stderr).replace(str(stand.Path.home()), "~"), encoding="utf-8")
    m = re.search(r"recommended: `--moe-cache-mib (\d+) --moe-cache-cpu-share ([\d.]+)`", r.stdout)
    stand.save(out / "advice.json", {"command": " ".join(["moe-cache-tune.py", "--", "llama-server", "-m", FILE, *BASE]), "exit": r.returncode, "mib": m and int(m[1]), "share": m and float(m[2])})
    print("совет:", m[0] if m else f"нет, код {r.returncode}", flush=True)


def tuned():
    a = json.loads((stand.RAW / "tune/advice.json").read_text(encoding="utf-8"))
    if not a["mib"]:
        print("совета нет, шаг пропущен", flush=True)
        return
    stand.step(stand.RAW / "tuned" / f"nemo-f16-{N}", "nemo", [*BASE, "--moe-cache-mib", str(a["mib"]), "--moe-cache-cpu-share", f"{a['share']:g}"], stand.long(N))


def more():
    for i in (3, 4, 5):
        for how in ("cache", "auto"):
            stand.step(stand.RAW / "more" / f"{how}-{N}-run{i}", "nemo", [*(["--moe-cache-fit"] if how == "cache" else []), "-c", str(N)], stand.long(N))


def work():
    """Этапы measure.py с другой командой и в другую папку: my-raw/work/<этап>/nemochonk.jsonl."""
    import measure
    folder = stand.RAW / "work"
    folder.mkdir(parents=True, exist_ok=True)
    stand.save(folder / "chosen.json", {"flags": ["--moe-cache-fit", "-c", str(N)]})
    stand.RAW = folder
    for stage in ("tasks", "terms") if (stand.STAND / "terms/punkty.json").exists() else ("tasks",):          # без договоров одни задания
        measure.run("nemochonk", stage)


def other(name, temperature):
    """Этапы measure.py с другой температурой вместо 1.0 из файла модели, остальное как в основном прогоне: my-raw/<name>/<этап>/nemochonk.jsonl."""
    import measure
    folder = stand.RAW / name
    folder.mkdir(parents=True, exist_ok=True)
    stand.save(folder / "chosen.json", {"flags": ["-c", str(N), "--temp", temperature]})
    stand.RAW = folder
    for stage in ("texts", "texts2", "tasks"):
        measure.run("nemochonk", stage)


def share():
    a = json.loads((stand.RAW / "tune/advice.json").read_text(encoding="utf-8"))
    for i in (1, 2, 3):
        stand.step(stand.RAW / "share" / f"cache-{N}-run{i}", "nemo", ["--moe-cache-fit", "--moe-cache-cpu-share", f"{a['share']:g}", "-c", str(N)], stand.long(N))


if __name__ == "__main__":
    {"again": again, "tune": tune, "tuned": tuned, "more": more, "work": work, "share": share, "cold": lambda: other("cold", "0.1"), "half": lambda: other("half", "0.5")}[sys.argv[1]]()
