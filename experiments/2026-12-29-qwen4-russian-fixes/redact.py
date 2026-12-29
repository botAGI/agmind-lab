#!/usr/bin/env python3
"""Prepares raw/ and repeats/ for publication. Standard library only.

    python3 redact.py RAW_DIR OUT_DIR > redaction.txt
    python3 redact.py --repeats REPEATS_DIR OUT_DIR > repeats/redaction.txt

1. Only the files of the two closed lists below are published. A missing file, or one that is not on the list, stops the script.
2. The home folder in front of a path is replaced by ~ in every file, byte by byte.
3. The keys of the notes about the server (*.json) are written in Russian on our side; here they are translated into English, together with a few service phrases
   of our own (translate_keys.py). The answers of the models are not touched.
4. Then every published file is read again from the disk and compared with the original, value by value: only the home folder, the keys and the
   named phrases differ, and nothing forbidden is left.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
from translate_keys import KEEP, KEYS, PHRASES, translate

AGAIN = sys.argv[1] == "--repeats"
RAW, OUT = map(Path, sys.argv[2 if AGAIN else 1:])
FOUR, TWO = "qwen4-35b-a3b-4bit", "qwen4-35b-a3b"
FIXES = [f"{FOUR}-{k}" for k in ("rufix", "mlfix", "duo", "head")] + [f"{TWO}-{k}" for k in ("rufix", "head")]
COLD = [f"{FOUR}-cold", f"{FOUR}-head-cold"]
STAGES = {"terms": [FOUR, TWO, *FIXES], "tasks": [FOUR, f"{FOUR}-advised", TWO, f"{TWO}-advised", *FIXES, *COLD]}
STAGES["texts"] = STAGES["texts2"] = [*STAGES["tasks"], f"{FOUR}-cool"]
ALLOW = [f"{s}/{m}.jsonl" for s, ms in STAGES.items() for m in ms] + [f"server/{m}.{s}.json" for s, ms in STAGES.items() for m in ms]
ALLOW += [f"server/{TWO}-{k}.{s}.{n}.failed.json" for k in ("rufix", "head") for s in STAGES for n in range(4)] + [f"server/{TWO}-head.tasks.4.failed.json", "ram.csv"]          # starts that did not fit, and one that ran out of card memory after 18 answers
if AGAIN:
    QUICK = [TWO, f"{TWO}-rufix"]
    ALLOW = [f"{n}-quick/{a}" for n in (1, 2) for m in QUICK for a in (f"texts/{m}.jsonl", f"server/{m}.texts.json")]
    ALLOW += [f"1-quick/server/{m}.texts.{n}.failed.json" for m in QUICK for n in range(4)]                                    # the first repeat still tried the settings that do not fit
    ALLOW += [a for s in ("texts", "tasks") for a in (f"3-head/{s}/{TWO}-head.jsonl", f"3-head/server/{TWO}-head.{s}.json")]
HOME = re.compile(rb"/home/[^/\s'\"\\]+")
FORBIDDEN = re.compile(rb"/home/|/Users/|Projects/")


def same(old, new, key=""):
    """The published object against the original: same structure, same values, only the keys and the named phrases differ."""
    if isinstance(old, dict):
        return isinstance(new, dict) and len(old) == len(new) and all(KEYS.get(k, k) in new and same(v, new[KEYS.get(k, k)], k) for k, v in old.items())
    if isinstance(old, list):
        return isinstance(new, list) and len(old) == len(new) and all(same(a, b, key) for a, b in zip(old, new))
    if old == new:
        return True
    return isinstance(old, str) and key not in KEEP and re.sub("|".join(map(re.escape, PHRASES)), "#", old) == re.sub("|".join(map(re.escape, PHRASES.values())), "#", new)


found = {str(p.relative_to(RAW)) for p in RAW.rglob("*") if p.is_file()}
if found != set(ALLOW):
    sys.exit(f"not on the list: {sorted(found - set(ALLOW))}, missing: {sorted(set(ALLOW) - found)}")
if OUT.exists() and any(OUT.iterdir()):
    sys.exit("the output folder is not empty")
homes, keys = {}, {}
for name in ALLOW:
    clean, homes[name] = HOME.subn(b"~", (RAW / name).read_bytes())
    count = {"keys": 0, "phrases": 0}
    if name.endswith(".json"):
        clean = (json.dumps(translate(json.loads(clean), "", count), ensure_ascii=False, indent=1) + "\n").encode()
    keys[name] = count["keys"]
    (OUT / name).parent.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_bytes(clean)

print(f"{'published file':44} home folder  keys  sha256 of the published file, read back from the disk")
for name in sorted(ALLOW):
    data, was = (OUT / name).read_bytes(), HOME.sub(b"~", (RAW / name).read_bytes())
    if FORBIDDEN.search(data):
        sys.exit(f"something forbidden is left in {name}")
    if not (same(json.loads(was), json.loads(data)) if name.endswith(".json") else was == data):
        sys.exit(f"{name} differs from the original in something else")
    print(f"{name:44} {homes[name]:11}  {keys[name]:4}  {hashlib.sha256(data).hexdigest()}")
if {str(p.relative_to(OUT)) for p in OUT.rglob("*") if p.is_file()} != set(ALLOW):
    sys.exit("the output folder does not match the list")
print(f"{len(ALLOW)} files, {sum(homes.values())} home folders cut, {sum(keys.values())} keys translated, nothing forbidden left")
