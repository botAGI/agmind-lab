#!/usr/bin/env python3
"""Why Qwen3-Embedding-0.6B is higher in our run than on the ArmBench board: the same gold set with the text cut at 512, 1 024 and 2 048 tokens.
Output: out/board_cut.json, the share of right passages found in the first twenty."""
import json

import armbench
from bench_languages import H, MODELS, load_model

if __name__ == "__main__":
    docs, q, tr, rel = armbench.data()
    folder, qp, dp = MODELS["Qwen3-Embedding-0.6B"]
    m = load_model(folder)
    enc = lambda x, pre: m.encode([pre + s for s in x], batch_size=8, normalize_embeddings=True, convert_to_tensor=True, show_progress_bar=False, prompt="").float()
    out = {}
    for cut in (512, 1024, 2048):
        m.max_seq_length = cut
        D = enc(docs, dp)
        share = lambda qs: round(sum(len(set(t.tolist()) & g) for t, g in zip((enc(qs, qp) @ D.T).topk(20).indices.cpu().numpy(), rel)) / sum(len(g) for g in rel), 4)
        out[cut] = {"gold top20": share(q), "gold top20, latin letters": share(tr), "passages cut": int(sum(len(x) > cut for x in m.tokenizer([dp + d for d in docs])["input_ids"]))}
        print(cut, out[cut], flush=True)
    out["board"] = {"gold top20": 0.5163, "gold top20, latin letters": 0.1957}
    (H / "out/board_cut.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
