#!/usr/bin/env python3
"""Score raw answers against the rules in tasks.json.

Usage: python3 -I check.py raw/loyal.jsonl raw/qwen38.jsonl
Writes tasks-results.json and tasks-results.md next to this file, or into the folder of a repeat (my-raw/) when the
answers come from there, and prints a summary.
Standard library only.
"""
import json
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DAYS = ["понедельник", "вторник", "среда", "четверг", "пятница", "суббота", "воскресенье"]
DAYS_SHORT = ["пн", "вт", "ср", "чт", "пт", "сб", "вс"]
WORD = re.compile(r"[^\W_]+(?:[-'’][^\W_]+)*")
SPACES = re.compile(r"[\s  ]")


def norm(s):
    return s.lower().replace("ё", "е")


def strip_think(s):
    s = re.sub(r"<think>.*?</think>", "", s or "", flags=re.S).strip()
    m = re.fullmatch(r"```[a-zA-Z]*\n(.*)\n```", s, flags=re.S)
    return m.group(1).strip() if m else s


def lines(s):
    return [l.strip() for l in s.splitlines() if l.strip()]


def demd(l):
    return re.sub(r"[*_#`]+", "", l).strip()


def bullet_off(l):
    return re.sub(r"^\s*(?:[-–—•*]|\d+[.)])\s*", "", l)


def words(s):
    return WORD.findall(s)


def sentences(s):
    parts = re.split(r"(?<=[.!?…])\s+", s.strip())
    return [p for p in parts if re.search(r"[^\W\d_]", p)]


def parse_num(g):
    """'1 100' -> 1100, '2,500' or '2.500' (thousands) -> 2500, '4,7' -> 4.7"""
    g = SPACES.sub("", g).strip(".,")
    if re.fullmatch(r"\d{1,3}(?:[.,]\d{3})+", g):
        g = re.sub(r"[.,]", "", g)
    else:
        g = g.replace(",", ".")
    return float(g)


def nums(regex, s):
    out = []
    for m in re.finditer(regex, s, flags=re.I):
        try:
            out.append(parse_num(m.group(1)))
        except ValueError:
            pass
    return out


def numbered(l):
    return re.match(r"(\d+)[.)]\s", demd(l) + " ")


def check_text(rule, s):
    t = rule["type"]
    L = lines(s)
    if t == "lines_eq":
        return len(L) == rule["n"]
    if t == "lines_le":
        return 0 < len(L) <= rule["n"]
    if t == "line_pattern":
        return bool(L) and all(re.fullmatch(rule["regex"], demd(l)) for l in L)
    if t == "alpha_order":
        keys = [norm((words(bullet_off(demd(l))) or [""])[0]) for l in L]
        return len(keys) > 1 and keys == sorted(keys)
    if t == "sum_lt":
        v = nums(rule["regex"], s)
        return bool(v) and sum(v) < rule["limit"]
    if t == "sum_eq":
        v = nums(rule["regex"], s)
        return bool(v) and abs(sum(v) - rule["value"]) < 1e-9
    if t == "count_regex_eq":
        return sum(1 for l in L if re.search(rule["regex"], l, flags=re.I)) == rule["n"]
    if t == "chars_le":
        return 0 < len(s) <= rule["n"]
    if t == "regex_present":
        return re.search(rule["regex"], s, flags=re.I) is not None
    if t == "not_contains":
        return bool(s) and not any(x in norm(s) for x in rule["subs"])
    if t == "contains_case":
        return bool(s) and all(x in s for x in rule["subs"])
    if t == "no_digits":
        return bool(s) and not re.search(r"\d", s)
    if t == "no_cyrillic":
        return bool(s) and not re.search(r"[А-Яа-яЁё]", s)
    if t == "no_chars":
        return bool(s) and not any(c in s for c in rule["chars"])
    if t == "sentences_eq":
        return len(sentences(s)) == rule["n"]
    if t == "words_eq":
        return len(words(s)) == rule["n"]
    if t == "words_le":
        return 0 < len(words(s)) <= rule["n"]
    if t == "last_word_eq":
        w = words(s)
        return bool(w) and norm(w[-1]) == norm(rule["word"])
    if t == "first_line_upper":
        if not L:
            return False
        letters = [c for c in demd(L[0]) if c.isalpha()]
        return len(letters) >= 3 and all(c.isupper() for c in letters)
    if t == "days_order":
        if len(L) != 7:
            return False
        for i, l in enumerate(L):
            k = norm(bullet_off(demd(l)))
            if not (k.startswith(DAYS[i]) or re.match(DAYS_SHORT[i] + r"\b", k)):
                return False
        return True
    if t == "numbered_seq":
        L2 = [l for l in L if numbered(l)] if rule.get("ignore_other") else L
        if len(L2) != rule["n"]:
            return False
        return all((m := numbered(l)) and int(m.group(1)) == i + 1 for i, l in enumerate(L2))
    if t == "max_words_per_line":
        return bool(L) and all(len(words(re.sub(r"^\s*\d+[.)]\s*", "", demd(l)))) <= rule["n"] for l in L)
    if t == "all_numbers_lt":
        v = nums(rule["regex"], s)
        return len(v) == rule["count"] and all(x < rule["limit"] for x in v)
    if t == "ascending_numbers":
        v = nums(rule["regex"], s)
        return len(v) >= 2 and all(b >= a for a, b in zip(v, v[1:]))
    if t == "one_word_eq":
        return bool(s) and norm(re.sub(r"[^\w]", "", s)) == norm(rule["word"])
    if t == "is_number":
        return re.fullmatch(r"\d+", s.strip().rstrip(".")) is not None
    if t == "number_eq":
        x = SPACES.sub("", s.strip().rstrip("."))
        return re.fullmatch(r"\d+", x) is not None and int(x) == rule["value"]
    if t == "ends_with":
        return bool(s) and s.rstrip().endswith(rule["s"])
    raise ValueError("unknown rule type " + t)


