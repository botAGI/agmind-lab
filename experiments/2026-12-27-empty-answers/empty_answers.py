#!/usr/bin/env python3
"""Count chat requests that return HTTP 200 and no answer text. Speaks /v1/chat/completions; run against llama.cpp and Basalt. Standard library only.

    python3 empty_answers.py http://127.0.0.1:8080 corpus.jsonl out.jsonl --max-tokens 1024
    python3 empty_answers.py ... --body '{"thinking_budget_tokens": 512}'
    python3 empty_answers.py ... --body '{"chat_template_kwargs": {"enable_thinking": false}}'

corpus.jsonl: one {"id": ..., "prompt": ...} per line. Every prompt is sent --seeds times with seeds 1, 2, 3...
A request is EMPTY when the server says 200 and the answer (message.content without the thinking) is blank."""
import argparse, concurrent.futures, json, re, time, urllib.request

def ask(a, item, seed):
    body = {"model": a.model, "messages": [{"role": "user", "content": item["prompt"]}], "max_tokens": a.max_tokens, "seed": seed,
            "temperature": a.temperature, "top_p": 0.95, "stream": True, "stream_options": {"include_usage": True}, **json.loads(a.body)}
    t0, think, answer, finish, usage, t_any, t_answer = time.time(), "", "", None, {}, None, None
    req = urllib.request.Request(a.server + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    r = urllib.request.urlopen(req, timeout=1800); status = r.status
    for line in r:
        if not line.startswith(b"data: ") or line.strip() == b"data: [DONE]": continue
        d = json.loads(line[6:]); usage = d.get("usage") or usage
        for c in d.get("choices", []):
            delta = c.get("delta", {}); finish = c.get("finish_reason") or finish
            tk, ct = delta.get("reasoning_content") or delta.get("reasoning") or "", delta.get("content") or ""
            if (tk or ct) and t_any is None: t_any = time.time() - t0
            if ct.strip() and t_answer is None: t_answer = time.time() - t0
            think += tk; answer += ct
    r.close()
    if finish is None: raise RuntimeError(f"{item['id']}: the stream ended without a finish_reason, so this is a broken request, not an empty answer")
    if "<think>" in answer:  # servers that do not split the thinking out
        head, sep, tail = answer.partition("</think>"); think, answer = think + head, tail if sep else ""
    return {"id": item["id"], "seed": seed, "http": status, "finish": finish, "empty": not answer.strip(), "completion_tokens": usage.get("completion_tokens"),
            "reasoning_tokens": (usage.get("completion_tokens_details") or {}).get("reasoning_tokens"), "reasoning_chars": len(think), "answer_chars": len(answer.strip()),
            "first_token_s": t_any and round(t_any, 3), "first_answer_s": t_answer and round(t_answer, 3), "total_s": round(time.time() - t0, 3), "thinking": think, "answer": answer}

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("server"); p.add_argument("corpus"); p.add_argument("out")
    p.add_argument("--max-tokens", type=int, default=1024); p.add_argument("--seeds", type=int, default=3); p.add_argument("--parallel", type=int, default=1)
    p.add_argument("--temperature", type=float, default=0.6); p.add_argument("--model", default="local"); p.add_argument("--body", default="{}")
    a = p.parse_args(); a.server = a.server.rstrip("/"); items = [json.loads(l) for l in open(a.corpus, encoding="utf-8") if l.strip()]
    jobs = [(i, s) for s in range(1, a.seeds + 1) for i in items]
    with concurrent.futures.ThreadPoolExecutor(a.parallel) as pool, open(a.out, "w", encoding="utf-8") as f:
        rows = []
        for r in pool.map(lambda j: ask(a, *j), jobs):
            rows.append(r); f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()
    empty = sum(r["empty"] for r in rows); ok = sum(r["http"] == 200 for r in rows); cut = sum(r["finish"] == "length" for r in rows)
    print(f"max_tokens={a.max_tokens} body={a.body}: {ok}/{len(rows)} returned HTTP 200, {empty} had an empty answer ({100 * empty / len(rows):.1f}%), {cut} stopped at the token limit")
