"""Builds the anonymous copy of the experiments for the reviewers. Usage: python3 make_reviewers_copy.py ../reviewers-copy.zip
Takes only files that git knows, so nothing private can slip in. A new file is reported and stays out until it is added with "git add".
Replaces paths of this computer, also inside packed logs, and stops if any trace of the author is left.
Uploading it is the author's task."""
import getpass, gzip, io, re, socket, subprocess, sys, zipfile
from pathlib import Path
me = Path(__file__).resolve().parent; X = me.parent / "experiments"; git = lambda *a: subprocess.run(["git", "-C", str(X), *a], capture_output=True, text=True, check=True).stdout
FOLDERS = {"engine-only": "engine-only", "complete-connectors": "complete-connectors", "start-after-the-end-date": "start-after-the-end-date", "deadlines": "deadlines", "what-each-entry-adds": "what-each-entry-adds", "makers-own-tests": "makers-own-tests", "where-in-the-code": "where-in-the-code", "after-the-second-review": "further-checks", "added-functions": "added-functions"}
home = str(Path.home())
REPLACE = [(re.compile(re.escape(home) + r"/clause-external"), "/path/to/connectors"), (re.compile(r"file://" + re.escape(home) + r"[^\s\"']*"), "file:///path/on/this/computer"), (re.compile(re.escape(home)), "/path/to/home"), (re.compile("after-the-second-review"), "further-checks"), (re.compile("Checks after the second review"), "Further checks"), (re.compile(r"\b(second|third) review\b"), r"\1 internal review")]
words = {getpass.getuser(), socket.gethostname(), git("config", "user.name").strip(), git("config", "user.email").strip(), Path(git("rev-parse", "--show-toplevel").strip()).name, "/home/", "/media/", "thesis", "ambulance", "supervisor", "rescue", "handoff", "clause-paper"}
words |= {w for w in re.split(r"[^A-Za-z]+", git("config", "user.name") + " " + git("config", "user.email").split("@")[0]) if len(w) > 3}; TRACE = re.compile("|".join(re.escape(w) for w in sorted(words, key=len, reverse=True) if w), re.I)
def clean(b):
    try: s = b.decode("utf-8")
    except UnicodeDecodeError: return b
    for old, new in REPLACE: s = old.sub(new, s)
    return s.encode("utf-8")
def traces(name, b):
    if name.endswith(".gz"): b = gzip.decompress(b)
    if name.endswith(".jar"): return [t for i in zipfile.ZipFile(io.BytesIO(b)).infolist() for t in traces(i.filename, zipfile.ZipFile(io.BytesIO(b)).read(i))]
    return [f"{name}: ...{s[max(0, m.start() - 50):m.end() + 40]!r}..." for s in [b.decode("utf-8", errors="replace")] for m in list(TRACE.finditer(s))[:3]] + ([f"{name}: the name of the file"] if TRACE.search(name) else [])
files = {"README.md": (me / "reviewers-guide.md").read_bytes()}; run = set()
known = git("ls-files", "-z", ".").split("\0"); others = git("ls-files", "--others", "--exclude-standard", "-z", ".").split("\0")
for f in others:
    if f.partition("/")[0] in FOLDERS: print("new file, not taken:", f)
for f in sorted(set(known)):
    top, _, rest = f.partition("/")
    if top not in FOLDERS or not rest: continue
    b = (X / f).read_bytes(); name = f"{FOLDERS[top]}/{rest}"
    if name.endswith(".gz"): out = io.BytesIO(); g = gzip.GzipFile(fileobj=out, mode="wb", compresslevel=9, mtime=0, filename=""); g.write(clean(gzip.decompress(b))); g.close(); b = out.getvalue()
    elif not name.endswith(".jar"): b = clean(b)
    files[name] = b
    if (X / f).stat().st_mode & 0o100: run.add(name)
bad = [t for n, b in files.items() for t in traces(n, b)]
if bad: print("TRACES OF THE AUTHOR LEFT, nothing written:"); print("\n".join(bad[:40])); sys.exit(1)
out = Path(sys.argv[1])
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for n in sorted(files): i = zipfile.ZipInfo("material/" + n, (2026, 12, 28, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; i.create_system = 3; i.external_attr = (0o100755 if n in run else 0o100644) << 16; z.writestr(i, files[n])
print(f"{len(files)} files, {out.stat().st_size / 1e6:.1f} MB, no trace of the author among {len(words)} words that were searched. Written: {out}")
