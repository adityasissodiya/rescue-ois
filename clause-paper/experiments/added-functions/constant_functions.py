#!/usr/bin/env python3
"""First check: release 0.13.0, the policy engine alone. What changes if a few functions with a constant answer are added?
Counts again the default effects, the rule for bans and the stated effects for the 32 earlier contracts, asks the 504 deadline questions again,
and looks at contract B with one added function that says yes or no.

    python3 constant_functions.py            runs everything and compares it with results/constant-functions.txt
    python3 constant_functions.py --write    writes this file again

Needs a JDK 17 or newer and Python 3.9 or newer. No connector is started. Five of the 32 contracts are protected; for them it takes the saved outcomes.
Written by ChatGPT (OpenAI) on 28 December 2026. The seven added functions are older: PreviewAndContracts.repair(), written by Claude (Anthropic) for the first survey of 25 December. Ours: the paths, the comparison with the saved result, and shorter messages."""
import contextlib, csv, io, json, os, runpy, subprocess, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
here = Path(__file__).resolve().parent; root = here.parent; engine, dates = root / "engine-only", root / "deadlines"; saved_result = here / "results/constant-functions.txt"
original, changed = "0.13.0", "0.13.0 after two repairs"          # the second name is the one in the older result files
def check(condition, message):
    if not condition: raise SystemExit("CHECK FAILED - " + message)
def read(path, separator=","):
    with path.open(encoding="utf-8", newline="") as src: return list(csv.DictReader(src, delimiter=separator))
def index(rows, name):
    mapping = {r[name]: r for r in rows}; check(len(mapping) == len(rows), f"duplicate {name} in a table"); return mapping

