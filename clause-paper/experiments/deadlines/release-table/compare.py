"""Does a carefully written table for one release do as well as the entries in the preview? And why should the connector say for which release they hold?
Asked by the third review of 25 December 2026. Nothing of the first comparison is changed: the same cases, the same answers of the engine, the same way to count.
Usage: python3 compare.py [another table]        Writes results.csv. Exit code 1 if a count differs from predicted.csv."""
import csv, sys
from collections import Counter
from pathlib import Path
me = Path(__file__).resolve().parent; sys.path.insert(0, str(me.parent)); sys.dont_write_bytecode = True
from readers import *
rows = {(r["release"], r["clause"]): r for r in load(sys.argv[1] if len(sys.argv) > 1 else me / "release-table.csv")}; other = dict(zip(releases, reversed(releases)))
def by_table(v, c, m):
    """A person reads: when does the period end, and is the end kept at this moment?"""
    r = rows[v, c["clause"]]; end = r["the period ends"]
    if end == "never" or r["kept at the start of a delivery" if m == "start" else "kept while a delivery runs"] == "no": return "yes"
    if end.startswith("at the date and time"): return said(c["t"] <= utc(c["value"]))
    if end.startswith("at 00:00 UTC, N days after the calendar day"): return said(c["t"] < midnight(c["s"]) + int(c["value"]) * day)
    if end.startswith("N times 24 hours after"): return said(c["t"] <= c["s"] + int(c["value"]) * day)      # only for the test of the test
    raise ValueError(end)
def either(v, c, m): both = {by_table(w, c, m) for w in releases}; return both.pop() if len(both) == 1 else SILENT
everybody = {"table for the installed release": by_table, "table for the other release": lambda v, c, m: by_table(other[v], c, m),
             "tables for both releases, installed release not known": either, "three entries handed out by the installed connector, release not named": four_entries}
def count(asked):
    """asked: list of (release, case, moment, what really happened). One situation is a release, a clause and a moment, as in ../evaluate.py."""
    out = {}
    for name, read in everybody.items():
        seen = {}
        for v, c, m, truth in asked: a = read(v, c, m); seen.setdefault((v, c["clause"], m), set()).add("silent" if a == SILENT else "right" if a == truth else "wrong")
        out[name] = Counter("wrong" if "wrong" in s else "silent" if "silent" in s else "right" for s in seen.values())
    return out
answer = {(v, r["contract"], r["planned"], r["moment"]): r["answer"] for v in releases for r in load(me.parent / "results" / f"answers-{v}.tsv", "\t")}
engine = [(v, c, m, answer[v, c["contract"], c["planned"], m]) for v in releases for c in load_cases(me.parent / "cases.csv") for m in moments]
planned = {(r["contract"], r["question"]): r for r in load(me.parent / "complete" / "predicted.csv")}; value = {"use-30-days": ("DataUsageEndDurationDays", "30"), "delivery-30-days": ("DataProvisioningEndDurationDays", "30"), "use-until-date": ("DataUsageEndDate", "2027-04-14T16:45:00Z"), "delivery-until-date": ("DataProvisioningEndDate", "2027-04-14T16:45:00Z")}
complete = [(r["release"], {"clause": value[r["contract"]][0], "value": value[r["contract"]][1], "t": utc(planned[r["contract"], r["question"]]["planned"]), "s": utc("2027-03-15T16:45:00Z")}, planned[r["contract"], r["question"]]["moment"], r["observed"])
            for r in load(me.parent / "complete" / "results" / "observed.csv") if r["contract"] in value and r["observed"] in ("yes", "no")]
E, C = count(engine), count(complete); bad = 0; predicted = {r["reader"]: r for r in load(me / "predicted.csv")}; assert predicted.keys() == everybody.keys()
print(f"engine alone: {len(engine)} answers. Two complete connectors: {len(complete)} outcomes.\n\n{'':72}{'engine alone':>20}{'complete':>22}\n{'who answers':72}{'right':>6}{'wrong':>6}{'silent':>8}{'right':>8}{'wrong':>6}{'silent':>8}   as predicted?")
with (me / ("results.csv" if len(sys.argv) == 1 else "/dev/null")).open("w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["reader", "right", "wrong", "silent", "as predicted", "complete: right", "complete: wrong", "complete: silent"])
    for name in everybody:
        n, k, p = E[name], C[name], predicted[name]; same = all(x[i] == int(p[i]) for x in (n, k) for i in ("right", "wrong", "silent")); bad += not same
        w.writerow([name, n["right"], n["wrong"], n["silent"], "yes" if same else "NO", k["right"], k["wrong"], k["silent"]]); print(f"{name:72}{n['right']:>6}{n['wrong']:>6}{n['silent']:>8}{k['right']:>8}{k['wrong']:>6}{k['silent']:>8}   {'yes' if same else 'NO'}")
sys.exit(1 if bad else 0)
