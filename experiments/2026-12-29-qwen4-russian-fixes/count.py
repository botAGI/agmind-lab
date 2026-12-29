#!/usr/bin/env python3
"""Counts every table of the report again. Standard library only.

    python3 count.py             our runs, raw/
    python3 count.py my-raw      your own repeat (words-found.tsv is made anew by words.py; the table of errors needs errors.tsv from join.py)"""
import importlib.util
import json
import random
import re
import statistics as st
import sys
import unicodedata
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
RAW = Path(sys.argv[1]).resolve() if __name__ == "__main__" and len(sys.argv) > 1 else HERE / "raw"
FOUND, ERRORS, READINGS = ((RAW.parent if RAW.name == "raw" else RAW) / n for n in ("words-found.tsv", "errors.tsv", "readings.jsonl"))
spec = importlib.util.spec_from_file_location("check", HERE / "check.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)
FOUR, TWO = "UD-Q4_K_XL", "UD-IQ2_XXS"
SETS = {                                                               # name of the run: (file of the model, what was loaded with it or changed)
    "qwen4-35b-a3b-4bit": (FOUR, "nothing"),
    "qwen4-35b-a3b-4bit-advised": (FOUR, "nothing, the sampling that Qwen advises"),
    "qwen4-35b-a3b-4bit-cool": (FOUR, "nothing, the same sampling without its penalty"),
    "qwen4-35b-a3b-4bit-cold": (FOUR, "nothing, temperature 0.1"),
    "qwen4-35b-a3b-4bit-rufix": (FOUR, "Russian-Fix"),
    "qwen4-35b-a3b-4bit-mlfix": (FOUR, "Multilingual-Fix v3.2"),
    "qwen4-35b-a3b-4bit-duo": (FOUR, "langleak-fix + Multilingual-Fix"),
    "qwen4-35b-a3b-4bit-head": (FOUR, "langleak-fix + its head"),
    "qwen4-35b-a3b-4bit-head-cold": (FOUR, "langleak-fix + its head, temperature 0.1"),
    "qwen4-35b-a3b": (TWO, "nothing"),
    "qwen4-35b-a3b-advised": (TWO, "nothing, the sampling that Qwen advises"),
    "qwen4-35b-a3b-rufix": (TWO, "Russian-Fix"),
    "qwen4-35b-a3b-head": (TWO, "langleak-fix + its head"),
}
SPEC, TEXTS = (json.loads((HERE / n).read_text(encoding="utf-8")) for n in ("tasks.json", "texts.json"))
CYR = re.compile(r"[А-Яа-яЁё]+")
GIVEN = {w.lower() for w in re.findall(r"[A-Za-z]+", json.dumps([SPEC, TEXTS], ensure_ascii=False))}
USUAL = {"email", "mail", "usb", "rgb", "led", "ivanov", "pochta", "ru", "com", "example", "vs", "pro", "wi", "fi", "whatsapp", "telegram",
         "bluetooth", "fm", "wildberries", "yandex", "market", "armenia", "persil", "professional", "tefal", "xiaomi", "mi", "band", "redmond", "kz"}       # Latin letters that are normal in a Russian text

ADDRESS = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+|(?:https?://|www\.)\S+")


def lines(p):
    with open(p, encoding="utf-8", newline="\n") as f:
        return [json.loads(x) for x in f]


def load(stage):
    return {m: lines(p) for m in SETS if (p := RAW / stage / f"{m}.jsonl").exists()}


def note(m, stage):
    p = RAW / "server" / f"{m}.{stage}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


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


def lost(r):
    """A text that ran up to the token limit, or an empty one: it is counted apart, in no other column."""
    return cut(r) or not CYR.search(said(r))


def english(text):
    """The answer went over into English: more English words than Russian ones."""
    return len(re.findall(r"[A-Za-z]{2,}", text)) > len(CYR.findall(text))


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


def hidden(text):
    """Single Latin letters inside a Russian word, often look-alikes: the eye does not see them, a search does. Counted apart."""
    return sum(len(run) == 1 and is_latin(run) and glued for run, glued in pieces(text))


def is_latin(run):
    return all("LATIN" in unicodedata.name(x, "") or unicodedata.combining(x) for x in run)


VERDICT = {r["word"]: r["real"] for r in tsv(HERE / "words.tsv")}
BROKEN, UNDECIDED = {}, set()                                          # (run, stage, task, seed) -> words that do not exist
for r in tsv(FOUND):
    if VERDICT.get(r["word"]) != "yes":
        BROKEN.setdefault((r["model"], r["stage"], r["task"], r["seed"]), set()).add(r["word"])
        if r["word"] not in VERDICT and r["model"] in SETS:
            UNDECIDED.add(r["word"])


def docs(rows):
    fresh = {}
    for r in rows:                                                     # the first question to each document: the model reads all of it
        fresh.setdefault(r["service"], r)
    later = [r["seconds"] for r in rows if r is not fresh[r["service"]]]
    return {"first": sum(r["first"] for r in rows), "three": sum(r["in_three"] for r in rows), "n": len(rows), "wait": max(r["seconds"] for r in fresh.values()), "next": st.median(later),
            "cut": sum(r.get("finish") == "length" for r in rows), "errors": sum("error" in r for r in rows)}


def daily(m, rows):
    score = check.score_file(str(RAW / "tasks" / f"{m}.jsonl"), SPEC)["runs"].values()
    s = {k: sum(r[k] for r in score) for k in ("rules_passed", "rules_total", "tasks_full", "tasks_total", "tool_calls_valid", "tool_tasks")}
    own = [said(r) for r in rows if r["task"] != "t08_translate"]       # that task asks for English
    return {**s, "sec": st.median(r["wall_s"] for r in rows), "cut": sum(map(cut, rows)), "errors": sum("error" in r for r in rows),
            "own": len(own), "alien": sum(bool(foreign(t)) for t in own), "english": sum(map(english, own))}


def prose(m, stages):
    out = {"texts": 0, "words": 0, "broken": 0, "alien": 0, "latin": 0, "capital": 0, "glued": 0, "hidden": 0, "clean": 0, "cut": 0, "english": 0, "long": [], "speed": [], "sec": [], "by": {}}
    for stage, rows in stages.items():
        for r in rows:
            out["cut"] += lost(r)
            if lost(r):
                continue
            text, seed = said(r), str(r["seed"])
            if english(text):                                          # its hundreds of English words would hide the other 29 texts
                out["english"] += 1
                continue
            runs = foreign(text)
            out["texts"] += 1
            out["words"] += len(CYR.findall(text))
            out["broken"] += len(BROKEN.get((m, stage, r["task"], seed), ()))
            out["alien"] += len(runs)
            out["latin"] += sum(map(is_latin, runs))
            out["capital"] += sum(is_latin(x) and x[0].isupper() for x in runs)
            out["glued"] += sum(runs.values())
            out["hidden"] += hidden(text)
            out["clean"] += not runs
            out["by"][seed] = out["by"].get(seed, 0) + len(runs)
            out["long"].append(len(re.findall(r"[А-Яа-яЁёA-Za-z]+(?:-[А-Яа-яЁё]+)*", text)))
            out["sec"].append(r["wall_s"])
            out["speed"].append(r["response"]["timings"]["predicted_per_second"])
    return out


def alike(stages):
    """How much two texts of one run on the same task have in common: shared triples of words out of all of theirs, %, the mean over the pairs of seeds."""
    seen = {}
    for r in (r for rs in stages.values() for r in rs):
        if not lost(r):
            w = re.findall(r"\w+", said(r).lower())
            seen.setdefault(r["task"], []).append({tuple(w[i:i + 3]) for i in range(len(w) - 2)})
    shares = [len(a & b) / len(a | b) for t in seen.values() for a, b in combinations(t, 2)]
    return 100 * st.mean(shares) if shares else None


READ = {}
for r in lines(READINGS) if READINGS.exists() else []:
    READ.setdefault((r["model"], r["task"], str(r["seed"])), set()).add(r["reading"])


def errors(m, stages):
    """Language errors in the texts that were proofread twice: how many, of which kind, and how the rate differs between the three seeds."""
    words, texts, parts, endless = {}, {}, {}, 0
    for r in (r for rs in stages.values() for r in rs):
        if lost(r) or english(said(r)):                                # an endless text would thin out the errors
            endless += 1
        elif READ.get((m, r["task"], str(r["seed"]))) == {"A", "B"}:   # a text nobody has read must not look like a text without errors
            words[str(r["seed"])] = words.get(str(r["seed"]), 0) + len(CYR.findall(said(r)))
            texts[r["task"], str(r["seed"])] = 0
            parts[r["task"], str(r["seed"])] = [len(CYR.findall(said(r))), 0, 0]                   # Russian words, errors, errors without the foreign words
    rows = [r for r in tsv(ERRORS) if r["model"] == m and (r["task"], r["seed"]) in texts]
    for r in rows:
        texts[r["task"], r["seed"]] += 1
        parts[r["task"], r["seed"]][1] += 1
        parts[r["task"], r["seed"]][2] += r["kind"] != "foreign"
    rate = {s: 1000 * sum(r["seed"] == s for r in rows) / n for s, n in words.items()}
    own = [r for r in rows if r["kind"] != "foreign"]
    return texts and {"n": len(rows), "words": sum(words.values()), "rate": 1000 * len(rows) / sum(words.values()), "low": min(rate.values()), "high": max(rate.values()), "rest": 1000 * len(own) / sum(words.values()), "clean": sum(not n for n in texts.values()), "texts": len(texts),
                      "endless": endless, "parts": parts, **{k: sum(r["kind"] == k for r in rows) for k in ("word", "form", "meaning", "foreign")}}


def chance(a, b, column, whole=False, times=4000):
    """Errors per 1,000 words of two runs in the texts that both have, and the range in which 95 of 100 differences lie when the same texts are drawn again at random.
    Texts on one task resemble each other, so a second range draws whole tasks, each with all of its texts."""
    a, b, rnd, groups = R[a]["parts"], R[b]["parts"], random.Random(1), {}
    both = sorted(set(a) & set(b))
    for k in both:
        groups.setdefault(k[0] if whole else k, []).append(k)
    groups = list(groups.values())
    rate = lambda d, keys: 1000 * sum(d[k][column] for k in keys) / sum(d[k][0] for k in keys)
    drawn = sorted(rate(b, k) - rate(a, k) for k in ([k for g in rnd.choices(groups, k=len(groups)) for k in g] for _ in range(times)))
    return rate(a, both), rate(b, both), drawn[times // 40], drawn[-times // 40 - 1]


def ran(m):
    """How a run was started: file, flags, the adapters that the server itself lists, where the weights lie, the peak on the card, the sampling."""
    notes = [n for s in ("texts", "texts2", "tasks", "terms") if (n := note(m, s))]
    if not notes:
        return None
    n = notes[0]
    log = "\n".join(n.get("log") or n.get("log_lines") or [])
    buf = {k: sum(float(x) for x in re.findall(rf"{k} model buffer size =\s*([\d.]+)", log)) for k in ("CUDA0", "CPU_Mapped", "CUDA_Host", "CPU")}
    peak = max((x["card"].get("память_пик_МиБ") or x["card"].get("peak_vram_mib") or 0) for x in notes)
    return {"file": n["file"], "flags": n["command"].split(n["file"])[1].strip(), "lora": [(Path(x["path"]).name, x["scale"]) for x in n.get("lora") or []], "same": all((x.get("lora") or []) == (n.get("lora") or []) for x in notes),
            "card": buf["CUDA0"], "host": buf["CPU_Mapped"] + buf["CUDA_Host"] + buf["CPU"], "peak": peak, "sampling": n["sampling"], "template": n["template"]}


T, K, X, X2 = (load(s) for s in ("terms", "tasks", "texts", "texts2"))
LONG = {m: {"texts": r, **({"texts2": X2[m]} if m in X2 else {})} for m, r in X.items()}
D, E, P = {m: docs(r) for m, r in T.items()}, {m: daily(m, r) for m, r in K.items()}, {m: prose(m, r) for m, r in LONG.items()}
R = {m: e for m, r in LONG.items() if (e := errors(m, r))} if ERRORS.exists() else {}
L = {m: alike(r) for m, r in LONG.items()}
S = {m: x for m in SETS if (x := ran(m))}

if __name__ == "__main__":
    pct = lambda a, b: f"{1000 * a / b:.1f}" if b else None
    get = lambda d, m, *k: [d[m][x] if m in d else None for x in k]
    table("Foreign words and characters in the Russian texts", ["file", "loaded or changed", "texts", "Russian words", "foreign insertions", "of the three seeds: fewest, most", "of them in Latin letters", "the Latin ones that start with a capital letter", "in other letters", "glued to Russian letters", "texts without one", "besides: single Latin letters inside a Russian word", "words that do not exist", "left out: went over into English", "left out: endless, empty or without a Russian word", "words in a text: shortest, median, longest", "words in common of two texts on one task, %"],
          [[*SETS[m], p["texts"], f"{p['words']:,}", p["alien"], f"{min(p['by'].values())}, {max(p['by'].values())}", p["latin"], p["capital"], p["alien"] - p["latin"], p["glued"], p["clean"], p["hidden"], p["broken"], p["english"], p["cut"], f"{min(p['long'])}, {st.median(p['long']):.0f}, {max(p['long'])}", None if L[m] is None else f"{L[m]:.0f}"] for m, p in P.items()],
          "30 texts: ten tasks, three seeds; about 250 or 300 words were asked for, the last column but one shows how many came. The insertions are counted by a program, without a proofreader: every run of letters that are not Russian; the names that the task gave, addresses and words such as USB do not count, a run that is repeated in one text counts once. A text with more English words than Russian ones is left out of the other columns. The last column: how many of all the word triples of two texts stand in both, the mean over the pairs of seeds.")
    table("Language errors in the same texts", ["file", "loaded or changed", "errors", "per 1,000 words", "lowest and highest of the seeds", "without the foreign words, per 1,000", "word that does not exist or is misspelt", "wrong form", "wrong meaning", "foreign word", "texts without an error", "left out: endless, empty or in another language"],
          [[*SETS[m], r["n"], f"{r['rate']:.1f}", f"{r['low']:.1f} to {r['high']:.1f}", f"{r['rest']:.1f}", *(r[k] for k in ("word", "form", "meaning", "foreign")), f"{r['clean']} of {r['texts']}", r["endless"]] for m in SETS if (r := R.get(m))],
          "Marked by a proofreader (ChatGPT, GPT-6.2) in both of two blind readings, plus the words that do not exist from the dictionary check. How the list is made: join.py.")
    pairs = [("qwen4-35b-a3b-4bit" if "4bit" in m else "qwen4-35b-a3b", m) for m in SETS if m not in ("qwen4-35b-a3b-4bit", "qwen4-35b-a3b", "qwen4-35b-a3b-4bit-head-cold")]
    pairs += [("qwen4-35b-a3b-4bit-rufix", "qwen4-35b-a3b-4bit-head"), ("qwen4-35b-a3b-rufix", "qwen4-35b-a3b-head"), ("qwen4-35b-a3b-4bit-head", "qwen4-35b-a3b-4bit-head-cold")]
    table("How much of a difference may be chance", ["file", "from", "to", "errors per 1,000 words", "the difference lies between, texts drawn again", "the same, whole tasks drawn", "without the foreign words, per 1,000", "the difference lies between, texts drawn again", "the same, whole tasks drawn"],
          [[SETS[a][0], SETS[a][1], SETS[b][1], *(x for c in (1, 2) for r, w in [(chance(a, b, c), chance(a, b, c, True))] for x in (f"{r[0]:.1f} to {r[1]:.1f}", f"{r[2]:+.1f} and {r[3]:+.1f}", f"{w[2]:+.1f} and {w[3]:+.1f}"))] for a, b in pairs if a in R and b in R],
          "The thirty texts are drawn again at random 4,000 times, then the ten tasks, each with its three texts; 95 of 100 differences lie in the range. A range with a minus and a plus in it means that the texts do not decide it.")
    table("Everyday tasks in Russian, three runs", ["file", "loaded or changed", "conditions met of 192", "whole tasks of 60", "tool calls of 18", "an answer, s (median)", "answers with a foreign word, of 57", "of them more English than Russian"],
          [[*SETS[m], e["rules_passed"], e["tasks_full"], e["tool_calls_valid"], f"{e['sec']:.1f}", e["alien"], e["english"]] for m, e in E.items()], "Foreign words are looked for in 57 of the 60 answers: the other three are a translation into English.")
    table("Documents: 84 plain questions to the Russian terms of eight services", ["file", "loaded or changed", "right passage first", "right passage among the three", "answers cut", "first answer on the longest document, s", "next question, s (median)"],
          [[*SETS[m], d["first"], d["three"], d["cut"], f"{d['wait']:.1f}", f"{d['next']:.1f}"] for m, d in D.items()], "Temperature 0, one run.")
    table("How each run was started", ["file", "loaded or changed", "adapters that the server lists, with the scale", "sampling", "weights on the card, MiB", "weights in system memory, MiB", "peak on the card, MiB", "writing the texts, tok/s (median)"],
          [[*SETS[m], ", ".join(f"{a} {b:g}" for a, b in s["lora"]) or "none", ", ".join(f"{k} {v:g}" for k, v in s["sampling"].items()), f"{s['card']:,.0f}", f"{s['host']:,.0f}", f"{s['peak']:,}", f"{st.median(P[m]['speed']):.1f}" if m in P else None] for m, s in S.items()],
          "Thinking off in every run, a window of 32,768 tokens.")
    if UNDECIDED:
        print("\nnot decided yet:", ", ".join(sorted(UNDECIDED)))
