"""Who can tell two companies before they sign what will happen to a contract with a deadline? Compares every reader with what the engine decides.
Usage: python3 evaluate.py <folder with the answers of the engine> <folder for the tables>. Exit code 1 if a count differs from predicted.csv."""
import csv, sys
from collections import Counter
from pathlib import Path
from readers import *
source, target = Path(sys.argv[1]), Path(sys.argv[2]); cases = load_cases(here / "cases.csv"); load_previews(source); answer, early = {}, {}
for v in releases:
    for r in load(source / f"answers-{v}.tsv", "\t"): k = (v, r["contract"], r["planned"], r["moment"]); answer[k], early[k] = r["answer"], r["asked 8 hours before the signature"]; assert r["can be offered"] == "yes", r
key = lambda v, c, m: (v, c["contract"], c["planned"], m)
everybody = {**readers, "installed connector, asked at the signature": lambda v, c, m: answer[key(v, c, m)], "installed connector, asked 8 hours before the signature": lambda v, c, m: early[key(v, c, m)], "our old sketch": old_sketch, **hiding}
situations, table, single, bad = [(v, k, m) for v in releases for k in ("DataUsageEndDate", "DataUsageEndDurationDays", "DataProvisioningEndDate", "DataProvisioningEndDurationDays") for m in moments], [], [], 0
predicted = {r["reader"]: r for r in load(here / "predicted.csv")}; assert predicted.keys() == everybody.keys(), predicted.keys() ^ everybody.keys()
for name, read in everybody.items():
    verdicts, errors = {}, Counter()
    for v, k, m in situations:
        seen = Counter(); example = ""
        for c in cases:
            if c["clause"] != k: continue
            a, truth = read(v, c, m), answer[key(v, c, m)]; what = "silent" if a == SILENT else "right" if a == truth else "said yes, but refused" if a == "yes" else "said no, but delivered"; seen[what] += 1
            if what.startswith("said") and not example: example = f"{c['contract']}, planned {c['planned']} ({c['planned in words']})"
        errors += seen; verdicts[v, k, m] = "wrong" if any(w.startswith("said") for w in seen) else "silent" if seen["silent"] else "right"
        single.append({"reader": name, "release": v, "clause": k, "moment": m, "verdict": verdicts[v, k, m], **{w: seen[w] for w in ("right", "said yes, but refused", "said no, but delivered", "silent")}, "first wrong answer": example})
    n = Counter(verdicts.values()); p = predicted[name]; same = all(n[w] == int(p[w]) for w in ("right", "wrong", "silent")); bad += not same
    table.append({"reader": name, "right": n["right"], "wrong": n["wrong"], "silent": n["silent"], "as predicted": "yes" if same else f"NO, predicted {p['right']}/{p['wrong']}/{p['silent']}", **{f"answers: {w}": errors[w] for w in ("right", "said yes, but refused", "said no, but delivered", "silent")}})
for file, rows in (("who-can-tell.csv", table), ("by-situation.csv", single)):
    with (target / file).open("w", newline="") as f: w = csv.DictWriter(f, list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
print(f"{len(cases)} planned moments x 2 questions x 2 releases = {len(answer)} answers of the engine. {len(situations)} situations: 4 clauses x 2 moments x 2 releases.\nright: every answer is right. wrong: at least one answer is wrong. silent: no wrong answer, but at least one is missing.\n")
print(f"{'who answers':58}{'right':>6}{'wrong':>6}{'silent':>7}   as predicted?"); [print(f"{r['reader']:58}{r['right']:>6}{r['wrong']:>6}{r['silent']:>7}   {r['as predicted']}") for r in table]
sys.exit(1 if bad else 0)
