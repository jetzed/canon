---
status: accepted
date: 2026-12-13
decision-makers: Jetzed Maintainers
---

# 0003. Python Validation Toolchain, Single Entry Point, and Local Hooks

## Context and Problem Statement

Although `canon` ships static Markdown skills, SVG branding, and JSON manifests rather
than a runtime application, every file type requires automated validation that executes
identically on Windows developer workstations and Linux/Windows CI runners without
licensing conflicts or network-dependent schema fetches.

## Decision Drivers

- Single cross-platform entry point (`make check` / `python scripts/canon_tasks.py check`).
- Zero copyleft (GPL) dependencies anywhere in the Python toolchain.
- Deterministic offline validation via vendored upstream JSON schemas and a frozen lockfile.
- Fast local pre-commit and Conventional Commits `commit-msg` hooks.

## Considered Options

- **Task runner:** Python CLI (`scripts/canon_tasks.py`) with thin `Makefile` wrapper vs shell
  scripts or Node/pnpm dual stack.
- **YAML linting:** Custom strict `PyYAML` unique-key validator + `check-jsonschema` vs `yamllint` (`GPL-3.0-or-later`).
- **Markdown linting:** `rumdl` (PyPI native wheels) vs `markdownlint-cli2` (requiring separate Node/pnpm toolchain).
- **Git hooks:** `lefthook` (PyPI native wheels, local commands) vs `pre-commit` (external repo clones).

## Decision Outcome

Chosen a single-ecosystem Python `>= 3.12` toolchain pinned in `pyproject.toml` and frozen in
`requirements-dev.txt`, driven by `python scripts/canon_tasks.py` (wrapped by `Makefile`), with
`lefthook` managing `pre-commit` and `commit-msg` hooks.

Notable choices:

- **GPL removal:** `yamllint` (`GPL-3.0-or-later`) was removed in favor of `_UniqueKeySafeLoader`
  in `scripts/canon_validators.py` plus `check-jsonschema` builtin schemas (`vendor.github-workflows`,
  `custom.github-workflows-require-timeout`, `vendor.dependabot`, `vendor.github-issue-config`,
  `vendor.github-issue-forms`), leaving 100% permissive dev dependencies (`MIT`, `Apache-2.0`,
  `BSD`, `MPL-2.0`, `PSF`).
- **Vendored schemas:** Upstream plugin/marketplace JSON schemas live in `schemas/vendor/` for
  reproducible offline checks.
- **Official skill validator:** Pinned `skills-ref` from `agentskills/agentskills` at commit
  `83021e2be457a9b6679148719c1f6074f0ad975e`.

### Consequences

- Good, because `make check` runs the exact same checks locally on Windows and in CI on Ubuntu/Windows.
- Good, because `lefthook` runs fast local gates without cloning external hook repos onto SHA-256 git.
- Bad, because adding a Node.js skill helper later would require introducing a second package lockfile.

### Confirmation

Confirmed by running `make check` (`ruff`, `mypy --strict`, `pytest --cov` >= 85%, `rumdl`,
`check-jsonschema`, `zizmor`, `gitleaks`, `pip-licenses`, and `lefthook validate`).

## More Information

- [Agent Skills Reference Validator (`skills-ref`)](https://github.com/agentskills/agentskills/tree/main/skills-ref)
- [Ruff Documentation](https://docs.astral.sh/ruff/)
- [Lefthook Documentation](https://lefthook.dev/)
- [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/)
- Verification date: 2026-12-13
