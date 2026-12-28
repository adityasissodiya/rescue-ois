#!/usr/bin/env python3
"""Checks what compare.py and other_solutions.py print if the five protected contracts are missing. Added on 27 December 2026.

Without these five contracts, both programs count 31 instead of 36 cases, and other_solutions.py then compares only its counts for the deadlines
before it prints "yes". This program closes the gap. It runs both, reads the counts that they print, and compares them with a second count, made here:
the saved verdicts of all cases whose contract is here (contracts.csv and other-solutions-contracts.csv).

Usage: python3 check_31_cases.py        Exit code 1 if a count differs"""
import csv, json, re, subprocess, sys
from collections import Counter
from pathlib import Path

me = Path(__file__).resolve().parent
up = me.parent
have = {c["id"] for f in ("complete-connectors/clause-contracts.json", "engine-only/private/official-examples.json") if (up / f).exists() for c in json.loads((up / f).read_text(encoding="utf-8"))}
bad = 0
print(f"{'':42}{'right':>7}{'wrong':>7}{'silent':>7}")
for program, saved in (("compare.py", "contracts.csv"), ("other_solutions.py", "other-solutions-contracts.csv")):
    printed = subprocess.run([sys.executable, str(me / program)], capture_output=True, text=True)
    verdicts = {}
    with (me / saved).open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["contract"] in have:
                verdicts.setdefault(r["reader"], Counter())[r["verdict"]] += 1
    for reader, n in verdicts.items():
        expected = [n["right"], n["wrong"], n["silent"]]
        numbers = re.search(rf"^{re.escape(reader)} +((?:\d+ +)+)(?:yes|NO)", printed.stdout, re.M)
        got = [int(x) for x in numbers[1].split()] if numbers else []
        got = got[len(got) // 2:]                                       # the first half of the line is about the deadlines
        same = got == expected[:len(got)] != [] and sum(got) == sum(expected)
        bad += not same
        print(f"{reader:42}" + "".join(f"{x:>7}" for x in expected) + ("   the same as printed" if same else f"   PRINTED: {got}"))
    bad += printed.returncode != 0
print("\nevery count agrees" if not bad else "\nSOMETHING DIFFERS")
sys.exit(1 if bad else 0)