def everything(tmp):
    def run(*cmd):
        r = subprocess.run(list(map(str, cmd)), cwd=tmp, text=True, capture_output=True)
        if r.returncode: raise SystemExit(r.stderr[-2500:] or r.stdout[-2500:] or "a program failed")
        return r.stdout
    h = runpy.run_path(str(engine / "run_all.py")); contracts = json.loads((root / "complete-connectors/clause-contracts.json").read_text(encoding="utf-8"))
    preds = index([r for r in read(root / "what-each-entry-adds/ban-rule.csv") if r["release"] == original], "contract")
    public = [k for k, r in preds.items() if r["contract is here"] == "yes"]; private = [k for k in preds if k not in public]
    check(set(public) == {c["id"] for c in contracts} and (len(public), len(private)) == (27, 5), "wrong set of contracts")
    print("Release 0.13.0, the policy engine alone, without and with added constant functions. All predictions are the saved ones.")
    inputs, grid = tmp / "contracts.tsv", tmp / "grid.tsv"
    inputs.write_text("".join(line for c in contracts for line in h["lines"](c["id"], c["contract"])), encoding="utf-8")
    with (dates / "cases.csv").open(newline="", encoding="utf-8") as f: grid.write_text("".join("\t".join(row) + "\n" for row in list(csv.reader(f))[1:]), encoding="utf-8")
    jar = engine / "engine-0.13.0.jar"; outcomes, actual = {}, {}
    for version, extra in ((original, []), (changed, ["repaired"])):
        actual[version] = index(h["table"](run("java", "-cp", jar, "PreviewAndContracts", "contracts", inputs, *extra)), "contract")
        live = {k: h["outcome"](k, r) for k, r in actual[version].items()}; logged = index([r for r in read(engine / "results/contracts.csv") if r["release"] == version], "contract")
        check(live == {k: r["outcome"] for k, r in logged.items()} and set(live) == set(public), "the 27 contracts end in another way than in the saved file")
        saved = index([r for r in read(engine / "results/official-examples.csv") if r["release"] == version], "example"); check(set(saved) == set(private), "wrong set of protected contracts")
        outcomes[version] = {**live, **{k: r["outcome"] for k, r in saved.items()}}
    check(all(outcomes[original][k] == r["observed on two complete connectors"] for k, r in preds.items()), "the engine and the complete connectors disagree")
    print("\nHow many contracts does each saved prediction get right?\n                           cases     default    + ban rule   stated effects")
    for title, keys in (("run again", public), ("saved outcomes only", private), ("all", list(preds))):
        for version in (original, changed):
            label = title + (" before" if version == original else " after"); numbers = [sum(preds[k][field] == outcomes[version][k] for k in keys) for field in ("default says", "with the rule for bans", "stated effects say (saved)")]
            print(f"{label:<27} {len(keys):>4} {numbers[0]:>11} {numbers[1]:>13} {numbers[2]:>16}")
        print("  other outcome:", ", ".join(k for k in keys if outcomes[original][k] != outcomes[changed][k]))
    print("The descriptions in the last column belong to the original engine. Nobody wrote new ones for the changed engine.")
    run("javac", "-nowarn", "-encoding", "UTF-8", "-cp", jar, "-d", tmp, dates / "AskTheEngine.java", root / "after-the-second-review/SamePreview.java", here / "RegistrationCheck.java")
    lines = [r.split("\t") for r in run("java", "-cp", str(tmp) + os.pathsep + str(jar), "RegistrationCheck", inputs, grid, tmp).splitlines()]
    pairs = [r[1:] for r in lines if r[0] == "pair"]; phases = ["contract.negotiation", "transfer.process", "policy.monitor"]
    check(len(pairs) == 81 and {(r[0], r[1]) for r in pairs} == {(k, p) for k in public for p in phases}, "wrong set of contracts and phases")
    print("\n27 contracts in 3 phases, each phase asked on its own. Printed preview the same without and with the added functions:", sum(r[2] == "true" for r in pairs), "of", len(pairs))
    for k, p, same, old, new in pairs:
        check([old, new] == [actual[v][k][p].lower() for v in (original, changed)], "two programs disagree about " + k + ", " + p)
        if old != new or same != "true": print(f"  {k:>2}  {p:<22} same printed preview={same:<5} {old} -> {new}")
    controls = [r[1:] for r in lines if r[0] == "control"]; check(len(controls) == 2 and {r[0] for r in controls} == {"true", "false"}, "contract B, both answers")
    print("\nContract B in the negotiation, one added function for UsageRestriction in a fresh engine")
    for value, same, old, new, in_plan, in_evaluation, shown in controls:
        print(f"  says {value:<5} same printed preview={same:<5} {old} -> {new}   calls to the added function: preview {in_plan}, decision {in_evaluation}\n    the preview shows {shown}, the added function is called RegistrationProbe")
    before, after = (read(tmp / (arm + ".tsv"), "\t") for arm in ("original", "changed")); check(len(before) == len(after) == 504 and before == read(dates / "results/answers-0.13.0.tsv", "\t"), "the saved deadline answers")
    check(all(all(a[key] == b[key] for key in ("contract", "planned", "moment")) for a, b in zip(before, after)), "the order of the deadline answers")
    print("\nDeadline answers that stay the same:", sum(a["answer"] == b["answer"] for a, b in zip(before, after)), "of", len(before))
    morning = [r[1:] for r in lines if r[0] == "morning"]; check([r[0] for r in morning] == ["original", "changed"], "the request at 09:00")
    print("Signed on 15 March 2027 at 16:45 UTC, start requested on 14 April at 09:00 UTC")
    for arm, period, end in morning: print(f"  {arm:<9} for 30 days: {period}   until 14 April 16:45: {end}")

if __name__ == "__main__":
    out = io.StringIO()
    with tempfile.TemporaryDirectory() as work, contextlib.redirect_stdout(out): everything(Path(work))
    text = out.getvalue(); print(text)
    if sys.argv[1:] == ["--write"]: saved_result.write_text(text, encoding="utf-8"); print("written")
    elif saved_result.exists() and saved_result.read_text(encoding="utf-8") == text: print("the same as the saved result")
    else: sys.exit("DIFFERENT from the saved result")
