#!/usr/bin/env python3
"""Черновик DFlash на IQ2_XS: сколько токенов просить за раз. Авторы файлов советуют 15, по умолчанию в llama.cpp 3.
    python3 draft_n.py 4,8              книга в окне 8192, пишет my-raw/draft-n/
    python3 draft_n.py 4 32768,40960    то же в других окнах
    python3 draft_n.py 4 tasks          20 бытовых заданий, три прогона и контроль: my-raw/tasks/iq2-low-draft4.jsonl"""
import sys
from stand import DRAFT, RAW, STAND, long, step, tasks

what = sys.argv[2] if len(sys.argv) > 2 else "8192"
for n in (sys.argv[1:] or ["4,8"])[0].split(","):
    draft = ["--model-draft", str(STAND / "models" / DRAFT), "-ngld", "99", "--spec-type", "draft-dflash", "--spec-draft-n-max", n]
    if what == "tasks":
        tasks("iq2", "low", "1,2,3", True, ["-np", "1", "-c", "32768", "-ngl", "99", "-fit", "off", *draft], f"-draft{n}")
    else:
        for w in what.split(","):
            step(RAW / f"draft-n/iq2-f16-{w}-n{n}", "iq2", ["-ngl", "99", "-fit", "off", "-np", "1", "-c", w, *draft], long(int(w)))
