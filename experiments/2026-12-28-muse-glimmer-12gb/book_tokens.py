#!/usr/bin/env python3
"""Сколько токенов книги на самом деле вошло в запрос, тем же токенизатором: python3 book_tokens.py   пишет my-raw/book-tokens.json
Стенд берёт начало книги на столько токенов, сколько просили, обрезает по концу строки и прячет посередине строчку с кодом."""
from stand import NEEDLE, RAW, RESERVE, Server, STAND, document, post, save

WINDOWS = (8192, 32768, 40960, 65536, 114688, 131072, 188416, 229376)
if (RAW / "book-tokens.json").exists():
    raise SystemExit("есть my-raw/book-tokens.json")
size = lambda text: len(post("/tokenize", {"content": text, "add_special": False})["tokens"])
s = Server(STAND / "out/book-tokens", "iq2", ["-ngl", "99", "-fit", "off", "-np", "1", "-c", "8192"])
rows = []
try:
    print(s.ready(), flush=True)
    for n in WINDOWS:
        with_line, _ = document(n - RESERVE)
        book = with_line.replace(NEEDLE, "\n", 1)
        rows.append({"окно": n, "просили_токенов": n - RESERVE, "токенов_книги": size(book), "токенов_строки": size(with_line) - size(book), "знаков": len(book)})
        print("  ", rows[-1], flush=True)
finally:
    s.stop()
save(RAW / "book-tokens.json", rows)
