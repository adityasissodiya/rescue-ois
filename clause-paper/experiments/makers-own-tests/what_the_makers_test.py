"""What do the makers' own small tests ask of each check that the connector announces?

For every check that release 0.13.0 announces for the negotiation, this script looks into the makers'
own unit tests and counts two kinds of test: the answer must be yes, and the answer must be no.
It reads files only and runs none of these tests.

Input 1: ../engine-only/results/announced-or-real.csv   (our own earlier result)
Input 2: the source code of release 0.13.0, folder edc-extensions/cx-policy/src/test
Usage:   python3 what_the_makers_test.py <folder of the source code>  > what-the-makers-test.txt
"""
import csv, re, sys
from pathlib import Path

here = Path(__file__).resolve().parent
source = Path(sys.argv[1]) / "edc-extensions/cx-policy/src/test/java"
rows = [r for r in csv.DictReader(open(here.parent / "engine-only/results/announced-or-real.csv", encoding="utf-8"))
        if r["release"] == "0.13.0" and r["phase"] == "negotiation" and r["announced"] == "will be checked"]
files = {f: f.read_text(encoding="utf-8") for f in sorted(source.rglob("*.java"))}

# a test method: from its annotation to the next annotation of the same kind (or the end of the file)
METHOD = re.compile(r"@(?:Test|ParameterizedTest)\b.*?(?=@(?:Test|ParameterizedTest)\b|\Z)", re.S)


def count(check):
    """How many tests of this check expect a yes, and how many a no?"""
    yes = no = 0
    unclear = []
    for f, text in files.items():
        names = set(re.findall(r"\b(\w+)\s*=\s*new\s+" + check + r"\b", text))
        for m in METHOD.findall(text) if names else []:
            for call in re.finditer(r"\b(\w+)\.evaluate\(", m):
                if call.group(1) not in names:
                    continue
                verdict = re.search(r"\.(isTrue|isFalse)\(\)", m[call.end():])
                if not verdict:
                    unclear.append(f.name)
                elif verdict.group(1) == "isTrue":
                    yes += 1
                else:
                    no += 1
    return yes, no, unclear


print("Checks that release 0.13.0 announces for the negotiation, and the makers' own unit tests of them")
print("The column 'really' is our own earlier result. yes / no = tests in which the answer must be yes / no\n")
print(f"{'rule':12} {'clause':34} {'really':28} {'yes':>4} {'no':>4}")
both = []
table = {}
for r in rows:
    yes, no, unclear = count(r["by"])
    if unclear:
        print("NOT READ:", r["by"], unclear)
    table.setdefault(r["real"], []).append((yes, no))
    if yes and no:
        both.append((r["clause"], r["real"]))
    print(f"{r['rule']:12} {r['clause']:34} {r['real']:28} {yes:4} {no:4}")
print(f"\nannounced: {len(rows)}")
for real, v in sorted(table.items()):
    print(f"  {real:28} {len(v):3} checks | tested with both answers: {sum(1 for y, n in v if y and n)}"
          f" | only yes: {sum(1 for y, n in v if y and not n)} | only no: {sum(1 for y, n in v if n and not y)}"
          f" | no test: {sum(1 for y, n in v if not y and not n)}")
print("\ntested with both answers:", ", ".join(f"{c} ({x})" for c, x in both))
