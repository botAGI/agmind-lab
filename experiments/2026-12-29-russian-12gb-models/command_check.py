#!/usr/bin/env python3
"""Starts the llama-server line of command.sh exactly as it is printed and writes down what the server says: my-raw/command-check.json (or $MUSE_RAW/…); ours lies next to this script. Standard library only.

    python3 command_check.py

The model is looked for in $MUSE_STAND/models, the server in $MUSE_STAND/src/llama.cpp-b13747/build-cuda/bin; $MUSE_STAND is ~/muse-stand unless you set it.
Written down: the window, the sampling, whether the model gets the same prompt as in our run although the request says nothing about thinking, and the first text of
raw/texts asked once more with the same seed. The same letters mean that the printed line is the one that was measured."""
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


def measured(file, sampling):
    """The run of raw/texts that had the same model file and sampling."""
    for p in sorted((HERE / "raw/server").glob("*.texts.json")):
        n = json.loads(p.read_text(encoding="utf-8"))
        if n["file"] == file and {k: n["sampling"].get(k) for k in SAMPLING} == sampling:
            with open(HERE / "raw/texts" / f"{n['model']}.jsonl", encoding="utf-8", newline="\n") as f:
                return n, json.loads(next(iter(f)))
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
        note.update(model=os.path.basename(p["model_path"]), window=g["n_ctx"], sampling={k: round(g["params"][k], 3) for k in SAMPLING})
        run, row = measured(note["model"], note["sampling"])
        if not run:
            return {**note, "error": "no run in raw/texts with this file and this sampling"}
        spec = json.loads((HERE / "texts.json").read_text(encoding="utf-8"))
        say = {"messages": [{"role": "system", "content": spec["system"]}, {"role": "user", "content": spec["texts"][0]["prompt"]}]}
        text = lambda k=None: ask("/apply-template", {**say, **({"chat_template_kwargs": k} if k else {})})["prompt"]
        other = {"enable_thinking": True} if "enable_thinking" in run["template"] else {"reasoning_effort": "high"}
        note["the prompt is that of our run, which had this switch in the request"] = {"switch": run["template"], "same": text() == text(run["template"]), "differs from": other, "differs": text() != text(other)}
        a = ask("/v1/chat/completions", {**say, "seed": 1, "max_tokens": 16000})
        words = a["choices"][0]["message"].get("content") or ""
        note.update(asked=spec["texts"][0]["id"] + ", seed 1", answer=words, tokens_per_second=round(a["timings"]["predicted_per_second"], 1), measured_as=run["model"],
                    same_letters_as_in_raw_texts=words == row["response"]["choices"][0]["message"].get("content"), card_mib=int(out("nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits")))
        return note
    finally:
        server.terminate()
        server.wait()
        log.close()


if __name__ == "__main__":
    if alive():
        sys.exit(f"{URL} is taken by another server")
    folder = Path(tempfile.mkdtemp(prefix="command-"))
    for p in (STAND / "models").glob("*.gguf"):
        (folder / p.name).symlink_to(p)                                  # the command is printed for the folder where the file lies
    notes = [check(x, folder) for x in (HERE / "command.sh").read_text(encoding="utf-8").splitlines() if x.startswith("llama-server ")]
    to = Path(os.environ.get("MUSE_RAW") or HERE / "my-raw").resolve()
    to.mkdir(parents=True, exist_ok=True)
    (to / "command-check.json").write_text(json.dumps({"machine": machine(), "commands": notes}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for n in notes:
        print(n.get("error") or f"{n['measured_as']}: temperature {n['sampling']['temperature']:g}, the prompt of our run: {n['the prompt is that of our run, which had this switch in the request']}, the same letters as in raw/texts: {n['same_letters_as_in_raw_texts']}, {n['card_mib']} MiB", "|", n["command"])
