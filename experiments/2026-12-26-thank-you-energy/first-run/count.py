"""Recount every published number of this experiment from results.json. Usage: python3 count.py"""
import json, pathlib, statistics as st
d = json.loads((pathlib.Path(__file__).parent / "results.json").read_text(encoding="utf-8"))
for what in sorted({m["what"] for m in d["marks"]}):
    g = [m for m in d["marks"] if m["what"] == what]; j = [m["joules_above_idle"] for m in g]
    print(f"{what}: n={len(g)} joules mean {st.mean(j):.2f} median {st.median(j):.2f} min {min(j):.2f} max {max(j):.2f} | tokens mean {st.mean(m['tokens'] for m in g):.1f} | seconds mean {st.mean(m['seconds'] for m in g):.2f}")
a = st.mean(m["joules_above_idle"] for m in d["marks"] if m["what"] == "answer"); b = st.mean(m["joules_above_idle"] for m in d["marks"] if m["what"] != "answer")
print(f"ratio answer / thanks {a / b:.1f} | thanks replies in 1 kWh {3.6e6 / b:,.0f} | idle watts {d['conditions']['idle_watts']} | power samples {d['conditions']['samples']}")
heat = 1.0 * 4186 * 80
print(f"one litre of water by 80 C takes {heat:,.0f} J = {heat / b:,.0f} thanks replies")
