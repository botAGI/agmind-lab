"""Print minutes, sizes, memory and speeds of the article from the records, no packages needed. Usage: python3 count.py
The scores are counted in ../2026-12-26-search-in-many-languages: python3 count.py page hy (ka, kk, uz)."""
import json
import pathlib
import re

R = pathlib.Path(__file__).parent / "results"
print("training")
for p in sorted(R.glob("*/train.json")):
    d = json.loads(p.read_text(encoding="utf-8"))
    log = p.parent / "log.txt"
    peak = re.findall(r"peak ([\d.]+) GiB", log.read_text(encoding="utf-8")) if log.exists() else []
    print(f"  {d['name']:12} {len(d['layers'])} layers, {d['parameters'] / 1e6:.1f}M parameters, {d['seconds'] / 60:.1f} minutes, {d['steps']} steps: {d['steps'] // d['epochs'] * d['batch']} pairs of {d['pairs']} in each of {d['epochs']} epochs, chance of a query to go as people type it {100 * d.get('typed_share', 0):.0f} %" + (f", peak memory {peak[-1]} GiB" if peak else ""))
print("the teacher read 400,000 texts, seconds")
for l in ("hy", "ka", "kk", "uz"):
    f = [p for p in (R / f"{l}-6l-typed/teacher.txt", R / f"{l}-6l-typed/log.txt") if p.exists()]
    print(f"  {l} {re.search(r'read 400000 texts in ([0-9]+) s', f[0].read_text(encoding='utf-8'))[1]}")
print("speed, passages a second on eight processor threads | on the card | milliseconds per question on the processor")
by = {}
for p in sorted((R / "speed").glob("*.json")):
    d = json.loads(p.read_text(encoding="utf-8"))
    by.setdefault(d["language"], {})[d["model"].split("/")[-1].split("__")[-1]] = d
for l, m in by.items():
    print(" ", l)
    for n, d in m.items():
        print(f"    {n:28} {d['cpu']['passages_per_s']:6.1f} | {d['cuda']['passages_per_s']:7.1f} | {d['cpu']['ms_per_question']}")
    own = next(d for n, d in m.items() if n.endswith("-typed"))["cpu"]["passages_per_s"]
    print(f"    ours against bge-m3 {own / m['bge-m3']['cpu']['passages_per_s']:.1f} times, against multilingual-e5-small {own / m['multilingual-e5-small']['cpu']['passages_per_s']:.1f} times")
