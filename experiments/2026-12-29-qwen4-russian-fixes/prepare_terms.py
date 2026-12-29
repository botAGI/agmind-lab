#!/usr/bin/env python3
"""Builds the two files terms_quiz.py reads, punkty.json and voprosy.json, from pages you save yourself.

    python3 prepare_terms.py PAGES_FOLDER $MUSE_STAND/terms

1. Open the eight addresses of terms-questions.json in a browser and save every page as HTML: PAGES_FOLDER/ChatGPT.html,
   WhatsApp.html, TikTok.html, Steam.html, Spotify.html, Apple.html, Netflix.html, Google.html. The texts belong to the
   services, so they are not in this folder.
2. The script cuts the pages into passages with passages.py and takes the questions and the marking words from
   terms-questions.json.
3. It compares the number of passages and the numbers of the right ones with terms-questions.json. "differs" means that the
   service has changed the page since 28 December 2026, and the scores can no longer be compared one to one."""
import json, re, sys
from pathlib import Path
from passages import kuski, paras

pages, to = Path(sys.argv[1]), Path(sys.argv[2])
quiz = json.loads((Path(__file__).resolve().parent / "terms-questions.json").read_text(encoding="utf-8"))
texts, questions = [], {}
for s in quiz:
    P, above = paras(pages / f"{s['service']}.html", True)
    cut = [dict({"n": i + 1, "f": k}, **({"nad": above[i]} if i in above else {})) for i, x in enumerate(P) for k in kuski(x)]
    clean = [" ".join(p["f"]) for p in cut]
    bad = [q["question"] for q in s["questions"] if [i + 1 for i, t in enumerate(clean) if re.search(q["words_in_the_passage"], t)] != q["right_passages"]]
    print(f"{s['service']:9} passages {len(cut):3} of {s['passages']:3}, questions whose right passages differ: {len(bad)}", *bad)
    texts.append({"imya": s["service"], "url": s["terms"], "punkty": cut})
    questions[s["service"]] = {q["question"]: q["words_in_the_passage"] for q in s["questions"]}
to.mkdir(parents=True, exist_ok=True)
(to / "punkty.json").write_text(json.dumps(texts, ensure_ascii=False), encoding="utf-8")
(to / "voprosy.json").write_text(json.dumps(questions, ensure_ascii=False, indent=1), encoding="utf-8")
