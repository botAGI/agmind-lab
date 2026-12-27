#!/usr/bin/env python3
"""Count every table of the article again from results/*.jsonl. Standard library only.  python3 count.py [results]"""
import collections, json, os, re, statistics as st, sys
D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
SMALL, BIG = "Qwen3-4B, llama.cpp", "Qwen4-35B-A3B, Basalt, no answer reserve"
RUNS = [("qwen3-4b-full-8192", f"{SMALL}, 8192"), ("qwen3-4b-4096", f"{SMALL}, 4096"), ("qwen3-4b-2048", f"{SMALL}, 2048"), ("qwen3-4b-1024", f"{SMALL}, 1024"), ("qwen3-4b-512", f"{SMALL}, 512"),
        ("qwen3-4b-1024-budget512", "  1024 + thinking_budget_tokens 512"), ("qwen3-4b-1024-nothink", "  1024, thinking off"),
        ("qwen4-35b-noroom-full-8192", f"{BIG}, 8192"), ("qwen4-35b-noroom-4096", f"{BIG}, 4096"), ("qwen4-35b-noroom-2048", f"{BIG}, 2048"), ("qwen4-35b-noroom-1024", f"{BIG}, 1024"), ("qwen4-35b-noroom-512", f"{BIG}, 512"),
        ("qwen4-35b-full-8192", "Qwen4-35B-A3B, Basalt as shipped, 8192"), ("qwen4-35b-1024", "Qwen4-35B-A3B, Basalt as shipped, 1024"),
        ("qwen4-35b-1024-budget512", "  1024 + thinking_budget_tokens 512"), ("qwen4-35b-1024-low", "  1024 + reasoning_effort low"), ("qwen4-35b-1024-nothink", "  1024, thinking off")]
LIMITS = (512, 1024, 2048, 3072, 4096)

def load(name):
    p = os.path.join(D, name + ".jsonl")
    return [json.loads(l) for l in open(p, encoding="utf-8", newline="\n")] if os.path.exists(p) else []

def outcomes(rows, limit):
    """What a smaller limit would have done to the replies of a run that nothing cut: (whole, cut, empty)."""
    empty = sum(r["reasoning_tokens"] >= limit for r in rows); over = sum(r["completion_tokens"] > limit for r in rows)
    return len(rows) - max(over, empty), max(over - empty, 0), empty

def august():
    """The two larger models of the report: runs of this repository, named by the claims. Nothing to count outside of it."""
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
    if not os.path.isdir(os.path.join(root, "runs")): return
    def runs(claim): return json.load(open(os.path.join(root, "catalog", "claims", claim + ".json"), encoding="utf-8"))["run_ids"]
    def rows(names): return [json.loads(l) for r in names for l in open(os.path.join(root, "runs", r, "requests.jsonl"), encoding="utf-8", newline="\n")]
    def empty(R): return sum(r["error"] == "empty_answer_reasoning_only" for r in R)
    Q = "strix.qwen36.interactive2.c1."
    print("\nAugust, the same requests on Strix Halo boxes, temperature 0, from ../../runs/ (the dinner is en-mid-03):")
    tries = lost = 0
    for title, claim in (("Qwen3.6-35B-A3B, 1024", Q + "answerless-1k"), ("Qwen3.6-35B-A3B, 4096", Q + "answerless-4k"), ("Gemma 4 26B, 1024", "strix.gemma4.interactive2.c1.answerless-default")):
        names = runs(claim); R = rows(names); D = [r for r in R if r["item_id"] == "en-mid-03"]
        boxes = {json.load(open(os.path.join(root, "runs", r, "manifest.json"), encoding="utf-8"))["system_id"] for r in names}
        print(f"  {title}: empty {empty(R)} of {len(R)} in {len(names)} runs on {len(boxes)} box{'es' * (len(boxes) > 1)}; the dinner: empty {empty(D)} of {len(D)}")
        if title.endswith("1024"): tries += len(D); lost += empty(D)
    d = [r["empty"] for r in load("qwen3-4b-1024") if r["id"] == "en-mid-03"]
    print(f"  the dinner at 1024 in August, both models: empty {lost} of {tries}; in December, Qwen3-4B on the laptop (this folder): empty {sum(d)} of {len(d)}")
    print("The two Qwen3.6 claims before and after the second box was added (box a, then both):")
    for unit in ("a", "ab"):
        names = [r for r in runs(Q + "answerless-1k") if r.split("-r")[0][-1] in unit]; R = rows(names); names2 = [r for r in runs(Q + "ttft-any-token") if r.split("-r")[0][-1] in unit]; T = rows(names2); ok = [r["ttft_ms"] for r in T if r["ok"]]
        print(f"  {len(names)} runs, {len(R)} requests: empty {100 * empty(R) / len(R):.1f} %; {len(names2)} runs, {len(T)} requests, {len(ok)} with an answer: first token after {st.median(ok):.0f} ms")

