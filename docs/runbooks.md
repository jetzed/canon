# Operational Runbooks

These runbooks cover operational tasks that exist in `jetzed/canon`.

## 1. Cutting a Signed Release

1. Ensure `main` is up to date, clean, and CI is green.

2. Create a release preparation branch:

   ```bash
   git checkout -b release/v0.1.0
   ```

3. Synchronize the target SemVer across `pyproject.toml` and all platform manifests:

   ```bash
   python scripts/canon_tasks.py bump-version 0.1.0
   ```

4. Move `## [Unreleased]` items in `CHANGELOG.md` under a dated heading
   `## [0.1.0] - YYYY-MM-DD` (ISO 8601 date).

5. Run the complete verification gate and archive audit locally:

   ```bash
   make check
   make package
   ```

6. Commit with an SSH-signed Conventional Commit (`chore(release): prepare v0.1.0`),
   open a PR to `main`, obtain `@jetzed/maintainers` approval, and merge.

7. From the updated `main` merge commit, create and push a signed annotated tag:

   ```bash
   git checkout main
   git pull origin main
   git tag -s v0.1.0 -m "Release v0.1.0"
   git push origin v0.1.0
   ```

8. Approve the `release` GitHub Environment deployment if required. Verify that
   `.github/workflows/release.yml` succeeds, publishes `canon-0.1.0.tar.gz`,
   `canon-0.1.0.zip`, `canon-0.1.0.spdx.json`, `SHA256SUMS.txt`, and build
   provenance plus SBOM attestations.

## 2. Submitting or Refreshing Marketplaces

Before submitting any release to external marketplaces, verify `make check` and
`make package` pass, and confirm the target tag is published on GitHub.

- **Google Antigravity Marketplace:** Run `agy plugin validate .` if `agy` CLI is
  installed locally (or inspect warnings per Antigravity multi-tool docs) and submit
  via the official Antigravity Marketplace partner intake form.
- **Cursor Marketplace:** Submit or update via `https://cursor.com/marketplace/publish`
  after confirming `.cursor-plugin/plugin.json` and `.cursor-plugin/marketplace.json` pass.
- **Claude Code / GitHub Copilot / `skills.sh`:** Catalog manifests live in
  `.claude-plugin/marketplace.json` and `.github/plugin/marketplace.json`, and skills
  are discovered from `skills/` once tagged/pushed to `github.com/jetzed/canon`.

## 3. Responding to an Exposed Secret or Compromised Key

1. **Rotate and revoke immediately:** Revoke any exposed token, SSH signing key, or
   GitHub credential before attempting git cleanup.
2. **Audit impact:** Check GitHub audit logs (`jetzed` org & repository events) and
   run `gitleaks detect --source . --config .gitleaks.toml --redact --verbose`.
3. **Remediate git history:** Deleting a secret in a new commit does **not** remove it
   from history. Coordinate explicit maintainer approval before running history rewrite
   (`git filter-repo`) and force-pushing protected branches.

## 4. Handling Upstream Schema or CI Drift

When `.github/workflows/freshness.yml` or a scheduled standards review identifies an
upstream schema update, dependency vulnerability, or deprecated GitHub Action:

1. Inspect the official upstream changelog or JSON schema source.
2. Update vendored schemas in `schemas/vendor/` (and `schemas/vendor/README.md`) or
   pinned hashes/versions in `pyproject.toml`, `requirements-dev.txt`, and workflows.
3. Record any architectural or tooling change in a new sequential ADR under
   `docs/decisions/` (superseding the prior ADR rather than editing it).
4. Run `make check` and submit a PR for `@jetzed/maintainers` review.
