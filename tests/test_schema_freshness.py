"""Exercise the scheduled upstream check without making network requests."""

from __future__ import annotations

import json
import re
import shlex
from hashlib import sha256
from pathlib import Path
from unittest.mock import MagicMock

import pytest
import yaml
from scripts import canon_tasks
from scripts import schema_freshness as freshness
from scripts.canon_validators import _iter_repo_files

SOURCE = "https://raw.githubusercontent.com/example/project/main/schema.json"
ROW = f"| `sample.json` | `{SOURCE}` | 2026-12-15 |\n"


@pytest.fixture
def vendor(tmp_path: Path) -> Path:
    directory = tmp_path / "schemas" / "vendor"
    directory.mkdir(parents=True)
    (directory / "sample.json").write_bytes(b"{}\n")
    (directory / "README.md").write_bytes(ROW.encode())
    return directory


def test_registry_covers_all_vendored_schemas() -> None:
    vendor = canon_tasks.ROOT / "schemas" / "vendor"
    assert "codex-plugin-manifest.json" in freshness.schema_sources(vendor)


def test_retired_link_remap_only_applies_to_one_vendor_comment() -> None:
    """Retire the mapping with the upstream fix; never mask a new reference in our docs."""
    root = canon_tasks.ROOT
    workflow = yaml.safe_load((root / ".github/workflows/freshness.yml").read_bytes())
    steps = workflow["jobs"]["audit-drift"]["steps"]
    lychee = next(step for step in steps if step.get("uses", "").startswith("lycheeverse/"))
    args = shlex.split(lychee["with"]["args"])
    pattern, target = args[args.index("--remap") + 1].split()
    assert target == "https://developers.openai.com/plugins/build/plugins"
    schema = root / "schemas/vendor/codex-plugin-manifest.json"
    url = json.loads(schema.read_bytes())["$comment"].split()[-1]
    assert url.endswith("/plugin-creator/scripts/validate_plugin.py")
    assert re.fullmatch(pattern, url)
    assert not re.search(pattern, url + ".new")
    citations = [
        path
        for path in _iter_repo_files(root)
        if path.suffix in {".md", ".json"} and url.encode() in path.read_bytes()
    ]
    assert citations == [schema]
    assert schema.read_bytes().count(url.encode()) == 1


@pytest.mark.parametrize(
    "registry",
    [
        "",
        ROW * 2,
        ROW.replace("sample.json", "missing.json"),
        ROW.replace("https:", "http:"),
        ROW.replace("githubusercontent.com", "githubusercontent.com.invalid"),
        ROW.replace(SOURCE, SOURCE + "?query"),
    ],
)
def test_bad_registry_stops_before_network(
    vendor: Path, registry: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    (vendor / "README.md").write_bytes(registry.encode())
    fetch = MagicMock()
    monkeypatch.setattr(freshness, "_upstream_digest", fetch)
    assert freshness.check_schema_freshness(vendor.parents[1])
    fetch.assert_not_called()


def test_online_check_reports_drift_and_fetch_failures(
    vendor: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(canon_tasks, "ROOT", vendor.parents[1])
    fetch = MagicMock(
        side_effect=[
            sha256(b"{}\n").hexdigest(),
            freshness.CODEX_MANIFEST_SHA256,
            sha256(b'{"type":"string"}\n').hexdigest(),
            TimeoutError("timed out"),
        ]
    )
    monkeypatch.setattr(freshness, "_upstream_digest", fetch)
    assert canon_tasks.main(["schema-freshness"]) == 0
    with pytest.raises(SystemExit) as exc:
        canon_tasks.main(["schema-freshness"])
    assert exc.value.code == 1
    errors = capsys.readouterr().err
    assert f"sample.json: upstream changed at {SOURCE}" in errors
    assert f"Codex manifest.rs: cannot fetch {freshness.CODEX_MANIFEST}" in errors
    assert (vendor / "sample.json").read_bytes() == b"{}\n"


def test_digest_requires_http_success_and_hashes_entire_body(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    connection = MagicMock()
    monkeypatch.setattr(freshness, "HTTPSConnection", connection)
    response = connection.return_value.getresponse.return_value.__enter__.return_value
    response.status = 200
    response.read.side_effect = [b"one", b"two", b""]
    assert freshness._upstream_digest(SOURCE) == sha256(b"onetwo").hexdigest()
    connection.return_value.request.assert_called_once_with(
        "GET", "/example/project/main/schema.json"
    )
    response.status = 302
    with pytest.raises(OSError, match="HTTP 302"):
        freshness._upstream_digest(SOURCE)
