# Review package: When Can Dispatch Treat a Rescue Assignment as Withdrawn?

This README belongs to the anonymous review package that `make export` builds from the
source tree, where it is `artifact/README.md`.

The paper is a **working draft**, not a submission. Its worked example uses synthetic
histories that we scripted; nobody observed them. The field evaluation in Section V is
proposed and has not been carried out, and the package contains no field data. The text
and the fixture were drafted with an AI assistant, and no person has reviewed them.

## Contents

| Path | What it is |
|---|---|
| `paper/main-anon.pdf` | The paper (review build) |
| `paper/main-anon.tex`, `paper/main.tex`, `paper/sections/`, `paper/refs.bib` | Its LaTeX sources. `refs.bib` holds only the cited entries. `main.tex` also serves an author build, which this package cannot make |
| `paper/generated/` | Generated inputs: `withdrawal_table.tex` (Table II) and `withdrawal_macros.tex`, written from the fixture, and `seed_macros.tex`, which gives the scenario count of the earlier seed in Appendix A |
| `paper/scripts/page_count.py` | Counts the main-text pages and checks the PDF metadata |
| `withdrawal/` | The four synthetic histories (`histories.json`), the standalone checker (`check.py`), and a description of both (`README.md`) |
| `tests/` | `test_withdrawal_fixture.py`: the checks, four mutations of the fixture that must each make one check fail, two malformed fixtures that must be rejected, and a comparison of the generated files with a fresh rendering |
| `research/` | The claim ledger (`withdrawal-claims.csv`) and the source log (`withdrawal-sources.md`) |
| `requirements/`, `ruff-seed.toml`, `Makefile`, `LICENSE` | Pinned, hash-checked Python dependencies, lint settings, commands and licence |

Some files name paths of the source repository that this package does not contain, such
as the earlier seed's code and evidence (`src/mandate/`, `sim/`, `experiments/`,
`research/claims.csv`) and `paper/history/`. Nothing in the package needs them.

## Reproduce

Requires GNU Make 4.3 or later and Python 3.12, with network access to install the
pinned dependencies. The PDF also needs TeX Live with `latexmk` and the `IEEEtran` class,
and `pdfinfo` (poppler-utils).

```bash
make venv          # .venv from requirements/seed.lock, hash-checked
make withdrawal    # validate the fixture, print each history, run the checks, rewrite paper/generated/withdrawal_*.tex
make test          # the fixture's tests
make paper-anon    # paper/build/main-anon.pdf; regenerates paper/generated/withdrawal_*.tex first if missing or stale
```

The checker uses only the Python standard library; the virtual environment adds pytest
and ruff for `make test` and `make lint`. The generated files are deterministic:
`make withdrawal` rewrites them byte for byte, and `make test` fails if they differ from
a fresh rendering. The fixture is identified by the first twelve hexadecimal digits of
its SHA-256 digest, which `make withdrawal` prints and Appendix B states.

## Licence

Apache License 2.0 (`LICENSE`). Third-party papers and standards are cited, not
included.
