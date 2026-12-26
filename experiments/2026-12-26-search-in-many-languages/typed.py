#!/usr/bin/env python3
"""How people really type: Armenian and Georgian in Latin letters, Kazakh on a Russian keyboard, Uzbek in the other alphabet.

typed(lang, text)        one fixed spelling, used in the tests
typed(lang, text, rng)   a random spelling out of the usual ones, used in training and in the test "every writer in their own way"
back(lang, text)         the same text turned back by a simple rule (no rule exists for Kazakh: the letters are lost)

  python typed.py                                        examples
  python typed.py words                                  how many words the rule turns back exactly
  python typed.py bench --models bge-m3,multilingual-e5-small
  python typed.py bench --models hy-6l --path <folder> --prefix "query: |passage: "
"""
import argparse
import json
import re

APO = "ʻʼ‘’'`´"
V = "aeiouўo"
UZ = {"sh": "ш", "ch": "ч", "yo": "ё", "yu": "ю", "ya": "я", "ye": "е", "a": "а", "b": "б", "d": "д", "f": "ф", "g": "г", "h": "ҳ", "i": "и", "j": "ж", "k": "к", "l": "л",
      "m": "м", "n": "н", "o": "о", "p": "п", "q": "қ", "r": "р", "s": "с", "t": "т", "u": "у", "v": "в", "x": "х", "y": "й", "z": "з", "c": "к", "w": "в"}
UZ_BACK = {"ш": "sh", "ч": "ch", "ё": "yo", "ю": "yu", "я": "ya", "а": "a", "б": "b", "д": "d", "ф": "f", "г": "g", "ҳ": "h", "и": "i", "ж": "j", "к": "k", "л": "l", "м": "m",
           "н": "n", "о": "o", "п": "p", "қ": "q", "р": "r", "с": "s", "т": "t", "у": "u", "в": "v", "х": "x", "й": "y", "з": "z", "ў": "oʻ", "ғ": "gʻ", "ъ": "ʼ", "э": "e", "ц": "ts", "ы": "i", "ь": "", "щ": "sh"}
# the first spelling of a letter is the one the tests use
KA = {k: v.split("|") for k, v in zip("აბგდევზთიკლმნოპჟრსტუფქღყშჩცძწჭხჯჰ",
      "a b g d e v z t|t|th i k l m n o p zh|j r s t u p|f|ph k|q gh|g q|y sh ch ts|c dz|z ts|w|c ch|tch kh|x|h j h".split())}
HY = {k: v.split("|") for k, v in zip("աբգդեզէըթժիլխծկհձղճմյնշոչպջռսվտրցւփքօֆև",
      "a b g d e z e y|e|@|i t|th zh|j i l kh|x ts|c k h dz|z gh|x ch|j|tch m y n sh o ch p j r|rr s v t r ts|c v p|ph k|q o f ev".split())}
KK = {k: v.split("|") for k, v in zip("әғқңөұүһі", "а|э|а г к н о|о|у у у х и|ы|и".split())}
MARKS = {"։": ".", "՞": "", "՛": "", "՜": "", "՝": ","}


def case(src, dst):
    return dst.upper() if len(src) == 1 and src.isupper() and len(dst) == 1 else dst.capitalize() if src[:1].isupper() else dst


def letters(t, table, rng=None):
    """Every letter by the table; one writer keeps to one spelling through the whole text."""
    pick = {k: v[0] if rng is None else rng.choice(v) for k, v in table.items()}
    if table is HY:
        t = t.replace("ու", "u").replace("Ու", "U").replace("ՈՒ", "U")
        if rng is not None and rng.random() < 0.5:  # many write the sound at the start of a word
            t = re.sub(r"\bո(?=[ա-և])", "vo", re.sub(r"\bե(?=[ա-և])", "ye", t))
    return "".join(case(c, pick[c.lower()]) if c.lower() in pick else MARKS.get(c, c) for c in t)


def uz_cyrillic(t):
    t = re.sub(f"([oO])[{APO}]", lambda m: "Ў" if m[1] == "O" else "ў", t)
    t = re.sub(f"([gG])[{APO}]", lambda m: "Ғ" if m[1] == "G" else "ғ", t)
    out, i = [], 0
    while i < len(t):
        two, one = t[i:i + 2], t[i]
        prev = t[i - 1].lower() if i else " "
        if two.lower() in UZ and len(two) == 2:
            out.append(case(two, UZ[two.lower()])); i += 2; continue
        if one.lower() == "e":
            out.append(case(one, "э" if not prev.isalpha() or prev in V else "е"))
        elif one in APO and prev.isalpha():
            out.append("ъ")
        else:
            out.append(case(one, UZ[one.lower()]) if one.lower() in UZ else one)
        i += 1
    return "".join(out)


def uz_latin(t):
    out = []
    for i, c in enumerate(t):
        prev = t[i - 1].lower() if i else " "
        x = c.lower()
        if x == "е":
            out.append(case(c, "ye" if not prev.isalpha() or prev in "аеёиоуўэюяъ" else "e"))
        else:
            out.append(case(c, UZ_BACK[x]) if x in UZ_BACK else c)
    return "".join(out)


def typed(lang, t, rng=None):
    if lang == "hy":
        return letters(t, HY, rng)
    if lang == "ka":
        return letters(t, KA, rng)
    if lang == "kk":
        return letters(t, KK, rng)
    if rng is not None and rng.random() < 0.4:  # Latin letters without the apostrophes
        return re.sub(f"[{APO}]", "", t)
    return uz_cyrillic(t)


