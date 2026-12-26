#!/usr/bin/env python3
"""Do the prefixes "query: " and "passage: " help multilingual-e5?

  python prefixes.py multilingual-e5-small multilingual-e5-base multilingual-e5-large

The card of the model says: yes, always, "otherwise you will see a performance degradation". Six ways to run the same model:
  card             questions with "query: ", passages with "passage: "   (what the card asks for)
  none             no prefixes at all
  query on both    "query: " on both sides
  passage on both  "passage: " on both sides (one function for everything, a common slip)
  bare question    passages with "passage: ", the question forgot its prefix
  bare passages    the question with "query: ", passages were indexed without a prefix
Tests: Belebele in 122 languages (900 questions each, 488 passages, 499, 500 and 493 in Bengali, Hindi and Nepali typed in Latin letters), RuBQ in Russian (1 692 questions, 56 826 paragraphs)
and the gold set of ArmBench in Armenian (184 questions, 5 055 passages). Inputs are cut at 512 tokens, the limit of the model.
Output: out/prefixes/<model>.json with the metrics, out/prefixes/<model>.npz with the place of the right passage for every
question (language × question, one array for every way), so that the ways can be compared question by question.
"""
import json
import sys
import time

import numpy as np

import armbench
import bench_embed
from bench_languages import H, MODELS, lang_data, load_model, metrics

Q, D = {"query": "query: ", "none": "", "passage": "passage: "}, {"passage": "passage: ", "none": "", "query": "query: "}
WAYS = {"card": ("query", "passage"), "none": ("none", "none"), "query on both": ("query", "query"), "passage on both": ("passage", "passage"), "bare question": ("none", "passage"), "bare passages": ("query", "none")}

if __name__ == "__main__":
    import torch
    codes = sorted(p.stem for p in (H / "data/belebele/data").glob("*.jsonl"))
    langs = {c: lang_data(c) for c in codes}
    ids, text, qids, qs, rel = bench_embed.load()
    adocs, aq, _, arel = armbench.data()
    out = H / "out/prefixes"
    out.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[1:]:
        t = time.time()
        m = load_model(MODELS[name][0])
        m.max_seq_length = 512
        enc = lambda x, p, b=64: m.encode([p + s for s in x], batch_size=b, normalize_embeddings=True, convert_to_tensor=True, show_progress_bar=False, prompt="").float()
        both = lambda docs, questions: ({k: enc(questions, p) for k, p in Q.items()}, {k: enc(docs, p) for k, p in D.items()})

        def place(docs, questions, gold):
            q, d = both(docs, questions)
            r = {}
            for way, (a, b) in WAYS.items():
                s = q[a] @ d[b].T
                r[way] = ((s > s[torch.arange(len(questions)), torch.as_tensor(gold, device=s.device)][:, None]).sum(1) + 1).cpu().numpy()
            return r

        def big(docs, questions, relevant, qkeys, dkeys):
            q, d = both(docs, questions)
            r = {}
            for way, (a, b) in WAYS.items():
                top = torch.cat([(q[a][i:i + 256] @ d[b].T).topk(100).indices.cpu() for i in range(0, len(questions), 256)]).numpy()
                r[way] = {**bench_embed.score(top, dkeys, qkeys, relevant), "first_is_right": [int(dkeys[x[0]] in relevant[k]) for x, k in zip(top, qkeys)]}
            return r

        per = [place(*langs[c]) for c in codes]
        where = {way: np.stack([p[way] for p in per]).astype(np.uint16) for way in WAYS}
        res = {"model": name, "repo": MODELS[name][0].replace("__", "/"), "max_tokens": 512, "ways": {w: {"question": Q[a], "passage": D[b]} for w, (a, b) in WAYS.items()},
               "belebele": {w: {c: metrics(r) for c, r in zip(codes, where[w])} for w in WAYS},
               "rubq": big(text, qs, rel, qids, ids), "armbench": big(adocs, aq, dict(enumerate(arel)), list(range(len(aq))), list(range(len(adocs))))}
        for w in WAYS:
            b = res["belebele"][w]
            print(f"{name:22s} {w:16s} 122 languages {100 * np.mean([x['hit@1'] for x in b.values()]):.1f} | ru {b['rus_Cyrl']['hit@1']:.3f} en {b['eng_Latn']['hit@1']:.3f} hy {b['hye_Armn']['hit@1']:.3f}"
                  f" | rubq {res['rubq'][w]['hit@1']:.3f} {res['rubq'][w]['ndcg@10']:.3f} | armbench {res['armbench'][w]['hit@1']:.3f} {res['armbench'][w]['ndcg@10']:.3f} | {time.time() - t:.0f} s", flush=True)
        (out / f"{name}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        np.savez_compressed(out / f"{name}.npz", codes=np.array(codes), **{w.replace(" ", "_"): v for w, v in where.items()})
        del m
        torch.cuda.empty_cache()
