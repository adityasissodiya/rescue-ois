"""What does each new entry add to the preview of today? Looks back at results that we already had. The expected counts were written down before this script ran.
Two data sets: the 16 deadline situations (1008 answers of the engine, ../deadlines/) and the 36 contracts that ran on two complete connectors (../complete-connectors/).
Usage: python3 compare.py        Writes results.csv and contracts.csv. Exit code 1 if a count differs from predicted.csv.

The preview of today says for each clause and moment: "a function with this name is asked" or "left out". The readers follow the manual of the connector, which says
that a clause that cannot be evaluated counts as fulfilled. So "left out" and "looks at nothing" mean "fulfilled" for them, unless the entry on the effect says otherwise."""
import csv, json, sys
from collections import Counter
from pathlib import Path
me = Path(__file__).resolve().parent; up = me.parent; sys.path.insert(0, str(up / "deadlines")); sys.dont_write_bytecode = True
from readers import *
import fits_earlier_contracts as earlier                                      # the 36 contracts, their clauses and the table of all clause forms. Importing it repeats its own comparison
load_previews(up / "deadlines" / "results"); other = dict(zip(releases, reversed(releases)))
# --- deadlines
def d_today(v, c, m): return preview_with_care(v, c, m)
def d_facts(v, c, m):
    if preview[v, c["clause"], m]["left out"] == "yes": return "yes"
    return said(not check_says_no(entries[v, c["clause"], m][1], c))
def d_both(v, c, m): return four_entries(v, c, m)
def d_other(v, c, m): return four_entries(other[v], c, m)
answer = {(v, r["contract"], r["planned"], r["moment"]): r["answer"] for v in releases for r in load(up / "deadlines" / "results" / f"answers-{v}.tsv", "\t")}
cases = load_cases(up / "deadlines" / "cases.csv")
def deadlines(read):
    seen = {}
    for v in releases:
        for c in cases:
            for m in moments: a = read(v, c, m); seen.setdefault((v, c["clause"], m), set()).add("silent" if a == SILENT else "right" if a == answer[v, c["contract"], c["planned"], m] else "wrong")
    return Counter("wrong" if "wrong" in s else "silent" if "silent" in s else "right" for s in seen.values())
# --- contracts
table = load(up / "engine-only" / "results" / "announced-or-real.csv"); named = {(r["release"], r["rule"], r["clause"], r["phase"]): r["announced"] == "will be checked" for r in table}; real = earlier.entry
def life(v, contract, level, w=None):
    """Goes through the life of a contract, moment by moment, with what the reader knows. w: the release that the entries belong to."""
    w = w or v
    for moment, effect in earlier.MOMENT:
        for rule, clause, value in earlier.clauses(contract):
            k = (w, rule, clause, moment)
            if level == "today":
                if named[k]: return SILENT
                continue
            what = real[k]
            if "date" in what and moment == "delivery runs" and str(value) == "NOW+30s": return effect
            if level == "both" and what == "always no": return effect
    return "agreed, keeps running"
def contracts(how):
    n = Counter()
    for r in earlier.rows:
        a = how(r["release"], earlier.contracts[r["contract"]]); verdict = "silent" if a == SILENT else "right" if a == r["observed on two complete connectors"] else "wrong"; n[verdict] += 1; single.append([name, r["release"], r["contract"], a, r["observed on two complete connectors"], verdict])
    return n
everybody = {"preview of today": (d_today, lambda v, c: life(v, c, "today")), "preview + facts": (d_facts, lambda v, c: life(v, c, "facts")), "preview + facts + effect": (d_both, lambda v, c: life(v, c, "both")), "facts and effect of the other release": (d_other, lambda v, c: life(v, c, "both", other[v]))}
predicted = {r["reader"]: r for r in load(me / "predicted.csv")}; assert predicted.keys() == everybody.keys(); missing = {r["contract"] for r in load(me / "contracts.csv")} - set(earlier.contracts) if (me / "contracts.csv").exists() else set()    # the five protected contracts, if they are not here
for r in load(me / "contracts.csv") if missing else []:                          # then the expected counts are smaller by exactly these five
    if r["contract"] in missing: predicted[r["reader"]]["contracts: " + r["verdict"]] = int(predicted[r["reader"]]["contracts: " + r["verdict"]]) - 1
bad, single, out = 0, [], []
print(f"\n{'':40}{'16 deadline situations':>26}{str(len(earlier.rows)) + ' contracts':>26}\n{'what the reader gets':40}" + f"{'right':>10}{'wrong':>8}{'silent':>8}" * 2 + "   as expected?")
for name, (d, k) in everybody.items():
    n, m = deadlines(d), contracts(k); got = [x[i] for x in (n, m) for i in ("right", "wrong", "silent")]; same = got == [int(x) for x in list(predicted[name].values())[1:]]; bad += not same
    out.append([name, *got, "yes" if same else "NO"]); print(f"{name:40}" + "".join(f"{g:>{10 if i % 3 == 0 else 8}}" for i, g in enumerate(got)) + f"   {'yes' if same else 'NO'}")
if not missing:
  with (me / "results.csv").open("w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow([*list(next(iter(predicted.values())))[:7], "as expected"]); w.writerows(out)
  with (me / "contracts.csv").open("w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["reader", "release", "contract", "the reader says", "observed on two complete connectors", "verdict"]); w.writerows(single)
print("\nwrong with the facts alone:", ", ".join(f"{r[2]} ({r[1]})" for r in single if r[0] == "preview + facts" and r[5] == "wrong")); print("wrong with the other release:", ", ".join(f"{r[2]} ({r[1]})" for r in single if r[0].startswith("facts and effect of the other") and r[5] == "wrong")); sys.exit(1 if bad else 0)