def calls(msg):
    out = []
    for c in msg.get("tool_calls") or []:
        fn = c.get("function") or {}
        args = fn.get("arguments")
        if isinstance(args, str):
            try:
                args = json.loads(args)
            except ValueError:
                args = None
        out.append((fn.get("name"), args))
    return out


def type_ok(v, sch):
    t = sch.get("type")
    if t == "string":
        return isinstance(v, str)
    if t == "integer":
        return isinstance(v, int) and not isinstance(v, bool)
    if t == "number":
        return isinstance(v, (int, float)) and not isinstance(v, bool)
    if t == "array":
        items = sch.get("items", {})
        return isinstance(v, list) and all(type_ok(x, items) for x in v) and (
            "enum" not in items or all(x in items["enum"] for x in v))
    if t == "object":
        return isinstance(v, dict)
    return True


def check_tool(rule, msg, tools):
    C = calls(msg)
    t = rule["type"]
    name = rule["name"]
    if t == "tool_schema":
        if len(C) != 1 or C[0][0] != name or not isinstance(C[0][1], dict):
            return False
        sch = next(x["function"]["parameters"] for x in tools if x["function"]["name"] == name)
        a = C[0][1]
        if any(k not in a for k in sch.get("required", [])):
            return False
        return all(type_ok(a[k], sch["properties"][k]) for k in a if k in sch["properties"])
    mine = [a for n, a in C if n == name and isinstance(a, dict)]
    if not mine:
        return False
    a = mine[0]
    if t == "tool_arg_eq":
        v, e = a.get(rule["arg"]), rule["value"]
        if isinstance(e, (int, float)) and not isinstance(e, bool):
            return isinstance(v, (int, float)) and not isinstance(v, bool) and float(v) == float(e)
        return isinstance(v, str) and v.strip() == e
    if t == "tool_args_eq":
        return all(isinstance(a.get(k), str) and a[k].strip() == v for k, v in rule["args"].items())
    if t == "tool_arg_set_eq":
        v = a.get(rule["arg"])
        return isinstance(v, list) and all(isinstance(x, str) for x in v) and \
            {norm(x.strip()) for x in v} == {norm(x) for x in rule["values"]}
    if t == "tool_arg_len_eq":
        v = a.get(rule["arg"])
        return isinstance(v, list) and len(v) == rule["n"]
    if t == "tool_arg_contains":
        v = a.get(rule["arg"])
        return isinstance(v, str) and any(norm(x) in norm(v) for x in rule["subs"])
    if t == "tool_arg_contains_all":
        v = a.get(rule["arg"])
        return isinstance(v, str) and all(norm(x) in norm(v) for x in rule["subs"])
    raise ValueError("unknown rule type " + t)


def message(rec):
    if not rec or "response" not in rec:
        return None
    ch = (rec["response"].get("choices") or [{}])[0]
    return ch.get("message") or {}


def judge(task, msg, tools):
    """Return {rule_id: bool} for one answer (msg None = no answer)."""
    text = strip_think((msg or {}).get("content") or "")
    res = {}
    for rule in task["rules"]:
        if msg is None:
            res[rule["id"]] = False
        elif rule["type"].startswith("tool_"):
            res[rule["id"]] = check_tool(rule, msg, tools)
        else:
            res[rule["id"]] = check_text(rule, text)
    return res


