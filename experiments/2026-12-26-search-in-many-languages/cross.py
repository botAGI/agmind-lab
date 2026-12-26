#!/usr/bin/env python3
"""Questions in one language, passages in another, on Belebele (the same passages and questions in every language).

  python cross.py --models multilingual-e5-small,bge-m3

1. Matrix question language × passage language for Russian, English, Armenian, Georgian, Kazakh, Uzbek.
2. Uzbek in two alphabets: the questions and the passages as they are (Latin) and rewritten by rule into Cyrillic.
3. Georgian and Armenian questions typed in Latin letters, by the usual national romanisation.
Output: out/cross/<model>.json, nDCG@10 and hit@1 for every pair.
"""
import argparse
import json
import re

from bench_languages import H, MODELS, encode, lang_data, load_model, metrics, places

LANGS = {"ru": "rus_Cyrl", "en": "eng_Latn", "hy": "hye_Armn", "ka": "kat_Geor", "kk": "kaz_Cyrl", "uz": "uzn_Latn"}
APO = "ʻʼ‘’'`´"
UZ = {"sh": "ш", "ch": "ч", "yo": "ё", "yu": "ю", "ya": "я", "ye": "е", "a": "а", "b": "б", "d": "д", "f": "ф", "g": "г", "h": "ҳ", "i": "и", "j": "ж", "k": "к", "l": "л",
      "m": "м", "n": "н", "o": "о", "p": "п", "q": "қ", "r": "р", "s": "с", "t": "т", "u": "у", "v": "в", "x": "х", "y": "й", "z": "з", "c": "к", "w": "в"}
KA = dict(zip("აბგდევზთიკლმნოპჟრსტუფქღყშჩცძწჭხჯჰ", "a b g d e v z t i k l m n o p zh r s t u p k gh q sh ch ts dz ts ch kh j h".split()))
HY = dict(zip("աբգդեզէըթժիլխծկհձղճմյնշոչպջռսվտրցւփքօֆև", "a b g d e z e y t zh i l kh ts k h dz gh ch m y n sh o ch p j r s v t r ts v p k o f ev".split()))


def case(src, dst):
    return dst.upper() if len(src) == 1 and src.isupper() and len(dst) == 1 else dst.capitalize() if src[:1].isupper() else dst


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
            out.append(case(one, "э" if not prev.isalpha() or prev in "aeiouўo" else "е"))
        elif one in APO and prev.isalpha():
            out.append("ъ")
        else:
            out.append(case(one, UZ[one.lower()]) if one.lower() in UZ else one)
        i += 1
    return "".join(out)


def latin(t, table):
    t = t.replace("ու", "u").replace("Ու", "U").replace("ՈՒ", "U") if table is HY else t
    return "".join(case(c, table[c.lower()]) if c.lower() in table else {"։": ".", "՞": "", "՛": "", "՜": "", "՝": ","}.get(c, c) for c in t)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--models", required=True)
    a.add_argument("--path", default="")
    a.add_argument("--prefix", default="|")
    a.add_argument("--show", action="store_true")
    o = a.parse_args()
    data = {k: lang_data(v) for k, v in LANGS.items()}
    if o.show:
        print(data["uz"][1][3], "→", uz_cyrillic(data["uz"][1][3])); print(data["uz"][0][5][:300], "→", uz_cyrillic(data["uz"][0][5][:300]))
        print(data["ka"][1][3], "→", latin(data["ka"][1][3], KA)); print(data["hy"][1][3], "→", latin(data["hy"][1][3], HY))
        raise SystemExit
    gold = data["ru"][2]
    assert all((d[2] == gold).all() for d in data.values()), "the order of questions differs"
    for name in o.models.split(","):
        folder, qp, dp = (o.path, *o.prefix.split("|")) if o.path else MODELS[name]
        m = load_model(folder)
        seen = {}

        def vec(prefix, texts):  # every set of texts is read once
            k = (prefix, id(texts))
            if k not in seen:
                seen[k] = (texts, encode(m, prefix, texts))
            return seen[k][1]

        def r(docs, qs):  # "rank" keeps the place of the right passage for each of the 900 questions
            p = places(vec(qp, qs), vec(dp, docs), gold)
            return {**{k: v for k, v in metrics(p).items() if k in ("hit@1", "ndcg@10")}, "rank": " ".join(map(str, p.tolist()))}

        res = {"model": name, "questions → passages": {f"{x} → {y}": r(data[y][0], data[x][1]) for x in LANGS for y in LANGS}}
        lat_d, lat_q = data["uz"][0], data["uz"][1]
        cyr_d, cyr_q = [uz_cyrillic(t) for t in lat_d], [uz_cyrillic(t) for t in lat_q]
        res["uzbek alphabets"] = {"latin → latin": r(lat_d, lat_q), "cyrillic → latin": r(lat_d, cyr_q), "latin → cyrillic": r(cyr_d, lat_q), "cyrillic → cyrillic": r(cyr_d, cyr_q)}
        res["questions in latin letters"] = {"ka": r(data["ka"][0], [latin(t, KA) for t in data["ka"][1]]), "hy": r(data["hy"][0], [latin(t, HY) for t in data["hy"][1]])}
        out = H / f"out/cross/{name}.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        g = lambda d: {k: v["ndcg@10"] for k, v in d.items()}
        print(name, {k: v for k, v in g(res["questions → passages"]).items() if k.split(" → ")[0] in ("ru", "kk") or k.split(" → ")[0] == k.split(" → ")[1]}, "\n   ", g(res["uzbek alphabets"]), g(res["questions in latin letters"]), flush=True)
