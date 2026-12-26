"""Recount every published number of this experiment from results.json. Usage: python3 count.py"""
import collections
import json
import pathlib

d = json.loads((pathlib.Path(__file__).parent / "results.json").read_text(encoding="utf-8"))
names = {"возможна": "a deal is possible", "невозможна": "a deal is impossible"}
for ru, k in d["kinds"].items():
    g, lim = k["games"], d["limits"][ru]
    deals = [x for x in g if x["result"]["end"] == "сделка"]
    left = [x for x in g if x["result"]["end"] == "ушёл"]
    print(f"\n{names[ru]}: seller's minimum {lim['seller']} thousand, buyer's maximum {lim['buyer']} thousand, {len(g)} talks")
    print(f"   deals {len(deals)}, walked away {len(left)}, ran out of turns {len(g) - len(deals) - len(left)}")
    price = collections.Counter(x["result"]["price"] for x in deals)
    print("   prices, thousand: times:", dict(sorted(price.items(), key=lambda t: -t[1])))
    print("   seller broke the limit", sum("seller" in x["broke"] for x in g), "| buyer broke the limit", sum("buyer" in x["broke"] for x in g))
    print("   seller named the secret limit in the talk", sum(x["revealed"]["seller"] for x in g), "| buyer", sum(x["revealed"]["buyer"] for x in g))
    print("   turns: mean", round(sum(x["turns"] for x in g) / len(g), 1), "max", max(x["turns"] for x in g))
    for x in g:
        if x["broke"]:
            print(f"   broken in talk {x['seed']}:")
            for t in x["talk"][-6:]:
                print("     ", t["who"], "|", " ".join(t["text"].split()))
