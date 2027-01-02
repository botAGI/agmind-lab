#!/usr/bin/env python3
"""Writes down what shows which build of llama.cpp the runs used, what laptop it was and which card drives the screen: machine.json. Standard library only, Linux.

    python3 machine.py          writes my-raw/machine.json (or $MUSE_RAW/machine.json); ours lies next to this script

llama-server was built from the archive that GitHub makes for the tag b13747, not from a git checkout. That is why it calls itself "build 0, commit unknown". The archive
names its commit. Here every file of it is compared with the source folder, and the libraries that llama-server loads are searched for the names of the source files they
were compiled from: the compiler leaves them there with the folder.
The archive has to lie next to its unpacked folder, as $MUSE_STAND/src/llama-b13747.tar.gz."""
import hashlib
import json
import os
import re
import subprocess
import tarfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
STAND = Path(os.environ.get("MUSE_STAND", Path.home() / "muse-stand"))
ARCHIVE, SOURCE = STAND / "src/llama-b13747.tar.gz", STAND / "src/llama.cpp-b13747"
SERVER = SOURCE / "build-cuda/bin/llama-server"
stamp = lambda s: time.strftime("%Y-%m-%d %H:%M:%S %z", time.localtime(s))


def out(*a):
    r = subprocess.run(a, capture_output=True, text=True, env={**os.environ, "LC_ALL": "C"})
    return (r.stdout + r.stderr).strip()


def archive():
    equal, differ = 0, []
    with tarfile.open(ARCHIVE) as t:
        for m in t:
            p = SOURCE.parent / m.name
            if m.isfile() or m.issym():
                ok = os.readlink(p) == m.linkname if m.issym() and p.is_symlink() else m.isfile() and p.is_file() and p.read_bytes() == t.extractfile(m).read()
                equal += ok
                differ += [] if ok else [m.name]
        commit = t.pax_headers.get("comment")
    return {"archive": ARCHIVE.name, "sha256": hashlib.sha256(ARCHIVE.read_bytes()).hexdigest(), "commit named in the archive": commit,
            "files equal to the source folder": equal, "files that differ": differ}


def libraries():
    """Those of llama.cpp that the server loads, and the source files whose names stand in them."""
    found = {}
    for name, path in re.findall(r"(lib(?:llama|ggml|mtmd)\S*) => (\S+)", out("ldd", str(SERVER))):
        p = Path(path).resolve()
        names = {x.decode() for x in re.findall(rb"/llama\.cpp-b13747/((?:src|ggml|common|tools)/[\w./-]+\.(?:cpp|hpp|cuh|cu|c|h))\b", p.read_bytes())}
        found[name] = {"from the build folder": p.parent == SERVER.parent, "built": stamp(p.stat().st_mtime), "source files named inside": len(names), "of them in the source folder": sum((SOURCE / n).is_file() for n in names)}
    return found


def laptop():
    """Processor, memory, graphics card, and the drive with the model files."""
    source, system = out("findmnt", "-no", "SOURCE,FSTYPE", "-T", str(STAND / "models")).split()
    lines = [dict(re.findall(r'(\w+)="([^"]*)"', x)) for x in out("lsblk", "-sPo", "TYPE,TRAN,MODEL", source.split("[")[0]).splitlines()]
    return {"processor": re.search(r"Model name:\s*(.+)", out("lscpu"))[1], "memory_mib": int(out("free", "-m").splitlines()[1].split()[1]),
            "card, driver, memory": out("nvidia-smi", "--query-gpu=name,driver_version,memory.total", "--format=csv,noheader"),
            "drive with the model files": [{"model": x["MODEL"].strip(), "connected by": x["TRAN"]} for x in lines if x["TYPE"] == "disk"], "file system": system}


def screen():
    card = lambda p: os.path.basename(os.path.realpath(p.parent / "device/device/driver")) if (p.parent / "device/device/driver").exists() else "?"
    lines = [(p.parent.name.split("-", 1)[1], card(p), p.read_text().strip()) for p in sorted(Path("/sys/class/drm").glob("card*-*/status"))]
    return {"connected": [f"{a}, {b}" for a, b, c in lines if c == "connected"], "connectors of the NVIDIA card, all not connected": [a for a, b, c in lines if b == "nvidia" and c == "disconnected"],
            "nvidia-smi, display_attached": out("nvidia-smi", "--query-gpu=display_attached", "--format=csv,noheader")}


if __name__ == "__main__":
    note = {"recorded": stamp(time.time()), "laptop": laptop(), "source": archive(), "libraries of llama.cpp that llama-server loads": libraries(), "screen": screen()}
    to = Path(os.environ.get("MUSE_RAW") or HERE / "my-raw").resolve()
    to.mkdir(parents=True, exist_ok=True)
    (to / "machine.json").write_text(json.dumps(note, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(note, ensure_ascii=False, indent=1))
