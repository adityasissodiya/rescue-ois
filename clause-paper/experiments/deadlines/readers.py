"""The ways to foresee what will happen to a contract with a deadline, as rules that a program can follow. Fixed before the first run.

A way to foresee something is a "reader". It gets a release, a contract with a planned moment, and a question:
  start:   the partner asks for the data at this moment. Will the delivery start?
  running: a delivery is running at this moment. Will it go on?
The answer is "yes", "no" or "not said"."""
import csv
from datetime import datetime, timedelta, timezone
from pathlib import Path
here = Path(__file__).resolve().parent; releases = ("0.12.4", "0.13.0"); moments = ("start", "running"); SILENT = "not said"
utc = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(timezone.utc); midnight = lambda t: t.replace(hour=0, minute=0, second=0); day = timedelta(days=1)
load = lambda p, sep=",": list(csv.DictReader(Path(p).open(), delimiter=sep))
def load_cases(p):
    cases = load(p)
    for c in cases: c["t"], c["s"] = utc(c["planned"]), utc(c["signed"])
    return cases
preview, sketch = {}, {}                                                    # what the engine's own preview and our old sketch say, see load_previews
def load_previews(folder):
    for v in releases:
        for r in load(Path(folder) / f"previews-{v}.tsv", "\t"): preview[v, r["clause"], r["moment"]] = r
        for r in load(Path(folder) / f"sketch-{v}.tsv", "\t"): sketch[v, r["clause"], r["value"], r["moment"]] = r["the sketch says"]
documents = {(r["release"], r["clause"]): r["statement"] for r in load(here / "documents.csv")}
entries = {(r["release"], r["clause"], r["moment"]): (r["when: asked at this moment"] == "yes", r["facts looked at"], r["effect"]) for r in load(here / "four-entries.csv")}
said = lambda yes: "yes" if yes else "no"; is_date = lambda c: c["clause"].endswith("Date")

def at_its_word(c):
    """The clause as it is written: until the end date, or N times 24 hours from the moment of the signature."""
    return said(c["t"] <= (utc(c["value"]) if is_date(c) else c["s"] + int(c["value"]) * day))
def preview_with_care(v, c, m):
    """Left out: the manual says that the connector takes such a clause as fulfilled. A function is named: nobody says what it looks at."""
    return "yes" if preview[v, c["clause"], m]["left out"] == "yes" else SILENT
def preview_at_its_word(v, c, m):
    """The same, but a function with the name of the clause is trusted to enforce the clause as it is written."""
    return "yes" if preview[v, c["clause"], m]["left out"] == "yes" else at_its_word(c)
def documents_with_care(v, c, m):
    """documents.csv. If a period in days is enforced, its last day stays open: no document says whether it ends at midnight or at the hour of the signature."""
    d = documents[v, c["clause"]]
    if d == "not enforced": return "yes"
    if d == "nothing": return SILENT
    if is_date(c): return at_its_word(c)
    last = midnight(c["s"]) + int(c["value"]) * day
    return "yes" if c["t"] < last else "no" if c["t"] >= last + day else SILENT
def documents_at_their_word(v, c, m): return at_its_word(c)
def check_says_no(facts, c):
    if facts == "nothing": return False
    if facts.startswith("the time now"): return c["t"] > utc(c["value"])
    return midnight(c["t"]) >= midnight(c["s"]) + int(c["value"]) * day
def four_entries(v, c, m, hidden=None):
    """four-entries.csv. If an entry is hidden, the reader answers only if every possible content of this entry leads to the same answer."""
    if hidden == "release": both = {four_entries(w, c, m) for w in releases}; return both.pop() if len(both) == 1 else SILENT
    asked, facts, effect = entries[v, c["clause"], m]
    if hidden == "when": both = {"yes"} | {said(not check_says_no(e[1], c)) for k, e in entries.items() if k[:2] == (v, c["clause"]) and e[0]}; return both.pop() if len(both) == 1 else SILENT
    if hidden == "facts" and asked: return SILENT                                       # it may look at nothing, at the time or at the day
    if hidden == "effect": return "yes" if asked and facts != "nothing" and not check_says_no(facts, c) else SILENT   # not asked, or asked but blind: bans and "no end date" show that this can also mean a no
    return "yes" if not asked or effect == "none" else said(not check_says_no(facts, c))
def old_sketch(v, c, m):
    s = sketch[v, c["clause"], c["value"], m]
    return "no" if s == "always refuses" else at_its_word(c) if s == "checked" else "yes"
readers = {"connector's preview, read with care": preview_with_care, "connector's preview, names taken at their word": preview_at_its_word,
           "public documents, read with care": documents_with_care, "public documents, clause taken at its word": documents_at_their_word, "preview with the four entries": four_entries}
hiding = {f"four entries without: {n}": (lambda v, c, m, h=h: four_entries(v, c, m, h)) for h, n in (("facts", "which facts"), ("when", "when"), ("effect", "which effect"), ("release", "which release"))}
