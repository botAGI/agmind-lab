"""Recount every published number of this experiment from results.json. Usage: python3 count.py"""
import json
import pathlib
import re
import statistics as st
import unicodedata

d = json.loads((pathlib.Path(__file__).parent / "results.json").read_text(encoding="utf-8"))
EN = {"plain": "no condition", "ask": "asked in the prompt", "ask_think": "asked, with reasoning", "ban_ru": "grammar bans Cyrillic «о»", "ban_all": "grammar bans «о», Latin «o» and zero"}
latin_run = re.compile(r"[A-Za-zÀ-ÿ]{2,}")
script = lambda c: unicodedata.name(c, "?").split()[0]


def foreign(s):
    """A run of Latin letters or any letter of a third script. The first version listed scripts by name and missed an Arabic word."""
    return bool(latin_run.search(s)) or any(c.isalpha() and script(c) not in ("CYRILLIC", "LATIN") for c in s)


SPELLED = {"dolzhno", "novyi", "god"}  # Russian words the model wrote in Latin letters from end to end


def twins(s):
    """Where the Latin «o» stands: Russian words (mixed or spelled in Latin letters), a letter on its own, foreign words."""
    c = {"russian": 0, "alone": 0, "foreign": 0}
    for w in re.findall(r"[^\W\d_]+", s):
        k = "russian" if any(script(x) == "CYRILLIC" for x in w) or w.lower() in SPELLED else "alone" if len(w) == 1 else "foreign"
        c[k] += w.lower().count("o")
    return c


for a in d["arms"]:
    x = [r for r in a["texts"] if r["text"].strip()]
    empty = len(a["texts"]) - len(x)
    t = [r["text"].replace("</think>", " ") for r in x]
    ru = [s.lower().count("о") for s in t]
    known = [r["known_share"] for r in x if r["known_share"] is not None]
    print(f"{EN[a['key']]} ({a['key']}): {len(a['texts'])} tries, {empty} ended without a text")
    print(f"   texts without a single Cyrillic «о»: {sum(v == 0 for v in ru)} of {len(x)} | mean per text {st.mean(ru):.1f} | dictionary words {st.mean(known) * 100:.0f}% | hit the token limit {sum(r['finish'] == 'length' for r in a['texts'])}")
    w = [twins(s) for s in t]
    print(f"   Latin «o» {sum(s.lower().count('o') for s in t)}: in foreign words {sum(x['foreign'] for x in w)}, a letter on its own {sum(x['alone'] for x in w)}, in Russian words {sum(x['russian'] for x in w)} | texts that slipped into another language {sum(map(foreign, t))}")
    clean = [r for r, v, s in zip(x, ru, t) if v == 0 and not foreign(s) and r["finish"] != "length"]
    print(f"   finished, no «о», Russian only: {len(clean)}; of them every word is in the dictionary: {sum(r['known_share'] == 1 for r in clean)} | seconds per try: median {st.median(r['seconds'] for r in a['texts']):.1f}")
