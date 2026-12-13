---
status: accepted
date: 2026-12-13
decision-makers: Jetzed Maintainers
---

# 0000. Use Markdown Architectural Decision Records

## Context and Problem Statement

Architectural, tooling, licensing, and governance decisions in `jetzed/canon` affect long-term
maintainability across multiple AI coding ecosystems. We needed a durable, version-controlled
format inside the repository so future contributors and agents can inspect decision rationale
offline without guessing or accidentally reversing settled constraints.

## Decision Drivers

- Plain-text Markdown readable in Git diffs and pull requests without proprietary tools.
- Machine-verifiable metadata (status, ISO date, source links, verification date) in `make check`.
- Active upstream standard with structured yet lightweight sections.

## Considered Options

- **Option 1 (Chosen):** [MADR](https://adr.github.io/madr/) `4.0.0` (Markdown Architectural Decision Records).
- **Option 2:** Informal Nygard-style notes without standardized YAML frontmatter or drivers/options sections.
- **Option 3:** Ad-hoc rationale scattered across pull request descriptions and external docs.

## Decision Outcome

Chosen Option 1 (`MADR 4.0.0`), stored under `docs/decisions/` with sequential 4-digit prefixes
(`0000-`, `0001-`, ...) and shared template [adr-template.md](adr-template.md), because:

- Implicit assumptions become explicit, reviewable alongside code, and transferable across maintainers.
- Standardized YAML frontmatter (`status`, `date`, `decision-makers`) and core MADR sections support
  both human reading and automated CI checks.
- Accepted records remain immutable; later policy or architecture shifts supersede prior records
  with a new sequential ADR instead of rewriting accepted rationale.
- `canon` pairs MADR `4.0.0` with two local evidence fields under **More Information**: live official
  `https://` source citations and `Verification date: YYYY-MM-DD`.

### Consequences

- Good, because decision history lives permanently in-repo and stays readable offline.
- Good, because `validate_boundaries()` in `make check` automatically enforces directory structure,
  contiguous numbering from `0000-`, valid metadata, and source citations.
- Bad, because architectural or policy changes require drafting an ADR alongside code updates.

### Confirmation

Enforced by `validate_boundaries()` in `scripts/canon_validators.py` (`make check`), verifying the
presence of `docs/decisions/README.md`, `docs/decisions/adr-template.md`, contiguous `0000-`,
`0001-`, ... records, valid frontmatter, ISO dates, HTTPS citations, and `Verification date:`.

## More Information

- [MADR 4.0.0 Specification](https://adr.github.io/madr/)
- [MADR 4.0.0 Release](https://github.com/adr/madr/releases/tag/4.0.0)
- [Decisions Index](README.md)
- [ADR Template](adr-template.md)
- Verification date: 2026-12-13
