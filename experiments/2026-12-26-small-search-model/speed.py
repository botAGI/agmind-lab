#!/usr/bin/env python3
"""How fast the models read and answer on this laptop: 488 Belebele passages of one language, card and processor.

  python speed.py --lang hye_Armn --own work/hy/hy-6l-typed --models multilingual-e5-small,bge-m3
"""
import argparse
import json
import statistics as st
import time
from pathlib import Path

import torch

from bench_languages import H, MODELS, lang_data, load_model

a = argparse.ArgumentParser()
a.add_argument("--lang", required=True)
a.add_argument("--own", default="")
a.add_argument("--models", default="")
o = a.parse_args()
docs, qs, _ = lang_data(o.lang)
jobs = ([(Path(o.own).name, str((H / o.own).resolve()), "query: ", "passage: ")] if o.own else []) + [(n, *MODELS[n]) for n in o.models.split(",") if n]
torch.set_num_threads(8)
out = H / "out/speed"
out.mkdir(parents=True, exist_ok=True)
for name, folder, qp, dp in jobs:
    r = {"model": name, "language": o.lang}
    for dev, dt, batch in (("cuda", torch.float16, 64), ("cpu", torch.float32, 16)):
        m = load_model(folder, dev, dt)
        enc = lambda x, b: m.encode(x, batch_size=b, normalize_embeddings=True, convert_to_tensor=True, show_progress_bar=False, prompt="")
        d = [dp + t for t in docs]
        enc(d[:64], batch)
        t = time.perf_counter()
        enc(d if dev == "cpu" else d * 4, batch)
        if dev == "cuda":
            torch.cuda.synchronize()
        sec = time.perf_counter() - t
        lat = []
        for q in qs[:60]:
            t = time.perf_counter(); enc([qp + q], 1)
            if dev == "cuda":
                torch.cuda.synchronize()
            lat.append(1000 * (time.perf_counter() - t))
        r[dev] = {"passages_per_s": round((len(d) if dev == "cpu" else 4 * len(d)) / sec, 1), "ms_per_question": round(st.median(lat), 1)}
        r["params_m"] = round(sum(p.numel() for p in m.parameters()) / 1e6, 1)
        del m
        torch.cuda.empty_cache()
    (out / f"{o.lang}-{name}.json").write_text(json.dumps(r, indent=1) + "\n", encoding="utf-8")
    print(r, flush=True)