HY_BACK = {"sh": "շ", "ch": "չ", "kh": "խ", "gh": "ղ", "zh": "ժ", "dz": "ձ", "ts": "ց", "ev": "և", "u": "ու", "a": "ա", "b": "բ", "g": "գ", "d": "դ", "e": "ե", "z": "զ", "t": "տ", "i": "ի", "l": "լ",
           "k": "կ", "h": "հ", "m": "մ", "y": "յ", "n": "ն", "o": "ո", "p": "պ", "j": "ջ", "r": "ր", "s": "ս", "v": "վ", "f": "ֆ", "x": "խ", "q": "ք", "c": "ց"}
KA_BACK = {"sh": "შ", "ch": "ჩ", "kh": "ხ", "gh": "ღ", "zh": "ჟ", "dz": "ძ", "ts": "ც", "a": "ა", "b": "ბ", "g": "გ", "d": "დ", "e": "ე", "v": "ვ", "z": "ზ", "t": "თ", "i": "ი", "l": "ლ", "k": "კ",
           "m": "მ", "n": "ნ", "o": "ო", "p": "პ", "r": "რ", "s": "ს", "u": "უ", "q": "ყ", "j": "ჯ", "h": "ჰ", "x": "ხ", "c": "ც", "w": "წ", "f": "ფ", "y": "ყ"}


def back(lang, t):
    if lang == "uz":
        return uz_latin(t)
    if lang == "kk":
        return None
    keep = re.split(r"(\b[A-Z][A-Z0-9]+\b)", t)  # DVD and other abbreviations stay
    if len(keep) > 1:
        return "".join(w if k % 2 else back(lang, w) for k, w in enumerate(keep))
    table, out, i, low = {"hy": HY_BACK, "ka": KA_BACK}[lang], [], 0, t.lower()
    while i < len(low):
        two, one = low[i:i + 2], low[i]
        prev, nxt = low[i - 1] if i else " ", low[i + 1] if i + 1 < len(low) else " "
        if two in table and len(two) == 2:
            out.append(table[two]); i += 2; continue
        if lang == "hy" and one == "y" and nxt not in "aeiou" and prev not in "aeiou":
            out.append("ը")
        elif lang == "hy" and one == "e" and not prev.isalpha():
            out.append("է")
        else:
            out.append(table.get(one, t[i]))
        i += 1
    return "".join(out)


CODES = {"hy": "hye_Armn", "ka": "kat_Geor", "kk": "kaz_Cyrl", "uz": "uzn_Latn"}

if __name__ == "__main__":
    import random
    from bench_languages import H, MODELS, encode, lang_data, load_model, metrics, places
    a = argparse.ArgumentParser()
    a.add_argument("cmd", nargs="?", default="show")
    a.add_argument("--models", default="")
    a.add_argument("--langs", default="hy,ka,kk,uz")
    a.add_argument("--path", default="")
    a.add_argument("--prefix", default="|")
    o = a.parse_args()
    if o.cmd == "show":
        for l, c in CODES.items():
            q = lang_data(c)[1][3]
            print(l, "|", q, "\n   test:  ", typed(l, q), "\n   train: ", typed(l, q, random.Random(1)), "\n          ", typed(l, q, random.Random(5)), "\n   back:  ", back(l, typed(l, q)))
        raise SystemExit
    if o.cmd == "words":
        found = {}
        for l in ("hy", "ka"):
            qs = lang_data(CODES[l])[1]
            true = ["".join(MARKS.get(c, c) for c in q).lower().split() for q in qs]
            same = lambda x: sum(a == b for q, t in zip(true, x) for a, b in zip(q, back(l, t).lower().split()))
            found[l] = {"words": sum(map(len, true)), "one spelling for everybody": same([typed(l, q) for q in qs]), "every writer in their own way": same([typed(l, q, random.Random(1000 + i)) for i, q in enumerate(qs)])}
        (H / "out/typed").mkdir(parents=True, exist_ok=True)
        (H / "out/typed/words.json").write_text(json.dumps(found, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(found)
        raise SystemExit
    for name in o.models.split(","):
        folder, qp, dp = (o.path, *o.prefix.split("|")) if o.path else MODELS[name]
        m, res = load_model(folder), {"model": name}
        for l in o.langs.split(","):
            docs, qs, gold = lang_data(CODES[l])
            seen = {}

            def r(d, q):  # every set of passages is read once; "rank" keeps the place of the right passage for each of the 900 questions
                if id(d) not in seen:
                    seen[id(d)] = encode(m, dp, d)
                p = places(encode(m, qp, q), seen[id(d)], gold)
                return {**{k: v for k, v in metrics(p).items() if k != "mrr@10"}, "rank": " ".join(map(str, p.tolist()))}
            t = [typed(l, q) for q in qs]
            res[l] = {"as in the test set": r(docs, qs), "as people type": r(docs, t)}
            if l != "kk":
                res[l]["typed, then turned back by a rule"] = r(docs, [back(l, q) for q in t])
            if l != "uz":
                ways = [typed(l, q, random.Random(1000 + i)) for i, q in enumerate(qs)]  # 900 writers, everyone with a spelling of their own
                res[l]["every writer in their own way"] = r(docs, ways)
                if l != "kk":
                    res[l]["every writer in their own way, then turned back by a rule"] = r(docs, [back(l, q) for q in ways])
            if l == "uz":
                cyr = [uz_cyrillic(d) for d in docs]
                res[l] |= {"latin question, cyrillic passages": r(cyr, qs), "cyrillic question, cyrillic passages": r(cyr, t), "latin question without apostrophes": r(docs, [re.sub(f"[{APO}]", "", q) for q in qs])}
        out = H / f"out/typed/{name}.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        old = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
        out.write_text(json.dumps({**old, **res}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        for l in o.langs.split(","):
            print(f"{name:36} {l}", {k: (v["hit@1"], v["ndcg@10"]) for k, v in res[l].items()}, flush=True)
