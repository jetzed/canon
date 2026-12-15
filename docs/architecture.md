# Architecture

`jetzed/canon` packages reusable [Agent Skills](https://agentskills.io/) for
multiple AI coding assistants from **one canonical source tree** without duplicating
skill payloads.

## Repository Layout

```text
canon/
├── skills/                     # Canonical Agent Skills (single source of truth)
│   ├── warden/                 # Audit and standardization skill + references/
│   └── clumsy/                 # Retained canary skill
├── assets/
│   └── logo.svg                # 1:1 square SVG icon shared across manifests
├── .antigravity-plugin/        # Antigravity native manifest (precedence over root plugin.json)
├── .claude-plugin/             # Claude Code plugin & marketplace manifests
├── .cursor-plugin/             # Cursor plugin & marketplace manifests
├── .codex-plugin/              # OpenAI Codex compatibility manifest
├── .agents/plugins/            # Native Codex marketplace catalog for the root plugin
├── .github/
│   ├── plugin/marketplace.json # GitHub Copilot / VS Code marketplace catalog
│   ├── workflows/              # CI, Release, and Freshness workflows
│   ├── ISSUE_TEMPLATE/         # Modern YAML issue forms
│   ├── CODEOWNERS              # @jetzed/maintainers code ownership
│   └── dependabot.yml          # Weekly dependency updates
├── plugin.json                 # Agent Plugins 1.0 root manifest (VS Code / Copilot / Codex)
├── gemini-extension.json       # Gemini CLI extension manifest
├── schemas/vendor/             # Vendored official JSON schemas for offline validation
├── scripts/                    # Single task entry point and validation modules
├── tests/                      # Unit, negative-fixture, and packaging tests
├── docs/
│   ├── architecture.md         # System layout and enforcement boundaries
│   ├── runbooks.md             # Operational procedures
│   └── decisions/              # Immutable MADR 4.0 records (0000+), README.md, adr-template.md
├── AGENTS.md                   # Standalone cross-tool agent instructions
├── CHANGELOG.md                # Keep a Changelog history
├── CONTRIBUTING.md             # Contributor onboarding and rules
├── SECURITY.md                 # Vulnerability reporting policy
├── LICENSE                     # Apache-2.0 text
└── NOTICE                      # Jetzed attribution notice
```

## Multi-Platform Manifest Matrix

| Manifest | Target Ecosystem | Governing Schema / Spec |
| --- | --- | --- |
| `plugin.json` | Agent Plugins 1.0 (VS Code / Copilot / Codex) | `schemas/vendor/agent-plugins-1.0.0.schema.json` |
| `.antigravity-plugin/plugin.json` | Google Antigravity | `schemas/vendor/antigravity-plugin.schema.json` |
| `.claude-plugin/plugin.json` | Claude Code | `schemas/vendor/claude-code-plugin-manifest.json` |
| `.claude-plugin/marketplace.json` | Claude Code Marketplace | `schemas/vendor/claude-code-marketplace.json` |
| `.cursor-plugin/plugin.json` | Cursor | `schemas/vendor/cursor-plugin.schema.json` |
| `.cursor-plugin/marketplace.json` | Cursor Marketplace | `schemas/vendor/cursor-marketplace.schema.json` |
| `.codex-plugin/plugin.json` | OpenAI Codex | `schemas/vendor/codex-plugin-manifest.json` |
| `.agents/plugins/marketplace.json` | Codex Marketplace | `CODEX_MARKETPLACE_SCHEMA` in `scripts/canon_validators.py` |
| `.github/plugin/marketplace.json` | GitHub Copilot Marketplace | `COPILOT_MARKETPLACE_SCHEMA` in `scripts/canon_validators.py` |
| `gemini-extension.json` | Gemini CLI | `GEMINI_EXTENSION_SCHEMA` in `scripts/canon_validators.py` |

The [Codex marketplace](decisions/0007-codex-root-marketplace.md) lists `canon` at `./`.
Codex reads the version and skills from the root package and uses `.codex-plugin/plugin.json`
for presentation metadata because the root manifest has no `extensions.com.openai` entry.

## Architectural Boundaries and Enforcers

| Rule | Enforcer | Scope |
| --- | --- | --- |
| Canonical skill placement (`skills/<name>/SKILL.md` only) | `validate_skills` (`make check`) | Automated |
| Valid Agent Skills frontmatter and internal links | `skills-ref` + `_validate_skill_links` (`make check`) | Automated |
| Offline JSON Schema compliance & version parity | `validate_manifests` (`make check`) | Automated |
| Upstream schema and Codex manifest changes | `make schema-freshness` (weekly, read-only) | Automated |
| SVG XML safety, 1:1 viewBox, no active scripts | `validate_svg_assets` (`make check`) | Automated |
| UTF-8 without BOM, LF endings, no secrets/symlinks | `check_hygiene` + `gitleaks` (`make check`, Lefthook, CI) | Automated |
| Approved root layout, sequential ADRs, `AGENTS.md` bounds | `validate_boundaries` (`make check`) | Automated |
| Python formatting, lint, strict typing, >=85% branch coverage | `ruff`, `mypy`, `pytest` (`make check`) | Automated |
| Conventional Commits 1.0.0 messages | `check-commit-msg` (Lefthook `commit-msg` + CI) | Automated |
| GitHub Actions security & schema validity | `zizmor`, `check-jsonschema`, `actionlint` (`make check` / CI) | Automated |
| Dependency vulnerabilities & permissive licenses | `pip-licenses` (`make check`), `pip-audit` + `dependency-review` (CI) | Automated |
| Semantic clarity & prose quality of skill instructions | Human & agent code review | Guidance |
