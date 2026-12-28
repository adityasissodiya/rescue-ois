#!/usr/bin/env python3
"""Second check: what if one clause has two functions? Both releases, the policy engine alone. TwoFunctions.java says how it works.

    python3 two_functions.py            runs everything, compares it with predicted.csv and with the saved files in results/
    python3 two_functions.py --write    writes the files in results/ again

Needs a JDK 17 or newer and Python 3.9 or newer. No connector is started."""
import csv, io, json, os, runpy, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
here = Path(__file__).resolve().parent; root = here.parent; E = root / "engine-only"; releases = ("0.12.4", "0.13.0")
def run(*cmd):
    r = subprocess.run(list(map(str, cmd)), text=True, capture_output=True, encoding="utf-8")
    if r.returncode: sys.exit(r.stderr[-2500:] or r.stdout[-2500:])
    return r.stdout
def ask(tmp, release):
    """The four parts of the Java program for one release."""
    jar, classes = E / f"engine-{release}.jar", tmp / release; classes.mkdir()
    run("javac", "-nowarn", "-encoding", "UTF-8", "-cp", jar, "-d", classes, root / "deadlines/AskTheEngine.java", root / "after-the-second-review/SamePreview.java", here / "TwoFunctions.java")
    out = {}
    for part, data in (("shipped", E / "input/cases.tsv"), ("every", E / "input/cases.tsv"), ("first", E / "input/cases.tsv"), ("whole", tmp / "contracts.tsv")):
        out[part] = list(csv.DictReader(io.StringIO(run("java", "-Dstdout.encoding=UTF-8", "-cp", str(classes) + os.pathsep + str(jar), "TwoFunctions", part, data)), delimiter="\t", quoting=csv.QUOTE_NONE))
    return out
with tempfile.TemporaryDirectory() as work:
    tmp = Path(work); h = runpy.run_path(str(E / "run_all.py")); contracts = json.loads((root / "complete-connectors/clause-contracts.json").read_text(encoding="utf-8"))
    (tmp / "contracts.tsv").write_text("".join(line for c in contracts for line in h["lines"](c["id"], c["contract"])), encoding="utf-8")
    with ThreadPoolExecutor(2) as pool: seen = dict(zip(releases, pool.map(lambda v: ask(tmp, v), releases)))
files = {"shipped-registrations.csv": [{"release": v, **r} for v in releases for r in seen[v]["shipped"]],
         "every-clause.csv": [{"release": v, "added": when, **r} for v in releases for part, when in (("every", "after the connector's own"), ("first", "before the connector's own")) for r in seen[v][part]],
         "whole-contracts.csv": [{"release": v, **r} for v in releases for r in seen[v]["whole"]]}

# ---------------------------------------------------------------- compared with what was written down before the first run
columns = ("printed preview", "preview names", "calls to the connector's own function", "calls to the added function")
def one(rows, key): values = {r[key] for r in rows}; return values.pop() if len(values) == 1 else " / ".join(sorted(values))
def follows(r): return r["decision with the added function"] == ({"yes": "refused", "no": "accepted"} if r["rule"] == "prohibition" else {"yes": "accepted", "no": "refused"})[r["added function says"]]
def observed(test, case):
    """The same columns as in predicted.csv, from the results alone."""
    if test == "shipped":
        two = sum(int(r["count"]) for r in files["shipped-registrations.csv"] if "two or more" in r["what"]); return {"decision": "no clause has two functions" if two == 0 else f"{two} with two functions"}
    if test in ("every clause", "added first"):
        chooser = case.startswith("Membership"); rows = [r for r in files["every-clause.csv"] if (r["added"].startswith("before")) == (test == "added first") and (r["registered"] == "chooses its clauses itself") == chooser]
        decision = "follows the added function" if all(map(follows, rows)) else "as without the added function" if all(r["decision with the added function"] == r["decision without the added function"] for r in rows) else "mixed"
        return {**{c: one(rows, c) for c in columns}, "decision": decision, "pairs": ", ".join(f"{len({(r['rule'], r['clause'], r['phase']) for r in rows if r['release'] == v})} in {v}" for v in releases)}
    release, *_ = case.split(","); r, = [r for r in files["whole-contracts.csv"] if r["release"] == release and (r["contract"].startswith("B:") and r["added function"] in case.replace("added function ", "") if test == "contract B" else r["contract"].startswith("use for 30") and r["request at"][11:16] in case)]
    with_it, without = r["decision with the added function"], r["decision without the added function"]
    return {**{c: r[c] for c in columns}, "preview names": r["the function in the preview"] if r["preview names"] == "the connector's own function" else r["preview names"], "decision": with_it if test == "contract B" else f"{with_it}, as without the added function" if with_it == without else f"{with_it}, {without} without the added function"}
files["predicted-and-observed.csv"] = []; wrong = 0
for p in csv.DictReader((here / "predicted.csv").open(encoding="utf-8")):
    o = observed(p["test"], p["case"]); same = all(p[c] == o.get(c, "") for c in (*columns, "decision"))
    if "pairs" in o and p["test"] == "every clause": same = same and all(f"{n} " in p["case"] for n in {x.split(" in ")[0] for x in o["pairs"].split(", ")})
    wrong += not same; files["predicted-and-observed.csv"].append({"test": p["test"], "case": p["case"], **{c: o.get(c, "") for c in (*columns, "decision")}, "pairs of clause and phase": o.get("pairs", ""), "as predicted": "yes" if same else "NO"})
def text(rows): out = io.StringIO(); w = csv.DictWriter(out, list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows); return out.getvalue()
different = []
for name, rows in files.items():
    path = here / "results" / name
    if sys.argv[1:] == ["--write"]: path.write_text(text(rows), encoding="utf-8")
    elif not path.exists() or path.read_text(encoding="utf-8") != text(rows): different.append(name)
for r in files["predicted-and-observed.csv"]: print(f"{r['as predicted']:<4}{r['test']}: {r['case']}\n      printed preview {r['printed preview'] or '-'}, names {r['preview names'] or '-'}, calls own/added {r[columns[2]] or '-'}/{r[columns[3]] or '-'}, decision: {r['decision']}" + (f", pairs: {r['pairs of clause and phase']}" if r["pairs of clause and phase"] else ""))
print(f"\n{len(files['predicted-and-observed.csv']) - wrong} of {len(files['predicted-and-observed.csv'])} as predicted;", "written" if sys.argv[1:] == ["--write"] else "DIFFERENT from the saved results: " + ", ".join(different) if different else f"all {len(files)} files are the same as the saved results")
sys.exit(1 if wrong or different else 0)
