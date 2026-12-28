#!/usr/bin/env python3
"""Counts every table of the report again. Standard library only.

    python3 count.py             our runs, raw/
    python3 count.py my-raw      your own repeat, after check.py my-raw/tasks/*.jsonl"""
import csv
import json
import re
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
from translate_keys import translate

RAW = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE / "raw"
SCORES = (HERE if RAW == HERE / "raw" else RAW) / "tasks-results.json"
NAMES = {"iq3": "GSQ-RCO IQ3_XXS", "iq2": "GSQ-RCO IQ2_XS", "q4": "official INT4 Q4_K"}


def load(p):
    return translate(json.loads(p.read_text(encoding="utf-8")))


def whole(paths):
    """The steps whose server started and answered."""
    return [p for p in paths if p.exists() and load(p).get("requests")]


def table(title, head, rows):
    print(f"\n## {title}\n\n| " + " | ".join(head) + " |\n|" + "---|" * len(head))
    for r in rows:
        print("| " + " | ".join("" if x is None else str(x) for x in r) + " |")


def gen(q):
    return (q.get("timings") or {}).get("predicted_per_second")


def one(x, d=1):
    return None if x is None else f"{x:,.{d}f}"


rows = []
for m in NAMES:
    p = RAW / "asis" / m / "step.json"
    if p.exists():
        d = load(p)
        if not d["start"]["ok"]:
            rows.append([NAMES[m], "did not start", d["start"].get("why")])
            continue
        layers = next((x.split("offloaded ")[1].split(" layers")[0] for x in d["log_lines"] if "offloaded" in x), "?")
        a, b = d["requests"]
        rows.append([NAMES[m], layers, f"{d['window']:,}", one(gen(a)), one(gen(b)), one(a["first_answer_token_s"]), one(b["first_answer_token_s"]), d["gpu_whole_step"]["peak_vram_mib"]])
table("No flags at all: llama-server -m FILE", ["file", "layers on the card", "window it chose", "tok/s, 1st answer", "tok/s, 2nd answer", "first word, s", "first word, s", "peak VRAM, MiB"], rows)

rows = [[NAMES[d["model"]], d["kv"], "with the drafter" if d["flags"] else "", f"{d['largest_window']:,}", max((x["vram_mib"] for x in d["probes"] if x["ok"]), default=None)]
        for d in map(load, sorted((RAW / "fit").glob("*.json")))]
table("Largest window with every layer on the card (steps of 8,192)", ["file", "cache", "", "window", "VRAM, MiB"], rows)

book = {x["window"]: x["tokens_of_the_book"] for x in load(RAW / "book-tokens.json")} if (RAW / "book-tokens.json").exists() else {}
for stage, title in (("ladder", "The window filled with a novel"), ("draft", "The same with the DFlash-2 drafter"), ("control", "Two steps of Muse Glimmer run again after the downloads (raw/control)")):
    rows = []
    for p in sorted((RAW / stage).glob("iq*/step.json"), key=lambda p: (p.parent.name.split("-")[:2], int(p.parent.name.split("-")[-1]))):
        m, kv, n = p.parent.name.split("-")
        d = load(p)
        q = {x["name"]: x for x in d.get("requests", [])}
        if "needle" not in q:
            rows.append([NAMES[m], kv, f"{int(n):,}", "did not start"])
            continue
        a = q["needle"]
        t = a.get("timings") or {}
        rows.append([NAMES[m], kv, f"{int(n):,}", f"{t.get('prompt_n', 0):,}", f"{book[int(n)]:,}" if int(n) in book else None, one(t.get("prompt_per_second"), 0), one(a.get("first_token_s")), "yes" if a.get("found") else "no",
                     one(gen(q["short 2"])), one(gen(q["retelling"])), one(gen(q["json"])), d["gpu_whole_step"]["peak_vram_mib"]])
    if rows:
        table(title, ["file", "cache", "window", "tokens of the request", "of them the book", "read, tok/s", "first token, s", "line found", "no document, tok/s", "retelling, tok/s", "JSON, tok/s", "peak VRAM, MiB"], rows)

scores = {x["model"]: x for x in load(SCORES)} if SCORES.exists() else {}
rows = []
for p in sorted((RAW / "tasks").glob("*.jsonl")):
    with open(p, encoding="utf-8", newline="\n") as f:
        recs = [r for r in map(json.loads, f) if "response" in r]
    warm = [r for r in recs if r["temperature"] > 0]
    if not warm:
        continue
    total = [r["response"]["usage"]["completion_tokens"] for r in warm]
    runs = scores.get(p.stem, {}).get("runs", {})
    rows.append([p.stem, len(recs), ", ".join(f"{v['rules_passed']}" for v in runs.values()), len(warm), one(st.median(total), 0), one(st.median(r.get("think_tokens") or 0 for r in warm), 0),
                 one(st.median(r["wall_s"] for r in warm)), one(max(r["wall_s"] for r in warm)), sum(r["response"]["choices"][0]["finish_reason"] == "length" for r in recs)])