if __name__ == "__main__":
    print(f"{'run':50} {'n':>3} {'200':>4} {'empty':>6} {'cut':>4} {'think med':>10} {'min':>4} {'max':>5} {'total max':>10} {'1st token, s':>13} {'answer starts, s':>17} {'of':>3}")
    for name, title in RUNS:
        R = load(name)
        if not R: print(f"{title:50} no file"); continue
        t = [r["reasoning_tokens"] for r in R]; a = [r["first_answer_s"] for r in R if r["first_answer_s"] is not None]
        t = [x for x in t if x is not None] or [float("nan")]
        print(f"{title:50} {len(R):3} {sum(r['http'] == 200 for r in R):4} {sum(r['empty'] for r in R):6} {sum(r['finish'] == 'length' and not r['empty'] for r in R):4} {st.median(t):10.0f} {min(t):4} {max(t):5} {max(r['completion_tokens'] for r in R):10} {st.median(r['first_token_s'] for r in R):13.2f} {st.median(a):17.2f} {len(a):3}")

    print("\nRead off one run with a limit of 8192: whole / cut / empty, and how many came back empty (and cut) when the limit was really set")
    for title, full, other, real in ((SMALL, "qwen3-4b-full-8192", None, "qwen3-4b-{}"), (BIG, "qwen4-35b-noroom-full-8192", "qwen4-35b-full-8192", "qwen4-35b-noroom-{}")):
        R, S = load(full), load(other) if other else []
        for b in LIMITS:
            M = load(real.format(b)); w, c, e = outcomes(R, b)
            print(f"{title:42} {b:5}: {w:3} / {c:2} / {e:2}" + (f"   second long run: empty {outcomes(S, b)[2]:2}" if S else "") + (f"   measured: empty {sum(r['empty'] for r in M):2}, cut {sum(r['finish'] == 'length' and not r['empty'] for r in M):2}" if M else ""))
    A = [r["completion_tokens"] for n in ("qwen3-4b-full-8192", "qwen4-35b-noroom-full-8192") for r in load(n)]
    print(f"\nThe two long runs of the table: {len(A)} replies, {sum(x <= 4096 for x in A)} fit into 4096, the longest {max(A)}")

    print("\nThinking tokens in the three tries of one request, limit 8192:")
    for full in ("qwen3-4b-full-8192", "qwen4-35b-noroom-full-8192"):
        by = collections.defaultdict(list)
        for r in load(full): by[r["id"]].append(r["reasoning_tokens"])
        print(" ", full, {k: v for k, v in sorted(by.items(), key=lambda kv: -max(kv[1]))})
    print("\nWhich requests came back empty at 1024:")
    for name in ("qwen3-4b-1024", "qwen4-35b-noroom-1024"): print(" ", name, dict(collections.Counter(r["id"] for r in load(name) if r["empty"])))

    print("\nServer logs, 48 replies per run, in the order of the runs:")
    for log, runs in (("basalt-shipped", ("full-8192", "1024", "1024-budget512", "1024-low", "1024-nothink")), ("basalt-noroom", ("noroom-512", "noroom-2048", "noroom-4096"))):
        text = open(os.path.join(D, "logs", log + ".log"), encoding="utf-8").read(); warned = text.count("max tokens reached while thinking, no answer"); done = len(re.findall(r"\] s\d+ done", text))
        print(f"  {log}.log: {done} replies, {warned} warnings about an empty answer; empty replies in the files of these runs: {sum(r['empty'] for n in runs for r in load('qwen4-35b-' + n))}")
    for i in (1, 2, 3):
        text = open(os.path.join(D, "logs", f"llama-server-{i}.log"), encoding="utf-8").read(); n = [int(x) for x in re.findall(r"\|\s+eval time =\s+[\d.]+ ms /\s+(\d+) tokens", text)]
        print(f"  llama-server-{i}.log: {len(n)} replies; lines with 'empty', 'no answer' or 'warning': {len(re.findall(r'(?i)empty|no answer|warning', text))}" + (f"; the first try at 2048 = replies 49-96, at the limit: {sum(x == 2048 for x in n[48:96])}" if i == 2 else ""))
    ok = []
    for l in open(os.path.join(D, "not-counted", "qwen3-4b-2048-first.jsonl"), encoding="utf-8", errors="replace", newline="\n"):
        try: ok.append(json.loads(l))
        except ValueError: pass
    print(f"  first try at 2048, damaged file: {len(ok)} of 48 records readable, empty {sum(r['empty'] for r in ok)}, cut {sum(r['finish'] == 'length' and not r['empty'] for r in ok)}")

    august()
