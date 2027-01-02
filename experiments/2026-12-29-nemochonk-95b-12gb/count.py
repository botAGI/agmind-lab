#!/usr/bin/env python3
"""Counts every table of the report again. Standard library only.

    python3 count.py             our runs, raw/
    python3 count.py my-raw      your own repeat (words-found.tsv is made anew by words.py; the table of errors needs errors.tsv from join.py)"""
import csv
import importlib.util
import json
import math
import random
import re
import statistics as st
import sys
import unicodedata
from itertools import combinations
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
RAW = Path(sys.argv[1]).resolve() if __name__ == "__main__" and len(sys.argv) > 1 else HERE / "raw"
LISTS = RAW.parent if RAW.name == "raw" else RAW                        # words-found.tsv, errors.tsv and readings.jsonl of the main runs
OTHER = {"half": "0.5", "cold": "0.1"}                                 # the texts and the tasks once more at another temperature: folders laid out like raw/, each with its own three lists
spec = importlib.util.spec_from_file_location("check", HERE / "check.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)
sys.path.insert(0, str(HERE))
from translate_keys import translate
M, NAME = "nemochonk", "NemoChonk Nano 95B A7B Preview, UD-IQ2_XXS"
SPEC, TEXTS = (json.loads((HERE / n).read_text(encoding="utf-8")) for n in ("tasks.json", "texts.json"))
CYR = re.compile(r"[А-Яа-яЁё]+")
ADDRESS = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+|(?:https?://|www\.)\S+")
GIVEN = {w.lower() for w in re.findall(r"[A-Za-z]+", json.dumps([SPEC, TEXTS], ensure_ascii=False))}
USUAL = {"email", "mail", "usb", "rgb", "led", "ivanov", "pochta", "ru", "com", "example", "vs", "pro", "wi", "fi", "whatsapp", "telegram",
         "bluetooth", "fm", "wildberries", "yandex", "market", "armenia", "persil", "professional", "tefal", "xiaomi", "mi", "band", "redmond", "kz"}       # Latin letters that are normal in a Russian text
START = {"asis/": "no flag at all", "auto/": "-c", "again/auto": "-c", "more/auto": "-c", "cache/": "--moe-cache-fit -c", "again/cache": "--moe-cache-fit -c", "more/cache": "--moe-cache-fit -c", "share/": "--moe-cache-fit --moe-cache-cpu-share 0.8 -c", "tuned/": "size and share of the cache as moe-cache-tune.py advises"}


def lines(p):
    with open(p, encoding="utf-8", newline="\n") as f:
        return [json.loads(x) for x in f]


def load(stage, raw=None):
    p = (raw or RAW) / stage / f"{M}.jsonl"
    return lines(p) if p.exists() else []


def note(stage, raw=None):
    top, _, name = stage.rpartition("/")
    p = (raw or RAW) / top / "server" / f"{M}.{name}.json"
    return translate(json.loads(p.read_text(encoding="utf-8"))) if p.exists() else {}


def tsv(p):
    rows = p.read_text(encoding="utf-8").split("\n") if p.exists() else [""]
    head = rows[0].split("\t")
    return [dict(zip(head, x.split("\t"))) for x in rows[1:] if x]


def table(title, head, rows, about=""):
    if rows:
        print(f"\n## {title}\n" + (f"\n{about}\n" if about else "") + "\n| " + " | ".join(head) + " |\n|" + "---|" * len(head))
        for r in rows:
            print("| " + " | ".join("" if x is None else str(x) for x in r) + " |")


def said(r):
    return re.sub("[\u00ad\u0301\u200b]", "", (check.message(r) or {}).get("content") or "")       # without soft hyphens and stress marks inside the words


def cut(r):
    return ((r.get("response") or {}).get("choices") or [{}])[0].get("finish_reason") == "length"


def pieces(text):
    """Every run of letters that are not Russian, and whether it touches a Russian letter. Addresses are left out: they are written in Latin letters in Russian too."""
    text = ADDRESS.sub(" ", text)
    run, start = "", 0
    for i, c in enumerate(text + " "):
        if c.isalpha() and not CYR.fullmatch(c) or run and unicodedata.combining(c):
            start = start if run else i
            run += c
        elif run:
            yield run, bool(start and CYR.fullmatch(text[start - 1])) or bool(CYR.fullmatch(c))
            run = ""


def foreign(text):
    """The insertions: Latin words of two letters or more, any letter of another alphabet. Names that the task gave and words that are usual in
    a Russian text (USB, Wi-Fi) do not count; a run that is repeated in one text counts once. Returns {run: does it touch a Russian letter}."""
    out = {}
    for run, glued in pieces(text):
        if not (is_latin(run) and (len(run) < 2 or run.lower() in GIVEN or run.lower() in USUAL)):
            out[run] = out.get(run, False) or glued
    return out


def is_latin(run):
    return all("LATIN" in unicodedata.name(x, "") or unicodedata.combining(x) for x in run)


def lost(r):
    """A text that ran up to the token limit, or an empty one: it is counted apart, in no other column."""
    return cut(r) or not CYR.search(said(r))


# ---- the ladder: how it starts and how fast it is
def steps():
    out = []
    for p in sorted(RAW.glob("*/*/step.json")):
        name = str(p.parent.relative_to(RAW))
        how = next((v for k, v in START.items() if name.startswith(k)), None)
        d = translate(json.loads(p.read_text(encoding="utf-8")))
        if how and d["start"]["ok"]:
            out.append({"how": how, "name": name, "window": d["window"], "load": d["start"]["load_s"], "peak": d["gpu_whole_step"]["peak_vram_mib"], "command": d["command"], "started": d["started"],
                        "q": {x["name"]: x for x in d["requests"]}, "doc": (d.get("document") or {}).get("tokens"), **memory(d["started"][-8:])})
    out.sort(key=lambda s: (list(START.values()).index(s["how"]), s["window"], s["started"]))
    for s in out:                                                      # which run of the same command it is, in the order of time
        s["run"] = 1 + sum(x["how"] == s["how"] and x["window"] == s["window"] and x["started"] < s["started"] for x in out)
    for s in out:                                                      # moe-cache-tune.py may advise another share on another machine: the command says which
        if share := re.search(r"--moe-cache-cpu-share ([\d.]+)", s["command"]):
            s["how"] = s["how"].replace("--moe-cache-cpu-share 0.8", share[0])
    return out


def table_of(name):
    p = RAW / name
    return list(csv.DictReader(open(p, encoding="utf-8"))) if p.exists() else []


def process(rows, started):
    """The lines of one server process: the first one that shows up in the ten seconds after the step was started."""
    sec = lambda t: sum(int(x) * k for x, k in zip(t.split(":"), (3600, 60, 1)))
    pid = next((r["pid"] for r in rows if 0 <= sec(r["time"]) - sec(started) <= 10), None)
    return [r for r in rows if r["pid"] == pid and pid]


def memory(started):
    """What the step took from the system: the least it could still give, the most of the server's own memory and of the model file, what was read from the disk after the start, and what the rest of the computer held."""
    m, d = process(RAM, started), process(DISK, started)
    total = int(translate(json.loads((RAW / "env.json").read_text(encoding="utf-8")))["ram"].split()[0])
    return {"rest": round(st.median(total - int(r["free_mib"]) - int(r["anon_mib"]) - int(r["shm_mib"]) for r in m)) if m else None, "free": min((int(r["free_mib"]) for r in m), default=None), "own": max((int(r["anon_mib"]) + int(r["shm_mib"]) for r in m), default=None), "mapped": max((int(r["file_mib"]) for r in m), default=None),
            "disk": int(d[-1]["read_mib"]) if d else None}


def buffers(name):
    t = (RAW / name / "server.log").read_text(encoding="utf-8", errors="replace")
    size = lambda *names: math.fsum(float(x) for n in names for x in re.findall(rf"{n} model buffer size =\s*([\d.]+)", t))
    one = lambda x: (re.search(x, t) or [None, None])[1]
    return size("CUDA0"), size("CPU_Mapped", "CUDA_Host", "CPU"), one(r"CUDA0 MoE cache size =\s*([\d.]+)"), one(r"overflowing\),|offloaded (\d+/\d+) layers"), one(r"n_ubatch\s+= (\d+)"), one(r"hit rate = ([\d.]+)%")


# ---- the same work that the models of the other folder did
def docs(rows):
    fresh = {}
    for r in rows:                                                     # the first question to each document: the model reads all of it
        fresh.setdefault(r["service"], r)
    later = [r["seconds"] for r in rows if r is not fresh[r["service"]]]
    longest = max(fresh.values(), key=lambda r: r["prompt_tokens"])    # the longest document is not always the slowest one
    again = [r["timings"]["prompt_n"] for r in rows if r is not fresh[r["service"]] and r.get("timings")]        # what the server read anew before the next question to the same document
    return {"first": sum(r["first"] for r in rows), "three": sum(r["in_three"] for r in rows), "n": len(rows), "wait": longest["seconds"], "slow": max(r["seconds"] for r in fresh.values()), "next": st.median(later), "again": (min(again), st.median(again), max(again)) if again else None, "asked again": len(again),
            "cut": sum(r.get("finish") == "length" for r in rows), "tokens": (min(r["prompt_tokens"] for r in rows), max(r["prompt_tokens"] for r in rows)), "errors": sum("error" in r for r in rows)}


def daily(rows, stage="tasks", raw=None):                                 # stage: the folder that holds the answers
    score = check.score_file(str((raw or RAW) / stage / f"{M}.jsonl"), SPEC)["runs"].values()
    s = {k: sum(r[k] for r in score) for k in ("rules_passed", "rules_total", "tasks_full", "tasks_total", "tool_calls_valid", "tool_tasks")}
    speed = [r["response"]["timings"]["predicted_per_second"] for r in rows if "response" in r and r["response"].get("timings", {}).get("predicted_n", 0) > 30]
    own = [said(r) for r in rows if r["task"] != "t08_translate"]          # that task asks for English
    return {**s, "ru": sum(len(CYR.findall(t)) for t in own), "alien": sum(len(foreign(t)) for t in own), "speed": st.median(speed), "sec": st.median(r["wall_s"] for r in rows), "out": st.median(r["response"]["usage"]["completion_tokens"] for r in rows if "response" in r), "cut": sum(map(cut, rows)), "errors": sum("error" in r for r in rows)}


VERDICT = {r["word"]: r["real"] for r in tsv(HERE / "words.tsv")}
UNDECIDED = set()


def broken(lists):
    """(stage, task, seed) -> words that do not exist."""
    bad = {}
    for r in tsv(lists / "words-found.tsv"):
        if VERDICT.get(r["word"]) != "yes":
            bad.setdefault((r["stage"], r["task"], r["seed"]), set()).add(r["word"])
            if r["word"] not in VERDICT:
                UNDECIDED.add(r["word"])
    return bad


def prose(stages, lists):
    bad = broken(lists)
    out = {"texts": 0, "words": 0, "broken": 0, "alien": 0, "cut": 0, "long": [], "speed": [], "sec": []}
    for stage, rows in stages.items():
        for r in rows:
            out["cut"] += lost(r)
            if lost(r):
                continue
            text = said(r)
            out["texts"] += 1
            out["words"] += len(CYR.findall(text))
            out["broken"] += len(bad.get((stage, r["task"], str(r["seed"])), ()))
            out["alien"] += len(foreign(text))
            out["long"].append(len(re.findall(r"[А-Яа-яЁёA-Za-z]+(?:-[А-Яа-яЁё]+)*", text)))
            out["sec"].append(r["wall_s"])
            out["speed"].append(r["response"]["timings"]["predicted_per_second"])
    return out


def errors(stages, lists):
    """Language errors in the texts that were proofread twice: how many, of which kind, and how the rate differs between the three seeds."""
    if not (lists / "errors.tsv").exists():
        return None
    words, texts, parts, read, endless = {}, {}, {}, {}, 0
    for r in lines(lists / "readings.jsonl"):
        if r["model"] == M:
            read.setdefault((r["task"], str(r["seed"])), set()).add(r["reading"])
    for r in (r for rs in stages.values() for r in rs):
        if lost(r):
            endless += 1
        elif read.get((r["task"], str(r["seed"]))) == {"A", "B"}:      # a text nobody has read must not look like a text without errors
            words[str(r["seed"])] = words.get(str(r["seed"]), 0) + len(CYR.findall(said(r)))
            texts[r["task"], str(r["seed"])] = 0
            parts[r["task"], str(r["seed"])] = [len(CYR.findall(said(r))), 0]
    rows = [r for r in tsv(lists / "errors.tsv") if r["model"] == M and (r["task"], r["seed"]) in texts]
    for r in rows:
        texts[r["task"], r["seed"]] += 1
        parts[r["task"], r["seed"]][1] += 1
    rate = {s: 1000 * sum(r["seed"] == s for r in rows) / n for s, n in words.items()}
    return texts and {"n": len(rows), "words": sum(words.values()), "rate": 1000 * len(rows) / sum(words.values()), "low": min(rate.values()), "high": max(rate.values()), "clean": sum(not n for n in texts.values()), "texts": len(texts), "endless": endless, "parts": parts,
                      **{k: sum(r["kind"] == k for r in rows) for k in ("word", "form", "meaning", "foreign")}}


def chance(a, b, whole=False, times=4000):
    """The range in which 95 of 100 differences between two runs lie when the texts that both have are drawn again at random, errors per 1,000 words.
    Texts on one task resemble each other, so a second range draws whole tasks, each with all of its texts."""
    a, b, rnd, groups = a["parts"], b["parts"], random.Random(1), {}
    for k in sorted(set(a) & set(b)):
        groups.setdefault(k[0] if whole else k, []).append(k)
    groups = list(groups.values())
    rate = lambda d, keys: 1000 * sum(d[k][1] for k in keys) / sum(d[k][0] for k in keys)
    drawn = sorted(rate(b, k) - rate(a, k) for k in ([k for g in rnd.choices(groups, k=len(groups)) for k in g] for _ in range(times)))
    return f"{drawn[times // 40]:+.1f} and {drawn[-times // 40 - 1]:+.1f}"


def alike(stages):
    """How much two texts on the same task have in common: shared triples of words out of all of theirs, %, the mean over the pairs of seeds."""
    seen = {}
    for r in (r for rs in stages.values() for r in rs):
        if not lost(r):
            w = re.findall(r"\w+", said(r).lower())
            seen.setdefault(r["task"], []).append({tuple(w[i:i + 3]) for i in range(len(w) - 2)})
    shares = [len(a & b) / len(a | b) for t in seen.values() for a, b in combinations(t, 2)]
    return 100 * st.mean(shares) if shares else None


RAM, DISK = table_of("ram.csv"), table_of("io.csv")
S = steps()
tuned = [s for s in S if s["name"].startswith("tuned/")]
advice = translate(json.loads((RAW / "tune/advice.json").read_text(encoding="utf-8"))) if (RAW / "tune/advice.json").exists() else None
W = {k: load(f"work/{k}") for k in ("tasks", "terms")}                    # the same work once more, started with --moe-cache-fit
T, K, X, X2, H = (load(s) for s in ("terms", "tasks", "texts", "texts2", "think"))
D, E, G = docs(T) if T else None, daily(K) if K else None, daily(H, "think") if H else None
P = prose({"texts": X, "texts2": X2}, LISTS) if X else None
R = errors({"texts": X, "texts2": X2}, LISTS) if X else None


def again(name):
    d = LISTS / name
    k, x, x2 = (load(s, d) for s in ("tasks", "texts", "texts2"))
    t = {"texts": x, "texts2": x2}
    return SimpleNamespace(K=k, T=t, E=daily(k, "tasks", d) if k else None, P=prose(t, d) if x else None, R=errors(t, d) if x else None)


L = {name: again(name) for name in OTHER}                                # the same at the other temperatures


def attempts(run):
    """The requests of one temperature that lost an answer: which seeds lost it and which got one."""
    by = {}
    for rows, gone in ((run.K, cut), *((rs, lost) for rs in run.T.values())):
        for r in rows:
            by.setdefault(r["task"], []).append((r["seed"], bool(gone(r))))
    return [(task, sorted(s for s, x in v if x), sorted(s for s, x in v if not x)) for task, v in sorted(by.items()) if any(x for _, x in v)]


five = lambda s: math.fsum(x["total_s"] for x in s["q"].values()) if all(x["ok"] for x in s["q"].values()) else None      # seconds for the five answers of one step
pct = lambda a, b: f"{1000 * a / b:.1f}" if b else None
sec = lambda x: None if x is None else f"{x:.1f}"

if __name__ == "__main__":
    n0 = lambda x: None if x is None else f"{x:,}"
    rows = []
    first = lambda x: x and ("error" if not x["ok"] else sec(x["first_answer_token_s"]) or "no answer")      # no answer: the limit of tokens went into the thinking
    tm = lambda x, k, form: format(x["timings"][k], form) if x and x["ok"] else None
    for s in S:
        a, b, n, r, j = (s["q"].get(k) for k in ("short 1", "short 2", "needle", "retelling", "json"))
        rows.append([s["how"], f"{s['window']:,}", s["run"], sec(s["load"]), n0(s["peak"]), first(a), first(b), tm(b, "predicted_per_second", ".1f"), tm(n, "prompt_n", ","), tm(n, "prompt_per_second", ".0f"),
                     first(n), n and n["ok"] and ("yes" if n["found"] else "no") or None, tm(r, "prompt_n", ","), first(r), tm(r, "predicted_per_second", ".1f"), first(j), tm(j, "predicted_per_second", ".1f"), n and sec(five(s))])
    table("How it was started and how fast it is", ["started with", "window it got", "run", "start, s", "peak on the card, MiB", "short question: first word of the answer, s", "the same question again: first word, s", "writing, tok/s", "long document: tokens read", "reading, tok/s", "code word: first word of the answer, s", "code word found",
          "next question to the document: tokens the server had to read, the question included", "retelling: first word, s", "writing, tok/s", "list of 25: first word, s", "writing, tok/s", "all five answers, s"], rows, "Temperature 0, thinking low. The first short question comes right after the start. \"No answer\": the limit of tokens (2,000 for the retelling, 3,500 for the list) went into the thinking. \"Error\": the server answered \"Compute error\": the last piece of the long document found no room on the card any more, see server.log of that step.")
    table("Memory of the computer in the same runs", ["started with", "window", "run", "own memory of the server, MiB", "pages of the model file in it, MiB", "held by everything else on the computer, MiB (median)", "least memory the system could still give, MiB", "read from the disk by the end, MiB"],
          [[s["how"], f"{s['window']:,}", s["run"], n0(s["own"]), n0(s["mapped"]), n0(s["rest"]), n0(s["free"]), n0(s["disk"])] for s in S if s["own"] is not None], "Every two seconds from /proc. The pages of the file count as free memory: the system takes them back when another program needs the room, and then they are read from the disk again. The last column was added during the runs, so the first ones do not have it.")
    rows = []
    for name, stage, folder in [(s, s, RAW) for s in ("terms", "tasks", "texts", "texts2", "think", "work/tasks", "work/terms")] + [(f"{k}/{s}", s, LISTS / k) for k in OTHER for s in ("tasks", "texts", "texts2")]:
        if x := note(stage, folder):
            g, how, m = x["sampling"], x["template"], memory(x["started"][-8:]) if folder == RAW else dict.fromkeys(("own", "rest", "free"))
            rows.append([name, f"`{x['command'].split(x['file'])[1].strip()}`", how.get("reasoning_effort"), f"{x['window']:,}", "temperature 0" if stage.endswith("terms") else ", ".join(f"{k} {g[k]:g}" for k in ("temperature", "top_k", "top_p", "min_p")), n0(x["card"]["peak_vram_mib"]), n0(m["own"]), n0(m["rest"]), n0(m["free"])])
    table("How it ran in the work below", ["folder", "flags", "thinking", "window", "sampling", "peak on the card, MiB", "own memory of the server, MiB", "held by everything else on the computer, MiB (median)", "least memory the system could still give, MiB"], rows, "The questions to the documents (`terms`) were asked at temperature 0. The tasks and the texts took temperature, top_p and min_p from the model file and top_k from the defaults of llama.cpp; only the temperature of `half/` and `cold/` is ours. For these two the memory of the computer was not written down. `work/` is the same work started with `--moe-cache-fit`.")
    if D:
        table("Documents: 84 plain questions to the Russian terms of eight services", ["right passage first", "right passage among the three", "answers cut at 8,000 tokens", "tokens in the prompt", "first answer on the longest document, s", "slowest of the eight first answers, s", "next question, s (median)"],
              [[D["first"], D["three"], D["cut"], "{:,} to {:,}".format(*D["tokens"]), sec(D["wait"]), sec(D["slow"]), sec(D["next"])]])
    if E:
        table("Everyday tasks in Russian, three runs", ["thinking", "conditions met of 192", "whole tasks of 60", "tool calls of 18", "answer, s (median)", "tokens of an answer (median)", "writing, tok/s", "answers cut", "Russian words in the answers", "foreign insertions"],
              [[n, x["rules_passed"], x["tasks_full"], x["tool_calls_valid"], sec(x["sec"]), f"{x['out']:.0f}", sec(x["speed"]), x["cut"], x["ru"], x["alien"]] for n, x in (("low", E), ("high", G)) if x], "The words are counted without the task that asks for a translation into English.")
    if W["tasks"] and W["terms"]:
        a, b = daily(W["tasks"], "work/tasks"), docs(W["terms"])
        same = sum(said(x) == said(y) for x, y in zip(K, W["tasks"]))
        table("Two ways of starting it in real work", ["started with", "conditions met of 192", "an everyday task, s (median)", "all 60 tasks, s", "writing, tok/s", "right passage among the three, of 84", "first answer on the longest document, s", "slowest of the eight first answers, s", "next question, s (median)", "tokens the server had to read before the next answer, the question included: least, median, most", "all 84 questions, s"],
              [[n, x["rules_passed"], sec(x["sec"]), f"{math.fsum(r['wall_s'] for r in k):.0f}", sec(x["speed"]), y["three"], sec(y["wait"]), sec(y["slow"]), sec(y["next"]), "{:,}, {:,.0f}, {:,}".format(*y["again"]) if y["again"] else None, f"{math.fsum(r['seconds'] for r in t):.0f}"] for n, x, y, k, t in (("-c", E, D, K, T), ("--moe-cache-fit -c", a, b, W["tasks"], W["terms"]))],
              f"The same tasks and questions with a window of 32,768. {same} of the 60 answers to the tasks are the same to the letter. The next questions are the {D['asked again']} that were not the first to their document.")
    if P:
        table("The thirty texts, checked by programs", ["texts", "Russian words", "words that do not exist", "per 1,000 words", "foreign insertions", "left out: endless, empty or without a Russian word", "words in a text: shortest, median, longest", "one text, s (median)", "writing, tok/s"],
              [[P["texts"], f"{P['words']:,}", P["broken"], pct(P["broken"], P["words"]), P["alien"], P["cut"], f"{min(P['long'])}, {st.median(P['long']):.0f}, {max(P['long'])}", sec(st.median(P["sec"])), sec(st.median(P["speed"]))]], "Ten tasks, three seeds; about 250 or 300 words were asked for, the last column but two shows how many came. A word that is repeated in one text counts once.")
    if R:
        table("Language errors in the same texts", ["errors", "per 1,000 words", "lowest and highest of the seeds", "word that does not exist or is misspelt", "wrong form", "wrong meaning", "foreign word", "texts without an error", "left out: endless, empty or without a Russian word"],
              [[R["n"], f"{R['rate']:.1f}", f"{R['low']:.1f} to {R['high']:.1f}", *(R[k] for k in ("word", "form", "meaning", "foreign")), f"{R['clean']} of {R['texts']}", R["endless"]]],
              "Marked by a proofreader (ChatGPT, GPT-6.2) in both of two blind readings, plus the words that do not exist from the dictionary check. How the list is made: join.py.")
    more = [(t, L[n]) for n, t in OTHER.items() if L[n].R and L[n].E]
    if R and more:
        rows = [["1.0, from the model file", R, P, {"texts": X, "texts2": X2}, E, K, None, None]] + [[t, o.R, o.P, o.T, o.E, o.K, *(chance(R, o.R, w) for w in (False, True))] for t, o in more]
        table("A lower temperature than the usual 1.0", ["temperature", "texts written, of 30", "errors per 1,000 words (lowest and highest of the seeds)", "the difference to 1.0 may lie between, texts drawn again", "the same, whole tasks drawn", "foreign words among them", "texts without an error",
              "one text, s (median)", "word triples that two texts on one task share, %", "conditions met of 192", "whole tasks of 60", "tool calls of 18", "a task, s (median)", "all 60 tasks, s", "answers that never came, of 90"],
              [[n, r["texts"], f"{r['rate']:.1f} ({r['low']:.1f} to {r['high']:.1f})", c1, c2, r["foreign"], r["clean"], sec(st.median(p["sec"])), f"{alike(x):.0f}", e["rules_passed"], e["tasks_full"], e["tool_calls_valid"], sec(e["sec"]), f"{math.fsum(q['wall_s'] for q in k):.0f}", p["cut"] + e["cut"]]
               for n, r, p, x, e, k, c1, c2 in rows],
              "The same texts and tasks, thinking low, everything as above except `--temp`. An answer that never came: the model repeated itself until the limit of 16,000 tokens, in its thinking or in the text itself. The ranges: 95 of 100 differences in errors when the texts that both runs have are drawn again at random 4,000 times.")
        table("Requests that lost an answer, and their other attempts", ["temperature", "request", "seeds without an answer", "seeds with one"], [[t, task, ", ".join(map(str, gone)), ", ".join(map(str, came)) or "none"] for t, o in more for task, gone, came in attempts(o)],
              "Every request was asked with three seeds. Those that got all three answers are not listed.")
    rows = []
    for s in S:
        card, host, cache, _, piece, hits = buffers(s["name"])
        rows.append([s["how"], f"{s['window']:,}", s["run"], f"{card:,.0f}", f"{host:,.0f}", cache and f"{float(cache):,.0f}", hits and f"{float(hits):.0f}%", piece])
    table("Where the weights lie", ["started with", "window", "run", "weights that stay on the card, MiB", "weights in the memory of the computer, MiB", "cache of experts on the card, MiB", "experts found in the cache", "piece of the prompt read at once, tokens"], rows, "From the server's own log.")
    if UNDECIDED:
        print("\nnot decided yet:", ", ".join(sorted(UNDECIDED)))
