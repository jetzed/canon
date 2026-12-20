"""Unit and integration tests for Canon repository validators and packaging."""

from __future__ import annotations

import json
import shutil
import tarfile
from pathlib import Path

import pytest
from scripts.canon_validators import (
    audit_archive_names,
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

REPO_ROOT = Path(__file__).resolve().parent.parent


def _copy_minimal_repo(tmp_path: Path) -> Path:
    """Copy minimal repository structure into tmp_path for mutation tests."""
    for rel in (
        "assets",
        "docs",
        "schemas",
        "skills",
        ".agents/plugins",
        ".antigravity-plugin",
        ".claude-plugin",
        ".codex-plugin",
        ".cursor-plugin",
        ".github/plugin",
    ):
        src = REPO_ROOT / rel
        if src.exists():
            shutil.copytree(src, tmp_path / rel, dirs_exist_ok=True)
    for rel_file in (
        "AGENTS.md",
        "CHANGELOG.md",
        "LICENSE",
        "NOTICE",
        "README.md",
        "gemini-extension.json",
        "plugin.json",
        "pyproject.toml",
    ):
        src_file = REPO_ROOT / rel_file
        if src_file.exists():
            shutil.copy2(src_file, tmp_path / rel_file)
    return tmp_path


def test_real_repo_passes_all_validators() -> None:
    """Verify the actual repository passes every offline validator."""
    assert check_hygiene(REPO_ROOT) == []
    assert validate_skills(REPO_ROOT) == []
    assert validate_manifests(REPO_ROOT) == []
    assert validate_yaml_files(REPO_ROOT) == []
    assert validate_svg_assets(REPO_ROOT) == []
    assert validate_boundaries(REPO_ROOT) == []


def test_yaml_validator_rejects_duplicate_keys(tmp_path: Path) -> None:
    """YAML validator catches syntax errors and duplicate mapping keys."""
    bad_yaml = tmp_path / "dup.yml"
    bad_yaml.write_bytes(b"name: a\nname: b\n")
    errs = validate_yaml_files(tmp_path)
    assert len(errs) == 1
    assert "duplicate key" in errs[0]


def test_verify_release_tag_checks_changelog_and_version(tmp_path: Path) -> None:
    """Release tag verifier extracts dated notes and rejects mismatched tags."""
    repo = _copy_minimal_repo(tmp_path)
    (repo / "CHANGELOG.md").write_bytes(
        b"# Changelog\n\n"
        b"## [Unreleased]\n\n"
        b"## [0.1.0] - 2026-12-13\n\n"
        b"### Added\n\n"
        b"- Initial release.\n"
    )
    notes = verify_release_tag(repo, "v0.1.0")
    assert "Initial release." in notes
    with pytest.raises(ValueError, match=r"does not match|!= "):
        verify_release_tag(repo, "v9.9.9")


def test_hygiene_rejects_bom_crlf_and_env(tmp_path: Path) -> None:
    """Hygiene check catches BOM, CRLF, missing final newline, and .env files."""
    bom_md = tmp_path / "bom.md"
    bom_md.write_bytes(b"\xef\xbb\xbf# Hello\n")
    crlf_json = tmp_path / "crlf.json"
    crlf_json.write_bytes(b'{"ok": true}\r\n')
    no_nl = tmp_path / "nonl.txt"
    no_nl.write_bytes(b"missing newline")
    secret_env = tmp_path / ".env"
    secret_env.write_bytes(b"SECRET=fake\n")

    errs = check_hygiene(tmp_path)
    joined = "\n".join(errs)
    assert "UTF-8 BOM is forbidden" in joined
    assert "CRLF or bare CR" in joined
    assert "missing final newline" in joined
    assert "environment secret files" in joined


def test_skills_validator_rejects_bad_name_and_broken_link(tmp_path: Path) -> None:
    """Skill validator catches mismatched folder name and broken relative reference link."""
    bad_skill = tmp_path / "skills" / "bad-skill"
    bad_skill.mkdir(parents=True)
    (bad_skill / "SKILL.md").write_bytes(
        b"---\n"
        b"name: wrong-name\n"
        b"description: Test skill with broken link.\n"
        b"---\n\n"
        b"See [missing](references/does-not-exist.md).\n"
    )
    errs = validate_skills(tmp_path)
    joined = "\n".join(errs)
    assert "must match skill name" in joined
    assert "broken relative link" in joined


def test_skills_validator_rejects_parent_escape_and_stray_skill(tmp_path: Path) -> None:
    """Skill validator catches path traversal links and SKILL.md outside skills/<name>/."""
    good_skill = tmp_path / "skills" / "ok-skill"
    good_skill.mkdir(parents=True)
    (good_skill / "SKILL.md").write_bytes(
        b"---\nname: ok-skill\ndescription: Escaping link.\n---\n\nSee [escape](../../README.md).\n"
    )
    stray = tmp_path / "extra" / "SKILL.md"
    stray.parent.mkdir(parents=True)
    stray.write_bytes(b"# stray\n")

    errs = validate_skills(tmp_path)
    joined = "\n".join(errs)
    assert "escapes skill directory" in joined
    assert "SKILL.md must live only at skills/<name>/SKILL.md" in joined


def test_manifests_reject_version_mismatch_and_unknown_cursor_key(tmp_path: Path) -> None:
    """Manifest validator catches version drift and Cursor additionalProperties violations."""
    repo = _copy_minimal_repo(tmp_path)
    cursor_manifest = repo / ".cursor-plugin" / "plugin.json"
    data = json.loads(cursor_manifest.read_text(encoding="utf-8"))
    data["version"] = "9.9.9"
    data["unexpectedKey"] = True
    cursor_manifest.write_bytes((json.dumps(data, indent=2) + "\n").encode("utf-8"))

    errs = validate_manifests(repo)
    joined = "\n".join(errs)
    assert "Additional properties are not allowed" in joined
    assert "Version mismatch" in joined


def test_manifests_reject_codex_length_limit_and_missing_logo(tmp_path: Path) -> None:
    """Manifest validator enforces Codex 30-char UI limits and existing logo paths."""
    repo = _copy_minimal_repo(tmp_path)
    codex_manifest = repo / ".codex-plugin" / "plugin.json"
    codex_data = json.loads(codex_manifest.read_text(encoding="utf-8"))
    codex_data["interface"]["shortDescription"] = "X" * 31
    codex_manifest.write_bytes((json.dumps(codex_data, indent=2) + "\n").encode("utf-8"))
    (repo / "assets" / "logo.svg").unlink()

    errs = validate_manifests(repo)
    joined = "\n".join(errs)
    assert "exceeds 30 chars" in joined
    assert "does not exist" in joined


def test_codex_marketplace_requires_one_local_root_plugin(tmp_path: Path) -> None:
    """A second entry, non-root source, policy change, or separate version must fail."""
    repo = _copy_minimal_repo(tmp_path)
    catalog = repo / ".agents/plugins/marketplace.json"
    data = json.loads(catalog.read_text(encoding="utf-8"))
    plugin = data["plugins"][0]
    plugin["source"]["path"] = "./other"
    plugin["policy"]["installation"] = "INSTALLED_BY_DEFAULT"
    plugin["version"] = "9.9.9"
    data["plugins"].append(plugin)
    catalog.write_bytes((json.dumps(data) + "\n").encode("utf-8"))

    errors = "\n".join(validate_manifests(repo))
    assert ".agents/plugins/marketplace.json: schema violation at 'plugins'" in errors
    assert "plugins/0/source" in errors
    assert "plugins/0/policy" in errors
    assert "Additional properties are not allowed ('version'" in errors


def test_codex_marketplace_is_the_only_allowed_agents_file(tmp_path: Path) -> None:
    """Do not allow extra agent configuration in the repository or the package."""
    repo = _copy_minimal_repo(tmp_path)
    stray = ".agents/plugins/other.json"
    (repo / stray).write_bytes(b"{}\n")
    assert any(stray in error for error in validate_boundaries(repo))
    errors = audit_archive_names([stray])
    assert "Archive contains unexpected .agents entry: " + stray in errors
    assert "Archive missing required file: .agents/plugins/marketplace.json" in errors


def test_svg_validator_rejects_script_and_non_square_viewbox(tmp_path: Path) -> None:
    """SVG validator blocks script tags, event handlers, external links, and non-square boxes."""
    assets = tmp_path / "assets"
    assets.mkdir()
    (assets / "logo.svg").write_bytes(
        b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 50" onload="alert(1)">'
        b'<image href="https://evil.example/track.png"/><script>evil()</script></svg>\n'
    )
    errs = validate_svg_assets(tmp_path)
    joined = "\n".join(errs)
    assert "viewBox must be square 1:1" in joined
    assert "<script> tags are forbidden" in joined
    assert "inline event attribute" in joined
    assert "external URL in 'href' is forbidden" in joined


def test_boundaries_reject_stray_root_entry_and_adr_gap(tmp_path: Path) -> None:
    """Boundary check rejects unapproved root files and skipped ADR sequence numbers."""
    repo = _copy_minimal_repo(tmp_path)
    (repo / "stray.txt").write_bytes(b"nope\n")
    (repo / "docs" / "decisions" / "0099-gap.md").write_bytes(
        b"---\nstatus: accepted\ndate: 2026-12-13\n---\n# Gap\n"
    )
    errs = validate_boundaries(repo)
    joined = "\n".join(errs)
    assert "Unexpected root entry 'stray.txt'" in joined
    assert "expected sequential prefix" in joined


@pytest.mark.parametrize(
    ("msg", "expected_ok"),
    [
        ("feat(skills): add validation rule\n", True),
        ("chore!: drop legacy format\n\nBody explanation.\n", True),
        ("Merge pull request #1 from jetzed/feat\n", True),
        ("added new feature without prefix\n", False),
        ("feat: " + ("x" * 75) + "\n", False),
        ("feat: header\nmissing blank line\n", False),
    ],
)
def test_commit_message_validation(msg: str, expected_ok: bool) -> None:
    """Commit message validator enforces Conventional Commits 1.0.0."""
    errs = validate_commit_message(msg)
    assert (len(errs) == 0) is expected_ok


def test_audit_remote_urls_detects_embedded_token() -> None:
    """Remote URL audit fails when credentials are embedded in URL."""
    clean = "origin\tgit@github.com:jetzed/canon.git (fetch)\n"
    dirty = "origin\thttps://user:secret_token@github.com/jetzed/canon.git (push)\n"
    assert audit_remote_urls(clean) == []
    assert len(audit_remote_urls(dirty)) == 1


def test_bump_version_and_package_audit(tmp_path: Path) -> None:
    """Version bump syncs all manifests and package builder audits clean archives."""
    repo = _copy_minimal_repo(tmp_path)
    catalog = ".agents/plugins/marketplace.json"
    original_catalog = (repo / catalog).read_bytes()
    bump_version(repo, "0.2.0")
    assert validate_manifests(repo) == []
    assert (repo / catalog).read_bytes() == original_catalog

    tgz, zp, sbom, sums = build_and_audit_package(repo, repo / "dist")
    assert tgz.is_file()
    assert zp.is_file()
    assert sbom.is_file()
    assert sums.is_file()
    sbom_doc = json.loads(sbom.read_text(encoding="utf-8"))
    assert sbom_doc["spdxVersion"] == "SPDX-2.3"
    assert sbom_doc["packages"][0]["versionInfo"] == "0.2.0"
    assert catalog in {entry["fileName"] for entry in sbom_doc["files"]}
    with tarfile.open(tgz, "r:gz") as tf:
        names = [m.name.removeprefix("canon-0.2.0/") for m in tf.getmembers()]
    assert audit_archive_names(names) == []
    assert catalog in names
    assert any(n.startswith("skills/warden/SKILL.md") for n in names)
    assert not any(n.startswith("tests/") for n in names)


def test_hygiene_rejects_invalid_utf8_and_private_key(tmp_path: Path) -> None:
    """Hygiene rejects invalid UTF-8 bytes and private key files."""
    (tmp_path / "bad.md").write_bytes(b"\xff\xfe\xfd\n")
    (tmp_path / "secret.pem").write_bytes(b"key\n")
    errs = check_hygiene(tmp_path)
    joined = "\n".join(errs)
    assert "invalid UTF-8" in joined
    assert "private key files" in joined


def test_manifests_reject_antigravity_branding_and_escape(tmp_path: Path) -> None:
    """Manifest validator catches forbidden brand prefixes and path traversal."""
    repo = _copy_minimal_repo(tmp_path)
    ag_path = repo / ".antigravity-plugin" / "plugin.json"
    ag = json.loads(ag_path.read_text(encoding="utf-8"))
    ag["displayName"] = "Antigravity Canon Plugin"
    ag["suggestedPrompts"] = []
    ag_path.write_bytes((json.dumps(ag, indent=2) + "\n").encode("utf-8"))

    cur_path = repo / ".cursor-plugin" / "plugin.json"
    cur = json.loads(cur_path.read_text(encoding="utf-8"))
    cur["logo"] = "../outside.svg"
    cur_path.write_bytes((json.dumps(cur, indent=2) + "\n").encode("utf-8"))

    errs = validate_manifests(repo)
    joined = "\n".join(errs)
    assert "branding rules" in joined
    assert "suggestedPrompts recommended" in joined
    assert "escapes repository root" in joined


def test_manifests_reject_marketplace_owner_and_missing_json(tmp_path: Path) -> None:
    """Manifest validator rejects invalid marketplace owner and missing files."""
    repo = _copy_minimal_repo(tmp_path)
    mkt_path = repo / ".claude-plugin" / "marketplace.json"
    mkt = json.loads(mkt_path.read_text(encoding="utf-8"))
    mkt["owner"]["name"] = "OtherOrg"
    mkt["plugins"][0]["source"] = "./subdir"
    mkt_path.write_bytes((json.dumps(mkt, indent=2) + "\n").encode("utf-8"))
    (repo / "gemini-extension.json").unlink()

    errs = validate_manifests(repo)
    joined = "\n".join(errs)
    assert "owner.name must be" in joined
    assert "source must be './'" in joined
    assert "Missing required JSON file" in joined


def test_boundaries_and_changelog_edge_cases(tmp_path: Path) -> None:
    """Boundary checks catch standalone violations, missing ADR docs, and bad CHANGELOG dates."""
    repo = _copy_minimal_repo(tmp_path)
    (repo / "AGENTS.md").write_bytes(b"# Agents\nAlways run Warden before editing.\n")
    (repo / "CHANGELOG.md").write_bytes(b"# Changelog\n\n## [0.1.0]\n")
    (repo / "docs" / "decisions" / "README.md").unlink()
    (repo / "docs" / "decisions" / "adr-template.md").unlink()
    errs = validate_boundaries(repo)
    joined = "\n".join(errs)
    assert "never instruct 'run Warden'" in joined
    assert "Standards last reviewed" in joined
    assert "Missing required docs/decisions/README.md" in joined
    assert "Missing required docs/decisions/adr-template.md" in joined
    assert "CHANGELOG.md must include '## [Unreleased]'" in joined
    assert "must end with ' - YYYY-MM-DD'" in joined


def test_svg_and_release_tag_error_branches(tmp_path: Path) -> None:
    """SVG validator rejects DOCTYPE and release verifier catches missing changelog tag."""
    assets = tmp_path / "assets"
    assets.mkdir()
    (assets / "logo.svg").write_bytes(b"<!DOCTYPE svg><svg viewBox='0 0 10 10'/>\n")
    assert "DOCTYPE" in validate_svg_assets(tmp_path)[0]

    repo = _copy_minimal_repo(tmp_path)
    with pytest.raises(ValueError, match="must start with 'v'"):
        verify_release_tag(repo, "0.1.0")
    with pytest.raises(ValueError, match="valid SemVer"):
        verify_release_tag(repo, "vnot-semver")
    (repo / "CHANGELOG.md").write_text("# Changelog\n\n## [Unreleased]\n", encoding="utf-8")
    with pytest.raises(ValueError, match=r"missing dated section"):
        verify_release_tag(repo, "v0.1.0")


def test_archive_audit_rejects_leaked_secret_or_test_files() -> None:
    """Archive auditor rejects packages missing LICENSE or leaking tests/.env."""
    errs = audit_archive_names(["README.md", "tests/test_a.py", ".env"])
    joined = "\n".join(errs)
    assert "Archive missing required file: LICENSE" in joined
    assert "Archive contains forbidden dev/secret path: tests/test_a.py" in joined
    assert "Archive contains forbidden dev/secret path: .env" in joined
