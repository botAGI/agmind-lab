#!/usr/bin/env python3
"""Compares the answers of a repeat with the first ones, letter by letter. Standard library only.

    python3 repeats.py             our own repeats, repeats/*
    python3 repeats.py my-raw      yours

It goes through every file of answers (*.jsonl) of the repeat and opens our file of the same name; a file that we do not have is named and left out. Compared is what the
file holds. For a task or a text that is the whole message of the model: its words, its thinking if it had any, and the calls of tools with their arguments. For a question
to a document it is the first 300 characters of the answer, measure.py keeps no more. Only the "id" of a call is left out: the server makes up a random one each time, so it
cannot agree. The start command is compared too, the speed is not.

"X of Y": Y are all questions that our file or the repeat holds, so a missing answer lowers the result. A question counts as the same only if every answer to it is the same,
so one that was asked twice must agree both times. Whatever differs, is missing, is not among ours or was asked twice is named. The last lines name our files that the repeat
does not have: one by one, or the folder as a whole if none of its files was repeated."""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OURS = [HERE / d for d in ("raw", "extra", "cold", "half") if (HERE / d).is_dir()]      # our answers: raw/ in every folder, the others where they exist


def answers(path):
    """name of the question -> all answers that the file holds for it, each with the ids of its calls."""
    found = {}
    with open(path, encoding="utf-8", newline="\n") as f:
        for r in map(json.loads, f):
            ids = []
            if "task" in r:
                key = f"{r['task']} seed {r['seed']}"
                said = r["response"]["choices"][0]["message"] if "response" in r else {"error": r.get("error")}
                ids = [c.pop("id") for c in said.get("tool_calls") or [] if "id" in c]
            elif "question" in r:
                key, said = f"{r['service']}: {r['question']}", [r["answer"], r.get("error")]
            elif "given" in r:
                key, said = f"{r['kind']}: {r['given']}", [r["answer"], r.get("error")]
            else:
                key, said = str(r.get("kind", "a line without a name")), r
            found.setdefault(key, []).append((said, ids))
    return found


def compare(a, b):
    """Our file and that of the repeat: how many questions there are, how many agree, the pairs of ids, and the names of all that do not agree."""
    every, both = list(dict.fromkeys([*a, *b])), [k for k in a if k in b]
    same = [k for k in both if all(x == y for x, _ in a[k] for y, _ in b[k])]
    ids = [pair for k in both for _, x in a[k] for _, y in b[k] for pair in zip(x, y)]
    odd = {"differ": [k for k in both if k not in same], "missing in the repeat": [k for k in a if k not in b], "not among ours": [k for k in b if k not in a],
           "asked twice": [k for k in b if len(b[k]) > 1], "asked twice in ours": [k for k in a if len(a[k]) > 1]}
    return len(every), len(same), ids, odd


def ours(rel):
    """Our file for a file of the repeat: raw/ first, then the folders that lie next to raw/."""
    beside = [HERE / rel] if HERE / rel.parts[0] in OURS else []
    return next((p for p in (HERE / "raw" / rel, *beside, HERE / "extra" / rel) if p.is_file()), None)


def command(path):
    note = path.parent.parent / "server" / f"{path.stem}.{path.parent.name}.json"
    return json.loads(note.read_text(encoding="utf-8")).get("command") if note.is_file() else None


def start(a, b):
    if not (a and b):
        return "no record of the start"
    return ("yes" if a == b else "NO") + "".join(f" ({x})" for x in re.findall(r"-ncmoe \d+", b))


def left(met, whole):
    """Our files that the repeat does not have, folder by folder."""
    lines = []
    for folder in sorted({p.parent for p in whole}):
        all_of_it = sorted(p for p in whole if p.parent == folder)
        gone = [p.stem for p in all_of_it if p not in met]
        if gone:
            lines.append(f"    {folder.relative_to(HERE).as_posix()}, " + (f"all {len(gone)}" if len(gone) == len(all_of_it) else f"{len(gone)} of {len(all_of_it)}: {', '.join(gone)}"))
    return lines


def main():
    folders = [Path(sys.argv[1]).resolve()] if len(sys.argv) > 1 else sorted(p for p in (HERE / "repeats").iterdir() if p.is_dir())
    whole = {p for d in OURS for p in d.glob("*/**/*.jsonl")}
    print("repeat | stage | run | the same, letter for letter | ids of calls left out, and how many of them agree | the same start command")
    same_all = every_all = 0
    cover = []
    for folder in folders:
        met = set()
        for p in sorted(folder.glob("*/**/*.jsonl"), key=lambda p: (p.parent.as_posix(), p.name)):        # answers lie in a folder of their stage
            rel = p.relative_to(folder)
            first = p if folder in OURS else ours(rel)
            if first is None:
                print(folder.name, rel.parent, p.stem, "not compared, we have no such file", sep=" | ")
                continue
            met.add(first)
            every, same, ids, odd = compare(answers(first), answers(p))
            same_all, every_all = same_all + same, every_all + every
            print(folder.name, rel.parent, p.stem, f"{same} of {every}", f"{len(ids)}, {sum(x == y for x, y in ids)}", start(command(first), command(p)), sep=" | ")
            for word, keys in odd.items():
                if keys:
                    print(f"    {word}, {len(keys)}:", "; ".join(keys))
        gone = left(met, whole)
        cover += [f"{folder.name} has {len(met)} of our {len(whole)} files of answers" + (", not repeated are:" if gone else ""), *gone]
    print(f"together {same_all} of {every_all}")
    print("\n".join(cover))
    if not every_all:
        sys.exit("nothing to compare")


if __name__ == "__main__":
    main()
