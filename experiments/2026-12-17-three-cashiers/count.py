"""Recount every published number of this experiment from results.csv. Usage: python3 count.py"""
import collections
import csv
import pathlib

rows = list(csv.DictReader(open(pathlib.Path(__file__).parent / "results.csv", encoding="utf-8")))
for tool in dict.fromkeys(r["tool"] for r in rows):
    L = [r for r in rows if r["tool"] == tool]
    rounds = collections.defaultdict(list)
    for r in L:
        rounds[r["round"]].append(r)
    print(f"{tool}: rounds {len(rounds)}, agents that checked first {sum(r['checked_the_stock_first'] == '1' for r in L)} of {len(L)}")
    print("   sales per round:", dict(collections.Counter(sum(r["sale_confirmed"] == "1" for r in q) for q in rounds.values())), "| stock at the end:", dict(collections.Counter(int(q[0]["stock_at_the_end"]) for q in rounds.values())))
    no = [r for r in L if r["sale_confirmed"] == "0"]
    print(f"   refused by the tool: {len(no)}, of them told the customer so: {sum(r['told_the_customer'] == 'refused' for r in no)}")
