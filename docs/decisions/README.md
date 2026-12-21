# Architecture Decision Records

`jetzed/canon` documents architectural, tooling, licensing, and governance decisions using
[MADR 4.0.0](https://adr.github.io/madr/) (Markdown Architectural Decision Records).

## Creating a New Decision Record

1. Copy [adr-template.md](adr-template.md) to `NNNN-<kebab-case-title>.md` using the next
   sequential 4-digit prefix.
2. Fill in the YAML frontmatter (`status`, `date` in `YYYY-MM-DD`, `decision-makers`) and include
   live official `https://` source links plus `Verification date: YYYY-MM-DD` under **More
   Information**.
3. Never edit an accepted ADR in place; create a new sequential ADR that supersedes it.
4. Run `make check` to verify sequential numbering, frontmatter, links, and formatting.

## Decision Index

- [0000: Use Markdown Architectural Decision Records](0000-use-markdown-architectural-decision-records.md)
- [0001: Project Identity, Git Object Format, Ownership, and License](0001-project-identity-and-license.md)
- [0002: Single-Plugin Root Layout and Multi-Platform Manifests](0002-multi-platform-plugin-architecture.md)
- [0003: Validation Toolchain and Single Task Entry Point](0003-toolchain-and-single-task-entrypoint.md)
- [0004: CI Hardening, Supply Chain Controls, and Tag-Triggered Release Model](0004-ci-supply-chain-and-release-model.md)
- [0005: Cross-Tool Agent Instructions and Monthly Standards Review](0005-agent-instructions-and-standards-freshness.md)
- [0006: Non-Applicable Runtime, Container, and Infrastructure Surfaces](0006-non-applicable-infrastructure-surfaces.md)
- [0007: Native Codex Marketplace for the Root Plugin](0007-codex-root-marketplace.md)
- [0008: Detect upstream schema changes independently of link checks](0008-schema-freshness.md)
- [0009: Enable OpenSSF Scorecard on the Public Repository](0009-openssf-scorecard.md)
