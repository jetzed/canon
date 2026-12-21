# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- OpenSSF Scorecard workflow (`.github/workflows/scorecard.yml`) for continuous
  host-side supply-chain posture monitoring on the public repository (ADR-0009).

## [0.1.0] - 2026-12-21

### Added

- Pitfall in `skills/warden/references/pitfalls.md` covering continuous host-side
  supply-chain posture monitoring for public repositories.
- Native Codex marketplace for `canon@jetzed-canon`, with root-source validation and archive checks.
- Weekly upstream content checks for all vendored schemas and the Codex manifest definition,
  also available via `make schema-freshness`.
- Apache-2.0 `LICENSE` and `NOTICE` attributing Jetzed (`https://jetzed.com`).
- Cross-platform plugin and marketplace manifests (`plugin.json`, `.antigravity-plugin/plugin.json`,
  `.claude-plugin/`, `.cursor-plugin/`, `.codex-plugin/plugin.json`, `.github/plugin/marketplace.json`,
  and `gemini-extension.json`) targeting the shared root `skills/` directory.
- Offline validation suite (`scripts/canon_tasks.py` and `scripts/canon_validators.py`) covering
  Agent Skills specification (`skills-ref`), vendored upstream JSON schemas, SVG safety, YAML
  uniqueness, file hygiene, architecture boundaries, and release archive auditing.
- Git hygiene configuration (`.gitignore`, `.gitattributes`, `.editorconfig`), Lefthook Git hooks,
  and GitHub governance templates (`.github/CODEOWNERS`, issue forms, PR template).
- SHA-pinned GitHub Actions workflows for cross-OS CI verification, tag-triggered signed releases
  with build provenance attestation, Dependabot updates, and weekly freshness audits.
- Repository documentation (`README.md`, `CONTRIBUTING.md`, `SECURITY.md`, `AGENTS.md`,
  `docs/architecture.md`, `docs/runbooks.md`, and MADR 4.0 decision records under `docs/decisions/`).

### Fixed

- Check OpenAI's current plugin guide in place of the retired sample cited by SchemaStore,
  without modifying the vendored Codex schema or accepting HTTP 404 responses.
- Restore byte-for-byte parity with both Cursor schemas by dropping an extra trailing blank line.
