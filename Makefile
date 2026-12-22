# The commands for the prototype. `make` lists them.
# Paths are relative, so the repository may live in a folder with spaces in its name.

SHELL := bash
.SHELLFLAGS := -eu -o pipefail -c
.DEFAULT_GOAL := help
.PHONY: help up down test test-docker

SERVICES := core/sync-api edge/ops-api edge/syncd
PACKAGES := fastapi 'uvicorn[standard]' asyncpg sqlalchemy pydantic-settings \
            python-multipart httpx pytest pytest-asyncio ruff
CORE_DB := postgresql+asyncpg://postgres:postgres@127.0.0.1:5432/rescue_ois

help:
	@echo "make up           start the prototype: the centre, one ambulance, one hospital (Docker)"
	@echo "make down         stop it and delete its test data"
	@echo "make test         lint and unit tests (no Docker)"
	@echo "make test-docker  every test, including whole handovers (Docker; a few minutes)"

up:
	BUILD=1 HOSPITAL=1 ./scripts/dev-up.sh

down:
	./scripts/dev-down.sh

.venv/ready:
	if command -v uv >/dev/null; then \
	  uv venv -q --allow-existing --python 3.12 .venv; \
	  uv pip install -q --python .venv/bin/python $(PACKAGES); \
	else \
	  python3 -m venv .venv; \
	  .venv/bin/pip install -q $(PACKAGES); \
	fi
	touch $@

test: .venv/ready
	for s in $(SERVICES); do \
	  echo "== $$s"; \
	  (cd $$s; ../../.venv/bin/ruff check .; ../../.venv/bin/python -m pytest -q); \
	done

# The first tests start the prototype. The core's tests need its database.
test-docker: .venv/ready
	(cd edge/syncd; RESCUE_OIS_INTEGRATION_TESTS=1 ../../.venv/bin/python -m pytest -q)
	(cd core/sync-api; RESCUE_OIS_INTEGRATION_TESTS=1 DATABASE_URL=$(CORE_DB) ../../.venv/bin/python -m pytest -q)
	(cd edge/ops-api; ../../.venv/bin/python -m pytest -q)
	@echo "The prototype is still running. 'make down' stops it."
