#!/usr/bin/env python3
"""Prepares raw/, extra/ and repeats/ for publication. Standard library only.

    python3 redact.py RAW_DIR OUT_DIR > redaction.txt
    python3 redact.py --extra RAW_DIR OUT_DIR > extra/redaction.txt
    python3 redact.py --repeats RAW_DIR OUT_DIR > repeats/redaction.txt

1. Only the files of the closed lists below are published. A missing file, or one that is not on the list, stops the script.
2. The home folder in front of a path is replaced by ~ in every file, byte by byte. ram.csv of extra/ is cut to the models of this folder (models.tsv).
3. The keys of the notes about the server (*.json) are written in Russian on our side; here they are translated into English, together with a few service phrases
   of our own (translate_keys.py). The answers of the models are not touched.
4. Then every published file is read again from the disk and compared with the original, value by value: only the home folder, the keys, the
   named phrases and the cut lines of ram.csv differ, and nothing forbidden is left.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
from translate_keys import KEEP, KEYS, PHRASES, translate

EXTRA, AGAIN = "--extra" in sys.argv, "--repeats" in sys.argv
RAW, OUT = (Path(x) for x in sys.argv[1:] if not x.startswith("--"))
MODELS = ("gemma-4-12b", "gemma-4-12b-qat", "gemma-4-26b-a4b", "muse", "qwen3.8-27b", "qwen4-35b-a3b", "ornith-1.5-9b", "qwen3.5-9b", "inkling-2-mini", "qwen3-vl-8b", "ministral-3-8b", "qwen2.5-14b", "qwen3-14b",
          "gigachat3.1-10b", "llama-3.1-8b", "gpt-oss-20b", "lfm2.5-24b", "t-lite-2.1", "glm-4-9b", "qwen2.5-7b", "qwen3-4b")
THINK = ("gemma-4-12b", "gemma-4-12b-qat", "gemma-4-26b-a4b", "muse", "qwen3.8-27b", "qwen4-35b-a3b", "ornith-1.5-9b", "qwen3.5-9b", "inkling-2-mini", "qwen3-14b", "gpt-oss-20b", "qwen3-4b")         # the ones with a thinking switch
STAGES = {"terms": MODELS, "tasks": MODELS, "texts": MODELS, "texts2": MODELS, "caps": MODELS, "think": THINK}
FAILED = {("qwen4-35b-a3b", s): 4 for s in STAGES} | {("gpt-oss-20b", s): 1 for s in STAGES if s != "think"}              # starts that did not fit, before the one that did; the last step of all began with the one that fits
FIRST = {"inkling-2-mini": ("terms", "tasks"), "lfm2.5-24b": ("terms", "tasks", "texts")}
ALLOW = [f"{s}/{m}.jsonl" for s, ms in STAGES.items() for m in ms] + [f"server/{m}.{s}.json" for s, ms in STAGES.items() for m in ms]
ALLOW += [f"server/{m}.{s}.{n}.failed.json" for (m, s), k in FAILED.items() for n in range(k)]
ALLOW += [f"first-try/{m}.{s}{x}" for m, ss in FIRST.items() for s in ss for x in (".jsonl", ".server.json")] + ["first-try/README.md", "server/qwen4-35b-a3b.terms.failed.json"]
if EXTRA:                                                              # the runs with the settings of the makers, at a temperature of 0.1, with the four-bit file of Qwen4 and of five more models made for Russian
    TUNED = ("yandexgpt-5-lite-8b", "qvikhr-3-8b", "vikhr-nemo-12b", "saiga-gemma3-12b", "vistral-24b")
    ADVISED = [f"{m}-advised" for m in ("qwen4-35b-a3b", "qwen3.8-27b", "qwen3.5-9b", "qwen3-14b", "qwen3-4b", "qwen3-vl-8b", "ornith-1.5-9b", "t-lite-2.1", "ministral-3-8b", "qwen4-35b-a3b-4bit")]
    COLD = [f"{m}-cold" for m in ("gemma-4-12b", "gigachat3.1-10b", "gemma-4-26b-a4b", "muse", "t-lite-2.1", "qwen3.5-9b", "ornith-1.5-9b")]
    BOTH = [f"{m}-cold" for m in ("gemma-4-12b", "gemma-4-26b-a4b", "ornith-1.5-9b", "muse", "qwen3.5-9b")]         # thinking on and 0.1 together
    STAGES = {"terms": ["qwen4-35b-a3b-4bit", *TUNED], "think": BOTH, **{s: [*ADVISED, *COLD, "qwen4-35b-a3b-4bit", *TUNED, *(f"{m}-cold" for m in TUNED)] for s in ("tasks", "texts", "texts2")}}
    ALLOW = [f"{s}/{m}.jsonl" for s, ms in STAGES.items() for m in ms] + [f"server/{m}.{s}.json" for s, ms in STAGES.items() for m in ms]
    ALLOW += [f"server/qwen4-35b-a3b-advised.{s}.{n}.failed.json" for s in ("tasks", "texts", "texts2") for n in range(4)] + ["ram.csv"]
    ALLOW += [x for k in ("f16", "user") for x in (f"documents-check/vikhr-nemo-12b.{k}.jsonl", f"server/vikhr-nemo-12b.{k}.documents-check.json")]          # its 84 questions in two other ways
if AGAIN:                                                              # our own run of repeat.sh quick
    ALLOW = [f"quick/{a}" for s in ("tasks", "texts") for a in (f"{s}/gemma-4-12b.jsonl", f"server/gemma-4-12b.{s}.json")]
HOME = re.compile(rb"/home/[^/\s'\"\\]+")
FORBIDDEN = re.compile(rb"/home/|/Users/")

FILES = {x.split("\t")[1].encode() for x in (Path(__file__).resolve().parent / "models.tsv").read_text(encoding="utf-8").splitlines()[1:]} if EXTRA else set()
left_out = 0


def ours(data):
    """ram.csv without the lines of other models: the first line and those whose model file stands in models.tsv."""
    global left_out
    head, *rows = data.splitlines(True)
    keep = [r for r in rows if r.split(b",")[3] in FILES]
    left_out = len(rows) - len(keep)
    return b"".join([head, *keep])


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
    clean = ours(clean) if name == "ram.csv" else clean
    if name.endswith(".json"):
        clean = (json.dumps(translate(json.loads(clean), "", count), ensure_ascii=False, indent=1) + "\n").encode()
    keys[name] = count["keys"]
    (OUT / name).parent.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_bytes(clean)

print(f"{'published file':44} home folder  keys  sha256 of the published file, read back from the disk")
for name in sorted(ALLOW):
    data, was = (OUT / name).read_bytes(), HOME.sub(b"~", (RAW / name).read_bytes())
    was = ours(was) if name == "ram.csv" else was
    if FORBIDDEN.search(data):
        sys.exit(f"something forbidden is left in {name}")
    if not (same(json.loads(was), json.loads(data)) if name.endswith(".json") else was == data):
        sys.exit(f"{name} differs from the original in something else")
    print(f"{name:44} {homes[name]:11}  {keys[name]:4}  {hashlib.sha256(data).hexdigest()}")
if {str(p.relative_to(OUT)) for p in OUT.rglob("*") if p.is_file()} != set(ALLOW):
    sys.exit("the output folder does not match the list")
print(f"{len(ALLOW)} files, {sum(homes.values())} home folders cut, {sum(keys.values())} keys translated, nothing forbidden left" + (f"; {left_out} lines about another model left out of ram.csv" if EXTRA else ""))
