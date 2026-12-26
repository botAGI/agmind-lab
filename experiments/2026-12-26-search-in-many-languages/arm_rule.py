#!/usr/bin/env python3
"""ArmBench questions in Latin letters (translit_query of the set), turned back to Armenian letters by the rule of typed.py before the search.

  python arm_rule.py
The same 184 questions and 5,055 passages as in armbench.py. Output: out/arm_rule.json
"""
import json

import numpy as np

from armbench import H, data
from bench_embed import score
from bench_languages import MODELS, load_model
from typed import back

PRE = ("query: ", "passage: ")
WHO = {"bge-m3": MODELS["bge-m3"], "armenian-text-embeddings-2-large": MODELS["armenian-text-embeddings-2-large"], "multilingual-e5-small": MODELS["multilingual-e5-small"], "hy-6l-typed": (str(H / "work/hy/hy-6l-typed"), *PRE)}

if __name__ == "__main__":
    docs, q, tr, rel = data()
    fixed = [back("hy", t) for t in tr]
    norm = lambda s: s.lower().replace("եւ", "և").split()
    words = [(a, b) for x, y in zip(q, fixed) if len(norm(x)) == len(norm(y)) for a, b in zip(norm(x), norm(y))]
    res = {"words restored exactly": sum(a == b for a, b in words), "words compared": len(words), "examples": [{"set": a, "latin": b, "rule": c} for a, b, c in list(zip(q, tr, fixed))[:5]]}
    for name, (folder, qp, dp) in WHO.items():
        m = load_model(folder)
        enc = lambda x, p: m.encode([p + s for s in x], batch_size=16, normalize_embeddings=True, convert_to_tensor=True, show_progress_bar=False, prompt="").float()
        D = enc(docs, dp)
        res[name] = {}
        for kind, qs in (("armenian letters", q), ("latin letters", tr), ("latin letters, then the rule", fixed)):
            top = (enc(qs, qp) @ D.T).topk(50).indices.cpu().numpy()
            res[name][kind] = {**score(top, list(range(len(docs))), list(range(len(qs))), dict(enumerate(rel))), "first_is_right": [int(int(t[0]) in rel[i]) for i, t in enumerate(top)]}
        print(name, {k: (round(v["hit@1"], 3), round(v["recall@10"], 3), round(v["ndcg@10"], 3)) for k, v in res[name].items()}, flush=True)
        del m, D
    (H / "out/arm_rule.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print({k: v for k, v in res.items() if not isinstance(v, dict)})
