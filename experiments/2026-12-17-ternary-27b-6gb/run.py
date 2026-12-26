#!/usr/bin/env python3
"""Send every task in tasks.json to an OpenAI-compatible llama-server and save raw answers as JSONL.

Usage:
  python3 -I run.py --url http://127.0.0.1:8095 --label loyal-6gb --out raw/loyal-6gb.jsonl [--seeds 1,2,3] [--control]
  python3 -I run.py ... --only t01_shopping,t15_alarm        # smoke test

Same prompts, system prompt and sampling for every model; thinking is switched off through
chat_template_kwargs.enable_thinking=false. Resumes: answers already in --out are skipped.
Standard library only.
"""
import argparse
import json
import os
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLING = {"top_p": 0.95, "top_k": 20, "min_p": 0.0, "presence_penalty": 1.5}


def post(url, body, timeout):
    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seeds", default="1,2,3")
    ap.add_argument("--temperature", type=float, default=1.0)
    ap.add_argument("--control", action="store_true", help="add one pass at temperature 0 (seed 0)")
    ap.add_argument("--max-tokens", type=int, default=600)
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--only", default="")
    ap.add_argument("--thinking", action="store_true", help="enable_thinking=true (default: thinking off)")
    a = ap.parse_args()

    spec = json.load(open(os.path.join(HERE, "tasks.json"), encoding="utf-8"))
    tasks = spec["tasks"]
    if a.only:
        keep = set(a.only.split(","))
        tasks = [t for t in tasks if t["id"] in keep]
    runs = [(int(s), a.temperature) for s in a.seeds.split(",") if s.strip()]
    if a.control:
        runs.append((0, 0.0))

    done = set()
    if os.path.exists(a.out):
        for line in open(a.out, encoding="utf-8"):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if "response" in r:
                done.add((r["task"], r["seed"], r["temperature"]))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)

    url = a.url.rstrip("/") + "/v1/chat/completions"
    with open(a.out, "a", encoding="utf-8") as f:
        for seed, temp in runs:
            for t in tasks:
                if (t["id"], seed, temp) in done:
                    continue
                body = {"model": a.label,
                        "messages": [{"role": "system", "content": spec["system"]},
                                     {"role": "user", "content": t["prompt"]}],
                        "temperature": temp, "seed": seed, "max_tokens": a.max_tokens,
                        "chat_template_kwargs": {"enable_thinking": bool(a.thinking)}, **SAMPLING}
                if t["kind"] == "tool":
                    body["tools"] = spec["tools"]
                rec = {"model": a.label, "task": t["id"], "seed": seed, "temperature": temp, "thinking": bool(a.thinking), "max_tokens": a.max_tokens,
                       "started": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
                t0 = time.time()
                try:
                    rec["response"] = post(url, body, a.timeout)
                except Exception as e:  # keep going, the error is recorded and scored as a miss
                    rec["error"] = repr(e)
                rec["wall_s"] = round(time.time() - t0, 3)
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                f.flush()
                resp = rec.get("response") or {}
                msg = (resp.get("choices") or [{}])[0].get("message") or {}
                tim = resp.get("timings") or {}
                print(f"{a.label} seed={seed} t={temp:g} {t['id']}: {rec['wall_s']}s "
                      f"gen={tim.get('predicted_per_second', '?')} tok/s"
                      f"{' TOOL' if msg.get('tool_calls') else ''}"
                      f"{' ERROR ' + rec['error'] if 'error' in rec else ''}", flush=True)


if __name__ == "__main__":
    main()
