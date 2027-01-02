#!/usr/bin/env python3
"""Counts every table of the report again. Standard library only.

    python3 count.py             our runs, raw/ and extra/
    python3 count.py my-raw      your own repeat (words-found.tsv is made anew by words.py; the table of errors needs errors.tsv from join.py)"""
import importlib.util
import json
import random
import re
import statistics as st
import sys
import unicodedata
from collections import Counter
from itertools import combinations
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
RAW = Path(sys.argv[1]).resolve() if __name__ == "__main__" and len(sys.argv) > 1 else HERE / "raw"
spec = importlib.util.spec_from_file_location("check", HERE / "check.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)
NAMES = {"gemma-4-12b": "Gemma 4 12B, Q4_K_M", "gemma-4-12b-qat": "Gemma 4 12B QAT, Q4_0", "gemma-4-26b-a4b": "Gemma 4 26B A4B, UD-IQ2_M", "muse": "Muse Glimmer 1.5 30B, IQ3_XXS", "qwen3.8-27b": "Qwen3.8-27B, UD-IQ3_XXS",
         "qwen4-35b-a3b": "Qwen4-35B-A3B, UD-IQ2_XXS", "ornith-1.5-9b": "Ornith-1.5-9B, Q4_K_M", "qwen3.5-9b": "Qwen3.5-9B, Q4_K_M", "inkling-2-mini": "Inkling 2 Mini, UD-Q2_K_XL", "qwen3-vl-8b": "Qwen3-VL-8B, Q4_K_M",
         "ministral-3-8b": "Ministral 3 8B, Q4_K_M", "qwen2.5-14b": "Qwen2.5-14B, Q4_K_M", "qwen3-14b": "Qwen3-14B, Q4_K_M", "gigachat3.1-10b": "GigaChat 3.1 10B, Q4_K_M", "llama-3.1-8b": "Llama 3.1 8B, Q4_K_M",
         "gpt-oss-20b": "gpt-oss-20b, MXFP4", "lfm2.5-24b": "LFM2.5-24B-A2B, UD-Q3_K_XL", "t-lite-2.1": "T-lite 2.1, Q4_K_M", "glm-4-9b": "GLM-4-9B-0414, Q4_K_M", "qwen2.5-7b": "Qwen2.5-7B, Q4_K_M", "qwen3-4b": "Qwen3-4B, Q4_K_M"}
FOUR = "qwen4-35b-a3b-4bit"                                            # the names of the runs in extra/: this one, <model>-advised, <model>-cold and the five below, each also with -cold
TUNED = {"yandexgpt-5-lite-8b": "YandexGPT 5 Lite 8B, Q4_K_M", "qvikhr-3-8b": "QVikhr-3 8B, Q4_K_M", "vikhr-nemo-12b": "Vikhr-Nemo 12B, Q4_K_M", "saiga-gemma3-12b": "Saiga Gemma3 12B, Q4_K_M", "vistral-24b": "Vistral 24B, IQ3_XXS"}      # made in Russia, or trained further for Russian
SPEC, TEXTS, CAPS = (json.loads((HERE / n).read_text(encoding="utf-8")) for n in ("tasks.json", "texts.json", "caps.json"))
WORDING = {"t13_bill.value": "the share of a bill for four with a tip of 10 %", "t12_weekday.friday": "the weekday of 1 January 2027", "t01_shopping.alphabet": "a shopping list in alphabetical order", "t01_shopping.sum": "its prices add up to less than 10,000",
           "t01_shopping.format": "each line of it in the given form", "t04_greeting.twelve_words": "a greeting of exactly 12 words", "t04_greeting.last_word": "it ends with the given word", "t06_runs.two_rest": "a plan for a week of running with exactly two days of rest",
           "t06_runs.sum30": "the plan adds up to exactly 30 km", "t10_lost_cat.caps": "the name of the lost cat in capital letters", "t02_landlord_sms.len160": "a text message of at most 160 characters", "t16_sms.contact": "the right contact in the call that sends a message"}
CYR = re.compile(r"[А-Яа-яЁё]+")
ADDRESS = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+|(?:https?://|www\.)\S+")
GIVEN = {w.lower() for w in re.findall(r"[A-Za-z]+", json.dumps([SPEC, TEXTS], ensure_ascii=False))}
USUAL = {"email", "mail", "usb", "rgb", "led", "ivanov", "pochta", "ru", "com", "example", "vs", "pro", "wi", "fi", "whatsapp", "telegram",
         "bluetooth", "fm", "wildberries", "yandex", "market", "armenia", "persil", "professional", "tefal", "xiaomi", "mi", "band", "redmond", "kz"}       # Latin letters that are normal in a Russian text


def lines(p):
    with open(p, encoding="utf-8", newline="\n") as f:
        return [json.loads(x) for x in f]


def load(stage):
    return {p.stem: lines(p) for p in sorted((RAW / stage).glob("*.jsonl"))}


def note(m, stage, raw=None):
    p = (raw or RAW) / "server" / f"{m}.{stage}.json"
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


VERDICT = {r["word"]: r["real"] for r in tsv(HERE / "words.tsv")}
UNDECIDED = set()


def said(r):
    return re.sub("[\u00ad\u0301\u200b]", "", (check.message(r) or {}).get("content") or "")       # without soft hyphens and stress marks inside the words


def cut(r):
    return ((r.get("response") or {}).get("choices") or [{}])[0].get("finish_reason") == "length"


def lost(r):
    """A long text that repeats itself up to the token limit, or an empty one: it is counted apart, in no other column."""
    return cut(r) or not CYR.search(said(r))


def docs(rows):
    fresh = {}
    for r in rows:                                                     # the first question to each document: the model reads all of it
        fresh.setdefault(r["service"], r)
    later = [r["seconds"] for r in rows if r is not fresh[r["service"]]]
    longest = max(fresh.values(), key=lambda r: r["prompt_tokens"])    # the longest document is not always the slowest one: some models think longer about another
    return {"first": sum(r["first"] for r in rows), "three": sum(r["in_three"] for r in rows), "n": len(rows), "wait": longest["seconds"], "slow": max(r["seconds"] for r in fresh.values()), "next": st.median(later),
            "cut": sum(r.get("finish") == "length" for r in rows), "tokens": (min(r["prompt_tokens"] for r in rows), max(r["prompt_tokens"] for r in rows)), "errors": sum("error" in r for r in rows)}


def daily(m, rows, stage="tasks"):
    score = check.score_file(str(RAW / stage / f"{m}.jsonl"), SPEC)["runs"].values()
    s = {k: sum(r[k] for r in score) for k in ("rules_passed", "rules_total", "tasks_full", "tasks_total", "tool_calls_valid", "tool_tasks")}
    speed = [r["response"]["timings"]["predicted_per_second"] for r in rows if "response" in r and r["response"].get("timings", {}).get("predicted_n", 0) > 30]
    asked = {t["id"] for t in SPEC["tasks"] if t["kind"] != "tool"}                                     # the conditions of the tasks that need no tool
    talk = [kept for r in score for k, kept in r["per_rule"].items() if k.split(".")[0] in asked]
    return {**s, "plain": sum(talk), "plain_total": len(talk), "speed": st.median(speed), "sec": st.median(r["wall_s"] for r in rows), "out": st.median(r["response"]["usage"]["completion_tokens"] for r in rows if "response" in r), "cut": sum(map(cut, rows)), "errors": sum("error" in r for r in rows),
            "longest": max(r["wall_s"] for r in rows), "most": max(r["response"]["usage"]["completion_tokens"] for r in rows if "response" in r), "broken": Counter(k for r in score for k, kept in r["per_rule"].items() if not kept)}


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


def prose(m, stages):
    out = {"texts": 0, "words": 0, "broken": 0, "alien": 0, "clean": 0, "cut": 0, "long": [], "speed": []}
    for stage, rows in stages.items():
        for r in rows:
            out["cut"] += lost(r)
            if lost(r):
                continue
            text = said(r)
            bad = BROKEN.get((m, stage, r["task"], str(r["seed"])), set())
            alien = foreign(text)
            out["texts"] += 1
            out["words"] += len(CYR.findall(text))
            out["broken"] += len(bad)
            out["alien"] += len(alien)
            out["clean"] += not bad and not alien
            out["long"].append(len(re.findall(r"[А-Яа-яЁёA-Za-z]+(?:-[А-Яа-яЁё]+)*", text)))
            t = r.get("response", {}).get("timings") or {}
            if t.get("predicted_n", 0) > 100:
                out["speed"].append(t["predicted_per_second"])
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


def errors(m, stages):
    """Language errors in the texts that were proofread twice: how many, of which kind, and how the rate differs between the three seeds."""
    words, texts, parts, endless = {}, {}, {}, 0
    for r in (r for rs in stages.values() for r in rs):
        if lost(r):                                                    # an endless text would thin out the errors
            endless += 1
        elif READ.get((m, r["task"], str(r["seed"]))) == {"A", "B"}:   # a text nobody has read must not look like a text without errors
            words[str(r["seed"])] = words.get(str(r["seed"]), 0) + len(CYR.findall(said(r)))
            texts[r["task"], str(r["seed"])] = 0
            parts[r["task"], str(r["seed"])] = [len(CYR.findall(said(r))), 0]
    rows = [r for r in tsv(ERRORS) if r["model"] == m and (r["task"], r["seed"]) in texts]
    for r in rows:
        texts[r["task"], r["seed"]] += 1
        parts[r["task"], r["seed"]][1] += 1
    rate = {s: 1000 * sum(r["seed"] == s for r in rows) / n for s, n in words.items()}
    return texts and {"n": len(rows), "words": sum(words.values()), "rate": 1000 * len(rows) / sum(words.values()), "low": min(rate.values()), "high": max(rate.values()), "clean": sum(not n for n in texts.values()), "texts": len(texts), "endless": endless, "parts": parts,
                      "once": once(m, stages), "added": sum(r["found by"] == "dictionary" for r in rows), **{k: sum(r["kind"] == k for r in rows) for k in ("word", "form", "meaning", "foreign")}}


def once(m, stages):
    """How many more places there would be if one reading were enough: marks that touch nothing on the list of errors and no other such mark."""
    text = {(r["task"], str(r["seed"])): (check.message(r) or {}).get("content") or "" for rs in stages.values() for r in rs if not lost(r)}

    def spot(k, quote):
        x = r"\s+".join(map(re.escape, quote.split()))
        found = x and (re.search(rf"(?<![^\W\d_]){x}(?![^\W\d_])", text[k]) or re.search(x, text[k]))
        return found.span() if found else None

    taken, more = {k: [] for k in text}, 0
    for r in tsv(ERRORS):
        if r["model"] == m and (r["task"], r["seed"]) in text and (s := spot((r["task"], r["seed"]), r["quote"])):
            taken[r["task"], r["seed"]].append(s)
    for k in text:
        for quote in (q for marks in MARKS.get((m, *k), {}).values() for q in marks):
            s = spot(k, quote)
            if s and not any(a < s[1] and s[0] < b for a, b in taken[k]):
                taken[k].append(s)
                more += 1
    return more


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


def capitals(m, rows):
    """100 lines copied in capitals and unchanged; own notices, sorted by the letters that the model really used, whatever it was asked for."""
    by = {}
    for r in rows:
        by.setdefault(r["kind"], []).append(r)
    right = {k: sum(r["answer"].rstrip(".") == (r["given"].upper() if k == "copy_caps" else r["given"]) for r in by[k]) for k in ("copy_caps", "copy_same")}
    own = {"caps": [0, 0, 0], "same": [0, 0, 0], "left": 0, "caps unasked": 0}      # notices, words, words that do not exist
    for r in by["write_caps"] + by["write_same"]:
        letters = [c for c in r["answer"] if c.isalpha()]
        share = sum(c.isupper() for c in letters) / max(1, len(letters))
        if r["finish"] != "stop" or .5 <= share <= .95:                 # endless ones, and ones in mixed letters
            own["left"] += 1
            continue
        k = "caps" if share > .95 else "same"
        own["caps unasked"] += k == "caps" and r["kind"] == "write_same"
        for n, x in enumerate((1, len(CYR.findall(r["answer"])), len(BROKEN.get((m, "caps", r["given"], r["kind"]), ())))):
            own[k][n] += x
    return {**right, **own, "tokens": tuple(sum(by["tokens"][0][k]) for k in ("same", "caps"))}


def read(raw):
    """Everything that is counted from one folder of answers. The lists of words, readings and errors lie next to raw/, for any other folder inside it."""
    global RAW, BROKEN, READ, ERRORS, MARKS
    lists = raw.parent if raw.name == "raw" else raw
    RAW, ERRORS, BROKEN, READ, MARKS = raw, lists / "errors.tsv", {}, {}, {}
    for r in tsv(lists / "words-found.tsv"):                           # BROKEN: (model, stage, task, seed) -> words that do not exist
        if VERDICT.get(r["word"]) != "yes":
            BROKEN.setdefault((r["model"], r["stage"], r["task"], r["seed"]), set()).add(r["word"])
            if r["word"] not in VERDICT:
                UNDECIDED.add(r["word"])
    for r in lines(lists / "readings.jsonl") if (lists / "readings.jsonl").exists() else []:
        READ.setdefault((r["model"], r["task"], str(r["seed"])), set()).add(r["reading"])
        MARKS.setdefault((r["model"], r["task"], str(r["seed"])), {}).setdefault(r["reading"], [m["quote"] for m in r["marks"]])
    s = SimpleNamespace(T=load("terms"), K=load("tasks"), X=load("texts"), X2=load("texts2"), C=load("caps"), H=load("think"))
    long = {m: {"texts": r, **({"texts2": s.X2[m]} if m in s.X2 else {})} for m, r in s.X.items()}
    s.D, s.E, s.G = {m: docs(r) for m, r in s.T.items()}, {m: daily(m, r) for m, r in s.K.items()}, {m: daily(m, r, "think") for m, r in s.H.items()}
    s.P, s.Z = {m: prose(m, r) for m, r in long.items()}, {m: capitals(m, r) for m, r in s.C.items()}
    s.L = {m: alike(r) for m, r in long.items()}
    s.R = {m: e for m, r in long.items() if (e := errors(m, r))} if ERRORS.exists() else {}
    return s


FOLDER = RAW
EXTRA = (RAW.parent if RAW.name == "raw" else RAW) / "extra"
B = read(EXTRA) if EXTRA.is_dir() else None                            # the checks beside the main folder; that one is read last, its names stay in force
A = read(FOLDER)
T, K, X, X2, C, H, D, E, P, R, Z, G = (getattr(A, k) for k in ("T", "K", "X", "X2", "C", "H", "D", "E", "P", "R", "Z", "G"))
order = sorted(set(D) | set(E) | set(P), key=lambda m: (-(D.get(m) or {"three": -1})["three"], -(D.get(m) or {"first": -1})["first"], m))


def pct(a, b):
    return f"{1000 * a / b:.1f}" if b else None


if __name__ == "__main__":
    table("Documents: 84 plain questions to the Russian terms of eight services", ["model", "right passage first", "right passage among the three", "answers cut at 8,000 tokens", "tokens in the prompt", "first answer on the longest document, s", "slowest of the eight first answers, s", "next question, s (median)"],
          [[NAMES[m], D[m]["first"], D[m]["three"], D[m]["cut"], "{:,} to {:,}".format(*D[m]["tokens"]), f"{D[m]['wait']:.1f}", f"{D[m]['slow']:.1f}", f"{D[m]['next']:.1f}"] for m in order if m in D])
    table("Everyday tasks in Russian, three runs", ["model", "conditions met of 192", "those of the 14 tasks without tools, of 132", "whole tasks of 60", "tool calls of 18", "answer, s (median)", "writing, tok/s"],
          [[NAMES[m], E[m]["rules_passed"], E[m]["plain"], E[m]["tasks_full"], E[m]["tool_calls_valid"], f"{E[m]['sec']:.1f}", f"{E[m]['speed']:.1f}"] for m in order if m in E])
    table("The thirty texts, checked by programs", ["model", "texts", "Russian words", "words that do not exist", "per 1,000 words", "foreign insertions", "texts without either", "left out: endless, empty or without a Russian word", "words in a text: shortest, median, longest", "writing, tok/s"],
          [[NAMES[m], P[m]["texts"], f"{P[m]['words']:,}", P[m]["broken"], pct(P[m]["broken"], P[m]["words"]), P[m]["alien"], P[m]["clean"], P[m]["cut"], f"{min(P[m]['long'])}, {st.median(P[m]['long']):.0f}, {max(P[m]['long'])}", f"{st.median(P[m]['speed']):.1f}"] for m in order if m in P],
          "Ten tasks, three seeds; about 250 or 300 words were asked for, the last column but one shows how many came. A word that is repeated in one text counts once.")
    table("Language errors in the same texts", ["model", "errors", "per 1,000 words", "lowest and highest of the seeds", "word that does not exist or is misspelt", "wrong form", "wrong meaning", "foreign word", "texts without an error", "left out: endless, empty or without a Russian word"],
          [[NAMES[m], R[m]["n"], f"{R[m]['rate']:.1f}", f"{R[m]['low']:.1f} to {R[m]['high']:.1f}", *(R[m][k] for k in ("word", "form", "meaning", "foreign")), f"{R[m]['clean']} of {R[m]['texts']}", R[m]["endless"]] for m in sorted(R, key=lambda m: R[m]["rate"])],
          "Marked by a proofreader (ChatGPT, GPT-6.2) in both of two blind readings, plus the words that do not exist from the dictionary check. How the list is made: join.py.")
    if Z:
        total = {k: [sum(z[k][n] for z in Z.values()) for n in range(3)] for k in ("caps", "same")}
        table("Capital letters", ["model", "copied in capitals, of 100", "copied unchanged, of 100", "tokens for the same lines: ordinary, capitals", "times more", "own notices in capitals", "words", "words that do not exist", "own notices in ordinary letters", "words", "words that do not exist", "notices left out: endless or in mixed letters"],
              [[NAMES[m], Z[m]["copy_caps"], Z[m]["copy_same"], "{:,}, {:,}".format(*Z[m]["tokens"]), f"{Z[m]['tokens'][1] / Z[m]['tokens'][0]:.1f}", *Z[m]["caps"], *Z[m]["same"], Z[m]["left"]] for m in sorted(Z, key=lambda m: Z[m]["caps"][2] / max(1, Z[m]["caps"][1]))]
              + [["all together", *[""] * 4, *(f"{x:,}" for x in total["caps"] + total["same"]), sum(z["left"] for z in Z.values())]],
              "The notices are sorted by the letters that the model really used: " + "; ".join(f"{NAMES[m].rsplit(', ', 1)[0]} wrote {z['caps unasked']} of the 30 ordinary ones in capitals all the same" for m, z in Z.items() if z["caps unasked"]) + ".")
    thinking = [m for m in order if m in G and m in E]
    table("The same everyday tasks with thinking on", ["model", "conditions met of 192 (without)", "whole tasks of 60 (without)", "tool calls of 18 (without)", "answer, s, median (without)", "longest answer, s (without)", "tokens of an answer, median (without)", "tokens of the longest answer (without)", "thought until the limit of 16,000 tokens and gave no answer", "answers that the server could not read"],
          [[NAMES[m], *(f"{G[m][k]} ({E[m][k]})" for k in ("rules_passed", "tasks_full", "tool_calls_valid")), *(f"{G[m][k]:.1f} ({E[m][k]:.1f})" for k in ("sec", "longest")), *(f"{G[m][k]:,.0f} ({E[m][k]:,.0f})" for k in ("out", "most")), G[m]["cut"], G[m]["errors"]] for m in thinking]
          + [["all together", *("{:,} ({:,})".format(sum(G[m][k] for m in thinking), sum(E[m][k] for m in thinking)) for k in ("rules_passed", "tasks_full", "tool_calls_valid")), *[""] * 4, *(sum(G[m][k] for m in thinking) for k in ("cut", "errors"))]] if thinking else [],
          "Without: Muse Glimmer and gpt-oss-20b at the level low, Inkling 2 Mini at 0, their lowest, because these three always think; with: high, high and 0.9. In the others thinking is a switch.")
    lost_by = {f"{t['id']}.{r['id']}": [sum(X[m]["broken"][f"{t['id']}.{r['id']}"] for m in thinking) for X in (E, G)] for t in SPEC["tasks"] for r in t["rules"]}
    table("Which conditions thinking saves", ["condition", "in words", f"broken without thinking, of {3 * len(thinking)}", "with thinking"],
          [[k, WORDING.get(k, k), *v] for k, v in sorted(lost_by.items(), key=lambda kv: kv[1][1] - kv[1][0]) if abs(v[0] - v[1]) >= 4]
          + [["all 64 together", "", *(sum(v[n] for v in lost_by.values()) for n in (0, 1))]] if thinking else [], f"The {len(thinking)} models of the table above together. Conditions that changed by less than four are left out.")
    def started(m, raw=None):
        """How a model ran: file, flags, where its weights lie, the peak on the card, the switch of thinking, the sampling."""
        n = note(m, "terms", raw) or note(m, "tasks", raw)
        if not n:
            return None
        log = "\n".join(n.get("log") or n.get("log_lines") or [])
        buf = {k: sum(float(x) for x in re.findall(rf"{k} model buffer size =\s*([\d.]+)", log)) for k in ("CUDA0", "CPU_Mapped", "CUDA_Host")}
        peak = max(((note(m, s, raw).get("card") or {}).get("память_пик_МиБ") or (note(m, s, raw).get("card") or {}).get("peak_vram_mib") or 0) for s in ("terms", "tasks", "texts", "texts2"))
        return [n["file"], n["command"].split(n["file"])[1].replace("-ngl 99 -fit off", "").strip(), f"{buf['CUDA0']:,.0f}", f"{buf['CPU_Mapped'] + buf['CUDA_Host']:,.0f}", f"{peak:,}", json.dumps(n["template"]) if n["template"] else "none",
                ", ".join(f"{k} {v:g}" for k, v in n["sampling"].items())]

    rows = [[NAMES[m], *x] for m in order if (x := started(m))]
    table("How each model ran", ["model", "file", "flags after -ngl 99 -fit off", "weights on the card, MiB", "weights in system memory, MiB", "peak on the card, MiB", "thinking switch", "sampling written in the file or the server's default"], rows,
          "The peak is the highest of the runs with the documents, the tasks and the texts. The runs with thinking on and with capital letters are not in it.")
    if B:
        plain = lambda m: m.removesuffix("-advised").removesuffix("-cold")
        same = lambda m: ((B if plain(m) == FOUR or plain(m) in TUNED else A), plain(m))     # the run that another setting is compared with
        name = lambda m: "Qwen4-35B-A3B, UD-Q4_K_XL" if m.startswith(FOUR) else {**NAMES, **TUNED}[plain(m)]
        rate, kinds, clean = lambda s, m: f"{s.R[m]['rate']:.1f} ({s.R[m]['low']:.1f} to {s.R[m]['high']:.1f})" if m in s.R else None, lambda s, m: s.R[m]["foreign"] if m in s.R else None, lambda s, m: f"{s.R[m]['clean']} of {s.R[m]['texts']}" if m in s.R else None
        rules = lambda s, m: s.E[m]["rules_passed"] if m in s.E else None
        shared = lambda s, m: f"{s.L[m]:.0f}" if s.L.get(m) is not None else None
        five = [m for m in TUNED if m in B.D and m in B.E and m in B.R]
        table("Five more models made for Russian or trained further for it", ["model", "errors per 1,000 words (lowest and highest of the seeds)", "word that does not exist or is misspelt", "wrong form", "wrong meaning", "foreign word", "texts without an error", "right passage first, of 84", "among the three", "tokens in the prompt",
                                                                              "conditions met of 192", "those of the 14 tasks without tools, of 132", "whole tasks of 60", "tool calls of 18", "first answer on the longest document, s", "slowest of the eight first answers, s", "next question, s (median)", "a task, s (median)", "writing the texts, tok/s", "peak on the card, MiB"],
              [[TUNED[m], rate(B, m), *(B.R[m][k] for k in ("word", "form", "meaning", "foreign")), clean(B, m), B.D[m]["first"], B.D[m]["three"], "{:,} to {:,}".format(*B.D[m]["tokens"]), *(B.E[m][k] for k in ("rules_passed", "plain", "tasks_full", "tool_calls_valid")), f"{B.D[m]['wait']:.1f}", f"{B.D[m]['slow']:.1f}", f"{B.D[m]['next']:.1f}", f"{B.E[m]['sec']:.1f}", f"{st.median(B.P[m]['speed']):.1f}", started(m, EXTRA)[4]]
               for m in sorted(five, key=lambda m: B.R[m]["rate"])], "The same documents, tasks and texts as in the tables above, everything as there. They were run a day later and proofread last, with 30 other texts of the main folder in the same packs (`extra/control-russian.txt`).")
        every = {**R, **{m: B.R[m] for m in five}}
        lax = lambda m: 1000 * (every[m]["n"] + every[m]["once"]) / every[m]["words"]
        by_list, by_any = sorted(every, key=lambda m: every[m]["rate"]), sorted(every, key=lax)
        alike_from = lambda a, b: next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), len(a))
        table("If a mark of one reading were enough", ["model", "errors on the list", "per 1,000 words", "place", "more marks that only one reading made", "per 1,000 words with them", "place"],
              [[{**NAMES, **TUNED}[m], every[m]["n"], f"{every[m]['rate']:.1f}", by_list.index(m) + 1, every[m]["once"], f"{lax(m):.1f}", by_any.index(m) + 1] for m in by_list] if five else [],
              f"The proofreader misses errors: some of its marks stand in one reading only and do not count. With them added every model makes more errors, but the first {alike_from(by_list, by_any)} places and the last {alike_from(by_list[::-1], by_any[::-1])} of the {len(every)} are the same.")
        tries = [("as in the table above", EXTRA / "terms/vikhr-nemo-12b.jsonl"), ("cache not compressed (f16), window of 24,576", EXTRA / "documents-check/vikhr-nemo-12b.f16.jsonl"),
                 ("document and question in one user message, no system message", EXTRA / "documents-check/vikhr-nemo-12b.user.jsonl"), ("Gemma 4 12B", FOLDER / "terms/gemma-4-12b.jsonl")]
        if all(p.exists() for _, p in tries):
            asked = [[json.loads(x) for x in open(p, encoding="utf-8", newline="\n") if x.strip()] for _, p in tries]
            size = {r["service"]: max(x["prompt_tokens"] for x in asked[0] if x["service"] == r["service"]) for r in asked[0]}
            found = lambda who: [sum(r["service"] in who for r in asked[0]), *(sum(r["in_three"] for r in rows if r["service"] in who) for rows in asked)]
            short = [k for k in size if size[k] < 9000]
            table("Vikhr-Nemo 12B loses the thread in long documents", ["document", "tokens with the question", "questions", *(f"right passage among the three: {name}" for name, _ in tries)],
                  [[k, f"{size[k]:,}", *found([k])] for k in sorted(size, key=size.get)] + [["the documents of less than 9,000 tokens", "", *found(short)], ["the longer ones", "", *found([k for k in size if k not in short])], ["all", "", *found(list(size))]],
                  "The same 84 questions in two other ways, to see whether our settings are to blame: `documents_check.py`, answers in `extra/documents-check/`.")
        best = [("Gemma 4 12B as in the tables above", A.R.get("gemma-4-12b")), ("GigaChat 3.1 10B at 0.1", B.R.get("gigachat3.1-10b-cold"))]
        if all(r for _, r in best):
            seven = [*((m, B, EXTRA) for m in five), *((m, A, FOLDER) for m in ("t-lite-2.1", "gigachat3.1-10b") if m in A.R)]
            table("The seven Russian models against two of the cleanest", ["model", "temperature", "errors per 1,000 words", *(f"{x}: the difference may lie between, {y}" for x, r in best for y in ("texts drawn again", "whole tasks drawn"))],
                  [[{**NAMES, **TUNED}[m], f"{note(k, 'texts', p)['sampling']['temperature']:g}", f"{s.R[k]['rate']:.1f}", *("the same run" if r is s.R[k] else chance(r, s.R[k], w) for _, r in best for w in (False, True))] for m, main, where in seven for k, s, p in ((m, main, where), (f"{m}-cold", B, EXTRA)) if k in s.R],
                  f"{best[0][0]}: {best[0][1]['rate']:.1f}; {best[1][0]}: {best[1][1]['rate']:.1f}. A range above zero: the model makes more errors than the one it is compared with. Below zero: fewer. With a minus and a plus in either of the two ranges the texts do not decide it. The ranges are made as in the next table.")
        for tail, title, new, about in (("-advised", "The settings that the makers advise", "maker", "The same 30 texts and 60 tasks, started with the sampling that the page of the maker names for answers without thinking or for ordinary tasks; the flags are in the last table."),
                                        ("-cold", "A temperature of 0.1", "0.1", "The same 30 texts and 60 tasks, everything as in the tables above except `--temp 0.1`.")):
            both = [m for m in sorted(set(B.R) | set(B.E)) if m.endswith(tail) and same(m)[1] in same(m)[0].E]
            sure = [same(m)[0].R[same(m)[1]]["rate"] / B.R[m]["rate"] for m in both if m in B.R and all(x.startswith("-") for w in (False, True) for x in chance(same(m)[0].R[same(m)[1]], B.R[m], w).split(" and "))]
            table(title, ["model", "errors per 1,000 words (lowest and highest of the seeds): as in the tables above", new, "the difference may lie between, texts drawn again", "the same, whole tasks drawn", "foreign words among them: above", new, "texts without an error: above", new, "conditions met of 192: above", new, "words in common of two texts on one task, %: above", new],
                  [[name(m), rate(*same(m)), rate(B, m), *(chance(same(m)[0].R[same(m)[1]], B.R[m], w) if m in B.R and same(m)[1] in same(m)[0].R else None for w in (False, True)), *(f(s, k) for f in (kinds, clean, rules, shared) for s, k in (same(m), (B, m)))] for m in sorted(both, key=lambda m: (same(m)[0].R.get(same(m)[1]) or {"rate": 0})["rate"])],
                  about + " The rates are over all texts of each run. The two ranges take only the texts that arrived in both, thirty or a few less: the first is made by drawing them again at random 4,000 times, the second by drawing the ten tasks, each with all of its texts. A range with a minus and a plus in it means that the texts do not decide it. The last two columns: how many of all the word triples of two texts stand in both."
                  + (f" The {len(sure)} models with both ranges below zero made {min(sure):.2f} to {max(sure):.2f} times fewer errors, by the rates before rounding." if tail == "-cold" and sure else ""))
        both = sorted((m for m in B.G if plain(m) in A.G), key=lambda m: -A.G[plain(m)]["rules_passed"])
        row = lambda f: [x for k in f for x in k]
        table("Thinking on and a temperature of 0.1 together", ["model", *(f"{x}: {y}" for x in ("conditions met of 192", "whole tasks of 60", "answers that never came, of 60", "answer, s (median)", "all 60 tasks, s") for y in ("usual temperature", "0.1"))],
              [[NAMES[plain(m)], *row((s.G[k][x] if x != "sec" else f"{s.G[k][x]:.1f}" for s, k in ((A, plain(m)), (B, m))) for x in ("rules_passed", "tasks_full", "cut", "sec")), *(f"{sum(r['wall_s'] for r in s.H[k]):,.0f}" for s, k in ((A, plain(m)), (B, m)))] for m in both]
              + ([["all together", *row((sum(s.G[k][x] for s, k in pairs) for pairs in ([(A, plain(m)) for m in both], [(B, m) for m in both])) for x in ("rules_passed", "tasks_full", "cut")), "", "", *(f"{sum(r['wall_s'] for s, k in pairs for r in s.H[k]):,.0f}" for pairs in ([(A, plain(m)) for m in both], [(B, m) for m in both]))]] if both else []),
              "The same 60 tasks, everything as in the table with thinking on except `--temp 0.1`. An answer that never came: the thinking went on until the limit of 16,000 tokens.")
        if FOUR in B.D and FOUR in B.E and "qwen4-35b-a3b" in A.D:
            two = "qwen4-35b-a3b"
            peak = lambda m, raw: started(m, raw)[2:5]
            table("Qwen4-35B-A3B in two bits and in four", ["file", "errors per 1,000 words (lowest and highest of the seeds)", "foreign words among them", "texts without an error", "right passage first, of 84", "among the three", "conditions met of 192", "whole tasks of 60", "tool calls of 18",
                                                          "first answer on the longest document, s", "slowest of the eight first answers, s", "next question, s (median)", "a task, s (median)", "writing the texts, tok/s", "weights on the card, MiB", "weights in system memory, MiB", "peak on the card, MiB"],
                  [[file, rate(s, m), kinds(s, m), clean(s, m), s.D[m]["first"], s.D[m]["three"], *(s.E[m][k] for k in ("rules_passed", "tasks_full", "tool_calls_valid")), f"{s.D[m]['wait']:.1f}", f"{s.D[m]['slow']:.1f}", f"{s.D[m]['next']:.1f}", f"{s.E[m]['sec']:.1f}", f"{st.median(s.P[m]['speed']):.1f}", *peak(m, raw)]
                   for file, s, m, raw in (("UD-IQ2_XXS, 23.9 GB with its table of word pieces", A, two, None), ("UD-Q4_K_XL, 36.6 GB with the same table", B, FOUR, EXTRA))], "Both with the sampling written in the file. The four-bit file was started with `-c 32768` alone: llama.cpp itself splits it between the card and the memory of the computer.")
        table("How the runs in extra/ were started", ["run", "file", "flags without -ngl 99 -fit off", "weights on the card, MiB", "weights in system memory, MiB", "peak on the card, MiB", "thinking switch", "sampling"], [[m, *x] for m in sorted(set(B.X) | set(B.K)) if (x := started(m, EXTRA))],
              "The peak is the highest of the runs with the documents, the tasks and the texts.")
    if UNDECIDED:
        print("\nnot decided yet:", ", ".join(sorted(UNDECIDED)))
