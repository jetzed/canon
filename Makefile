ifeq ($(OS),Windows_NT)
  VENV_PYTHON := .venv/Scripts/python.exe
else
  VENV_PYTHON := .venv/bin/python
endif

ifneq ($(wildcard $(VENV_PYTHON)),)
  PYTHON := $(VENV_PYTHON)
else
  PYTHON := python
endif

.PHONY: help setup hooks check check-ci schema-freshness lint typecheck test security package

help: ## Show available repository targets
	@$(PYTHON) scripts/canon_tasks.py help

setup: ## Create .venv, install pinned dev dependencies, and install git hooks
	@$(PYTHON) -m pip install --upgrade pip
	@$(PYTHON) -m pip install --no-deps -r requirements-dev.txt
	@$(PYTHON) scripts/canon_tasks.py install-hooks

hooks: ## Install local git hooks via lefthook
	@$(PYTHON) scripts/canon_tasks.py install-hooks

check: ## Run the full local and CI verification gate
	@$(PYTHON) scripts/canon_tasks.py check

check-ci: ## Run full verification gate plus CI-only workflow and supply-chain checks
	@$(PYTHON) scripts/canon_tasks.py check-ci

schema-freshness: ## Compare vendored schemas and the Codex manifest online
	@$(PYTHON) scripts/canon_tasks.py schema-freshness

lint: ## Run formatting, lint, schema, skill, asset, and boundary checks
	@$(PYTHON) scripts/canon_tasks.py lint

typecheck: ## Run strict static type checking
	@$(PYTHON) scripts/canon_tasks.py typecheck

test: ## Run unit and integration test suite with coverage gate
	@$(PYTHON) scripts/canon_tasks.py test

security: ## Run secret scan, remote credential audit, and dependency license checks
	@$(PYTHON) scripts/canon_tasks.py security

package: ## Build and audit release archives under dist/
	@$(PYTHON) scripts/canon_tasks.py package
