"""Looking back, not a prediction: do the four entries of the single clauses also explain what the earlier contracts did on two complete connectors?
These contracts cover 25 of the 27 clause types of the standard, not only deadlines. The two others, BusinessPartnerGroup and
BusinessPartnerNumber, decide who sees an offer. They do not belong into a contract. Their outcomes were known before this script was written.
Usage: python3 fits_earlier_contracts.py        Writes results/fits-earlier-contracts.csv. Exit code 1 if one contract does not fit."""
import csv, json, sys
from collections import Counter
from pathlib import Path
here = Path(__file__).resolve().parent; old = here.parent; bad = 0; load = lambda p: list(csv.DictReader(p.open(encoding="utf-8")))
MOMENT = (("negotiation", "refused in the negotiation"), ("delivery starts", "agreed, never starts"), ("delivery runs", "agreed, started, then ended by the monitor"))
entry = {(r["release"], r["rule"], r["clause"], r["phase"]): r["real"] for r in load(old / "engine-only" / "results" / "announced-or-real.csv")}    # facts and effect, for each release and moment
contracts = {c["id"]: c["contract"] for c in json.loads((old / "complete-connectors" / "clause-contracts.json").read_text())}
official = old / "engine-only" / "private" / "official-examples.json"                      # five worked examples of the data space. Protected text, so not part of the public files
if official.exists(): contracts |= {c["id"]: c["contract"] for c in json.loads(official.read_text())}
def clauses(contract):
    def walk(x):
        if isinstance(x, dict):
            if "leftOperand" in x: yield x
            for y in x.values(): yield from walk(y)
        elif isinstance(x, list):
            for y in x: yield from walk(y)
    for rule in ("permission", "prohibition", "obligation"):
        for c in walk(contract.get(rule, [])): yield rule, c["leftOperand"].split("/")[-1].split(":")[-1], c["rightOperand"]
def outcome(release, contract):
    """Goes through the life of a contract. The first clause whose entry says "no" decides."""
    for moment, effect in MOMENT:
        for rule, clause, value in clauses(contract):
            what = entry[release, rule, clause, moment]
            if what == "always no" or ("date" in what and moment == "delivery runs" and str(value) == "NOW+30s"): return effect, f"{clause}: {what}"
    return "agreed, keeps running", ""
rows = []
for release in ("0.13.0", "0.12.4"):
    for r in load(old / "complete-connectors" / "results" / f"observed-{release}.csv"):
        if r["contract"] == "contract" or r["contract"] not in contracts: print("left out:", release, r["contract"]) if r["contract"] != "contract" else None; continue
        says, why = outcome(release, contracts[r["contract"]]); same = says == r["observed"]; bad += not same
        rows.append({"release": release, "contract": r["contract"], "the four entries say": says, "because of": why, "observed on two complete connectors": r["observed"], "same": "yes" if same else "NO"})
if not official.exists(): print("The five protected contracts are not here, see engine-only/official_examples.py. All others are checked, and the saved table stays as it is.")
else:
  with (here / "results" / "fits-earlier-contracts.csv").open("w", newline="") as f: w = csv.DictWriter(f, list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
for release in ("0.13.0", "0.12.4"): x = [r for r in rows if r["release"] == release]; print(f"{release}: {sum(r['same'] == 'yes' for r in x)} of {len(x)} contracts fit.", dict(Counter(r["observed on two complete connectors"] for r in x)))
print("clause types covered:", len({c for i in {r["contract"] for r in rows} for _, c, _ in clauses(contracts[i])})); [print("DOES NOT FIT:", r) for r in rows if r["same"] == "NO"]
if __name__ == "__main__": sys.exit(1 if bad else 0)