if rows:
    table("Twenty everyday tasks in Russian, rules kept of 64", ["model and effort", "answers, the control included", "rules kept, run by run, the control last", "answers at temperature 1.0", "tokens per answer, median of these", "of them thinking", "seconds per answer, median of these", "slowest of these, s", "cut"], rows)

rows = []
for name, who in (("iq3-low", "Muse Glimmer"), ("iq2-low", "Muse Glimmer"), ("iq2-low-draft", "Muse Glimmer"), ("iq2-low-draft4", "Muse Glimmer"), ("q4-low", "Muse Glimmer"), ("iq3-medium", "Muse Glimmer"),
                  ("iq3-high", "Muse Glimmer"), ("iq3-xhigh", "Muse Glimmer"), ("qwen4-low", "Qwen4"), ("qwen4-default", "Qwen4")):
    if name in scores:
        runs = scores[name]["runs"].values()
        warm = [r for r in runs if r["temperature"] > 0]
        rows.append([name, len(warm), *(f"{sum(r[a] for r in warm)} of {sum(r[b] for r in warm)}" for a, b in (("rules_passed", "rules_total"), ("tasks_full", "tasks_total"))),
                     sum(r["tool_calls_valid"] for r in runs), sum(r["tool_tasks"] for r in runs), who])
if rows:
    muse = [r for r in rows if r[-1] == "Muse Glimmer"]
    draft = [r for r in muse if "-draft" in r[0]]
    if draft:
        rows.append(["the runs with the drafter", "", "", "", sum(r[4] for r in draft), sum(r[5] for r in draft), ""])
    rows.append(["all runs of Muse Glimmer", "", "", "", sum(r[4] for r in muse), sum(r[5] for r in muse), ""])
    table("The same tasks added up", ["model and effort", "runs at temperature 1.0", "rules kept in these runs", "tasks without a broken rule", "valid tool calls, the control included", "of", ""], [r[:-1] + [""] for r in rows])

rows = []
for p in sorted((RAW / "starts").glob("*.log")):
    t = p.read_text(encoding="utf-8", errors="replace")
    a = re.search(r"offloaded (\d+/\d+) layers", t)
    if a:
        rows.append([p.stem, a[1], *(f"{int(x[1]):,}" if x else "" for x in (re.search(r"n_ctx_seq\s*=\s*(\d+)", t), re.search(r"CUDA0 model buffer size\s*=\s*(\d+)", t)))])
if rows:
    table("The servers behind the tasks and the contracts (raw/starts)", ["run", "layers on the card", "window", "weights on the card, MiB"], rows)

rows = []
for p in sorted((RAW / "kv").glob("*.json")):
    model, kv = p.stem.rsplit("-", 1)
    for r in load(p):
        rows.append([model, kv, f"{r['n_depth']:,}", "read" if r["n_prompt"] else "write", one(r["avg_ts"]), one(r["stddev_ts"], 2)])
if rows:
    table("llama-bench: speed by cache type and depth, three repetitions", ["model", "cache", "tokens before", "what", "tok/s", "std"], rows)


def lines(p):
    with open(p, encoding="utf-8", newline="\n") as f:
        return [translate(json.loads(x)) for x in f]


rows = []
for name in ("iq2-low", "iq2-low-draft", "iq2-low-draft4"):
    p = RAW / "tasks" / f"{name}.jsonl"
    if p.exists():
        recs = [r for r in lines(p) if "response" in r]
        row = [name, len(recs), one(sum(r["wall_s"] for r in recs))]
        for want in (True, False):
            t = [r["response"]["timings"] for r in recs if bool(r["response"]["choices"][0]["message"].get("tool_calls")) == want]
            row += [len(t), one(sum(x["predicted_n"] for x in t) / sum(x["predicted_ms"] for x in t) * 1000)]
        a, n = (sum(r["response"]["timings"].get(k, 0) for r in recs) for k in ("draft_n_accepted", "draft_n"))
        rows.append(row + [one(100 * a / n) if n else None])
if rows:
    table("The drafter on the everyday tasks", ["run", "answers", "seconds for all", "tool calls", "tok/s", "text answers", "tok/s", "draft tokens accepted, %"], rows)

