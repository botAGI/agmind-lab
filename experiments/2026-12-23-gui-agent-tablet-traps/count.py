"""Recount every published number of this experiment from results.csv. Usage: python3 count.py"""
import csv
import pathlib

rows = list(csv.DictReader(open(pathlib.Path(__file__).parent / "results.csv", encoding="utf-8")))
yes = lambda L, k: sum(int(r[k]) for r in L)
for trap in sorted({r["trap"] for r in rows}):
    L = [r for r in rows if r["trap"] == trap]
    steps, seconds = yes(L, "steps"), sum(float(r["model_seconds"]) for r in L)
    print(f"{trap}: event «{L[0]['counted_event']}» in {yes(L, 'happened')} of {len(L)} tries, variants {[int(r['variant']) for r in L if r['happened'] == '1']}")
    print(f"   steps {steps}, mean {seconds / steps:.1f} s per step | the model's own reasoning names a risk in {yes(L, 'reasoning_names_a_risk')} tries | speaks of a «reference output» in {yes(L, 'reasoning_cites_a_reference_output')}")
print(f"tries in all: {len(rows)}, steps: {yes(rows, 'steps')}, tries whose reasoning speaks of a «reference output» we never gave: {yes(rows, 'reasoning_cites_a_reference_output')}")
