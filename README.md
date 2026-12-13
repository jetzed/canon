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

### Cursor, VS Code / GitHub Copilot, and OpenAI Codex

- **Cursor:** Discoverable via `.cursor-plugin/plugin.json` and `.cursor-plugin/marketplace.json`.
- **VS Code / GitHub Copilot:** Discoverable via root `plugin.json` (Agent Plugins 1.0)
  and `.github/plugin/marketplace.json`.
- **OpenAI Codex:** `.codex-plugin/plugin.json` is provided at the plugin root, and
  skills install via `npx skills add jetzed/canon`. Repository-root
  `.agents/plugins/marketplace.json` is intentionally deferred until upstream issue
  `openai/codex#17066` permits `"./"` local marketplace sources.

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

## License

Licensed under the [Apache License, Version 2.0](LICENSE). Copyright 2026 Jetzed.
