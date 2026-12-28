#!/usr/bin/env python3
"""Длинный текст для заполнения окна: «Война и мир», четыре тома, из страниц az.lib.ru в один txt.

    python3 -I make_haystack.py RAW_DIR OUT.txt

RAW_DIR: страницы text_0040.shtml, text_0050.shtml, text_0060.shtml, text_0070.shtml (cp1251), скачанные с
http://az.lib.ru/t/tolstoj_lew_nikolaewich/ . Текст в общественном достоянии. В репозиторий он не кладётся:
в run.json прогона записаны адреса, размер и контрольная сумма получившегося файла.
"""
import hashlib
import html
import re
import sys
from pathlib import Path

VOLUMES = ["text_0040.shtml", "text_0050.shtml", "text_0060.shtml", "text_0070.shtml"]
START = "<!----------- Собственно произведение --------------->"
END = "<!--------------------------------------------------->"


def page_text(raw: bytes) -> str:
    s = raw.decode("cp1251", errors="replace")
    a = s.find(START)
    if a >= 0:
        s = s[a + len(START):]
        b = s.find(END)
        if b >= 0:
            s = s[:b]
    s = re.sub(r"(?is)<(script|style|noscript).*?</\1>", " ", s)
    s = re.sub(r"(?i)<(dd|p|br|div|h\d|li|tr)[^>]*>", "\n", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s).replace("\xa0", " ")
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in s.splitlines()]
    return "\n".join(ln for ln in lines if ln)


def main() -> None:
    raw_dir, out = Path(sys.argv[1]), Path(sys.argv[2])
    parts = []
    for i, name in enumerate(VOLUMES, 1):
        t = page_text((raw_dir / name).read_bytes())
        parts.append(f"ТОМ {i}\n\n{t}")
        print(f"{name}: {len(t)} знаков")
    text = "\n\n".join(parts) + "\n"
    out.write_text(text, encoding="utf-8")
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    print(f"{out}: {len(text)} знаков, {len(text.encode('utf-8'))} байт, sha256 {digest}")


if __name__ == "__main__":
    main()
