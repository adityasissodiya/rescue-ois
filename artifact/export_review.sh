#!/usr/bin/env bash
# Build the anonymous review package of the active paper ("When Can Dispatch Treat a
# Rescue Assignment as Withdrawn?") from an ALLOWLIST, anonymize it, and check it.
#
#   artifact/out/review/        the package: the anonymous PDF, its LaTeX sources and
#                               generated inputs, the synthetic fixture and its checker,
#                               the fixture's tests, and the claim ledger and source log
#   artifact/out/review.tar.gz  the same tree as a reproducible tarball (no user names,
#                               fixed time stamps)
#
# The package's README.md and Makefile are artifact/README.md and artifact/export.mk.
# Never exported: Git history, the author PDF and the author and acknowledgment files,
# email drafts, methodology notes and task prompts, private snapshots and the migration
# record, downloaded third-party papers (research/cache/), graph caches (graphify-out/),
# the locally excluded STE dictionary (paper/ste/dict.local.json), the historical drafts
# (paper/history/), the MANDATE seed's code and evidence, and the legacy prototype.
# Run through `make export`, which first builds paper/build/main-anon.pdf.
# The exit status is nonzero on any failure, including a failed anonymity check.
set -euo pipefail

root="$(git rev-parse --show-toplevel)"
cd "$root"
out="artifact/out"
dest="$out/review"
pdf="paper/build/main-anon.pdf"
aux="paper/build/main-anon.aux"
[[ -f "$pdf" && -f "$aux" ]] || { echo "export: build $pdf first (make paper-anon)" >&2; exit 2; }

rm -rf "$dest" "$out/review.tar.gz"
mkdir -p "$dest"

# The allowlist: directories are copied with their files, minus caches. paper/refs.bib is
# not copied: check_export.py writes a copy with only the cited entries.
allow=(
  LICENSE
  ruff-seed.toml
  requirements/seed.in
  requirements/seed.lock
  withdrawal
  tests/pytest.ini
  tests/test_withdrawal_fixture.py
  research/withdrawal-claims.csv
  research/withdrawal-sources.md
  paper/main.tex
  paper/main-anon.tex
  paper/sections
  paper/generated/withdrawal_macros.tex
  paper/generated/withdrawal_table.tex
  paper/generated/seed_macros.tex
  paper/scripts/page_count.py
)
for p in "${allow[@]}"; do
  [[ -e "$p" ]] || { echo "export: allowlisted path $p is missing" >&2; exit 1; }
  mkdir -p "$dest/$(dirname "$p")"
  cp -R "$p" "$dest/$(dirname "$p")/"
done
find "$dest" \( -name __pycache__ -o -name .pytest_cache -o -name .ruff_cache \) -prune \
  -exec rm -rf {} +
find "$dest" -name '*.pyc' -delete

# Files written for the export.
cp artifact/README.md "$dest/README.md"
cp artifact/export.mk "$dest/Makefile"
cp "$pdf" "$dest/paper/main-anon.pdf"
.venv/bin/python artifact/check_export.py anonymize --root "$dest" --aux "$aux" \
  --bib paper/refs.bib

# A reproducible tarball: sorted names, numeric owner 0, fixed modification time.
tar --sort=name --owner=0 --group=0 --numeric-owner --mtime='@0' --format=gnu \
  -C "$out" -cf - review | gzip -n > "$out/review.tar.gz"

.venv/bin/python artifact/check_export.py check --root "$dest" --tarball "$out/review.tar.gz"
echo "export: $dest and $out/review.tar.gz ($(find "$dest" -type f | wc -l) files)"
