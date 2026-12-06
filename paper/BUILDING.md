# Building the paper and the review package

This is the reference for building the active paper, *When Can Dispatch Treat a Rescue
Assignment as Withdrawn?*, and its review package. The root
[`README.md`](../README.md#quick-start) has the short version.

## Prerequisites

* GNU Make 4.3 or later (the Makefile uses a grouped target).
* Python 3.12. `make venv` creates `.venv` from the hash-checked lock
  `requirements/seed.lock` (pytest, ruff, cryptography). It uses `uv` if it is
  installed and `python3 -m venv` with pip otherwise, and it needs network access the
  first time. The fixture's checker itself uses only the standard library.
* TeX Live with `latexmk`, BibTeX, the `IEEEtran` class and TikZ. We built with TeX Live
  2023 (Debian, pdfTeX 1.40.25); other distributions are untested. On Debian or Ubuntu,
  `texlive-publishers`, `texlive-latex-extra`, `texlive-pictures`, `texlive-science` and
  `latexmk` should be enough.
* `pdfinfo` and `pdftotext` (`poppler-utils`): the page count and the export checks use
  them.

## Commands

From the repository root:

```bash
make venv         # once: .venv from requirements/seed.lock
make paper        # paper/build/main.pdf: names, affiliations and acknowledgment
make paper-anon   # paper/build/main-anon.pdf: the anonymous review build
make export       # artifact/out/review/ and artifact/out/review.tar.gz
```

Both paper targets print the number of main-text pages and fail if it is more than 10.
The label `end-of-main-text`, before the references, marks the end of the main text.

Both paper targets first bring the generated inputs up to date: if
`generated/withdrawal_table.tex` or `generated/withdrawal_macros.tex` is missing, or
older than `../withdrawal/histories.json` or `../withdrawal/check.py`, they run the
fixture's checker, which rewrites both. If a check fails, the two files are deleted and
the build stops. `make withdrawal` runs the checker and rewrites the files
unconditionally; `../withdrawal/README.md` describes the checks.

The paper also reads `generated/seed_macros.tex`, which gives the scenario count of the
earlier seed in Appendix A. It is committed. If it is lost, `make seed` rewrites it
together with the seed's other files ([the seed in the root README](../README.md#historical-the-mandate-seed-24-november-2026)).

By hand, from this directory, once the generated files exist:

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build main.tex
latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build -jobname=main-anon main-anon.tex
python3 scripts/page_count.py build/main
python3 scripts/page_count.py build/main-anon --anonymous
```

## The review build

`main-anon.tex` defines `\seedanon` and inputs `main.tex`. With it:

* the title block says "Anonymous authors" and "Affiliation withheld for review";
* `authors.tex`, `authors_meta.tex` and `acks.tex` are not read;
* the PDF author field is empty, and pdfTeX writes no creation date, source file name
  or banner.

`make paper-anon` checks the metadata.

## The review package

`make export` builds the review PDF again, then `../artifact/export_review.sh` copies an
allowlist of files to `../artifact/out/review/` and packs the same tree into
`../artifact/out/review.tar.gz`, with sorted names, numeric owner 0 and a fixed time
stamp. The package holds:

* the anonymous PDF (`paper/main-anon.pdf`) and its sources: `main.tex`, `main-anon.tex`,
  `sections/`, the three generated inputs, `scripts/page_count.py`, and a `refs.bib`
  reduced to the entries the review build cites;
* the fixture and its checker (`withdrawal/`) and their tests
  (`tests/test_withdrawal_fixture.py`, `tests/pytest.ini`);
* the claim ledger and the source log (`research/withdrawal-claims.csv`,
  `research/withdrawal-sources.md`);
* `LICENSE`, `requirements/seed.*` and `ruff-seed.toml`, and a README and a Makefile,
  which are `../artifact/README.md` and `../artifact/export.mk` in this repository.

It leaves out the author PDF, the author and acknowledgment files, Git history, the
historical drafts in `history/`, the MANDATE seed's code and evidence, the private
records and notes, downloaded papers and caches. `../artifact/check_export.py` then
fails the export if a required file is missing, a forbidden file or directory is
present, any file or the PDF contains a name, an affiliation, a funding identifier, a
Git identity or a path on a local machine, the PDF metadata names an author, or the
tarball carries owners or real time stamps.

In an unpacked package, `make venv`, `make withdrawal`, `make test` and
`make paper-anon` rebuild the fixture's outputs and the PDF; the package's README lists
its prerequisites.

## Other papers

* The MANDATE seed paper of 24 November 2026 is not built from this directory: the
  [root README](../README.md#historical-the-mandate-seed-24-november-2026) gives the
  commands that rebuild it from commit `0d12a41`.
* The TCPS manuscript (`acmart`) is not built from this branch. To build it, check out
  commit `3ebd585` in a separate worktree (`git worktree add ../tcps 3ebd585`) and follow
  its `paper/BUILDING.md`.
