"""Writes start-after-the-end-date.json: three contracts with one common end date, the same text for both releases.
Usage: python3 make_contracts.py <minutes from now until the end date>"""
import json, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
here = Path(__file__).resolve().parent
end = (datetime.now(timezone.utc) + timedelta(minutes=float(sys.argv[1]))).strftime("%Y-%m-%dT%H:%M:%SZ")
base = {c["id"]: c["contract"] for c in json.loads((here.parent / "complete-connectors" / "clause-contracts.json").read_text())}
def contract(source, clause, value):                                   # a contract that was used before, with another end date
    t = json.loads(json.dumps(base[source])); hits = [c for c in [*t["permission"][0]["constraint"][0]["and"], *[x for o in t.get("obligation", []) for x in o["constraint"]]] if c["leftOperand"] == clause]
    assert len(hits) == 1; hits[0]["rightOperand"] = value; return t
out = {"END": end, "contracts": [
    {"id": "use-until-END", "text": "the partner may use the data until END (contract A with another date)", "contract": contract("A", "DataUsageEndDate", end)},
    {"id": "delivery-until-END", "text": "the provider delivers until END (contract 23 with another date)", "contract": contract("23", "DataProvisioningEndDate", end)},
    {"id": "control-2036", "text": "control: the partner may use the data until 2036 (contract A, unchanged)", "contract": contract("A", "DataUsageEndDate", "2036-01-01T00:00:00Z")}]}
(here / "start-after-the-end-date.json").write_text(json.dumps(out, indent=1) + "\n"); print("END =", end)
