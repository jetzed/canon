---
status: accepted
date: 2026-12-13
decision-makers: Jetzed Maintainers
---

# 0006. Non-Applicable Runtime, Container, and Infrastructure Surfaces

## Context and Problem Statement

Repository standardization must cover every applicable engineering surface without introducing
dead configuration or unrequested boilerplate for surfaces that do not exist.

## Decision Drivers

- Avoid phantom checks (Dockerfile linters, Terraform scanners, database migration checks) on a
  static skill and manifest bundle.
- Record explicit non-applicability reasons so future contributors and agents do not re-propose them.

## Considered Options

- Record non-applicable areas explicitly in an immutable decision record and `AGENTS.md` vs silently omitting them.

## Decision Outcome

The following areas are formally marked **Not Applicable** for `jetzed/canon` until the repository
introduces runtime services or deployable infrastructure:

- **Runtime application configuration and `.env` examples:** `canon` ships static Markdown skills,
  SVG branding, JSON manifests, and local CI/dev Python scripts with no runtime configuration secrets.
- **Containers and local container dependency stacks:** No `Dockerfile`, container runtime, or
  database dependency exists.
- **Infrastructure as Code and deployment pipelines:** No cloud resources, Terraform/Pulumi state,
  or staging/production servers exist; artifact distribution occurs solely via GitHub Releases and
  agent plugin marketplaces.

### Consequences

- Good, because CI stays fast, honest, and free of dead checks.
- Good, because any future PR adding an MCP server, container, or service must explicitly revisit
  and supersede this record before introducing deployment or runtime configuration.

### Confirmation

Confirmed by `validate_boundaries()` verifying root layout has no unmanaged infrastructure or runtime artifacts.

## More Information

- [Agent Skills Specification](https://agentskills.io/specification)
- [Antigravity Plugins Documentation](https://antigravity.google/docs/plugins)
- [Architecture Documentation](../architecture.md)
- Verification date: 2026-12-13
