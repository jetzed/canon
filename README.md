# Canon

![Canon logo](assets/logo.svg)

Canonical Agent Skills and cross-platform AI plugin bundle maintained by
[Jetzed](https://jetzed.com).

## Included Skills

| Skill | Path | Purpose |
| --- | --- | --- |
| `warden` | `skills/warden/SKILL.md` | Audits and standardizes repositories to current engineering standards using live official sources. |
| `clumsy` | `skills/clumsy/SKILL.md` | Canary skill retained intentionally in the bundle as a mis-activation check. |

## Installation

`canon` keeps a single canonical `skills/` directory at the repository root and
ships platform manifests for major AI coding agents and marketplaces.

### Universal Agent Skills CLI (`skills.sh`)

```bash
npx skills add jetzed/canon
```

### Google Antigravity

```bash
agy plugin install https://github.com/jetzed/canon
```

### Claude Code

```text
/plugin marketplace add jetzed/canon
/plugin install canon@jetzed-canon
```

### Gemini CLI

```bash
gemini extensions install https://github.com/jetzed/canon
```

### OpenAI Codex

From the root of a clean Canon checkout, register the local marketplace, install
the plugin, and confirm that Codex lists it as installed:

```bash
codex plugin marketplace add .
codex plugin add canon@jetzed-canon
codex plugin list --marketplace jetzed-canon
```

The [Codex catalog](.agents/plugins/marketplace.json) points to the repository
root. For just the skills, use the universal CLI above instead.

### Cursor and VS Code / GitHub Copilot

- **Cursor:** Discoverable via `.cursor-plugin/plugin.json` and `.cursor-plugin/marketplace.json`.
- **VS Code / GitHub Copilot:** Discoverable via root `plugin.json` (Agent Plugins 1.0)
  and `.github/plugin/marketplace.json`.

## Local Verification and Development

```bash
python -m venv .venv
make setup
make check
```

To build and audit deterministic release archives under `dist/`:

```bash
make package
```

Run `make schema-freshness` to compare the vendored schemas and Codex manifest definition
with their live sources. This read-only check runs weekly, not during `make check`.
See the [upstream review runbook](docs/runbooks.md#4-handling-upstream-schema-or-ci-drift).

## License

Licensed under the [Apache License, Version 2.0](LICENSE). Copyright 2026 Jetzed.
