# Makefile of the review package (artifact/export.mk in the source tree; copied into the
# package as Makefile). Every target fails with a nonzero status on any error.
# GNU Make 4.3 or later (for the grouped target `&:` below).

SHELL := bash
.SHELLFLAGS := -eu -o pipefail -c
.DEFAULT_GOAL := help
# A generated file whose recipe fails is deleted, so a failed fixture check never leaves
# a table behind for the paper to use.
.DELETE_ON_ERROR:

PY := .venv/bin/python
RUFF := .venv/bin/ruff
PY_SOURCES := withdrawal tests paper/scripts/page_count.py
WD_SRC := withdrawal/check.py withdrawal/histories.json
WD_GEN := paper/generated/withdrawal_macros.tex paper/generated/withdrawal_table.tex
LATEXMK := latexmk -pdf -interaction=nonstopmode -halt-on-error -file-line-error -outdir=build

.PHONY: help venv withdrawal lint test paper-anon

help:
	@echo "make venv         create .venv from requirements/seed.lock (hash-checked)"
	@echo "make withdrawal   run the checks of the synthetic histories; write paper/generated/withdrawal_*.tex"
	@echo "make lint | test  lint and the fixture's tests"
	@echo "make paper-anon   anonymous PDF: paper/build/main-anon.pdf, metadata checked"

venv:
	if command -v uv >/dev/null; then \
	  uv venv --allow-existing .venv --python 3.12 && \
	  uv pip install --python .venv/bin/python --require-hashes -r requirements/seed.lock; \
	else \
	  python3 -m venv .venv && \
	  .venv/bin/pip install --require-hashes -r requirements/seed.lock; \
	fi

$(PY):
	@echo "make: $(PY) is missing; run 'make venv' first" >&2; exit 1

# Always reruns the checks and rewrites the table and macros.
withdrawal:
	$(PY) -m withdrawal.check --tex paper/generated

# paper-anon calls this rule: it rewrites the table and macros only when one is missing
# or older than the fixture or its checker.
$(WD_GEN) &: $(WD_SRC) | $(PY)
	$(PY) -m withdrawal.check --tex paper/generated

lint:
	$(RUFF) check --config ruff-seed.toml $(PY_SOURCES)
	$(RUFF) format --check --config ruff-seed.toml $(PY_SOURCES)

test:
	$(PY) -m pytest -c tests/pytest.ini tests

paper-anon: $(WD_GEN) | $(PY)
	cd paper && $(LATEXMK) -jobname=main-anon main-anon.tex
	$(PY) paper/scripts/page_count.py paper/build/main-anon --anonymous
