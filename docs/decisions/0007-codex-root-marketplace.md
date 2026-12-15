---
status: accepted
date: 2026-12-15
decision-makers: Jetzed Maintainers
---

# 0007. Native Codex Marketplace for the Root Plugin

## Context and Problem Statement

[ADR-0002](0002-multi-platform-plugin-architecture.md) deferred a native Codex catalog
because Codex rejected local sources pointing to the marketplace root. OpenAI fixed
that restriction in PR #28771 and shipped it in Codex CLI 0.142.0. This decision
supersedes only the Codex marketplace deferral in ADR-0002.

## Decision Drivers

- Let Codex discover and install Canon without relying on another host's marketplace format.
- Keep the root plugin, its assets, and its canonical skills in one place.

## Considered Options

- Keep relying on compatibility discovery and skills-only installation.
- Add a native Codex catalog that points to the existing root plugin.
- Move the plugin into a subdirectory and change other platforms' installation paths.

## Decision Outcome

Use `.agents/plugins/marketplace.json` to expose `canon@jetzed-canon` with a local
`source.path` of `./`. Codex resolves this path relative to the marketplace root, not
the catalog directory. The catalog describes discovery and installation policy;
the plugin manifest supplies the version. No skill files move or need copying.

### Consequences

- Codex can use its native catalog alongside the existing Claude Code and Cursor catalogs.
- Older clients without root-source support can still install the skills via `npx skills add jetzed/canon`.
- The catalog adds one distribution file to validate and include in release archives.

### Confirmation

`make check` validates the catalog against Canon's strict local marketplace schema.
`make package` checks that the catalog ships in the archives. For an installation
smoke test, run the [Codex CLI instructions](../../README.md#openai-codex) from a
clean checkout and verify that `canon@jetzed-canon` is installed and enabled.

## More Information

- [OpenAI: Marketplace metadata](https://developers.openai.com/plugins/build/plugins#marketplace-metadata)
- [OpenAI: Portable manifests and the Codex fallback](https://developers.openai.com/plugins/build/plugins#plugin-structure)
- [Codex PR #28771: Support root local marketplace plugins](https://github.com/openai/codex/pull/28771)
- [Codex CLI 0.142.0 release](https://github.com/openai/codex/releases/tag/rust-v0.142.0)
- Verification date: 2026-12-15
