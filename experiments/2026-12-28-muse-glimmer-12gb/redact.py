#!/usr/bin/env python3
"""Prepares raw/ for publication. Standard library only.

    python3 redact.py RAW_DIR OUT_DIR > redaction.txt

1. Only the files of the closed list below are published. A missing file, or one that is neither on the list
   nor named as part of a later write-up, stops the script.
2. The home folder is cut out of every file, byte by byte; the folder of our own project goes with it.
3. The keys of the JSON files are written in Russian on our side; here they are translated into English, together
   with a few service phrases of our own (translate_keys.py). The answers of the model are not touched.
4. Then every published file is read again from the disk and compared with the original, value by value:
   only the keys and the named phrases differ, and nothing forbidden is left.
"""
import hashlib, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
from translate_keys import KEEP, KEYS, PHRASES, STEP_NAMES, translate

RAW, OUT = Path(sys.argv[1]), Path(sys.argv[2])
STEPS = [f"asis/{m}" for m in ("iq3", "iq2", "q4")]
STEPS += [f"ladder/iq3-f16-{n}" for n in (8192, 32768, 65536, 114688)] + [f"ladder/iq3-q8-{n}" for n in (65536, 131072, 188416)]
STEPS += [f"ladder/iq2-f16-{n}" for n in (8192, 32768, 65536, 131072, 229376)] + [f"draft/iq2-f16-{n}" for n in (8192, 32768, 40960)]
STEPS += [f"draft-n/iq2-f16-{n}" for n in ("8192-n4", "8192-n8", "32768-n4", "40960-n4")] + ["control/iq3-f16-65536", "control/iq3-q8-65536", "control/page-command", "memory/iq3-f16-114688", "memory/iq3-f16-65536", "page/main", "page/drafter"]
ALLOW = [f"{s}/{f}" for s in STEPS for f in ("step.json", "server.log", "gpu.csv")]
ALLOW += [f"fit/{n}.json" for n in ("iq3-f16", "iq3-q8", "iq3-f16-draft", "iq2-f16", "iq2-q8", "iq2-f16-draft")]
ALLOW += [f"tasks/{n}.jsonl" for n in ("iq3-low", "iq3-medium", "iq3-high", "iq3-xhigh", "iq2-low", "iq2-low-draft", "iq2-low-draft4", "q4-low", "qwen4-low", "qwen4-default")]
ALLOW += [f"terms/{n}.jsonl" for n in ("iq3-low", "iq2-low", "q4-low", "qwen4-low", "qwen4-off")] + ["interview.jsonl", "env.json", "ram.csv", "ram-65536.csv", "book-tokens.json", "qwen4-ladder/card.txt"]
ALLOW += [f"qwen4-ladder/mtp/ctx{n}/{f}" for n in (8192, 32768, 65536, 131072, 262144) for f in ("step.json", "server.log", "engine.log", "gpu.csv")]
ALLOW += [f"control/qwen4-{i}/mtp/ctx{n}/{f}" for i in (1, 2) for n in (8192, 65536) for f in ("step.json", "server.log", "engine.log", "gpu.csv")]
ALLOW += [f"repeat/{n}" for n in ("tasks-iq2-low.jsonl", "tasks-qwen4-low.jsonl", "terms-qwen4-off.jsonl", "count.txt")]
ALLOW += [f"starts/tasks-{n}.log" for n in ("iq3-low", "iq3-medium", "iq3-high", "iq3-xhigh", "iq2-low", "iq2-low-draft", "iq2-low-draft4", "q4-low", "qwen4-low", "qwen4-default")]
ALLOW += [f"starts/terms-{n}.log" for n in ("iq3-low", "iq2-low", "q4-low", "qwen4-off")]
LATER = re.compile(r"kv/|ladder/iq3-q4-|ladder/iq3-q8-(8192|32768|114688)/|qwen4-ladder/(summary|run|ladder)|control/qwen4-[12]/[^/]+$")          # measurements of the next write-up and leftovers of the ladder script

