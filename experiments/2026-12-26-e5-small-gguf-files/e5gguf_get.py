#!/usr/bin/env python3
"""Downloads one file of every ready GGUF copy of multilingual-e5-small (the revision and the file named in e5gguf/heads.json), checks the size and the sha256 given by Hugging Face.

  python e5gguf_get.py [heads_paraphrase.json]        files go to gguf/ready/<owner>__<repo>.gguf
"""
import hashlib
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from e5gguf_heads import fetch

H = Path(__file__).resolve().parent
UA = "model-catalog-script/1.0"
OUT = H / "gguf/ready"
OUT.mkdir(parents=True, exist_ok=True)


def one(x):
    i = json.loads(subprocess.run(["curl", "-sSfL", "-m", "60", "-A", UA, f"https://huggingface.co/api/models/{x['repo']}/revision/{x['sha']}?blobs=true"], capture_output=True, check=True).stdout)
    f = next(s for s in i["siblings"] if s["rfilename"] == x["file"])
    want, size = f["lfs"]["sha256"], f["size"]
    p = OUT / (x["repo"].replace("/", "__") + ".gguf")
    if not (p.exists() and p.stat().st_size == size):
        with open(p, "wb") as o:
            subprocess.run(fetch(f"curl -sSfL -A {UA} 'https://huggingface.co/{x['repo']}/resolve/{x['sha']}/{x['file']}'"), stdout=o, check=True)
    got = hashlib.sha256(p.read_bytes()).hexdigest()
    return x["repo"], x["file"], size, "ok" if got == want else "SHA MISMATCH"


if __name__ == "__main__":
    todo = [x for x in json.loads((H / "e5gguf" / (sys.argv[1] if len(sys.argv) > 1 else "heads.json")).read_text(encoding="utf-8")) if "error" not in x]
    with ThreadPoolExecutor(2) as ex:
        for r in ex.map(one, todo):
            print(*r, flush=True)
