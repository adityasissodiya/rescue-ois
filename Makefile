# Commands for the active paper, "When Can Dispatch Treat a Rescue Assignment as
# Withdrawn?" (paper/, withdrawal/), and for the historical MANDATE seed (spec/,
# src/mandate/, sim/, experiments/, spec/tla/; see "Historical: The MANDATE Seed" in
# README.md).
# The legacy prototype and testbed keep their own commands (README.md); nothing here runs
# Docker or the legacy harnesses. Every target fails with a nonzero status on any error.
# Paths are relative, so the repository may live in a directory whose name has spaces.
# GNU Make 4.3 or later (for the grouped target `&:` below).

SHELL := bash
.SHELLFLAGS := -eu -o pipefail -c
.DEFAULT_GOAL := help
# A generated file whose recipe fails is deleted, so a failed fixture check never leaves
# a table behind for the paper to use.
.DELETE_ON_ERROR:

PY := .venv/bin/python
RUFF := .venv/bin/ruff
SEED_PY := src/mandate sim experiments tests withdrawal spec/tla/summarize.py paper/scripts/page_count.py artifact/check_export.py
WD_SRC := withdrawal/check.py withdrawal/histories.json
WD_GEN := paper/generated/withdrawal_macros.tex paper/generated/withdrawal_table.tex
TLA_JAR := .tools/tla2tools-v1.7.4.jar
TLA_URL := https://github.com/tlaplus/tlaplus/releases/download/v1.7.4/tla2tools.jar
TLA_SHA256 := 936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88
LATEXMK := latexmk -pdf -interaction=nonstopmode -halt-on-error -file-line-error -outdir=build

.PHONY: help venv lint test experiments seed withdrawal tla-tools tla paper paper-anon export review-diff

help:
	@echo "Active paper (paper/BUILDING.md):"
	@echo "  make venv         create .venv from requirements/seed.lock (hash-checked)"
	@echo "  make withdrawal   run the checks of the synthetic histories; write paper/generated/withdrawal_*.tex"
	@echo "  make lint | test  lint and tests (the fixture's and the seed's)"
	@echo "  make paper        author PDF: paper/build/main.pdf"
	@echo "  make paper-anon   anonymous PDF: paper/build/main-anon.pdf, metadata checked"
	@echo "  make export       review package: artifact/out/review/ and artifact/out/review.tar.gz"
	@echo "  (paper and paper-anon regenerate paper/generated/withdrawal_*.tex when missing or stale)"
	@echo "Historical MANDATE seed (README.md, 'Historical: The MANDATE Seed'):"
	@echo "  make seed         lint + tests + all directed scenarios (writes experiments/results/ and the seed's paper/generated/ files)"
	@echo "  make experiments  the directed scenarios only"
	@echo "  make tla-tools    download the pinned TLA+ tools jar into .tools/"
	@echo "  make tla          bounded TLA+ model (9 to 14 minutes in our runs), logs and paper macros"
	@echo "  make review-diff  every change against the private pre-seed baseline ref"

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

lint:
	$(RUFF) check --config ruff-seed.toml $(SEED_PY)
	$(RUFF) format --check --config ruff-seed.toml $(SEED_PY)

test:
	$(PY) -m pytest -c tests/pytest.ini tests

experiments:
	PYTHONPATH=src:. $(PY) -m experiments.run

seed: lint test experiments

# Always reruns the checks and rewrites the table and macros.
withdrawal:
	$(PY) -m withdrawal.check --tex paper/generated

# The paper builds call this rule: it rewrites the table and macros only when one is
# missing or older than the fixture or its checker.
$(WD_GEN) &: $(WD_SRC) | $(PY)
	$(PY) -m withdrawal.check --tex paper/generated

tla-tools: $(TLA_JAR)

$(TLA_JAR):
	mkdir -p .tools
	curl -fsSL -o "$@.part" "$(TLA_URL)"
	echo "$(TLA_SHA256)  $@.part" | sha256sum --check --quiet -
	mv "$@.part" "$@"

tla: $(TLA_JAR)
	spec/tla/run_tlc.sh
	$(PY) spec/tla/summarize.py

paper: $(WD_GEN) | $(PY)
	cd paper && $(LATEXMK) main.tex
	$(PY) paper/scripts/page_count.py paper/build/main

paper-anon: $(WD_GEN) | $(PY)
	cd paper && $(LATEXMK) -jobname=main-anon main-anon.tex
	$(PY) paper/scripts/page_count.py paper/build/main-anon --anonymous

export: paper-anon
	artifact/export_review.sh

review-diff:
	artifact/review_diff.sh
