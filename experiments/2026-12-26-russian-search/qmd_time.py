#!/usr/bin/env python3
"""How long one expansion takes with the grammar of qmd and with the corrected one, one question at a time, on a free machine.

  python qmd_time.py <llama-server> <gguf> <name> [--cpu]     → out/qmd/time-<name>.json
"""
import json
import statistics as st
import sys
import time

import bench_embed as B
import qmd_sim as Q
from bench_languages import lang_data
from qmd_fix import FIXED

server, gguf, name = sys.argv[1:4]
ids, text, qids, qs, rel = B.load()
sets = {"russian": qs[100:140], "english": lang_data("eng_Latn")[1][100:140]}
flags = ["-c", "2048", "-np", "1", "--jinja", "-fa", "on"]  # 2 048 is the context qmd gives to the expansion
if "--cpu" in sys.argv:
    flags += ["-ngl", "0", "-t", "8"]
p = Q.start(server, gguf, *flags)
res = {"cpu": "--cpu" in sys.argv}
try:
    for label, g in (("grammar of qmd", Q.GRAMMAR), ("line break optional at the end", FIXED)):
        for lang, x in sets.items():
            def one(i):
                t = time.perf_counter()
                d = Q.post("/v1/chat/completions", {"messages": [{"role": "user", "content": f"/no_think Expand this search query: {x[i]}"}], "grammar": g, "max_tokens": 600, "temperature": 0.7, "top_k": 20, "top_p": 0.8, "min_p": 0.0,
                                                    "presence_penalty": 0.5, "repeat_last_n": 64, "repeat_penalty": 1.0, "seed": 7000 + i, "chat_template_kwargs": {"enable_thinking": False}}, 600)
                return {"seconds": round(time.perf_counter() - t, 3), "tokens": d["usage"]["completion_tokens"], "finish": d["choices"][0]["finish_reason"]}
            one(0)
            n = 12 if res["cpu"] else len(x)
            r = [one(i) for i in range(n)]
            res[f"{label} | {lang}"] = {"questions": n, "median s": round(st.median(v["seconds"] for v in r), 2), "mean s": round(st.mean(v["seconds"] for v in r), 2), "median tokens": st.median(v["tokens"] for v in r), "cut at 600": sum(v["finish"] == "length" for v in r), "rows": r}
            print(name, "| processor" if res["cpu"] else "| card", "|", label, "|", lang, {k: v for k, v in res[f"{label} | {lang}"].items() if k != "rows"}, flush=True)
finally:
    p.terminate(); p.wait(20)
(Q.OUT / f"time-{name}{'-cpu' if res['cpu'] else ''}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