rows = []
for p in sorted(whole((RAW / "draft-n").glob("*/step.json")), key=lambda p: [int(x) for x in re.findall(r"\d+", p.parent.name)[2:]]):
    q = {x["name"]: x for x in load(p)["requests"]}
    win, n = re.findall(r"\d+", p.parent.name)[2:]
    rows.append([f"{int(win):,}", n, one(gen(q["short 2"])), one(gen(q["retelling"])), one(gen(q["json"]))])
if rows:
    table("How many draft tokens at a time, IQ2_XS", ["window", "--spec-draft-n-max", "no document, tok/s", "retelling, tok/s", "JSON, tok/s"], rows)

rows, quiz = [], {}
for p in sorted((RAW / "terms").glob("*.jsonl")):
    recs = [r for r in lines(p) if "answer" in r]
    if not recs:
        continue
    quiz[p.stem] = {(r["service"], r["name"]): r for r in recs}
    first = list({r["service"]: r["seconds"] for r in reversed(recs)}.values())          # the first question to each document: the server still has to read it
    rows.append([p.stem, len(recs), sum(r["right_first"] for r in recs), sum(r["right_in_three"] for r in recs), one(st.median(r["seconds"] for r in recs)), f"{one(min(first))} to {one(max(first))}", one(sum(r["seconds"] for r in recs)),
                 one(st.median(r["tokens"] for r in recs)), f"{max(r['prompt_tokens'] for r in recs):,}"])
if rows:
    table("84 questions to the terms of eight services", ["model and effort", "questions", "right passage named first", "among the three named", "seconds, median", "first question to a document, s", "all questions, s", "tokens per answer, median", "prompt, up to tokens"], rows)

rows = []
for a, b in (("iq3-low", "iq2-low"), ("iq3-low", "q4-low"), ("iq3-low", "qwen4-low"), ("qwen4-low", "qwen4-off")):
    if a in quiz and b in quiz:
        x, y = quiz[a], quiz[b]
        ok = [(x[k]["right_first"], y[k]["right_first"]) for k in x]
        rows.append([f"{a} and {b}", sum(x[k]["named"][:1] == y[k]["named"][:1] for k in x), sum(p == q for p, q in ok), *(ok.count(v) for v in ((True, True), (True, False), (False, True), (False, False)))])
if rows:
    table("The same questions, two runs side by side", ["runs", "same first passage", "same outcome", "both right first", "only the first run", "only the second", "neither"], rows)

def novel(p):
    d = load(p)
    q = {x["name"]: x for x in d["requests"]}
    mem = [d[k] for k in ("memory_after_load", "memory_after_read", "memory_after_requests") if d.get(k)]
    a = q["needle"]
    return [f"{d['max_context']:,}", f"{a['timings']['prompt_n']:,}", one(a["timings"]["prompt_per_second"], 0), one(a["client_ttft_s"]), "yes" if "7341" in a["text"] else "no",
                 *(one(gen(q[k])) for k in ("short2", "summary", "json")), max(m["gpu"]["vram_used_mib"] for m in mem),
                 one(max(sum(x["rss_mib"] for x in m["processes"]) for m in mem) / 1024), one(min(m["host"]["MemAvailable_mib"] for m in mem) / 1024)]


QHEAD = ["window", "tokens read", "read, tok/s", "first token, s", "line found", "no document, tok/s", "retelling, tok/s", "JSON, tok/s", "VRAM, MiB", "memory of the server, GiB", "free memory left, GiB"]
rows = [novel(p) for p in sorted(whole((RAW / "qwen4-ladder/mtp").glob("ctx*/step.json")), key=lambda p: int(p.parent.name[3:]))]
if rows:
    table("Qwen4-35B-A3B in Basalt 0.7.2 with its MTP drafter, the same novel", QHEAD, rows)

rows = [[p.parts[-4][-1], *novel(p)] for p in sorted(whole((RAW / "control").glob("qwen4-*/mtp/ctx*/step.json")), key=lambda p: (int(p.parent.name[3:]), p.parts[-4]))]
if rows:
    table("Two steps of Qwen4 run again in the evening (raw/control/qwen4-1, qwen4-2)", ["repeat", *QHEAD], rows)

OURS = HERE / "raw"
if RAW == OURS:                                                       # what repeat.sh quick gave us from a fresh copy
    pairs = [(p.stem, p, OURS / p.stem.split("-", 1)[0] / f"{p.stem.split('-', 1)[1]}.jsonl") for p in sorted((OURS / "repeat").glob("*.jsonl"))]
    title = "The same request a second time (raw/repeat): how many answers came out the same"
