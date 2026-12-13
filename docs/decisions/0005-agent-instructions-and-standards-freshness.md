---
status: accepted
date: 2026-12-13
decision-makers: Jetzed Maintainers
---

# 0005. Cross-Tool Agent Instructions and Monthly Standards Review

## Context and Problem Statement

Future coding agents working on `jetzed/canon` need concise, standalone repository rules,
boundaries, and a lightweight drift-detection cadence without relying on external skills
or duplicating `README.md`.

## Decision Drivers

- Broad compatibility across Antigravity, Claude Code, Cursor, Codex, Copilot, and Gemini CLI.
- Minimal context footprint (`<= 175` lines) with depth stored in `docs/`.
- One unified standards-review mechanism without noisy issue-tracker reminders.

## Considered Options

- **Root agent file:** Single `AGENTS.md` at repository root vs separate `CLAUDE.md` / `GEMINI.md` / `.cursorrules` files.
- **Review cadence:** 1 month vs 3 months vs 2 weeks.

## Decision Outcome

1. **Root `AGENTS.md`:** Adopt the `AGENTS.md` open convention stewarded by the Agentic AI
   Foundation as the sole root agent instructions file. Tool-specific root wrappers (`CLAUDE.md`,
   `GEMINI.md`) are omitted because no prior tool-specific files existed and extra root files trigger
   multi-tool noise in Antigravity plugin validation.
2. **Standards Review Cadence:** Set `Review interval: 1 month` (`Standards last reviewed: 2026-12-13`),
   checked offline at session start by comparing today's date with last review plus interval.

### Consequences

- Good, because contributor instructions remain standalone, concise, and single-sourced.
- Good, because Antigravity natively treats root `AGENTS.md` as contributor documentation rather than
  injecting it as an active end-user plugin rule.
- Bad, because agents that ignore `AGENTS.md` must still be directed to read it.

### Confirmation

Enforced by `validate_boundaries()` in `make check` (`AGENTS.md` existence, line budget,
review metadata, and standalone check).

## More Information

- [AGENTS.md Open Specification](https://agents.md/)
- [Antigravity Multi-Tool Repository Warnings](https://antigravity.google/docs/build-plugins#warnings-in-multi-tool-repositories)
- Verification date: 2026-12-13
