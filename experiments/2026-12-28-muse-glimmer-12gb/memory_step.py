#!/usr/bin/env python3
"""Флаги команды со страницы и заполненное окно, пока ram.py пишет память процесса: python3 memory_step.py [окно]   пишет my-raw/memory/"""
import sys
from stand import RAW, long, step

n = sys.argv[1] if len(sys.argv) > 1 else "114688"
step(RAW / f"memory/iq3-f16-{n}", "iq3", ["-ngl", "99", "-np", "1", "-c", n, "--reasoning-effort", "low"], long(int(n)))
