"""Находит ли модель верный пункт по простому вопросу. Сравниваю оценку по пункту, по лучшей фразе и по обеим вместе. python proverka.py <модель[=приставка вопроса|приставка пункта]>…"""
import gc, json, os, re, sys, time
os.environ.update(HF_HUB_OFFLINE="1", USE_HUB_KERNELS="0"); sys.path.insert(0, os.path.expanduser("~/geo-stand"))
import torch
from sentence_transformers import SentenceTransformer
def load_model(n): p = n if os.path.isdir(n) else os.path.expanduser("~/geo-stand/models/" + n); return SentenceTransformer(p, device=os.environ.get("DEV", "cpu"), model_kwargs={"dtype": torch.float32})
def encode(m, pre, xs): return m.encode([pre + x for x in xs], normalize_embeddings=True, convert_to_tensor=True, batch_size=32, show_progress_bar=False).float().cpu()
D = json.load(open("punkty.json", encoding="utf-8")); Q = json.load(open("voprosy.json", encoding="utf-8")); nq = 0
for d in D:
    d["chistyy"] = [" ".join(p["f"]) for p in d["punkty"]]; d["t"] = [(p.get("nad", "") + " " + " ".join(p["f"])).strip() for p in d["punkty"]]; d["fr"] = [(i, f) for i, p in enumerate(d["punkty"]) for f in p["f"]]
    for q, r in Q[d["imya"]].items():
        g = {i for i, t in enumerate(d["chistyy"]) if re.search(r, t)}; assert g, (d["imya"], q); d.setdefault("gold", {})[q] = g; nq += 1
print("вопросов", nq, "| верных кусков в среднем", round(sum(len(g) for d in D for g in d["gold"].values()) / nq, 1), "из", round(sum(len(d["t"]) for d in D) / len(D)))
for a in sys.argv[1:]:
    name, _, pre = a.partition("="); qp, _, dp = pre.partition("|"); m = load_model(name); res = {k: [0, 0] for k in ("пункт", "фраза", "вместе")}; miss = []
    for d in D:
        e = encode(m, dp, d["t"]); f = encode(m, dp, [x for _, x in d["fr"]]); qs = list(d["gold"]); v = encode(m, qp, qs); s1 = v @ e.T; sf = v @ f.T; s2 = torch.full_like(s1, -1.0)
        for j, (i, _) in enumerate(d["fr"]): s2[:, i] = torch.maximum(s2[:, i], sf[:, j])
        for k, s in (("пункт", s1), ("фраза", s2), ("вместе", s1 + s2)):
            for n, q in enumerate(qs):
                t = s[n].topk(3).indices.tolist(); g = d["gold"][q]; res[k][0] += t[0] in g; res[k][1] += any(x in g for x in t)
                if k == "вместе" and not any(x in g for x in t): miss.append(d["imya"] + ": " + q)
    print(f"{name.split('/')[-1][-34:]:34} " + " | ".join(f"{k} {x}/{y}" for k, (x, y) in res.items()) + f" из {nq} (первым/в трёх)"); print("     мимо:", "; ".join(miss)[:420]); del m; gc.collect(); torch.cuda.empty_cache()
