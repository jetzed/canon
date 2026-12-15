"""Single cross-platform task entry point for Canon."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _venv_python() -> Path | None:
    """Return workspace .venv Python interpreter if present."""
    if os.name == "nt":
        candidate = ROOT / ".venv" / "Scripts" / "python.exe"
    else:
        candidate = ROOT / ".venv" / "bin" / "python"
    return candidate if candidate.is_file() else None


def _ensure_venv_if_available() -> None:
    """Re-exec inside workspace .venv when invoked from global python."""
    venv_py = _venv_python()
    if venv_py is None:
        return
    if Path(sys.executable).resolve() == venv_py.resolve():
        return
    result = subprocess.run([str(venv_py), *sys.argv], check=False)
    raise SystemExit(result.returncode)


_ensure_venv_if_available()

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Import after venv re-exec so third-party packages resolve from .venv.
from scripts.canon_validators import (  # noqa: E402
    audit_remote_urls,
    build_and_audit_package,
    bump_version,
    check_hygiene,
    validate_boundaries,
    validate_commit_message,
    validate_manifests,
    validate_skills,
    validate_svg_assets,
    validate_yaml_files,
    verify_release_tag,
)

APPROVED_LICENSE_TOKENS = (
    "apache",
    "bsd",
    "isc",
    "mit",
    "mozilla public license 2.0",
    "mpl 2.0",
    "mpl-2.0",
    "python software foundation",
    "psf",
    "public domain",
    "unlicense",
    "zpl",
    "0bsd",
)


def _bin_path(name: str) -> str | None:
    """Locate an executable inside .venv scripts or system PATH."""
    exe_name = f"{name}.exe" if os.name == "nt" else name
    venv_dir = Path(sys.executable).resolve().parent
    local_bin = venv_dir / exe_name
    if local_bin.is_file():
        return str(local_bin)
    return shutil.which(name)


def _run_step(
    title: str, cmd: list[str], *, check: bool = True
) -> subprocess.CompletedProcess[str]:
    """Run a subprocess command from ROOT with clean output."""
    print(f"==> {title}")
    proc = subprocess.run(cmd, cwd=ROOT, text=True, check=False)
    if check and proc.returncode != 0:
        raise SystemExit(proc.returncode)
    return proc


def _run_validator(title: str, errs: list[str]) -> None:
    """Print validator result and exit non-zero if any error occurred."""
    print(f"==> {title}")
    if errs:
        for err in errs:
            print(f"ERROR: {err}", file=sys.stderr)
        raise SystemExit(1)
    print("OK")


def _check_python_tools() -> list[str]:
    """Return list of missing required executables in .venv."""
    required = ["ruff", "mypy", "pytest", "rumdl", "zizmor", "check-jsonschema"]
    return [tool for tool in required if _bin_path(tool) is None]


def _run_lint_and_validators(*, include_schema_builtins: bool = True) -> None:
    """Run all hygiene, lint, skill, manifest, asset, and boundary gates."""
    missing = _check_python_tools()
    if missing:
        print(
            f"ERROR: Missing required dev tools in environment: {', '.join(missing)}. "
            "Run `make setup` first.",
            file=sys.stderr,
        )
        raise SystemExit(1)

    _run_validator("Checking file encoding and line endings", check_hygiene(ROOT))
    _run_validator("Validating Agent Skills (skills-ref + links)", validate_skills(ROOT))
    _run_validator("Validating plugin and marketplace manifests", validate_manifests(ROOT))
    _run_validator("Validating YAML files (syntax and unique keys)", validate_yaml_files(ROOT))
    _run_validator("Validating SVG branding assets", validate_svg_assets(ROOT))
    _run_validator("Checking architecture boundaries and ADRs", validate_boundaries(ROOT))

    py = str(Path(sys.executable).resolve())
    _run_step(
        "Checking Python formatting (ruff format)",
        [py, "-m", "ruff", "format", "--check", "scripts", "tests"],
    )
    _run_step("Linting Python code (ruff check)", [py, "-m", "ruff", "check", "scripts", "tests"])

    rumdl_bin = _bin_path("rumdl")
    if rumdl_bin is None:
        raise RuntimeError("rumdl binary missing after tool preflight")
    _run_step("Linting Markdown files (rumdl)", [rumdl_bin, "check", "."])

    if include_schema_builtins:
        check_js = _bin_path("check-jsonschema")
        if check_js is None:
            raise RuntimeError("check-jsonschema binary missing after tool preflight")
        workflows = sorted((ROOT / ".github" / "workflows").glob("*.yml"))
        if workflows:
            wf_args = [str(p.relative_to(ROOT)) for p in workflows]
            _run_step(
                "Validating GitHub Actions schemas (check-jsonschema)",
                [check_js, "--builtin-schema", "vendor.github-workflows", *wf_args],
            )
            _run_step(
                "Checking workflow timeout policies (check-jsonschema)",
                [check_js, "--builtin-schema", "custom.github-workflows-require-timeout", *wf_args],
            )
        dependabot = ROOT / ".github" / "dependabot.yml"
        if dependabot.is_file():
            _run_step(
                "Validating Dependabot schema (check-jsonschema)",
                [check_js, "--builtin-schema", "vendor.dependabot", ".github/dependabot.yml"],
            )
        issue_cfg = ROOT / ".github" / "ISSUE_TEMPLATE" / "config.yml"
        if issue_cfg.is_file():
            _run_step(
                "Validating Issue config schema (check-jsonschema)",
                [
                    check_js,
                    "--builtin-schema",
                    "vendor.github-issue-config",
                    str(issue_cfg.relative_to(ROOT)),
                ],
            )
        issue_forms = [
            str(p.relative_to(ROOT))
            for p in sorted((ROOT / ".github" / "ISSUE_TEMPLATE").glob("*.yml"))
            if p.name != "config.yml"
        ]
        if issue_forms:
            _run_step(
                "Validating Issue form schemas (check-jsonschema)",
                [check_js, "--builtin-schema", "vendor.github-issue-forms", *issue_forms],
            )
        lefthook_bin = _bin_path("lefthook")
        if lefthook_bin is not None and (ROOT / "lefthook.yml").is_file():
            _run_step("Validating Lefthook config (lefthook validate)", [lefthook_bin, "validate"])


def _run_typecheck() -> None:
    """Run strict static type checking with mypy."""
    py = str(Path(sys.executable).resolve())
    _run_step(
        "Type-checking Python scripts and tests (mypy)", [py, "-m", "mypy", "scripts", "tests"]
    )


def _run_tests() -> None:
    """Run pytest test suite with branch coverage enforcement."""
    py = str(Path(sys.executable).resolve())
    _run_step("Running test suite with coverage gate (pytest)", [py, "-m", "pytest", "--cov"])


def _check_dependency_licenses() -> list[str]:
    """Audit installed Python dev dependencies against approved permissive licenses."""
    pip_lic = _bin_path("pip-licenses")
    if pip_lic is None:
        return ["Missing pip-licenses in environment"]
    proc = subprocess.run(
        [pip_lic, "--format=json", "--with-system"],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        return [f"pip-licenses failed: {proc.stderr.strip()}"]
    entries = json.loads(proc.stdout)
    errors: list[str] = []
    for item in entries:
        name = str(item.get("Name", ""))
        lic = str(item.get("License", "")).lower()
        if name == "canon-tooling":
            continue
        if not any(tok in lic for tok in APPROVED_LICENSE_TOKENS):
            errors.append(f"Unapproved dependency license for '{name}': '{item.get('License')}'")
    return errors


def _run_security(*, require_ci_tools: bool = False) -> None:
    """Run secret scan, git remote credential check, license audit, and zizmor."""
    gitleaks = _bin_path("gitleaks")
    if gitleaks is None:
        print(
            "ERROR: `gitleaks` is not installed in PATH. Install gitleaks before security checks.",
            file=sys.stderr,
        )
        raise SystemExit(1)

    if (ROOT / ".git").is_dir():
        _run_step(
            "Scanning git repository and history for secrets (gitleaks)",
            [gitleaks, "detect", "--source", ".", "--config", ".gitleaks.toml", "--redact"],
        )
        git_bin = _bin_path("git")
        if git_bin is None:
            raise SystemExit("ERROR: `git` is not installed in PATH")
        proc = subprocess.run(
            [git_bin, "remote", "-v"],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        _run_validator("Auditing git remote URLs for credentials", audit_remote_urls(proc.stdout))

    _run_step(
        "Scanning working tree for secrets (gitleaks --no-git)",
        [gitleaks, "detect", "--no-git", "--source", ".", "--config", ".gitleaks.toml", "--redact"],
    )
    _run_validator("Auditing Python dependency licenses", _check_dependency_licenses())

    zizmor_bin = _bin_path("zizmor")
    if zizmor_bin is None:
        print("ERROR: Missing zizmor in environment", file=sys.stderr)
        raise SystemExit(1)
    workflows_dir = ROOT / ".github" / "workflows"
    if workflows_dir.is_dir() and any(workflows_dir.glob("*.yml")):
        _run_step(
            "Auditing GitHub Actions security (zizmor)",
            [zizmor_bin, "--persona", "pedantic", "--offline", ".github/workflows"],
        )

    if require_ci_tools:
        actionlint = _bin_path("actionlint")
        if actionlint is None:
            print(
                "ERROR: `actionlint` is missing locally (enforced in CI via rhysd/actionlint).",
                file=sys.stderr,
            )
            raise SystemExit(1)
        _run_step("Linting GitHub Actions workflows (actionlint)", [actionlint])
        py = str(Path(sys.executable).resolve())
        _run_step("Auditing dependencies for CVEs (pip-audit)", [py, "-m", "pip_audit"])


def main(argv: list[str] | None = None) -> int:
    """Dispatch repository governance tasks."""
    parser = argparse.ArgumentParser(prog="canon_tasks", description="Canon repository tasks")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("help")
    sub.add_parser("install-hooks")
    sub.add_parser("pre-commit")
    msg_p = sub.add_parser("check-commit-msg")
    msg_p.add_argument("commit_msg_file", type=Path)
    sub.add_parser("lint")
    sub.add_parser("typecheck")
    sub.add_parser("test")
    sub.add_parser("security")
    sub.add_parser("check")
    sub.add_parser("check-ci")
    sub.add_parser("schema-freshness")
    bump_p = sub.add_parser("bump-version")
    bump_p.add_argument("version")
    pkg_p = sub.add_parser("package")
    pkg_p.add_argument("--out", type=Path, default=Path("dist"))
    rel_p = sub.add_parser("verify-release")
    rel_p.add_argument("tag")
    rel_p.add_argument("--notes-out", type=Path, default=Path("dist/RELEASE_NOTES.md"))

    args = parser.parse_args(argv)

    if args.command == "help":
        print(
            "Available commands via `make <target>` or `python scripts/canon_tasks.py <cmd>`:\n"
            "  setup          Install pinned dev tools and git hooks\n"
            "  check          Run full verification gate (lint, typecheck, test, security)\n"
            "  check-ci       Run full verification gate plus pip-audit and actionlint\n"
            "  schema-freshness  Compare vendored schemas and the Codex manifest online\n"
            "  lint           Run hygiene, schemas, skills, assets, boundaries, ruff, rumdl\n"
            "  typecheck      Run strict mypy type checking\n"
            "  test           Run pytest suite with >=85% branch coverage gate\n"
            "  security       Run gitleaks, remote check, license audit, and zizmor\n"
            "  package        Build and audit reproducible release archives under dist/\n"
            "  bump-version   Synchronize a new SemVer version across all manifests\n"
        )
        return 0

    if args.command == "install-hooks":
        lefthook = _bin_path("lefthook")
        if lefthook is None:
            print("ERROR: Missing lefthook in environment. Run `make setup`.", file=sys.stderr)
            return 1
        _run_step("Installing Git hooks (lefthook)", [lefthook, "install"])
        return 0

    if args.command == "pre-commit":
        _run_lint_and_validators(include_schema_builtins=True)
        return 0

    if args.command == "check-commit-msg":
        text = args.commit_msg_file.read_text(encoding="utf-8")
        errs = validate_commit_message(text)
        if errs:
            for err in errs:
                print(f"ERROR: {err}", file=sys.stderr)
            return 1
        return 0

    if args.command == "lint":
        _run_lint_and_validators(include_schema_builtins=True)
        return 0

    if args.command == "typecheck":
        _run_typecheck()
        return 0

    if args.command == "test":
        _run_tests()
        return 0

    if args.command == "security":
        _run_security(require_ci_tools=False)
        return 0

    if args.command == "check":
        _run_lint_and_validators(include_schema_builtins=True)
        _run_typecheck()
        _run_tests()
        _run_security(require_ci_tools=False)
        return 0

    if args.command == "check-ci":
        _run_lint_and_validators(include_schema_builtins=True)
        _run_typecheck()
        _run_tests()
        _run_security(require_ci_tools=True)
        return 0

    if args.command == "schema-freshness":
        from scripts.schema_freshness import check_schema_freshness

        _run_validator("Checking upstream schema content", check_schema_freshness(ROOT))
        return 0

    if args.command == "bump-version":
        updated = bump_version(ROOT, args.version)
        for p in updated:
            print(f"Updated {p.relative_to(ROOT).as_posix()}")
        _run_validator("Validating updated manifests", validate_manifests(ROOT))
        return 0

    if args.command == "package":
        out_dir = args.out if args.out.is_absolute() else ROOT / args.out
        tgz, zp, sbom, sums = build_and_audit_package(ROOT, out_dir)
        print(f"Created & audited:\n  {tgz}\n  {zp}\n  {sbom}\n  {sums}")
        return 0

    if args.command == "verify-release":
        notes = verify_release_tag(ROOT, args.tag)
        notes_path = args.notes_out if args.notes_out.is_absolute() else ROOT / args.notes_out
        notes_path.parent.mkdir(parents=True, exist_ok=True)
        notes_path.write_bytes(notes.encode("utf-8"))
        print(f"Verified release tag {args.tag}; notes written to {notes_path}")
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
