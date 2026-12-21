---
status: accepted
date: 2026-12-21
decision-makers: Jetzed Maintainers
---

# 0009. Enable OpenSSF Scorecard on the Public Repository

## Context and Problem Statement

`jetzed/canon` transitioned to a public repository for its `v0.1.0` release. While
`make check`, `zizmor`, `gitleaks`, and `pip-audit` validate repository contents,
they do not continuously monitor host-side supply-chain posture (such as branch
protection, signed releases, token permissions, and pinned dependencies) or publish
an industry-standard security score.

## Decision Drivers

- Keep least-privilege workflow permissions, explicit timeouts, concurrency control,
  and full commit SHA pinning established in ADR-0004.
- Complement code-level checks with continuous host-side supply-chain posture audits.
- Align with the public-repository posture monitoring pitfall recorded in `warden`.

## Considered Options

- Rely only on manual host-side checklists and `freshness.yml`.
- Add the official `ossf/scorecard-action` workflow publishing SARIF results to GitHub
  Code Scanning and OpenSSF's public Scorecard API.

## Decision Outcome

Chosen the second option via `.github/workflows/scorecard.yml`, running on `main`
pushes, `branch_protection_rule` events, weekly schedule (`31 4 * * 1`), and
`workflow_dispatch`, with `publish_results: true` and `persist-credentials: false`.

Pinned actions:

- `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1` (`v7.0.1`)
- `ossf/scorecard-action@23f22cd43608bae7a1f1fa2603d7314dee9538a5` (`v2.6.0`)
- `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9` (`v7.0.2`)
- `github/codeql-action/upload-sarif@536ab0cf61cdc964bbc218ac93b5274e7c297b2c` (`v4.39.7`)

### Consequences

- Good, because host-side posture regressions surface automatically in GitHub Security
  and Scorecard results.
- Good, because Dependabot continues maintaining the pinned action SHAs weekly.
- Bad, because adding a workflow slightly increases weekly GitHub Actions runtime.

### Confirmation

Confirmed by `make check` (`check-jsonschema`, `zizmor`, YAML unique-key check) and by
running the `OpenSSF Scorecard` workflow on `main`.

## More Information

- [OpenSSF Scorecard Action](https://github.com/ossf/scorecard-action)
- [OpenSSF Scorecard Checks](https://github.com/ossf/scorecard/blob/main/docs/checks.md)
- [GitHub CodeQL Action](https://github.com/github/codeql-action)
- [GitHub Upload Artifact Action](https://github.com/actions/upload-artifact)
- Verification date: 2026-12-21
