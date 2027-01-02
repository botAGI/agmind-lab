#!/usr/bin/env python3
"""What the server makes of a request before the model sees it: the chat template of the file, filled in by llama-server itself (/apply-template). Standard library only.

    python3 prompts.py [model ...] > prompts.json        without names: the five models of extra/ that were made for Russian or trained further for it

Two requests: the first everyday task (is the system message there?) and the first tool call (are the tools there?). Nothing is generated."""
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import stand
import measure as run

spec = json.loads((stand.HERE / "tasks.json").read_text(encoding="utf-8"))
first, tool = (next(t for t in spec["tasks"] if (t["kind"] == "tool") is k) for k in (False, True))
out = {}
for m in sys.argv[1:] or list(run.RUSSIAN):
    file, flags, how = {**run.MODELS, **run.EXTRA}[m]
    s = stand.Server(stand.STAND / "out" / f"prompts-{m}", m, ["-ngl", "99", "-fit", "off", "-c", "8192", *flags])
    try:
        ready = s.ready()
        assert ready["ok"], ready
        row = {"file": file, "chat_template_kwargs": how}
        for name, t, more in (("task", first, {}), ("tool call", tool, {"tools": spec["tools"]})):
            prompt = stand.post("/apply-template", {"messages": [{"role": "system", "content": spec["system"]}, {"role": "user", "content": t["prompt"]}], "chat_template_kwargs": how, **more})["prompt"]
            row[name] = {"id": t["id"], "the system message is in the prompt": spec["system"] in prompt, **({"tools named in the prompt": sum(x["function"]["name"] in prompt for x in spec["tools"]), "tools in the request": len(spec["tools"])} if more else {}), "prompt": prompt}
        out[m] = row
    finally:
        s.stop()
print(json.dumps(out, ensure_ascii=False, indent=1))
