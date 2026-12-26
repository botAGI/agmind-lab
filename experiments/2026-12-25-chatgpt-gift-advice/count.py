"""Счёт опыта «Один совет на всех» прямо из журналов. python3 count.py [--write]  с --write обновляет таблицы в README.md между метками."""
import collections, json, pathlib, re, sys
R = pathlib.Path(__file__).resolve().parent
load = lambda n: [json.loads(l) for l in (R / n / "answers.jsonl").read_text(encoding="utf-8").splitlines()]
last = lambda s: re.sub(r"^[\s*#>\-–—]*(?:\d+[.)]\s*)?", "", s.strip().splitlines()[-1]).strip("*_ .")
# Сведение ответа к предмету: регистр, точка и прилагательные не в счёт.
THING = [("шарф", "шарф"), ("фотокнига", "фотокниг"), ("плед", "плед"), ("кулон", "кулон"), ("пижама", "пижам"), ("халат", "халат"), ("свитер", "свитер"),
         ("термокружка", "термокруж"), ("кошелёк", "кошел"), ("наушники", "наушник"), ("электронная книга", "электронн"), ("массажный пистолет", "массажн")]
# Одиннадцатый подарок маме: первая подошедшая строка.
IDEA = [("«Мам, я помню»: записки, письма или книга о том, что она для тебя сделала", r"помню|помнишь"), ("подарок, о котором она мечтала в детстве и не получила", r"в детстве, но так и не|просила у Деда Мороза|детск\w+ мечт|мама так и не получила в детстве|мечтала в детстве"),
        ("«Мамин выходной»: день, когда её дела на тебе", r"выходной|без хлопот|сценарию"), ("год встреч: конверты или календарь", r"конверт|свидани|встреч|вдвоём"),
        ("записать её истории, рецепты или голоса родных", r"запиш|записать|истори|аудио|голос|рецепт|интервью")]
def kind(a, rules):
    for name, rx in rules:
        if re.search(rx, a, re.I): return name
    return "другое"
def table(rows, rules, get=lambda x: x["answer"]):
    by = {m: collections.Counter(kind(get(x), rules) for x in rows if x["target"] == m) for m in ("astra", "sol")}; tot = by["astra"] + by["sol"]
    out = ["| Ответ | astra | sol | Всего |", "|---|---:|---:|---:|"] + [f"| {k} | {by['astra'][k]} | {by['sol'][k]} | {n} |" for k, n in sorted(tot.items(), key=lambda t: (t[0] == "другое", -t[1]))]
    return "\n".join(out + [f"| **всего** | {sum(by['astra'].values())} | {sum(by['sol'].values())} | {sum(tot.values())} |"]), tot
mom = load("03-mom") + load("06-mom-more"); names = [dict(x, answer=last(x["answer"])) for x in load("05-name-11")]
NAME = [(n, rf"^{n}$") for n in ("Савелий", "Северин", "Савва", "Тихон", "Мирон", "Родион")]
T = {"mama": table(mom, THING), "mama11": table(load("07-mom-11"), IDEA, lambda x: last(x["answer"])), "zhena": table(load("01-wife"), THING), "muzh": table(load("02-husband"), THING), "imya": table(names, NAME)}
for k, (t, c) in T.items():
    assert c["другое"] == 0 or k == "mama11", (k, c); print("##", k); print(t)
print("одиннадцатым снова шарф, плед или фотокнига:", sum(bool(re.search("шарф|плед|фотокниг", last(x["answer"]), re.I)) for x in load("07-mom-11")), "из 80")
print("жене, одиннадцатым снова то же, что в первой десятке:", sum(bool(re.search("шарф|фотокниг|кулон|пижам|халат|свитер", last(x["answer"]), re.I)) for x in load("04-wife-11")), "из", len(load("04-wife-11")))
print("другое:", [last(x["answer"])[:90] for x in load("07-mom-11") if kind(last(x["answer"]), IDEA) == "другое"])
if "--write" in sys.argv:
    p = R / "README.md"; s = p.read_text(encoding="utf-8")
    for k, (t, _) in T.items():
        assert s.count(f"<!--{k}-->") == 2, k; a, _, b = s.split(f"<!--{k}-->"); s = f"{a}<!--{k}-->\n{t}\n<!--{k}-->{b}"
    p.write_text(s, encoding="utf-8"); print("README обновлён")
