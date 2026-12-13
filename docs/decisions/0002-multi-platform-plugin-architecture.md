---
status: accepted
date: 2026-12-13
decision-makers: Jetzed Maintainers
---

# 0002. Single-Plugin Root Layout and Multi-Platform Manifests

## Context and Problem Statement

`canon` must be installable across major AI coding agents (`agentskills.io` / `skills.sh`,
Google Antigravity, Claude Code, Cursor, VS Code / GitHub Copilot, OpenAI Codex, and
Gemini CLI) and submittable to their marketplaces without duplicating `skills/` payloads.

## Decision Drivers

- Single source of truth for `skills/` and `assets/logo.svg` with zero copied skill files.
- Strict schema compliance (`additionalProperties: false` across several ecosystems).
- Direct root installation via `npx skills add jetzed/canon`, `agy plugin install`, and `gemini extensions install`.

## Considered Options

- **Option 1 (Chosen):** Single-plugin root layout (`skills/` at repository root) with dedicated
  platform manifests (`plugin.json`, `.antigravity-plugin/plugin.json`, `.claude-plugin/`,
  `.cursor-plugin/`, `.codex-plugin/plugin.json`, `.github/plugin/marketplace.json`, `gemini-extension.json`).
- **Option 2:** Multi-plugin marketplace layout (`plugins/canon/...`), moving skills out of repository root.

## Decision Outcome

Chosen Option 1 (`Single-plugin root layout`), because root `skills/` and root manifests support
direct installation by `npx skills`, Antigravity, Claude Code, Cursor, Copilot, and Gemini CLI.

Key platform separation rules verified against official schemas:

- **Antigravity vs Agent Plugins 1.0 collision prevention:** Root `plugin.json` follows Agent Plugins
  `1.0.0` (`https://agent-plugins.org/schemas/1.0.0/plugin.schema.json`), while `.antigravity-plugin/plugin.json`
  carries Antigravity's native manifest (`https://antigravity.google/schemas/v1/plugin.json`), which takes
  precedence in Antigravity over root `plugin.json`.
- **Cursor strictness:** `.cursor-plugin/plugin.json` and `.cursor-plugin/marketplace.json` omit `$schema`
  and `author.url` because Cursor's official schemas enforce `additionalProperties: false`.
- **Gemini CLI minimalism:** `gemini-extension.json` declares only `name` and `version` matching
  Gemini CLI's `ExtensionConfig` TypeScript interface.
- **Deferred exclusion — Codex `.agents/plugins/marketplace.json`:** Intentionally omitted because
  upstream `openai/codex#17066` (`resolve_plugin_source_path()`) currently rejects local `"path": "./"`
  pointing to the marketplace root. Codex users install via `.codex-plugin/plugin.json` or `npx skills`.

### Consequences

- Good, because skills live once under `skills/<name>/SKILL.md` with zero drift or symlinks.
- Good, because every manifest validates strictly against its authoritative schema.
- Bad, because bumping `canon`'s version requires updating multiple manifest files (mitigated by
  `python scripts/canon_tasks.py bump-version` and automated cross-manifest checks).
- Bad, because Codex self-hosted root marketplace discovery awaits resolution of `openai/codex#17066`.

### Confirmation

Confirmed by `validate_manifests()` and `validate_skills()` in `make check` against vendored
upstream schemas under `schemas/vendor/`.

## More Information

- [Agent Skills Specification](https://agentskills.io/specification)
- [Antigravity Build Plugins Documentation](https://antigravity.google/docs/build-plugins)
- [Antigravity Plugin Schema v1](https://antigravity.google/schemas/v1/plugin.json)
- [Agent Plugins 1.0.0 Schema](https://agent-plugins.org/schemas/1.0.0/plugin.schema.json)
- [Cursor Plugins Repository Schemas](https://github.com/cursor/plugins)
- [OpenAI Codex Issue #17066](https://github.com/openai/codex/issues/17066)
- [Gemini CLI ExtensionConfig Source](https://github.com/google-gemini/gemini-cli/blob/main/packages/cli/src/config/extension.ts)
- Verification date: 2026-12-13
