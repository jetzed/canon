# AGENTS.md

Canonical contributor and agent instructions for `jetzed/canon` ([Jetzed](https://jetzed.com)).
This file stands alone; verify rules mechanically rather than guessing.

## 1. Stack & Single Command Entry Point

- **Domain:** Cross-platform Agent Skills and AI plugin bundle (`Apache-2.0`, SHA-256 Git repo).

- **Tooling:** Python `>= 3.12` (`.python-version`: `3.14`), pinned in `requirements-dev.txt`.

- **Single verification gate (local & CI):**

  ```bash
  make check        # or: python scripts/canon_tasks.py check
  ```

- **Other targets:** `make setup` (install pinned deps + hooks), `make package` (build & audit `dist/`),
  `python scripts/canon_tasks.py bump-version <X.Y.Z>`.

## 2. Layout, Boundaries & Naming

- `skills/<kebab-case>/SKILL.md`: Canonical skills (single source of truth; no duplicate copies).
- `assets/logo.svg`: Shared 1:1 square SVG icon (no `<script>`, event attrs, or external URLs).
- Platform manifests at root: `plugin.json` (Agent Plugins 1.0), `.antigravity-plugin/plugin.json`
  (takes precedence over root `plugin.json` in Antigravity), `.claude-plugin/`, `.cursor-plugin/`,
  `.codex-plugin/plugin.json`, `.agents/plugins/marketplace.json`, `.github/plugin/marketplace.json`,
  `gemini-extension.json`.
- The Codex catalog `jetzed-canon` points to `./` and reads the version from the plugin manifest.
  Keep `.agents/` limited to this catalog; never copy skills there (ADR-0007).
- `schemas/vendor/`: Vendored official JSON schemas for offline validation.
- `scripts/` & `tests/`: Tooling & tests (`ruff`, `mypy --strict`, `pytest --cov` >= 85%).
- `docs/decisions/`: Sequential immutable MADR 4.0 decision records (`0000-...md`, `0001-...md`, ...)
  plus `README.md` and `adr-template.md`.

## 3. Invariants (Never Violate)

- **Never** commit secrets, tokens, `.env`, `.pem`, `.key`, or credentials in git remote URLs.
- **Never** use bypass flags (`--no-verify`), delete or skip failing tests, loosen lint/type/schema
  rules, or grow a suppression baseline.
- **Never** edit an accepted ADR in `docs/decisions/`; create a new sequential ADR that supersedes it.
- **Never** duplicate `SKILL.md` files or let versions/metadata drift across platform manifests.
- **Never** write CRLF or UTF-8 BOM files; `.gitattributes` and `make check` enforce LF + UTF-8 no-BOM.

## 4. How to Make a Change Correctly

1. Read `docs/architecture.md` and relevant records in `docs/decisions/`.
2. Work on a dedicated branch off `main` using SSH-signed Conventional Commits (`feat:`, `fix:`, etc.).
3. Verify any new tool, schema, version, or GitHub Action SHA against live official upstream docs
   before adopting; pin actions by full commit SHA and Python tools in `pyproject.toml` + `requirements-dev.txt`.
4. Record architectural, tooling, or policy decisions in a new sequential MADR 4.0 ADR with source
   links and verification date.
5. Keep `README.md`, `CHANGELOG.md` (`[Unreleased]`), and all manifests synchronized.
6. Run `make check` (and `make package` if changing distributable files) and verify green before finishing.

## 5. Mechanical Enforcement vs. Guidance

- **Enforced mechanically (`make check`, Lefthook, CI):** UTF-8/LF hygiene, `skills-ref` + link resolution,
  vendored JSON Schema + version/brand parity, SVG XML/XSS safety, root layout + ADR sequencing + `AGENTS.md`
  metadata, `ruff`, `mypy --strict`, `pytest` >= 85% branch coverage, `rumdl`, `PyYAML` unique keys,
  `check-jsonschema`, `zizmor`, `actionlint` (CI), `gitleaks`, `pip-licenses`, `pip-audit` (CI/freshness),
  Conventional Commits (`commit-msg` + PR CI), and `@jetzed/maintainers` `CODEOWNERS`.
- **Guidance only (human/agent review):** Prose clarity of skill instructions and ADR rationale quality.

## 6. Recorded Exclusions & Non-Applicable Surfaces

- **Retained skill:** `skills/clumsy/SKILL.md` is intentionally kept in `skills/` per maintainer decision.
- **Not applicable:** Containers, IaC, databases/migrations, remote deployment, and runtime `.env`
  configs (see ADR-0006). Do not add dead checks for these surfaces unless introduced deliberately.

## 7. Standards Review Cadence

Standards last reviewed: 2026-12-13
Review interval: 1 month

At the start of a working session, compare today's date with `Standards last reviewed` + `Review interval`
(offline, zero cost). If overdue, notify the user once briefly, continue their primary task, and run the
review only if they approve. If they postpone, update a postponement note/date and do not prompt again
until another interval passes. When running a review: re-verify each ADR in `docs/decisions/` against
current official sources, report only material changes (deprecations, successors, security, or major shifts),
apply approved updates via superseding ADRs, and update `Standards last reviewed`.

## 8. Deeper Documentation

- [README.md](README.md) · [CONTRIBUTING.md](CONTRIBUTING.md) · [SECURITY.md](SECURITY.md)
- [Architecture](docs/architecture.md) · [Runbooks](docs/runbooks.md) · [Decisions](docs/decisions/README.md)
