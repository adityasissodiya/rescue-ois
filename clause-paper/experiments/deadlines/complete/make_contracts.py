"""Writes thirty-days.json: five contracts that are signed on 15 March 2027 at 16:45 UTC. Fixed before the first run. Usage: python3 make_contracts.py"""
import json
from pathlib import Path
here = Path(__file__).resolve().parent; base = {c["id"]: c["contract"] for c in json.loads((here.parent.parent / "complete-connectors" / "clause-contracts.json").read_text())}
def contract(source, clause, new, value):                              # a contract that was used before, with another deadline
    t = json.loads(json.dumps(base[source])); hits = [c for c in [*t["permission"][0]["constraint"][0]["and"], *[x for o in t.get("obligation", []) for x in o["constraint"]]] if c["leftOperand"] == clause]
    assert len(hits) == 1; hits[0].update({"leftOperand": new, "rightOperand": value}); return t
end = "2027-04-14T16:45:00Z"                                            # 30 times 24 hours after the signature
out = [("use-30-days", "the partner may use the data for 30 days", contract("A", "DataUsageEndDate", "DataUsageEndDurationDays", "30")),
       ("use-until-date", f"the partner may use the data until {end}", contract("A", "DataUsageEndDate", "DataUsageEndDate", end)),
       ("delivery-30-days", "the provider delivers for 30 days, use until 2036", contract("23", "DataProvisioningEndDate", "DataProvisioningEndDurationDays", "30")),
       ("delivery-until-date", f"the provider delivers until {end}, use until 2036", contract("23", "DataProvisioningEndDate", "DataProvisioningEndDate", end)),
       ("control-2036", "control: the partner may use the data until 2036", contract("A", "DataUsageEndDate", "DataUsageEndDate", "2036-01-01T00:00:00Z"))]
(here / "thirty-days.json").write_text(json.dumps({"contracts": [{"id": i, "text": t, "contract": c} for i, t, c in out]}, indent=1) + "\n")
