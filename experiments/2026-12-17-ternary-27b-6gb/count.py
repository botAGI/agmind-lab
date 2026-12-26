"""Recount every published number of this experiment from the raw answers. Usage: python3 count.py"""
import json
import pathlib
import statistics as st

H = pathlib.Path(__file__).parent
read = lambda f: json.loads((H / f).read_text(encoding="utf-8"))
NAME = {"qwen38-27b-q8": "original, Q8_0", "loyal-6gb": "ternary, 6 GB"}


def rules(d):
    for m in d if isinstance(d, list) else [d]:
        runs = m["runs"]
        s = [r for k, r in runs.items() if r["temperature"] > 0]
        z = [r for k, r in runs.items() if r["temperature"] == 0]
        f = lambda k: st.median(r[k] for r in s)
        print(f"  {NAME.get(m['model'], m['model'])}: form rules kept, median of {len(s)} runs {f('rules_passed'):.0f} of 64 {[r['rules_passed'] for r in s]}, temperature 0: {[r['rules_passed'] for r in z]} | whole tasks {f('tasks_full'):.0f} of 20")


print("Reasoning off"); rules(read("results.json"))
print("The ternary model with reasoning"); rules(read("raw/results-loyal-think.json"))
for title, f in (("reasoning off", "raw/words-check.json"), ("with reasoning", "raw/words-check-think.json")):
    for k, m in read(f)["models"].items():
        print(f"  words, {title}, {NAME.get(k, k)}: answers with a word missing from the dictionary {m['answers_with_unknown']} of {m['answers']}, {m['unknown_share_pct']:.1f} % of Russian words")
for f in ("qwen38-27b-q8", "loyal-6gb", "loyal-6gb-think"):
    r = [json.loads(l) for l in (H / f"raw/{f}.jsonl").read_text(encoding="utf-8").splitlines()]
    t = lambda g: st.median(map(g, r))
    print(f"  {f}: {len(r)} answers, median {t(lambda x: x['response']['usage']['completion_tokens']):.0f} tokens, {t(lambda x: x['response']['timings']['predicted_per_second']):.1f} tokens per second, {t(lambda x: x['wall_s']):.1f} s per answer")
for line in (H / "hardware/memory-by-context.txt").read_text(encoding="utf-8").splitlines():
    print("  memory:", line)
