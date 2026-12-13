"""CLI tests for scripts/canon_tasks.py."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest
from scripts import canon_tasks


def test_cli_help_returns_zero(capsys: pytest.CaptureFixture[str]) -> None:
    """Help subcommand prints usage and returns 0."""
    rc = canon_tasks.main(["help"])
    assert rc == 0
    out = capsys.readouterr().out
    assert "check" in out
    assert "package" in out


def test_cli_check_commit_msg_pass_and_fail(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """check-commit-msg validates Conventional Commits files."""
    good = tmp_path / "good.txt"
    good.write_text("feat: add new skill\n", encoding="utf-8")
    assert canon_tasks.main(["check-commit-msg", str(good)]) == 0

    bad = tmp_path / "bad.txt"
    bad.write_text("oops bad commit\n", encoding="utf-8")
    assert canon_tasks.main(["check-commit-msg", str(bad)]) == 1
    assert "Conventional Commits" in capsys.readouterr().err


def test_cli_bump_version_and_verify_release_in_copy(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """bump-version, package, and verify-release work end-to-end on a copied tree."""
    from tests.test_canon_validators import _copy_minimal_repo

    repo = _copy_minimal_repo(tmp_path)
    (repo / "CHANGELOG.md").write_bytes(
        b"# Changelog\n\n## [Unreleased]\n\n## [0.3.0] - 2026-12-13\n\n### Added\n\n- Test.\n"
    )
    monkeypatch.setattr(canon_tasks, "ROOT", repo)

    assert canon_tasks.main(["bump-version", "0.3.0"]) == 0
    assert canon_tasks.main(["package", "--out", "dist"]) == 0
    assert (repo / "dist" / "canon-0.3.0.tar.gz").is_file()
    assert (repo / "dist" / "canon-0.3.0.spdx.json").is_file()

    notes_file = repo / "dist" / "NOTES.md"
    assert canon_tasks.main(["verify-release", "v0.3.0", "--notes-out", str(notes_file)]) == 0
    assert "Test." in notes_file.read_text(encoding="utf-8")


def test_cli_dispatches_check_subcommands(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Lint, typecheck, test, security, check, and install-hooks dispatch cleanly."""
    calls: list[list[str]] = []

    def fake_run(
        cmd: list[str],
        cwd: Path | None = None,
        text: bool = False,
        capture_output: bool = False,
        check: bool = False,
    ) -> subprocess.CompletedProcess[str]:
        del cwd, text, check
        calls.append(cmd)
        if capture_output and "pip-licenses" in cmd[0]:
            payload = json.dumps([{"Name": "ruff", "License": "MIT"}])
            return subprocess.CompletedProcess(cmd, 0, stdout=payload, stderr="")
        if capture_output and "git" in cmd[0]:
            return subprocess.CompletedProcess(
                cmd, 0, stdout="origin\tgit@github.com:jetzed/canon.git (fetch)\n", stderr=""
            )
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    monkeypatch.setattr(subprocess, "run", fake_run)
    monkeypatch.setattr(
        canon_tasks,
        "_bin_path",
        lambda name: f"/fake/{name}",
    )

    assert canon_tasks.main(["lint"]) == 0
    assert canon_tasks.main(["typecheck"]) == 0
    assert canon_tasks.main(["test"]) == 0
    assert canon_tasks.main(["security"]) == 0
    assert canon_tasks.main(["check"]) == 0
    assert canon_tasks.main(["check-ci"]) == 0
    assert canon_tasks.main(["install-hooks"]) == 0
    assert canon_tasks.main(["pre-commit"]) == 0
    assert len(calls) > 10


def test_check_dependency_licenses_rejects_gpl(monkeypatch: pytest.MonkeyPatch) -> None:
    """License audit flags unapproved GPL packages."""

    def fake_run(
        cmd: list[str],
        cwd: Path | None = None,
        text: bool = False,
        capture_output: bool = False,
        check: bool = False,
    ) -> subprocess.CompletedProcess[str]:
        del cwd, text, capture_output, check
        payload = json.dumps([{"Name": "badpkg", "License": "GPL-3.0-only"}])
        return subprocess.CompletedProcess(cmd, 0, stdout=payload, stderr="")

    monkeypatch.setattr(subprocess, "run", fake_run)
    monkeypatch.setattr(canon_tasks, "_bin_path", lambda name: f"/fake/{name}")
    errs = canon_tasks._check_dependency_licenses()
    assert len(errs) == 1
    assert "badpkg" in errs[0]


def test_missing_tools_fails_explicitly(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Missing dev tools fail loudly instead of silently skipping."""
    monkeypatch.setattr(canon_tasks, "_bin_path", lambda _name: None)
    with pytest.raises(SystemExit) as exc:
        canon_tasks.main(["lint"])
    assert exc.value.code == 1
    assert "Missing required dev tools" in capsys.readouterr().err

    assert canon_tasks.main(["install-hooks"]) == 1


def test_run_step_and_validator_exit_nonzero(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """_run_step and _run_validator exit non-zero on failure."""

    def failing_run(
        cmd: list[str],
        cwd: Path | None = None,
        text: bool = False,
        check: bool = False,
    ) -> subprocess.CompletedProcess[str]:
        del cwd, text, check
        return subprocess.CompletedProcess(cmd, 3, stdout="", stderr="")

    monkeypatch.setattr(subprocess, "run", failing_run)
    with pytest.raises(SystemExit) as exc1:
        canon_tasks._run_step("failing step", ["false"])
    assert exc1.value.code == 3

    with pytest.raises(SystemExit) as exc2:
        canon_tasks._run_validator("failing validator", ["broken item"])
    assert exc2.value.code == 1
    assert "broken item" in capsys.readouterr().err


def test_security_missing_binaries_fail_explicitly(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Security check fails explicitly if gitleaks, zizmor, or actionlint is missing."""
    monkeypatch.setattr(canon_tasks, "_bin_path", lambda _name: None)
    with pytest.raises(SystemExit) as exc1:
        canon_tasks._run_security(require_ci_tools=False)
    assert exc1.value.code == 1

    monkeypatch.setattr(
        canon_tasks,
        "_bin_path",
        lambda name: f"/fake/{name}" if name in {"gitleaks", "git"} else None,
    )
    monkeypatch.setattr(
        subprocess,
        "run",
        lambda cmd, **_kw: subprocess.CompletedProcess(cmd, 0, stdout="", stderr=""),
    )
    monkeypatch.setattr(canon_tasks, "_check_dependency_licenses", lambda: [])
    with pytest.raises(SystemExit) as exc2:
        canon_tasks._run_security(require_ci_tools=False)
    assert exc2.value.code == 1

    monkeypatch.setattr(
        canon_tasks,
        "_bin_path",
        lambda name: None if name == "actionlint" else f"/fake/{name}",
    )
    with pytest.raises(SystemExit) as exc3:
        canon_tasks._run_security(require_ci_tools=True)
    assert exc3.value.code == 1
