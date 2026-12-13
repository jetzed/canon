# Contributing to Canon

Thank you for contributing to `jetzed/canon` by [Jetzed](https://jetzed.com).

## Prerequisites

- **Git `>= 2.41`** (required because this repository uses the SHA-256 Git object format)
- **Python `>= 3.12`** (3.14 recommended; see `.python-version`)
- **GNU Make** (optional wrapper around `python scripts/canon_tasks.py`)
- **Gitleaks `>= 8.30`** available on `PATH` for local secret scanning

## Clean Checkout Onboarding

```bash
git clone git@github.com:jetzed/canon.git
cd canon
python -m venv .venv
make setup
make check
```

On Windows without activating `.venv` manually, `make check` automatically uses
`.venv/Scripts/python.exe` if present. You can also run:

```bash
python scripts/canon_tasks.py check
```

## Making Changes

1. Branch from `main` using a descriptive branch name (never commit directly to `main`).
2. Follow [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/)
   for all commit messages (`feat:`, `fix:`, `docs:`, `ci:`, `build:`, `chore:`, etc.).
   Lefthook validates commit messages and runs pre-commit checks automatically.
3. Keep `skills/` as the single source of truth for skill content; keep manifests
   synchronized across all platforms.
4. Record architectural, policy, or standards changes as a new sequential MADR 4.0
   decision record in `docs/decisions/` with live official source URLs and a
   verification date. Never edit accepted decision records in place; supersede them.
5. Update `CHANGELOG.md` under `## [Unreleased]` for user-visible changes.
6. Run `make check` and confirm every check passes before opening a pull request.
