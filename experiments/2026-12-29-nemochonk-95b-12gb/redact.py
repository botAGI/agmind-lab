#!/usr/bin/env python3
"""Prepares raw/ for publication. Standard library only.

    python3 redact.py RAW_DIR OUT_DIR > redaction.txt
    python3 redact.py --other COLD_DIR OUT_DIR > cold/redaction.txt        (half/ the same)
    python3 redact.py --repeats RAW_DIR OUT_DIR > repeats/redaction.txt

1. Only the files of the closed lists below are published. A missing file, or one that is not on the list, stops the script.
2. The home folder in front of a path is replaced by ~ in every file, byte by byte.
3. The keys of the *.json files are written in Russian on our side; here they are translated into English, together with a few service phrases of our own
   (translate_keys.py). The answers of the model are not touched.
4. ram.csv is cut to the lines of this model, env.json to the entry of its file.
5. Then every published file is read again from the disk and compared with the original, value by value: only the home folder, the keys, the named
   phrases and what step 4 names differ, and nothing forbidden is left.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
from translate_keys import KEEP, KEYS, PHRASES, STEP_NAMES, translate

OTHER, AGAIN = "--other" in sys.argv, "--repeats" in sys.argv
RAW, OUT = (Path(x) for x in sys.argv[1:] if not x.startswith("--"))
STEPS = ["asis/nemo"] + [f"{how}/nemo-f16-{n}" for how in ("auto", "cache") for n in (8192, 32768, 131072)] + ["again/auto-32768", "again/cache-32768", "tuned/nemo-f16-32768"]
STEPS += [f"more/{how}-32768-run{i}" for i in (3, 4, 5) for how in ("cache", "auto")] + [f"share/cache-32768-run{i}" for i in (1, 2, 3)]
ALLOW = [f"{s}/{f}" for s in STEPS for f in ("step.json", "server.log", "gpu.csv")] + [f"{s}/nemochonk.jsonl" for s in ("terms", "tasks", "texts", "texts2", "think")]
ALLOW += [f"server/nemochonk.{s}.json" for s in ("terms", "tasks", "texts", "texts2", "think")] + ["env.json", "chosen.json", "ram.csv", "io.csv", "tune/advice.json", "tune/tune.txt"]
ALLOW += [f"work/{s}/nemochonk.jsonl" for s in ("tasks", "terms")] + [f"work/server/nemochonk.{s}.json" for s in ("tasks", "terms")] + ["work/chosen.json"]
if OTHER:                                                              # the texts and the tasks once more at another temperature, 0.1 (cold/) or 0.5 (half/)
    ALLOW = ["chosen.json"] + [f"{s}/nemochonk.jsonl" for s in ("texts", "texts2", "tasks")] + [f"server/nemochonk.{s}.json" for s in ("texts", "texts2", "tasks")]
if AGAIN:                                                              # our own run of repeat.sh quick: the answers to the tasks
    ALLOW = ["quick/tasks/nemochonk.jsonl", "quick/server/nemochonk.tasks.json"]
FILE = "NemoChonk-Nano-95B-A7B-Preview-UD-IQ2_XXS.gguf"
HOME = re.compile(rb"/home/[^/\s'\"\\]+")
FORBIDDEN = re.compile(rb"/home/|/Users/")


def same(old, new, key=""):
    """The published object against the original: same structure, same values, only the keys and the named phrases differ."""
    if isinstance(old, dict):
        return isinstance(new, dict) and len(old) == len(new) and all(KEYS.get(k, k) in new and same(v, new[KEYS.get(k, k)], k) for k, v in old.items())
    if isinstance(old, list):
        return isinstance(new, list) and len(old) == len(new) and all(same(a, b, key) for a, b in zip(old, new))
    if old == new:
        return True
    if key == "вопрос" and old in STEP_NAMES:
        return new == STEP_NAMES[old]
    return isinstance(old, str) and key not in KEEP and re.sub("|".join(map(re.escape, PHRASES)), "#", old) == re.sub("|".join(map(re.escape, PHRASES.values())), "#", new)


def ours(name, data):
    """Step 4: the lines of ram.csv and the entry of env.json that belong to this measurement."""
    if name == "ram.csv":
        head, *rows = data.decode().splitlines(keepends=True)
        return "".join([head, *(r for r in rows if r.split(",")[3] == FILE)]).encode()
    if name == "env.json":
        d = json.loads(data)
        d["файлы"] = {FILE: d["файлы"][FILE]}
        return json.dumps(d, ensure_ascii=False).encode()
    return data


found = {str(p.relative_to(RAW)) for p in RAW.rglob("*") if p.is_file()}
if found != set(ALLOW):
    sys.exit(f"not on the list: {sorted(found - set(ALLOW))}, missing: {sorted(set(ALLOW) - found)}")
if OUT.exists() and any(OUT.iterdir()):
    sys.exit("the output folder is not empty")
homes, keys = {}, {}
for name in ALLOW:
    clean, homes[name] = HOME.subn(b"~", ours(name, (RAW / name).read_bytes()))
    count = {"keys": 0, "phrases": 0}
    if name.endswith(".json"):
        clean = (json.dumps(translate(json.loads(clean), "", count), ensure_ascii=False, indent=1) + "\n").encode()
    keys[name] = count["keys"]
    (OUT / name).parent.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_bytes(clean)

print(f"{'published file':44} home folder  keys  sha256 of the published file, read back from the disk")
for name in sorted(ALLOW):
    data, was = (OUT / name).read_bytes(), HOME.sub(b"~", ours(name, (RAW / name).read_bytes()))
    if FORBIDDEN.search(data):
        sys.exit(f"something forbidden is left in {name}")
    if not (same(json.loads(was), json.loads(data)) if name.endswith(".json") else was == data):
        sys.exit(f"{name} differs from the original in something else")
    print(f"{name:44} {homes[name]:11}  {keys[name]:4}  {hashlib.sha256(data).hexdigest()}")
if {str(p.relative_to(OUT)) for p in OUT.rglob("*") if p.is_file()} != set(ALLOW):
    sys.exit("the output folder does not match the list")
print(f"{len(ALLOW)} files, {sum(homes.values())} home folders cut, {sum(keys.values())} keys translated, nothing forbidden left")
