---
status: accepted
date: 2026-12-13
decision-makers: Jetzed Maintainers
---

# 0001. Project Identity, Git Object Format, Ownership, and License

## Context and Problem Statement

`jetzed/canon` packages canonical Agent Skills for distribution across AI
coding ecosystems under the legal ownership of Jetzed (`https://jetzed.com`).
We needed permanent, transferable decisions for repository hosting, Git object hash
format, code ownership, public security contact handling, licensing, and existing
skill inventory (`skills/clumsy/SKILL.md`).

## Decision Drivers

- Institutional ownership bound to the Jetzed legal entity rather than an individual handle.
- Explicit user mandate to host at `https://github.com/jetzed/canon` using SHA-256 Git objects,
  kept Private during pre-release development until ready for public marketplace launch.
- Public marketplace readiness requiring an open-source license and verifiable attribution.
- No personal email addresses exposed in public manifests or security documentation.

## Considered Options

- **Identity & Ownership:** Organization team (`@jetzed/maintainers`) in `.github/CODEOWNERS`
  vs personal `@jalal-rahimi` handle.
- **License:** Apache-2.0 vs MIT vs Proprietary.
- **Git Hash Format:** SHA-256 (`hash_algorithm: "sha256"`) vs SHA-1 (`sha1`).
- **Existing `clumsy` skill:** Retain in `skills/clumsy/SKILL.md` vs relocate/remove.

## Decision Outcome

1. **Hosting & Git Object Format:** GitHub organization repository `https://github.com/jetzed/canon`,
   initially `Private` during pre-release authoring (planned for `Public` release),
   created with `hash_algorithm: "sha256"`. Contributors require Git `>= 2.41`.
2. **Institutional Ownership:** Attribution uses `Jetzed` (`https://jetzed.com`).
   `.github/CODEOWNERS` assigns ownership to `@jetzed/maintainers` (organization team with
   `maintain` access on `canon`). Git commits use SSH-signed contributor identities.
3. **License:** `Apache-2.0` (`LICENSE` verbatim from Apache Software Foundation + `NOTICE` attributing Jetzed).
4. **Contact & Security:** Personal emails are omitted from public manifests and `SECURITY.md`;
   vulnerability reports use GitHub Private Vulnerability Reporting / Security Advisories.
5. **Retained Skill:** `skills/clumsy/SKILL.md` is intentionally kept in `skills/` as part of the
   published plugin per explicit maintainer decision.

### Consequences

- Good, because organization team ownership (`@jetzed/maintainers`) and GitHub Security Advisories
  decouple governance from individual accounts.
- Good, because `Apache-2.0` satisfies open-source marketplace rules and provides explicit patent and
  trademark clauses protecting Jetzed.
- Bad, because GitHub SHA-256 repositories are in Public Preview (announced 2026-12-03) and cannot be
  converted to SHA-1 later; external tools assuming 40-char commit SHAs may encounter edge cases.
- Bad, because retaining `skills/clumsy/SKILL.md` in `skills/` may require explanation during manual
  marketplace review.

### Confirmation

Verified `GET /repos/jetzed/canon/hash-algorithm` returns `{"hash_algorithm":"sha256"}`,
`git rev-parse --show-object-format` returns `sha256`, `.github/CODEOWNERS` targets `@jetzed/maintainers`,
and `LICENSE` matches official Apache-2.0 text.

## More Information

- [GitHub Docs: About repositories (SHA-256)](https://docs.github.com/en/repositories/creating-and-managing-repositories/about-repositories)
- [GitHub Docs: About code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)
- [Apache License, Version 2.0](https://www.apache.org/licenses/LICENSE-2.0.txt)
- Verification date: 2026-12-13
