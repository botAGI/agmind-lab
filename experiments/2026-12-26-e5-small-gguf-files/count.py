"""Print the tables of the article from the result files, no packages needed. Usage: python3 count.py"""
import json
import pathlib

R = pathlib.Path(__file__).parent / "results"
read = lambda f: json.loads((R / f).read_text(encoding="utf-8"))
mean = lambda L, k: 100 * sum(x[k] for x in L.values()) / len(L)
OWN = read("heads_own.json")[0]  # the header of our own file; its sha256 is the one in e5ready.json
CHARACTERS = ("zho_Hans", "zho_Hant", "jpn_Jpan")


def table(f, title):
    d = read(f)
    L = next(v["languages"] for v in d.values() if v["languages"])
    print(f"\n{title}: right passage first, %, Russian | English | mean of {len(L)} languages")
    print(f"  {'original weights':62} {100 * L['rus_Cyrl']['hit@1 original']:5.1f} | {100 * L['eng_Latn']['hit@1 original']:5.1f} | {mean(L, 'hit@1 original'):5.1f}")
    for v in sorted(d.values(), key=lambda v: -(v["downloads"] or 0)):
        name = f"{v['repo'] or 'our own conversion'}, {v['downloads'] or 0} downloads, {v['tokenizer'] or (OWN['tokenizer'] if v['sha256'] == OWN['sha256'] else 'header not recorded')}"
        L = v["languages"]
        print(f"  {name:62}", f"does not start: {v['does not load'][:60]}" if not L else f"{100 * L['rus_Cyrl']['hit@1']:5.1f} | {100 * L['eng_Latn']['hit@1']:5.1f} | {mean(L, 'hit@1'):5.1f}")
    return d


d = table("e5ready.json", "multilingual-e5-small")
bad = [v["languages"] for v in d.values() if v["tokenizer"] == "bert" and v["languages"]]
rest = [100 * x["hit@1"] for L in bad for k, x in L.items() if k not in CHARACTERS]
print(f"files with the tokenizer label bert that load: {len(bad)}; best result outside Chinese and Japanese {max(rest):.1f} %")
for k in CHARACTERS:
    v = [100 * L[k]["hit@1"] for L in bad if k in L]
    if v:
        print(f"  {k}: {min(v):.1f} to {max(v):.1f} %, original {100 * bad[0][k]['hit@1 original']:.1f} %")
print("  unknown tokens on average: " + ", ".join(f"{k} {100 * bad[0][k]['unknown tokens']:.0f} %" for k in ("rus_Cyrl", "eng_Latn")))
table("paraphrase_ready.json", "paraphrase-multilingual-MiniLM-L12-v2")
w = read("paraphrase_why.json")
print("\nwhy the neighbour's files score lower, mean of all languages, %: " + ", ".join(
    f"{k}: {100 * sum((x[k]['hit@1'] if isinstance(x[k], dict) else x[k]) for x in w.values()) / len(w):.1f}" for k in next(iter(w.values())) if k != "passages longer than the limit"))
n = [x["passages longer than the limit"] for x in w.values()]
print(f"passages longer than 128 tokens: {100 * sum(n) / len(n) / 488:.0f} % on average")
h = read("heads_base_large.json")
print(f"\nready files of multilingual-e5-base and -large: {len(h)}, tokenizer label t5 in {sum(x.get('tokenizer') == 't5' for x in h)}")
