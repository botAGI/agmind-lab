#!/usr/bin/env python3
"""Starts the llama-server lines of command*.sh exactly as they are printed and writes down what the server says: command-check.json. Standard library only.

    python3 command_check.py

The model and the fixes are looked for in $MUSE_STAND/models and $MUSE_STAND/models/lora, the server in $MUSE_STAND/src/llama.cpp-b13747/build-cuda/bin; $MUSE_STAND is
~/muse-stand unless you set it. For each line: the fixes and their scale, the window, the sampling, whether thinking is off without a word about it in the request,
and the first text of raw/texts asked once more with the same seed. The same letters mean that the printed line is the one that was measured."""
import json
import os
import re
import resource
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
STAND = Path(os.environ.get("MUSE_STAND", Path.home() / "muse-stand"))
BUILD = STAND / "src/llama.cpp-b13747/build-cuda"
URL = "http://127.0.0.1:9931"                                            # no port in the command: this is the default of the build
SAMPLING = ("temperature", "top_k", "top_p", "min_p", "repeat_penalty", "presence_penalty")


def out(*a):
    r = subprocess.run(a, capture_output=True, text=True, env={**os.environ, "LC_ALL": "C"})
    return (r.stdout + r.stderr).strip()


def ask(path, body=None, wait=900):
    r = urllib.request.Request(URL + path, None if body is None else json.dumps(body).encode(), {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, timeout=wait))


def alive():
    try:
        return ask("/health", wait=2).get("status") == "ok"
    except Exception:
        return False


def machine():
    cmake = next(iter(BUILD.glob("CMakeFiles/*/CMakeCUDACompiler.cmake")), None)
    cuda = re.search(r'CMAKE_CUDA_COMPILER_VERSION "([\d.]+)"', cmake.read_text()) if cmake else None
    return {"processor": re.search(r"Model name:\s*(.+)", out("lscpu"))[1], "memory_mib": int(out("free", "-m").splitlines()[1].split()[1]),
            "card, driver, memory": out("nvidia-smi", "--query-gpu=name,driver_version,memory.total", "--format=csv,noheader"), "kernel": out("uname", "-r"),
            "llama-server --version": out(str(BUILD / "bin/llama-server"), "--version").splitlines()[:2], "compiled with CUDA": cuda and cuda[1]}


def measured(file, lora, sampling):
    """The run of raw/texts that had the same model file, fixes and sampling."""
    for p in sorted((HERE / "raw/server").glob("*.texts.json")):
        n = json.loads(p.read_text(encoding="utf-8"))
        if n["file"] == file and sorted((x["path"], x["scale"]) for x in n.get("lora") or []) == sorted(lora) and {k: n["sampling"].get(k) for k in SAMPLING} == sampling:
            with open(HERE / "raw/texts" / f"{n['model']}.jsonl", encoding="utf-8", newline="\n") as f:
                return n["model"], json.loads(next(iter(f)))
    return None, None


def check(line, folder):
    log = open(folder / "server.log", "w")
    server = subprocess.Popen(["bash", "-c", "exec " + line], cwd=folder, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                              env={**os.environ, "PATH": f"{BUILD / 'bin'}:{os.environ['PATH']}"}, preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_CORE, (1, 1)))
    note = {"command": line, "started": time.strftime("%Y-%m-%d %H:%M:%S %z")}
    try:
        while not alive():
            if server.poll() is not None:
                return {**note, "error": f"the server stopped with code {server.returncode}"}
            time.sleep(.5)
        p = ask("/props")
        g = p["default_generation_settings"]
        note.update(model=os.path.basename(p["model_path"]), window=g["n_ctx"], sampling={k: round(g["params"][k], 3) for k in SAMPLING},
                    fixes=[{"file": os.path.basename(x["path"]), "scale": x["scale"]} for x in ask("/lora-adapters")])
        spec = json.loads((HERE / "texts.json").read_text(encoding="utf-8"))
        say = {"messages": [{"role": "system", "content": spec["system"]}, {"role": "user", "content": spec["texts"][0]["prompt"]}]}
        text = lambda **k: ask("/apply-template", {**say, **({"chat_template_kwargs": k} if k else {})})["prompt"]
        note["thinking is off without a word about it in the request"] = text() == text(enable_thinking=False) != text(enable_thinking=True)
        a = ask("/v1/chat/completions", {**say, "seed": 1, "max_tokens": 3000})
        words = a["choices"][0]["message"].get("content") or ""
        run, row = measured(note["model"], [(x["file"], x["scale"]) for x in note["fixes"]], note["sampling"])
        note.update(asked=spec["texts"][0]["id"] + ", seed 1", answer=words, tokens_per_second=round(a["timings"]["predicted_per_second"], 1), measured_as=run,
                    same_letters_as_in_raw_texts=bool(row) and words == row["response"]["choices"][0]["message"].get("content"), card_mib=int(out("nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits")))
        return note
    finally:
        server.terminate()
        server.wait()
        log.close()


if __name__ == "__main__":
    if alive():
        sys.exit(f"{URL} is taken by another server")
    folder = Path(tempfile.mkdtemp(prefix="command-", dir=os.environ.get("TMPDIR") or STAND / "out"))
    for p in (*(STAND / "models").glob("*.gguf"), *(STAND / "models/lora").glob("*.gguf")):
        (folder / p.name).symlink_to(p)                                  # the command is printed for a folder where all files lie together
    notes = [check(x, folder) for p in sorted(HERE.glob("command*.sh")) for x in p.read_text(encoding="utf-8").splitlines() if x.startswith("llama-server ")]
    (HERE / "command-check.json").write_text(json.dumps({"machine": machine(), "commands": notes}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for n in notes:
        print(n.get("error") or f"{n['measured_as']}: fixes {len(n['fixes'])}, temperature {n['sampling']['temperature']:g}, the same letters as in raw/texts: {n['same_letters_as_in_raw_texts']}, {n['card_mib']} MiB", "|", n["command"])