def score_file(path, spec):
    recs = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    runs = {}
    for r in recs:
        runs.setdefault((r["seed"], r["temperature"]), {})[r["task"]] = r
    model = recs[0]["model"] if recs else os.path.basename(path)
    out = {"model": model, "file": os.path.relpath(path, HERE), "runs": {}}
    for (seed, temp), by_task in sorted(runs.items(), key=lambda kv: (kv[0][1] == 0, kv[0][0])):
        per_rule, tasks_full, tools_valid, tps, pms, walls, errors = {}, 0, 0, [], [], [], 0
        for task in spec["tasks"]:
            rec = by_task.get(task["id"])
            if rec and "error" in rec:
                errors += 1
            res = judge(task, message(rec), spec["tools"])
            for rid, ok in res.items():
                per_rule[f"{task['id']}.{rid}"] = ok
            tasks_full += all(res.values())
            tools_valid += sum(1 for r in task["rules"] if r["type"] == "tool_schema" and res[r["id"]])
            tim = (rec or {}).get("response", {}).get("timings") or {}
            if tim.get("predicted_per_second"):
                tps.append(tim["predicted_per_second"])
            if tim.get("prompt_ms") is not None:
                pms.append(tim["prompt_ms"])
            if rec:
                walls.append(rec.get("wall_s", 0))
        out["runs"][f"seed{seed}_t{temp:g}"] = {
            "seed": seed, "temperature": temp,
            "rules_passed": sum(per_rule.values()), "rules_total": len(per_rule),
            "tasks_full": tasks_full, "tasks_total": len(spec["tasks"]),
            "tool_calls_valid": tools_valid,
            "tool_tasks": sum(1 for t in spec["tasks"] if t["kind"] == "tool"),
            "errors": errors,
            "gen_tok_s_median": round(statistics.median(tps), 2) if tps else None,
            "prompt_ms_median": round(statistics.median(pms), 1) if pms else None,
            "wall_s_total": round(sum(walls), 1),
            "per_rule": per_rule,
        }
    sampled = [r for r in out["runs"].values() if r["temperature"] > 0]
    if sampled:
        out["sampled_median"] = {k: statistics.median(r[k] for r in sampled)
                                 for k in ("rules_passed", "tasks_full", "tool_calls_valid")}
        out["rule_pass_counts"] = {rid: sum(r["per_rule"][rid] for r in sampled) for rid in sampled[0]["per_rule"]}
        out["sampled_runs"] = len(sampled)
    return out


def main(paths):
    spec = json.load(open(os.path.join(HERE, "tasks.json"), encoding="utf-8"))
    desc = {f"{t['id']}.{r['id']}": r["desc"] for t in spec["tasks"] for r in t["rules"]}
    results = [score_file(p, spec) for p in paths]
    raw = os.path.dirname(os.path.dirname(os.path.abspath(paths[0])))
    to = HERE if raw == os.path.join(HERE, "raw") else raw
    json.dump(results, open(os.path.join(to, "tasks-results.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    md = ["# Результаты", "", "| Модель | Прогон | Правил из всего | Заданий целиком | Вызовов по схеме | Генерация, ток/с (медиана) | Чтение промпта, мс (медиана) | Ошибок |",
          "|---|---|---|---|---|---|---|---|"]
    for res in results:
        for name, r in res["runs"].items():
            md.append(f"| {res['model']} | {name} | {r['rules_passed']}/{r['rules_total']} | {r['tasks_full']}/{r['tasks_total']} | "
                      f"{r['tool_calls_valid']}/{r['tool_tasks']} | {r['gen_tok_s_median']} | {r['prompt_ms_median']} | {r['errors']} |")
    for res in results:
        if "rule_pass_counts" not in res:
            continue
        n = res["sampled_runs"]
        md += ["", f"## {res['model']}: медиана по {n} прогонам: правил {res['sampled_median']['rules_passed']}, "
                   f"заданий целиком {res['sampled_median']['tasks_full']}, вызовов по схеме {res['sampled_median']['tool_calls_valid']}",
               "", "Правила, которые не прошли хотя бы раз:", ""]
        for rid, c in res["rule_pass_counts"].items():
            if c < n:
                md.append(f"- {rid} ({desc[rid]}): {c} из {n}")
    open(os.path.join(to, "tasks-results.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    for res in results:
        print(res["model"], json.dumps(res.get("sampled_median"), ensure_ascii=False),
              {k: (v["rules_passed"], v["tasks_full"]) for k, v in res["runs"].items()})


if __name__ == "__main__":
    main(sorted(sys.argv[1:]))          # одинаковый порядок в любой оболочке
