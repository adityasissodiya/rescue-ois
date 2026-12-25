"""Do other tests of the makers, besides the small test of each function, ask one of the 20 constant functions of the negotiation for an answer?
Reads the source code of the connector and runs nothing. Usage: python3 other_tests.py <folder of the released source code>"""
import csv, re, sys
from pathlib import Path
root = Path(sys.argv[1]); table = Path(__file__).resolve().parent.parent / "engine-only" / "results" / "announced-or-real.csv"
rows = [r for r in csv.DictReader(table.open()) if r["release"] == "0.13.0" and r["phase"] == "negotiation" and r["announced"] == "will be checked"]
constant = [r for r in rows if r["real"].startswith("always")]; clauses = sorted({r["clause"] for r in constant})
names = {r["by"] for r in constant} | {"BaseConstraintFunction", "ValueValidatingConstraintFunction"}
files = [p for p in root.rglob("*.java") if re.search(r"/(test|testFixtures)/|/edc-tests/", str(p.relative_to(root)).join("//")) and "ClauseLifecycle" not in p.name and "StartAfterTheEndDate" not in p.name]
print(f"{len(files)} test files in the project, {len(constant)} clause forms with a function that always gives the same answer\n")
small, others = [], []
for p in sorted(files):
    t = p.read_text(errors="replace"); hit = [c for c in clauses if re.search(rf"\b{c}\b|\b{re.sub(r'(?<!^)(?=[A-Z])', '_', c).upper()}\b", t)]; direct = [n for n in names if re.search(rf"\b{n}\b", t)]
    calls = len(re.findall(r"[.]evaluate[(]", t))
    if direct: small.append((p, direct, calls))
    elif hit: others.append((p, hit, calls))
print(f"{len(small)} files are the small tests of single functions. makers-own-tests/ counts what they expect: never a no.\n")
print(f"{len(others)} other files mention one of these clauses:")
for p, hit, calls in others: print(f"  {p.relative_to(root)}\n      clauses: {', '.join(hit)}\n      calls of evaluate(...): {calls}")
print("\nNotes of the makers about a refused start:")
for p in sorted(files):
    for n, l in enumerate(p.read_text(errors="replace").splitlines(), 1):
        if "TODO" in l and "not fulfilled" in l: print(f"  {p.relative_to(root)}:{n}\n      {l.strip()}")
