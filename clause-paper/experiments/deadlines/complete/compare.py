"""Compares the logs of the two complete connectors with predicted.csv, and with what each reader would have told the two companies.
Usage: python3 compare.py        Writes results/observed.csv and results/who-would-have-known.csv. Exit code 1 if anything differs from the predictions.
The readers are the same as for the engine alone (../readers.py), and we expect the same counts (../predicted.csv)."""
import csv, json, sys
from collections import Counter, defaultdict
from pathlib import Path
me = Path(__file__).resolve().parent; sys.path.insert(0, str(me.parent)); sys.dont_write_bytecode = True
from readers import *
load_previews(me.parent / "results"); predicted = load(me / "predicted.csv"); bad = 0
deadline = {"use-30-days": ("DataUsageEndDurationDays", "30"), "use-until-date": ("DataUsageEndDate", "2027-04-14T16:45:00Z"), "delivery-30-days": ("DataProvisioningEndDurationDays", "30"), "delivery-until-date": ("DataProvisioningEndDate", "2027-04-14T16:45:00Z")}
seen, reads, reason, runs = defaultdict(list), defaultdict(list), defaultdict(set), defaultdict(set)
def steps(x):
    if isinstance(x, dict):
        if x.get("@type") == "AtomicConstraintStep": yield x
        for y in x.values(): yield from steps(y)
    elif isinstance(x, list):
        for y in x: yield from steps(y)
for v in releases:
    last = None
    for r in csv.DictReader((me / "results" / f"thirty-days-{v}.tsv").open(), delimiter="\t", quoting=csv.QUOTE_NONE):
        runs[v].add(r["run"]); e = r["event"]
        if e.startswith("outcome: "): seen[v, r["contract"], e[9:]].append(r["value"])
        if e.startswith("reads the data: "): reads[v, r["contract"], e[16:]].append(r["value"].split(",")[0])
        if " because: " in r["value"] or e == "reason": t = r["value"].split(" because: ")[-1]; reason[v, r["contract"]].add(r["side"] + ": " + ("; ".join(json.loads(t)["reason"]) if t.startswith("{") else t))
        if e.startswith("complete preview for ") and r["contract"] in deadline:                    # does the complete connector's preview say the same as the engine alone?
            clause, moment = deadline[r["contract"]][0], {"contract.negotiation": "negotiation", "transfer.process": "start", "policy.monitor": "running"}[e.split()[-1]]
            s = [s for s in steps(json.loads(r["value"])) if clause in str(s["functionParams"])]; p = preview[v, clause, moment]; assert len(s) == 1
            if (s[0]["isFiltered"], s[0].get("functionName") or "null") != (p["left out"] == "yes", p["function"]): bad += 1; print("the preview differs from the engine alone:", v, clause, moment, s[0], p)
n = {v: len(runs[v]) for v in releases}; print(f"runs: {dict(n)}\n")
with (me / "results" / "observed.csv").open("w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["contract", "question", "release", "predicted", "observed", "runs", "same", "partner reads the data"])
    for p in predicted:
        for v in releases:
            o = seen[v, p["contract"], p["question"]]; what = " / ".join(sorted(set(o))) or "no result"; ok = what == p[v] and len(o) == n[v]; bad += not ok
            d = " / ".join(sorted(set(reads[v, p["contract"], p["question"]]))); ok2 = p["moment"] == "running" or d == p[v]; bad += not ok2
            w.writerow([p["contract"], p["question"], v, p[v], what, len(o), "yes" if ok and ok2 else "NO", d])
            if not (ok and ok2): print("DIFFERENT:", v, p["contract"], p["question"], "| predicted", p[v], "| observed", what, "| reads the data:", d)
questions = sorted({(p["planned"], p["question"]) for p in predicted}, key=lambda q: (q[0], "start" not in q[1])); print(f"{'':22}" + "".join(f"{q[1]:26}" for q in questions))
for v in releases:
    print(f"release {v}"); [print(f"  {c:20}" + "".join(f"{' / '.join(sorted(set(seen[v, c, q[1]]))) or 'no result':26}" for q in questions)) for c in dict.fromkeys(p["contract"] for p in predicted)]
print("\nwhat the companies were told:"); [print(f"  {v} {c:20} {x[:230]}") for (v, c), xs in sorted(reason.items()) for x in sorted(xs)]
expected = {r["reader"]: r for r in load(me.parent / "predicted.csv")}; print(f"\n{'who would have known':58}{'right':>6}{'wrong':>6}{'silent':>7}   of 16 situations")
with (me / "results" / "who-would-have-known.csv").open("w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["reader", "right", "wrong", "silent", "the same count as with the engine alone"])
    for name, read in {**readers, **hiding}.items():
        verdict = defaultdict(set)
        for p in predicted:
            if p["contract"] not in deadline: continue
            c = {"contract": p["contract"], "clause": deadline[p["contract"]][0], "value": deadline[p["contract"]][1], "t": utc(p["planned"]), "s": utc("2027-03-15T16:45:00Z")}
            for v in releases:
                truth = set(seen[v, p["contract"], p["question"]]); a = read(v, c, p["moment"])
                if truth <= {"yes", "no"} and len(truth) == 1: verdict[v, c["clause"], p["moment"]].add("silent" if a == SILENT else "right" if {a} == truth else "wrong")
        k = Counter("wrong" if "wrong" in x else "silent" if "silent" in x else "right" for x in verdict.values()); e = expected[name]; same = all(k[i] == int(e[i]) for i in ("right", "wrong", "silent")); bad += not same
        w.writerow([name, k["right"], k["wrong"], k["silent"], "yes" if same else "NO"]); print(f"{name:58}{k['right']:>6}{k['wrong']:>6}{k['silent']:>7}   {'as expected' if same else 'NOT as expected'}")
print("\nas predicted" if not bad else f"\n{bad} DIFFERENCES"); sys.exit(1 if bad else 0)
