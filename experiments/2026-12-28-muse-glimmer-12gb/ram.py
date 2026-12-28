#!/usr/bin/env python3
"""Память процессов сервера раз в две секунды, пока идут прогоны: python3 ram.py [имя]   пишет my-raw/ram.csv или my-raw/<имя>.csv
rss вся память процесса, anon своя, file страницы файла модели, shm общая; free_mib сколько система ещё может отдать."""
import os, re, sys, time
from pathlib import Path
from stand import RAW

OUT = RAW / f"{sys.argv[1] if len(sys.argv) > 1 else 'ram'}.csv"
OUT.parent.mkdir(parents=True, exist_ok=True)
new = not OUT.exists()
with open(OUT, "a", encoding="utf-8") as f:
    if new:
        f.write("time,pid,program,model,window,rss_mib,anon_mib,file_mib,shm_mib,free_mib\n")
    while True:
        free = int(re.search(r"MemAvailable:\s+(\d+)", Path("/proc/meminfo").read_text())[1]) // 1024
        for d in Path("/proc").iterdir():
            if not d.name.isdigit():
                continue
            try:
                cmd = (d / "cmdline").read_bytes().decode(errors="replace").split("\0")
                exe = os.path.basename(cmd[0])
                if exe not in ("llama-server", "llama-bench") and "basalt" not in exe:
                    continue
                s = (d / "status").read_text()
            except (OSError, IndexError):
                continue
            g = lambda k: int((re.search(k + r":\s+(\d+)", s) or [0, 0])[1]) // 1024
            if g("VmRSS") < 200:
                continue
            model = next((os.path.basename(x) for x in cmd if x.endswith((".gguf", ".basalt"))), "")
            win = next((cmd[i + 1] for i, x in enumerate(cmd[:-1]) if x in ("-c", "--max-context")), "")
            f.write(f"{time.strftime('%H:%M:%S')},{d.name},{exe},{model},{win},{g('VmRSS')},{g('RssAnon')},{g('RssFile')},{g('RssShmem')},{free}\n")
        f.flush()
        time.sleep(2)