HOME = re.compile(rb"/home/[^/\s'\"\\]+")
PROJECT = re.compile(rb"~/Projects/[^\s'\"\\]*/")
FORBIDDEN = re.compile(rb"/home/|/Users/|Projects/")
count = {}


def same(old, new, key=""):
    """The published object against the original: same structure, same values, only the named phrases differ."""
    if isinstance(old, dict):
        return isinstance(new, dict) and len(old) == len(new) and all(KEYS.get(k, k) in new and same(v, new[KEYS.get(k, k)], k) for k, v in old.items())
    if isinstance(old, list):
        return isinstance(new, list) and len(old) == len(new) and all(same(a, b, key) for a, b in zip(old, new))
    if old == new:
        return True
    if not isinstance(old, str) or key in KEEP - {"вопрос"}:
        return False
    return new == STEP_NAMES.get(old) if key == "вопрос" else re.sub("|".join(map(re.escape, PHRASES)), "#", old) == re.sub("|".join(map(re.escape, PHRASES.values())), "#", new)


def russian_keys(x):
    return [k for k in x if re.search("[а-яё]", k)] + [r for v in x.values() for r in russian_keys(v)] if isinstance(x, dict) else [r for v in x for r in russian_keys(v)] if isinstance(x, list) else []


def objects(data, name):
    return [json.loads(x) for x in data.split(b"\n") if x.strip()] if name.endswith(".jsonl") else [json.loads(data)]


found = {str(p.relative_to(RAW)) for p in RAW.rglob("*") if p.is_file()}
later = {f for f in found if LATER.match(f)}
if found - later != set(ALLOW):
    sys.exit(f"not on the list: {sorted(found - later - set(ALLOW))}, missing: {sorted(set(ALLOW) - found)}")
if OUT.exists() and any(OUT.iterdir()):
    sys.exit("the output folder is not empty")

done = {}
for name in ALLOW:
    clean, homes = HOME.subn(b"~", (RAW / name).read_bytes())
    clean = PROJECT.sub(b"", clean)
    count.update(keys=0, phrases=0)
    if name.endswith((".json", ".jsonl")):
        objs = objects(clean, name)
        if name == "env.json":
            objs[0]["файлы"] = {k: v for k, v in objs[0]["файлы"].items() if "Muse" in k}                        # the same laptop holds the files of another write-up
        new = [translate(o, count=count) for o in objs]
        text = "".join(json.dumps(o, ensure_ascii=False) + "\n" for o in new) if name.endswith(".jsonl") else json.dumps(new[0], ensure_ascii=False, indent=1) + "\n"
        published = text.encode()
    else:
        objs, published = None, clean
    to = OUT / name
    to.parent.mkdir(parents=True, exist_ok=True)
    to.write_bytes(published)
    done[name] = (homes, count["keys"], count["phrases"], objs, clean)

print(f"{'published file':42} home folder  keys  phrases  sha256 of the published file, read back from the disk")
for name in sorted(done):
    homes, keys, phrases, objs, clean = done[name]
    data = (OUT / name).read_bytes()
    if FORBIDDEN.search(data):
        sys.exit(f"something forbidden is left in {name}")
    if objs is None:
        assert data == clean, name
    else:
        new = objects(data, name)
        if len(new) != len(objs) or not all(same(a, b) for a, b in zip(objs, new)):
            sys.exit(f"{name} differs from the original in more than keys")
        if name != "env.json" and any(map(russian_keys, new)):
            sys.exit(f"{name}: a key was left untranslated")
    print(f"{name:42} {homes:11}  {keys:4}  {phrases:7}  {hashlib.sha256(data).hexdigest()}")
if {str(p.relative_to(OUT)) for p in OUT.rglob("*") if p.is_file()} != set(ALLOW):
    sys.exit("the output folder does not match the list")
print(f"{len(done)} files, {sum(v[0] for v in done.values())} home folders cut, {sum(v[1] for v in done.values())} keys and {sum(v[2] for v in done.values())} phrases translated, nothing forbidden left")
