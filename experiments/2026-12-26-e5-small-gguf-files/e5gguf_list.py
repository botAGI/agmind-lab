#!/usr/bin/env python3
"""Ready GGUF copies of multilingual-e5 on Hugging Face: names, files, downloads. Writes e5gguf/list.json"""
import json
import subprocess
from pathlib import Path

H = Path(__file__).resolve().parent
UA = "model-catalog-script/1.0"
get = lambda url: json.loads(subprocess.run(["curl", "-sSfL", "-m", "60", "-A", UA, url], capture_output=True, check=True).stdout)
seen = {}
for q in ("multilingual-e5-small", "multilingual-e5-base", "multilingual-e5-large"):
    for u in (f"https://huggingface.co/api/models?search={q}&filter=gguf&sort=downloads&direction=-1&limit=40", f"https://huggingface.co/api/models?search={q}-gguf&sort=downloads&direction=-1&limit=40"):
        for m in get(u):
            seen[m["id"]] = m["downloads"]
out = []
for repo, dl in sorted(seen.items(), key=lambda x: -x[1]):
    if "instruct" in repo.lower() or "-ko" in repo.lower() or "nep" in repo.lower():
        continue
    if dl < 150:
        continue
    i = get(f"https://huggingface.co/api/models/{repo}?blobs=true")
    files = [(f["rfilename"], f.get("size") or 0) for f in i["siblings"] if f["rfilename"].endswith(".gguf")]
    out.append({"repo": repo, "downloads": dl, "sha": i["sha"], "created": i.get("createdAt", "")[:10], "files": files})
    print(dl, repo, [(n, round(s / 1e6)) for n, s in files][:8])
(H / "e5gguf/list.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
