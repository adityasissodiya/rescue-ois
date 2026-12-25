"""At which moments does the preview say the same in both releases, and how many of the named functions really look at something?
Reads the saved results of the engine test (../engine-only/results/announced-or-real.csv). Usage: python3 same_names_other_checks.py"""
import csv
from pathlib import Path
R = list(csv.DictReader((Path(__file__).resolve().parent.parent / "engine-only" / "results" / "announced-or-real.csv").open())); old, new = "0.12.4", "0.13.0"
phases = ("offer is listed", "negotiation", "delivery starts", "delivery runs"); total = {old: [0, 0], new: [0, 0]}
print("Clause forms for which the preview names a function, and how many of these functions look at something\n")
print(f"{'moment':18}{'named ' + old:>14}{'look':>6}{'named ' + new:>15}{'look':>6}   does the preview say the same for all clause forms?")
for ph in phases:
    at = {v: {(r["rule"], r["clause"]): r for r in R if r["release"] == v and r["phase"] == ph} for v in (old, new)}; line = f"{ph:18}"
    for v, width in ((old, 14), (new, 15)):
        named = [r for r in at[v].values() if r["announced"] == "will be checked"]; look = [r for r in named if r["real"].startswith("looks")]
        total[v][0] += len(named); total[v][1] += len(look); line += f"{len(named):>{width}}{len(look):>6}"
    assert at[old].keys() == at[new].keys(); says = lambda r: (r["announced"], r["by"], r["reason given"]); other = [k for k in at[old] if says(at[old][k]) != says(at[new][k])]
    behave = sorted(k[1] for k in at[old] if k not in other and at[old][k]["real"] != at[new][k]["real"])
    print(line + f"   {'yes, for all ' + str(len(at[old])) if not other else 'no, different for ' + str(len(other)) + ' of ' + str(len(at[old]))}" + (f". Same preview, other behaviour: {', '.join(behave)}" if behave else ""))
print(f"{'together':18}{total[old][0]:>14}{total[old][1]:>6}{total[new][0]:>15}{total[new][1]:>6}")
print('\n"Left out" can have opposite effects. Release 0.13.0, while the delivery runs:')
for r in R:
    if r["release"] == new and r["phase"] == "delivery runs" and r["rule"] == "permission" and r["clause"] in ("UsagePurpose", "DataUsageEndDefinition"): print(f"  {r['clause']:24}{r['announced']}, effect: {'none' if r['real'] == 'left out' else 'the delivery is ended'}. Reasons given: {r['reason given']}")
