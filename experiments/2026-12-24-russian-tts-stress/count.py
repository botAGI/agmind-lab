"""Recount the stress table from readings.tsv. Usage: python3 count.py"""
import csv
import pathlib
import re

rows = list(csv.reader(open(pathlib.Path(__file__).parent / "readings.tsv", encoding="utf-8"), delimiter="\t"))[1:]
MODELS = {"drama": "drama-3-4bit", "higgs": "higgs-tts-3"}
slips = lambda r: [] if r[6] == "-" else re.findall(r"«([^»]+)»", r[6])
print(len(rows), "readings")
for short, model in MODELS.items():
    spoken = [r for r in rows if r[1] == model and "-odd-" not in r[0]]
    print(f"\n{model}\n  spoken passage: {len(spoken)} readings, every word recognised in {sum(r[5] == '1.00' for r in spoken)}, a misplaced stress in {sum(bool(slips(r)) for r in spoken)} {[slips(r)[0] for r in spoken if slips(r)]}")
    g = lambda t: [r for r in rows if r[0] == f"{short}-odd-{t}"]
    has = lambda t, w: sum(w in slips(r) for r in g(t))
    plain, marks = g("dvoyniki"), g("dvoyniki-znak")
    print(f"  homographs, plain text: castle read as lock {has('dvoyniki', 'замок')} of 3, stands read as costs {has('dvoyniki', 'стоит')} of 3, pay read as cry {has('dvoyniki', 'плачу') if short == 'drama' else 0} of 3")
    print(f"  slips in three readings: plain {sum(len(slips(r)) for r in plain)}, with accent marks {sum(len(slips(r)) for r in marks)}")
    # The marks on these three words are not the norm. "Reported" means the model did not follow the mark, which is the correct reading.
    print(f"  the word «принял» read with a wrong stress in the plain text: {3 - has('slova', 'принял')} of 3")
    print(f"  wrong marks followed, «зво́нок» and «языко́вая»: {6 - has('slova-znak', 'звонок') - has('slova-znak', 'языковая')} of 6 (in the plain text {6 - has('slova', 'звонок') - has('slova', 'языковая')} of 6)")
    plus = [float(r[5]) for r in rows if r[0].startswith(f"{short}-odd-") and r[0].endswith("-plus")]
    print(f"  texts with «+»: share of words recognised {min(plus):.2f} to {max(plus):.2f}")
