---
status: accepted
date: 2026-12-15
decision-makers: Jetzed Maintainers
---

# 0008. Detect upstream schema changes independently of link checks

## Context and Problem Statement

SchemaStore's Codex schema cites a Python sample removed by OpenAI. This broke the
weekly link check even though the schema still matched SchemaStore. Conversely, a URL
can return HTTP 200 after a breaking change. Link checks alone cannot detect that case.

## Decision Drivers

- Keep the offline validation and read-only CI model in ADR-0003 and ADR-0004.
- Detect changes to source content, including upstream fixes to provenance metadata.

## Considered Options

- Edit the vendored comment or link only to the historical sample.
- Keep the exact upstream file, check the current guide and compare live source bytes.

## Decision Outcome

Choose the second option. Weekly Freshness compares SHA-256 digests for every entry
in the [vendor registry](../../schemas/vendor/README.md) and monitors OpenAI's live
Codex manifest definition separately, since SchemaStore can lag behind OpenAI.
Report differences and HTTP failures without replacing files or executing downloads.

Lychee remaps only the exact retired sample URL to the current OpenAI plugin guide.
The original comment remains covered by the schema digest. Do not exclude the vendor
tree or accept 404 responses. When SchemaStore corrects the reference, remove the
remap and update its guard test to reject the obsolete citation.

### Consequences

- Offline checks remain reproducible and source changes require human review.
- Formatting changes also trigger review. New versioned URLs and changes outside
  the watched files still require the periodic standards review.

### Confirmation

`make check` tests the registry, drift detection, retrieval failures and remap scope.
`make schema-freshness` exercises the live endpoints. Run the Freshness workflow
to verify both the comparison and external link check.

## More Information

- [SchemaStore Codex schema](https://github.com/SchemaStore/schemastore/blob/master/src/schemas/json/codex-plugin-manifest.json)
- [Removal of the bundled sample](https://github.com/openai/codex/pull/48604)
- [OpenAI plugin guide](https://developers.openai.com/plugins/build/plugins)
- [Codex manifest definition](https://github.com/openai/codex/blob/main/codex-rs/plugin/src/manifest.rs)
- [Lychee URL remapping](https://lychee.cli.rs/guides/config/)
- Verification date: 2026-12-15
