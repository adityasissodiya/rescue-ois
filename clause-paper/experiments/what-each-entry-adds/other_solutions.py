"""How far do three simpler solutions get? Asked by a strict reader of the first draft, 25 December 2026. Looks back at results that we already had.
The expected counts were written down and committed before this script ran (predicted-other-solutions.csv).
Usage: python3 other_solutions.py        Writes other-solutions.csv and other-solutions-contracts.csv. Exit code 1 if a count differs.

names trusted    today's preview. If it names a function, the reader believes that the clause is kept as it is written. "Left out" means: no consequence.
correct list     a list without mistakes that says for each clause type whether this release checks it at all. The reader believes that a checked clause
                 is kept as it is written, and that all others have no consequence. Such lists are planned in older designs. This is how WE would read one.
dry run          the policy engine is asked about the whole contract before the signature. For the contracts these are the predictions of the first
                 experiment: they came from the engine alone and were committed before the first run on complete connectors."""
import csv, io, sys
from collections import Counter
from contextlib import redirect_stdout
from pathlib import Path
me = Path(__file__).resolve().parent; up = me.parent; sys.path.insert(0, str(up / "deadlines")); sys.dont_write_bytecode = True
from readers import *
with redirect_stdout(io.StringIO()): import fits_earlier_contracts as earlier                          # the contracts, their clauses and the table of all clause forms
load_previews(up / "deadlines" / "results"); PHASES = ("negotiation", "delivery starts", "delivery runs")
table = load(up / "engine-only" / "results" / "announced-or-real.csv"); named = {(r["release"], r["rule"], r["clause"], r["phase"]): r["announced"] == "will be checked" for r in table}
checked = {(r["release"], r["rule"], r["clause"]) for r in table if r["phase"] in PHASES and r["real"].startswith("looks at")}
# --- deadlines: the same cases, the same answers of the engine and the same way to count as in compare.py
answer = {(v, r["contract"], r["planned"], r["moment"]): r["answer"] for v in releases for r in load(up / "deadlines" / "results" / f"answers-{v}.tsv", "\t")}; cases = load_cases(up / "deadlines" / "cases.csv")
def deadlines(read):
    seen = {}
    for v in releases:
        for c in cases:
            for m in moments: seen.setdefault((v, c["clause"], m), set()).add("right" if read(v, c, m) == answer[v, c["contract"], c["planned"], m] else "wrong")
    return Counter("wrong" if "wrong" in s else "right" for s in seen.values())
def by_list(v, c, m): return at_its_word(c) if any((v, rule, c["clause"]) in checked for rule in ("permission", "obligation")) else "yes"
def asked(v, c, m): return answer[v, c["contract"], c["planned"], m]                                                      # right by definition: it is the same question to the same engine
# --- whole contracts. A clause that is kept as it is written has a consequence only if its end date has passed: the partner is a member, and nobody has broken a ban yet
def life(v, contract, kept):
    for moment, effect in earlier.MOMENT:
        for rule, clause, value in earlier.clauses(contract):
            if kept(v, rule, clause, moment) and moment == "delivery runs" and str(value) == "NOW+30s": return effect
    return "agreed, keeps running"
engine = {(r["release"], r["contract"]): r["outcome"] for r in load(up / "engine-only" / "results" / "contracts.csv")} | {(r["release"], r["example"]): r["outcome"] for r in load(up / "engine-only" / "results" / "official-examples.csv")}
everybody = {"names trusted": (preview_at_its_word, lambda v, i: life(v, earlier.contracts[i], lambda *k: named[k])),
             "correct list of checked clauses": (by_list, lambda v, i: life(v, earlier.contracts[i], lambda v, rule, clause, _: (v, rule, clause) in checked)),
             "dry run": (asked, lambda v, i: engine[v, i])}
predicted = {r["reader"]: r for r in load(me / "predicted-other-solutions.csv")}; assert predicted.keys() == everybody.keys(); bad, out, single = 0, [], []; full = len(earlier.rows) == 36
print(f"{'':34}{'16 deadline situations':>24}{str(len(earlier.rows)) + ' contracts':>18}\n{'':34}" + f"{'right':>12}{'wrong':>8}" * 2 + "   as expected?")
for name, (d, k) in everybody.items():
    n, m = deadlines(d), Counter()
    for r in earlier.rows: a = k(r["release"], r["contract"]); seen = r["observed on two complete connectors"]; ok = "right" if a == seen else "wrong"; m[ok] += 1; single.append([name, r["release"], r["contract"], a, seen, ok])
    got = [n["right"], n["wrong"], m["right"], m["wrong"]]; p = [int(x) for x in list(predicted[name].values())[1:]]; same = got == p or (not full and got[:2] == p[:2]); bad += not same    # without the five protected contracts, only the deadlines can be compared
    out.append([name, *got, "yes" if same else "NO"]); print(f"{name:34}" + "".join(f"{g:>{12 if i % 2 == 0 else 8}}" for i, g in enumerate(got)) + f"   {'yes' if same else 'NO'}")
if full:
    for file, head, rows in (("other-solutions.csv", [*list(next(iter(predicted.values())))[:5], "as expected"], out), ("other-solutions-contracts.csv", ["reader", "release", "contract", "the reader says", "observed on two complete connectors", "verdict"], single)):
        with (me / file).open("w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)
for name in list(everybody)[:2]: print(f"wrong with '{name}':", ", ".join(f"{r[2]} ({r[1]})" for r in single if r[0] == name and r[5] == "wrong"))
sys.exit(1 if bad else 0)
