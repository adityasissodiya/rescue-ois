#!/usr/bin/env python3
"""Was the monitor awake while we watched a delivery, and did it look at this very delivery?

    python3 monitor_awake.py results/clause-lifecycle-0.13.0.tsv results/console-*.log

Without this check, "agreed, keeps running" proves nothing: a monitor that has stopped ends no delivery either.
Reads the log of ClauseLifecycleEndToEndTest and the console output of the same runs. After every round the monitor of
release 0.13.0 writes "watchdog completed: N entries evaluated". N counts all deliveries that still run. So this delivery
was looked at if N is at least the number of deliveries that this run has started and not yet ended.
Release 0.12.4 writes no such line. For that release the script says so and claims nothing.
"""
import csv, datetime as dt, pathlib, re, sys

ROUND = re.compile(r"\[PROVIDER\] DEBUG (\S+) \[PolicyMonitorManagerImpl\] watchdog completed: (\d+) entries evaluated")
OWN_RUN = re.compile(r"CLAUSE-LIFECYCLE (\S+)\t")
REFUSED = re.compile(r"\[PROVIDER\] DEBUG (\S+) .*?Policy evaluation for TP \S+ failed: (.*?)(?:\x1b\[0m)?\s*$")
utc = lambda text: (dt.datetime.fromisoformat(text.replace("Z", "+00:00")) if text.endswith("Z") else dt.datetime.fromisoformat(text[:26]).astimezone()).astimezone(dt.timezone.utc)

def main(lifecycle, consoles):
    rounds, refusals, logs = [], [], {}          # logs: which console log belongs to which run, because several runs can go on at once
    for path in consoles:
        for line in open(path, encoding="utf-8", errors="replace"):
            if m := ROUND.search(line): rounds.append((utc(m[1]), int(m[2]), path))
            elif m := REFUSED.search(line): refusals.append((utc(m[1]), m[2], path))
            elif m := OWN_RUN.search(line): logs.setdefault(m[1], set()).add(path)
    events = {}
    for r in csv.DictReader(open(lifecycle, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE): events.setdefault(r["run"], []).append(r)
    print(f"{len(rounds)} rounds of the monitor in {len(consoles)} console logs\n")
    bad = 0
    for run, rows in events.items():
        print(f"run {run}\n  contract  outcome                                      watched  rounds  looked at / running  this delivery looked at  refused after")
        running, own = 0, logs.get(run, set())
        if not own: print("  no console log for this run was given"); bad += 1; continue
        for contract in dict.fromkeys(r["contract"] for r in rows):
            mine = [r for r in rows if r["contract"] == contract]
            started = next((utc(r["time"]) for r in mine if r["event"] in ("delivery", "running delivery") and r["side"] == "provider" and r["value"].startswith("STARTED")), None)
            outcome = next((r for r in mine if r["event"] == "outcome"), None)
            if not outcome: print(f"  {contract:<8}  no outcome in the log"); bad += 1; continue
            if not started: print(f"  {contract:<8}  {outcome['value']:<43}  no delivery, nothing to look at"); continue
            running += 1; end = utc(outcome["time"])
            here = [n for t, n, log in rounds if log in own and started <= t <= end]; no = [t for t, _, log in refusals if log in own and started <= t <= end + dt.timedelta(seconds=2)]
            ended = "ended by the monitor" in outcome["value"]
            looked = bool(no) if ended else bool(here) and max(here) >= running
            bad += not looked and bool(rounds)
            print(f"  {contract:<8}  {outcome['value']:<43}  {(end - started).total_seconds():5.0f} s  {len(here):6}  {max(here, default=0):9} / {running:<7}  {('yes' if looked else 'NO') if rounds else 'cannot tell':<23}  {f'{(no[0] - started).total_seconds():.0f} s' if no else '-'}")
            running -= ended
        print()
    print("this release writes no line per round, so this script cannot tell" if not rounds else "the monitor looked at every delivery that we watched" if not bad else f"{bad} deliveries or contracts WITHOUT a sign of the monitor: nothing can be concluded from those")
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
