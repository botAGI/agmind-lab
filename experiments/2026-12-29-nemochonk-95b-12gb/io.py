#!/usr/bin/env python3
"""Сколько сервер NemoChonk дочитывает с диска, пока работает: раз в пять секунд, python3 io.py [имя]   пишет my-raw/io.csv или my-raw/<имя>.csv
read_mib прочитано с диска с начала процесса, faults сколько раз нужной страницы файла не оказалось в памяти, cached_mib вся память под файлами у системы, free_mib сколько система ещё может отдать,
in_memory_mib какая часть файла модели сейчас лежит в памяти (fincore из util-linux; эта колонка добавлена по ходу прогонов)."""
import re, subprocess, sys, time
from pathlib import Path
from stand import RAW

OUT = RAW / f"{sys.argv[1] if len(sys.argv) > 1 else 'io'}.csv"
OUT.parent.mkdir(parents=True, exist_ok=True)
new = not OUT.exists()
with open(OUT, "a", encoding="utf-8") as f:
    if new:
        f.write("time,pid,window,read_mib,faults,cached_mib,free_mib,in_memory_mib\n")
    while True:
        info = Path("/proc/meminfo").read_text()
        mem = lambda k: int(re.search(k + r":\s+(\d+)", info)[1]) // 1024
        for d in Path("/proc").iterdir():
            if not d.name.isdigit():
                continue
            try:
                cmd = (d / "cmdline").read_bytes().decode(errors="replace").split("\0")
                if not cmd[0].endswith("llama-server") or "NemoChonk" not in " ".join(cmd):
                    continue
                read = int(re.search(r"read_bytes: (\d+)", (d / "io").read_text())[1]) >> 20
                faults = (d / "stat").read_text().rsplit(") ", 1)[1].split()[9]
            except (OSError, IndexError, TypeError):
                continue
            file = next((x for x in cmd if x.endswith(".gguf")), "")
            res = subprocess.run(["fincore", "-b", "-n", "-r", "-o", "RES", file], capture_output=True, text=True).stdout.split()
            win = next((cmd[i + 1] for i, x in enumerate(cmd[:-1]) if x == "-c"), "")
            f.write(f"{time.strftime('%H:%M:%S')},{d.name},{win},{read},{faults},{mem('Cached')},{mem('MemAvailable')},{int(res[0]) >> 20 if res else ''}\n")
        f.flush()
        time.sleep(5)
