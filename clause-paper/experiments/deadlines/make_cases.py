"""Writes cases.csv: every contract with one deadline, when it is signed, and the moments at which the two companies plan something.
The list was fixed before the first run. Usage: python3 make_cases.py"""
import csv
from datetime import datetime, timedelta, timezone
from pathlib import Path
utc = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(timezone.utc); text = lambda t: t.strftime("%Y-%m-%dT%H:%M:%SZ")
minute, hour, day = timedelta(minutes=1), timedelta(hours=1), timedelta(days=1)
signings = {"morning": utc("2027-03-15T07:20:00Z"), "afternoon": utc("2027-03-15T16:45:00Z"), "evening": utc("2027-06-30T22:30:00Z")}
clauses = [("permission", "DataUsageEndDate", v) for v in ("2027-09-30T23:59:59Z", "2027-12-31T18:00:00+01:00")] + [("obligation", "DataProvisioningEndDate", v) for v in ("2027-10-15T12:00:00Z", "2028-02-29T09:00:00+01:00")] \
        + [("permission", "DataUsageEndDurationDays", v) for v in ("1", "2", "30", "365")] + [("obligation", "DataProvisioningEndDurationDays", v) for v in ("1", "2", "30", "365")]
rows = []
for rule, clause, value in clauses:
    for name, signed in signings.items():
        if clause.endswith("Date"):
            end = utc(value); planned = {"one hour after the signature": signed + hour, "one minute before the end date": end - minute, "one minute after the end date": end + minute, "nine hours after the end date": end + 9 * hour, "30 days after the end date": end + 30 * day}
        else:
            n = int(value); last = signed.replace(hour=0, minute=0, second=0) + n * day; end = signed + n * day      # the last calendar day, and the moment n times 24 hours after the signature
            planned = {"one hour after the signature": signed + hour, "one minute before the last day begins": last - minute, "one minute after the last day has begun": last + minute, "last day, one minute before the hour of the signature": end - minute,
                       "last day, one minute after the hour of the signature": end + minute, "one minute before the last day is over": last + day - minute, "one minute after the last day is over": last + day + minute, "30 days later": end + 30 * day}
        for what, when in planned.items(): rows.append([f"{clause}={value}, signed in the {name}", rule, clause, value, text(signed), text(when), what])
with (Path(__file__).resolve().parent / "cases.csv").open("w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["contract", "rule", "clause", "value", "signed", "planned", "planned in words"]); w.writerows(rows)
print(len({r[0] for r in rows}), "contracts,", len(rows), "planned moments")
