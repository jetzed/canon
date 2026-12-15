# Vendored Upstream Schemas

These JSON Schema files are vendored verbatim from their authoritative upstream
sources so offline validation (`canon_tasks.py` and CI) runs deterministically
without runtime network fetches.

| File | Source URL | Retrieved |
| --- | --- | --- |
| `agent-plugins-1.0.0.schema.json` | `https://agent-plugins.org/schemas/1.0.0/plugin.schema.json` | 2026-12-13 |
| `antigravity-plugin.schema.json` | `https://antigravity.google/schemas/v1/plugin.json` | 2026-12-13 |
| `claude-code-plugin-manifest.json` | `https://raw.githubusercontent.com/SchemaStore/schemastore/master/src/schemas/json/claude-code-plugin-manifest.json` | 2026-12-13 |
| `claude-code-marketplace.json` | `https://raw.githubusercontent.com/SchemaStore/schemastore/master/src/schemas/json/claude-code-marketplace.json` | 2026-12-13 |
| `codex-plugin-manifest.json` | `https://raw.githubusercontent.com/SchemaStore/schemastore/master/src/schemas/json/codex-plugin-manifest.json` | 2026-12-13 |
| `cursor-plugin.schema.json` | `https://raw.githubusercontent.com/cursor/plugins/main/schemas/plugin.schema.json` | 2026-12-15 |
| `cursor-marketplace.schema.json` | `https://raw.githubusercontent.com/cursor/plugins/main/schemas/marketplace.schema.json` | 2026-12-15 |

This table is the source registry for `make schema-freshness`. Keep one row per JSON file.
The online check compares the full response bytes, including provenance comments, and also
monitors the Codex manifest definition independently of SchemaStore.

SchemaStore's Codex schema still cites a [removed sample](https://github.com/openai/codex/pull/48604).
The link checker uses the [current plugin guide](https://developers.openai.com/plugins/build/plugins)
for that citation only. Remove the mapping when refreshing a corrected upstream copy
([ADR-0008](../../docs/decisions/0008-schema-freshness.md)).
