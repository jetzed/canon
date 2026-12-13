---
status: accepted
date: 2026-12-13
decision-makers: Jetzed Maintainers
---

# 0004. CI Hardening, Supply Chain Controls, and Tag-Triggered Release Model

## Context and Problem Statement

`jetzed/canon` is hosted as a Private GitHub organization repository (planned for Public
transition on release) with SSH commit signing enforced locally and multiple plugin manifests
that must stay synchronized across releases. CI and release pipelines must enforce least
privilege, immutable pinning, secret scanning, and verifiable release artifacts.

## Decision Drivers

- Least-privilege GitHub Actions without static PATs or third-party GitHub Apps.
- Full compatibility with `Squash and merge` PR history (`Verified` commits on `main`),
  SSH-signed local commits/tags, and GitHub Free Private repository rules.
- Organization-compatible open-source secret scanning without paid action licenses.
- Automated freshness monitoring for dependencies, workflows, and external links.

## Considered Options

- **Release model:** Tag-triggered signed release (`v*`) + `canon_tasks.py bump-version` vs `googleapis/release-please-action`.
- **Secret scanning in CI:** SHA-256 verified `gitleaks` CLI binary vs `gitleaks/gitleaks-action`.

## Decision Outcome

1. **Tag-Triggered Signed Releases (`.github/workflows/release.yml`):**
   Maintainers synchronize versions via `python scripts/canon_tasks.py bump-version <X.Y.Z>`,
   update `CHANGELOG.md` (Keep a Changelog 1.1.0), merge via PR (`Squash and merge`), and push an
   SSH-signed tag `vX.Y.Z`. `release.yml` omits a GitHub `environment:` gate while Private on
   GitHub Free (so signed tags publish directly; `environment: release` can be enabled once
   Public or on Team), runs without `cache: pip` (preventing cache poisoning), verifies
   tag/changelog parity, runs `make check` and `make package`, generates SLSA build provenance
   and SPDX SBOM attestations with `actions/attest-build-provenance` and `actions/attest`, and
   publishes the GitHub Release via `gh release create`.
   `Release Please` was declined because default `GITHUB_TOKEN` PRs do not trigger required CI
   workflows under strict branch protection without creating and storing a separate GitHub App token.
2. **SHA-256 Verified `gitleaks` CLI:**
   `gitleaks/gitleaks-action` requires a paid `GITLEAKS_LICENSE` for GitHub Organizations; instead,
   CI downloads `gitleaks` `v8.30.1` and verifies exact SHA-256 release digests before scanning full history.
3. **Immutable CI & Freshness Controls:**
   All third-party actions in `.github/workflows/` are pinned by 40-character commit SHA. Workflows
   declare top-level `permissions: {}`, job-scoped permissions with comments, `persist-credentials: false`,
   explicit `timeout-minutes`, concurrency controls, `actionlint`, `zizmor` (`advanced-security: false`
   with `annotations: true` while Private on GitHub Free), `dependency-review-action`, `lychee`,
   `.github/dependabot.yml` (with 7-day update `cooldown`), and weekly read-only
   `.github/workflows/freshness.yml`.

### Consequences

- Good, because zero static tokens or GitHub App secrets are required and `zizmor --persona pedantic`
  passes with zero findings.
- Good, because every published archive includes `SHA256SUMS.txt` and build provenance attestation.
- Bad, because maintainers run `bump-version` and `git tag -s` manually instead of merging an automated
  release PR.

### Confirmation

Confirmed via `zizmor --persona pedantic --offline .github`, `check-jsonschema`, and
`make package` archive audit.

## More Information

- [GitHub Docs: Securing your workflows](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions)
- [GitHub Docs: Artifact attestations](https://docs.github.com/en/actions/security-for-github-actions/using-artifact-attestations/using-artifact-attestations-to-establish-provenance-for-builds)
- [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/)
- [Zizmor Audits Documentation](https://docs.zizmor.sh/audits/)
- Verification date: 2026-12-13