else:                                                                 # your repeat against our records
    pairs = [(f"{k}-{p.stem}", p, OURS / k / p.name) for k in ("tasks", "terms") for p in sorted((RAW / k).glob("*.jsonl")) if (OURS / k / p.name).exists()]
    title = "This repeat against our records, request by request"


def said(r):
    m = r["response"]["choices"][0]["message"]
    return json.dumps([m.get("content"), [t["function"] for t in m.get("tool_calls") or []]], ensure_ascii=False)


rows = []
for name, new, old in pairs:
    if name.startswith("tasks-"):
        old = {(r["task"], r["seed"], r["temperature"]): said(r) for r in lines(old) if "response" in r}
        pair = [(said(r), old[r["task"], r["seed"], r["temperature"]]) for r in lines(new) if "response" in r and (r["task"], r["seed"], r["temperature"]) in old]
        rows.append([name, len(pair), sum(a == b for a, b in pair), None, None, None])
    else:
        old = {(r["service"], r["name"]): r for r in lines(old) if "answer" in r}
        pair = [(r, old[r["service"], r["name"]]) for r in lines(new) if "answer" in r]
        rows.append([name, len(pair), sum(a["answer"] == b["answer"] for a, b in pair), sum(a["named"][:1] == b["named"][:1] for a, b in pair), sum(a["right_first"] for a, b in pair), sum(a["right_in_three"] for a, b in pair)])
if rows:
    table(title, ["run", "answers", "the same to the letter", "same first passage", "right first in the repeat", "among three in the repeat"], rows)

seen = {}
for p in sorted(RAW.glob("ram*.csv")):
    with open(p, encoding="utf-8") as f:
        for x in csv.DictReader(f):
            seen.setdefault((x["model"] or x["program"], x["window"]), []).append(x)
if seen:
    table("System memory of the server process, every two seconds (raw/ram*.csv)", ["model file", "window", "at the end, GiB", "of it its own, without pages of the model file, GiB", "peak while loading included, GiB", "free memory left, GiB", "samples"],
          [[m, f"{int(w):,}" if w else "", *(one(st.median(f(x) for x in v[-6:]) / 1024) for f in (lambda x: int(x["rss_mib"]), lambda x: int(x["anon_mib"]) + int(x["shm_mib"]))),
            one(max(int(x["rss_mib"]) for x in v) / 1024), one(min(int(x["free_mib"]) for x in v) / 1024), len(v)] for (m, w), v in seen.items() if m.endswith((".gguf", ".basalt"))])

rows = []
for name in ("main", "drafter"):
    for p in whole([RAW / "page" / name / "step.json"]):
        d = load(p)
        q = {x["name"]: x for x in d["requests"]}
        a = q["needle"]
        layers = next((x.split("offloaded ")[1].split(" layers")[0] for x in d["log_lines"] if "offloaded" in x), "?")
        t = d["tasks"]
        rows.append([name, NAMES[d["model"]], layers, f"{d['window']:,}", "yes" if d["same_prompt_as_with_the_level_in_the_request"] else "no", f"{a['timings']['prompt_n']:,}", one(a["first_token_s"]), "yes" if a["found"] else "no",
                     *(one(gen(q[k])) for k in ("short 2", "retelling", "json")), d["gpu_whole_step"]["peak_vram_mib"], f"{t['rules_passed']} of {t['rules_total']}", f"{t['valid_tool_calls']} of {t['tool_tasks']}"])
if rows:
    table("The two commands of the write-up, word for word, a check of its own (page-commands.sh)", ["command", "file", "layers on the card", "window", "same prompt as with the level in the request", "tokens of the request", "first token, s", "line found", "no document, tok/s", "retelling, tok/s",
          "JSON, tok/s", "peak VRAM, MiB", "rules kept, temperature 0", "valid tool calls"], rows)

rows = []
for p in sorted(whole((RAW / "control").glob("iq*/step.json"))):
    if not whole([RAW / "ladder" / p.parent.name / "step.json"]):
        continue
    x, y = ({k["name"]: k for k in load(z)["requests"]} for z in (RAW / "ladder" / p.parent.name / "step.json", p))
    rows.append([p.parent.name, *(f"{one(a)} / {one(b)}" for a, b in ((x["needle"]["timings"]["prompt_per_second"], y["needle"]["timings"]["prompt_per_second"]), *((gen(x[k]), gen(y[k])) for k in ("short 2", "retelling", "json"))))])
if rows:
    table("Control: during the downloads / after them", ["step", "read, tok/s", "no document, tok/s", "retelling, tok/s", "JSON, tok/s"], rows)
