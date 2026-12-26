#!/usr/bin/env python3
"""One of our small models as a GGUF file for llama.cpp.

  python to_gguf.py <llama.cpp folder> <model folder> <out folder> <name>

multilingual-e5-small is a BertModel with the tokenizer of XLM-RoBERTa. The converter knows this pair only under the name
XLMRobertaModel, and there it cuts the position table by pad_token_id + 1, which a plain BERT does not need. So the config of a
temporary copy is changed in two places: the architecture gets that name, pad_token_id becomes empty. The converter also wants the
normalizer of tokenizer.json to be the character map alone; e5 keeps it in a list together with a rule about double spaces, and
llama.cpp has its own flag for those. The weights are not touched.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

if __name__ == "__main__":
    llama, model, out, name = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(), sys.argv[4]
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        t = Path(t) / name
        t.mkdir()
        for p in model.iterdir():
            if p.name not in ("config.json", "train.json", "tokenizer.json"):
                (t / p.name).symlink_to(p)
        c = json.loads((model / "config.json").read_text(encoding="utf-8"))
        assert c["architectures"] == ["BertModel"]
        c["architectures"] = ["XLMRobertaModel"]
        c["pad_token_id"] = None  # leaving the key out is not enough: the converter would put the default 0 back and cut one row
        (t / "config.json").write_text(json.dumps(c, indent=1), encoding="utf-8")
        k = json.loads((model / "tokenizer.json").read_text(encoding="utf-8"))
        if k["normalizer"]["type"] == "Sequence":
            k["normalizer"] = next(n for n in k["normalizer"]["normalizers"] if n["type"] == "Precompiled")
        (t / "tokenizer.json").write_text(json.dumps(k, ensure_ascii=False), encoding="utf-8")
        for kind in ("f16", "q8_0"):
            subprocess.run([sys.executable, str(llama / "convert_hf_to_gguf.py"), str(t), "--outtype", kind, "--outfile", str(out / f"{name}.{kind.upper()}.gguf")],
                           check=True, env={"PATH": "/usr/bin:/bin", "HF_HUB_OFFLINE": "1", "HOME": str(Path.home()), "CUDA_VISIBLE_DEVICES": ""})
