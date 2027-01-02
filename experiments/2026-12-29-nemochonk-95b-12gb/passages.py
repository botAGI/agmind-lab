"""Пункты правил из сохранённых страниц: только русские абзацы, без меню и повторов, длинные разрезаны по предложениям. Отсюда берёт функции prepare_terms.py."""
import html, re
from pathlib import Path
def paras(f, spiski=False):
    """Русские абзацы страницы. spiski=True: ещё и строка, под которой стоит пункт списка («Вы не можете:»)."""
    t = Path(f).read_text(encoding="utf-8", errors="replace")
    t = re.sub(r"<(script|style|svg|noscript|head|nav|footer|header)[^>]*>.*?</\1>", " ", t, flags=re.S | re.I); t = re.sub(r"<li[^>]*>", "\n\u2063", t, flags=re.I); t = re.sub(r"</(p|h\d|li|div|section|td|tr|br)>|<br\s*/?>", "\n", t, flags=re.I); out, nad, item, pre = [], {}, False, ""
    for l in (re.sub(r"\s+", " ", re.sub(r"[⁠​]|\(открывается в новом окне\)", "", l)).strip() for l in html.unescape(re.sub(r"<[^>]+>", " ", t)).split("\n")):
        if "\u2063" in l: item = True; l = l.replace("\u2063", " ")
        l = re.sub(r"\s+([.,;:)»])", r"\1", l).strip()
        if len(l) < 4 or not re.search("[А-Яа-яё]", l): continue
        if not item: pre = l if l.endswith(":") else ""
        if len(l) > 60 and len(re.findall("[А-Яа-яё]", l)) > .5 * len(l) and l not in out:
            out.append(l)
            if item and pre: nad[len(out) - 1] = hvost(re.split(r"(?<=[.!?])\s+", pre)[-1])
        item = False
    return (out, nad) if spiski else out
def hvost(s, n=200):
    """Длинная строка над списком: только конец, но с целого слова."""
    return s if len(s) <= n else "…" + s[-n:].split(" ", 1)[1]
def fraz(x):
    """Фразы пункта: точка с заглавной буквой после неё или точка с запятой; короткие прилипают к соседней."""
    r = []
    for p in re.split(r"(?<=[.!?;…])\s+(?=[А-ЯЁA-Z(«—\-•])", x):
        if r and (len(p) < 40 or len(r[-1]) < 40): r[-1] += " " + p
        else: r.append(p)
    return r
def kuski(x, n=700):
    """Длинный пункт режется на куски до n знаков."""
    r = [[]]
    for p in fraz(x):
        if r[-1] and sum(map(len, r[-1])) + len(p) > n: r.append([])
        r[-1].append(p)
    return r
