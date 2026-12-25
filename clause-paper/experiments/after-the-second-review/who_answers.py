"""For every clause form for which the preview of the negotiation names a function: which compiled class holds the code that answers, and is it a constant?
Reads the two jar files of engine-only/ with javap. Runs nothing of the connector. Usage: python3 who_answers.py"""
import csv, re, subprocess, zipfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
engine = Path(__file__).resolve().parent.parent / "engine-only"
for v in ("0.13.0", "0.12.4"):
    jar = engine / f"engine-{v}.jar"; names = {n.split("/")[-1][:-6]: n[:-6].replace("/", ".") for n in zipfile.ZipFile(jar).namelist() if n.endswith(".class")}
    def code(c): return subprocess.run(["javap", "-p", "-c", "-cp", str(jar), names[c]], capture_output=True, text=True, check=True).stdout
    def answer(c):                                                     # go up from class to parent class until one has its own "evaluate"
        while c in names:
            t = code(c)
            for m in re.finditer(r"public boolean evaluate\([^)]*\);\s*Code:\s*(.*?)(?:\n\s*\n|\n\})", t, re.S):
                steps = [x.split(":", 1)[1].strip() for x in m.group(1).splitlines() if re.match(r"\s*\d+:", x)]
                if any("Method evaluate:" in s for s in steps): continue            # only a bridge that Java adds, it calls the real one
                return c, "always returns true" if steps == ["iconst_1", "ireturn"] else f"{len(steps)} steps, not a constant"
            head = re.search(r"class (.*?)\{", t, re.S).group(1); depth, flat = 0, ""          # drop the <...> parts, then read "extends"
            for ch in head: depth += (ch == "<") - (ch == ">"); flat += ch if depth == 0 and ch != ">" else ""
            e = re.search(r"extends ([\w.]+)", flat); c = e.group(1).split(".")[-1] if e else None
        return "not found", "?"
    rows = [r for r in csv.DictReader((engine / "results" / "announced-or-real.csv").open()) if r["release"] == v and r["phase"] == "negotiation" and r["announced"] == "will be checked"]
    with ThreadPoolExecutor(6) as p: found = list(p.map(lambda r: answer(r["by"]), rows))
    print(f"Release {v}: the preview of the negotiation names a function for {len(rows)} clause forms")
    for (kind, c, what), n in Counter((r["real"].split(" at")[0], *f) for r, f in zip(rows, found)).most_common(): print(f"  {n:2}  {kind:10}  {c:50} {what}")
