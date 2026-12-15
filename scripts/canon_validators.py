"""Core offline validators, boundary checks, and release packager for Canon."""

from __future__ import annotations

import json
import re
import tarfile
import zipfile
from hashlib import sha256
from pathlib import Path
from typing import Any
from urllib.parse import unquote

import defusedxml.ElementTree as DefusedET
import jsonschema
import yaml
from skills_ref.validator import validate as validate_skill_dir

SEMVER_RE = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)"
    r"(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*)?$"
)

CONVENTIONAL_HEADER_RE = re.compile(
    r"^(feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)"
    r"(?:\(([a-z0-9-]+)\))?(!)?: (.+)$"
)

EMBEDDED_CREDENTIAL_RE = re.compile(r"https?://[^/\s:@]+:[^/\s@]+@")
FENCED_CODE_RE = re.compile(r"```.*?```", re.DOTALL)
MARKDOWN_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

EXPECTED_PLUGIN_NAME = "canon"
EXPECTED_LICENSE = "Apache-2.0"
EXPECTED_AUTHOR_NAME = "Jetzed"
EXPECTED_HOMEPAGE = "https://jetzed.com"
EXPECTED_REPOSITORY = "https://github.com/jetzed/canon"
CODEX_MARKETPLACE = ".agents/plugins/marketplace.json"

TEXT_EXTENSIONS = {
    ".editorconfig",
    ".gitattributes",
    ".gitignore",
    ".json",
    ".jsonc",
    ".md",
    ".py",
    ".sh",
    ".svg",
    ".toml",
    ".txt",
    ".yaml",
    ".yml",
}
TEXT_BASENAMES = {"LICENSE", "Makefile", "NOTICE"}

IGNORED_DIRS = {
    ".git",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".rumdl_cache",
    ".venv",
    "__pycache__",
    "build",
    "dist",
    "node_modules",
}

ALLOWED_ROOT_ENTRIES = {
    ".agents",
    ".antigravity-plugin",
    ".claude-plugin",
    ".codex-plugin",
    ".cursor-plugin",
    ".editorconfig",
    ".git",
    ".gitattributes",
    ".github",
    ".gitignore",
    ".gitleaks.toml",
    ".mypy_cache",
    ".pytest_cache",
    ".python-version",
    ".ruff_cache",
    ".rumdl_cache",
    ".venv",
    "AGENTS.md",
    "CHANGELOG.md",
    "CONTRIBUTING.md",
    "LICENSE",
    "Makefile",
    "NOTICE",
    "README.md",
    "SECURITY.md",
    "assets",
    "dist",
    "docs",
    "gemini-extension.json",
    "lefthook.yml",
    "plugin.json",
    "pyproject.toml",
    "requirements-dev.txt",
    "schemas",
    "scripts",
    "skills",
    "tests",
}

GEMINI_EXTENSION_SCHEMA: dict[str, Any] = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "required": ["name", "version"],
    "additionalProperties": False,
    "properties": {
        "name": {"type": "string", "pattern": "^[a-z0-9]+(-[a-z0-9]+)*$"},
        "version": {"type": "string", "pattern": SEMVER_RE.pattern},
        "mcpServers": {"type": "object"},
        "contextFileName": {
            "oneOf": [
                {"type": "string", "minLength": 1},
                {"type": "array", "items": {"type": "string", "minLength": 1}},
            ]
        },
        "excludeTools": {"type": "array", "items": {"type": "string"}},
        "settings": {"type": "array", "items": {"type": "object"}},
        "themes": {"type": "array", "items": {"type": "object"}},
        "plan": {"type": "object"},
        "migratedTo": {"type": "string"},
    },
}

# Canon's single-plugin profile of the Codex marketplace format. The plugin
# manifests own the version; the catalog only locates the package and sets policy.
CODEX_MARKETPLACE_SCHEMA: dict[str, Any] = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "required": ["name", "interface", "plugins"],
    "additionalProperties": False,
    "properties": {
        "name": {"const": "jetzed-canon"},
        "interface": {"const": {"displayName": "Jetzed Canon"}},
        "plugins": {
            "type": "array",
            "minItems": 1,
            "maxItems": 1,
            "items": {
                "type": "object",
                "required": ["name", "source", "policy", "category"],
                "additionalProperties": False,
                "properties": {
                    "name": {"const": EXPECTED_PLUGIN_NAME},
                    "source": {"const": {"source": "local", "path": "./"}},
                    "policy": {
                        "const": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"}
                    },
                    "category": {"const": "Developer Tools"},
                },
            },
        },
    },
}

COPILOT_MARKETPLACE_SCHEMA: dict[str, Any] = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "required": ["name", "owner", "plugins"],
    "additionalProperties": False,
    "properties": {
        "name": {"type": "string", "minLength": 1},
        "metadata": {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "description": {"type": "string"},
                "version": {"type": "string"},
            },
        },
        "owner": {
            "type": "object",
            "required": ["name"],
            "additionalProperties": False,
            "properties": {
                "name": {"type": "string", "minLength": 1},
                "email": {"type": "string"},
                "url": {"type": "string", "format": "uri"},
            },
        },
        "plugins": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "required": ["name", "source"],
                "additionalProperties": False,
                "properties": {
                    "name": {"type": "string", "pattern": "^[a-z0-9]+(-[a-z0-9]+)*$"},
                    "description": {"type": "string"},
                    "version": {"type": "string"},
                    "author": {
                        "type": "object",
                        "required": ["name"],
                        "additionalProperties": False,
                        "properties": {
                            "name": {"type": "string", "minLength": 1},
                            "email": {"type": "string"},
                            "url": {"type": "string", "format": "uri"},
                        },
                    },
                    "repository": {"type": "string", "format": "uri"},
                    "homepage": {"type": "string", "format": "uri"},
                    "license": {"type": "string"},
                    "keywords": {"type": "array", "items": {"type": "string"}},
                    "source": {"type": "string", "minLength": 1},
                },
            },
        },
    },
}

DISTRIBUTABLE_PATHS = [
    "LICENSE",
    "NOTICE",
    "README.md",
    "plugin.json",
    "gemini-extension.json",
    ".antigravity-plugin",
    ".claude-plugin",
    ".cursor-plugin",
    ".codex-plugin",
    CODEX_MARKETPLACE,
    ".github/plugin",
    "assets",
    "skills",
]

FORBIDDEN_ARCHIVE_PATTERNS = (
    ".git/",
    ".venv/",
    "tests/",
    "scripts/",
    "docs/decisions/",
    ".env",
    ".pem",
    ".key",
    ".tmp",
    "__pycache__/",
)


def _iter_repo_files(root: Path) -> list[Path]:
    """Return sorted regular files under root excluding ignored directories."""
    files: list[Path] = []
    for path in sorted(root.rglob("*")):
        rel_parts = path.relative_to(root).parts
        if any(part in IGNORED_DIRS or part.endswith(".egg-info") for part in rel_parts):
            continue
        if path.is_file() or path.is_symlink():
            files.append(path)
    return files


def _is_text_file(path: Path) -> bool:
    """Return True when a repository file must satisfy text encoding rules."""
    return path.name in TEXT_BASENAMES or path.suffix.lower() in TEXT_EXTENSIONS


def check_hygiene(root: Path) -> list[str]:
    """Verify UTF-8 without BOM, LF line endings, trailing newlines, and no symlinks."""
    errors: list[str] = []
    for path in _iter_repo_files(root):
        rel = path.relative_to(root).as_posix()
        if path.is_symlink():
            errors.append(f"{rel}: symlinks are forbidden for cross-platform safety")
            continue
        if path.name == ".env" or (path.name.startswith(".env.") and path.name != ".env.example"):
            errors.append(f"{rel}: environment secret files must never exist in repository")
        if path.suffix.lower() in {".pem", ".key"}:
            errors.append(f"{rel}: private key files must never exist in repository")
        if not _is_text_file(path):
            continue
        raw = path.read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            errors.append(f"{rel}: UTF-8 BOM is forbidden")
        if b"\r\n" in raw or b"\r" in raw:
            errors.append(f"{rel}: CRLF or bare CR line endings are forbidden; use LF")
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            errors.append(f"{rel}: invalid UTF-8 ({exc})")
            continue
        if text and not text.endswith("\n"):
            errors.append(f"{rel}: missing final newline")
    return errors


def _validate_skill_links(skill_dir: Path, skill_md: Path) -> list[str]:
    """Ensure relative markdown links inside SKILL.md resolve inside skill_dir."""
    errors: list[str] = []
    content = skill_md.read_text(encoding="utf-8")
    stripped = FENCED_CODE_RE.sub("", content)
    for match in MARKDOWN_LINK_RE.finditer(stripped):
        target = match.group(1).strip()
        if not target or target.startswith(("#", "http://", "https://", "mailto:")):
            continue
        path_part = unquote(target.split("#", 1)[0].split("?", 1)[0]).strip()
        if not path_part:
            continue
        resolved = (skill_md.parent / path_part).resolve()
        try:
            resolved.relative_to(skill_dir.resolve())
        except ValueError:
            errors.append(
                f"{skill_md.as_posix()}: relative link '{target}' escapes skill directory"
            )
            continue
        if not resolved.exists():
            errors.append(f"{skill_md.as_posix()}: broken relative link '{target}'")
    return errors


def validate_skills(root: Path) -> list[str]:
    """Validate all skills against agentskills.io specs and repo skill rules."""
    errors: list[str] = []
    skills_root = root / "skills"
    if not skills_root.is_dir():
        return ["Missing required skills/ directory"]

    skill_dirs = sorted(p for p in skills_root.iterdir() if p.is_dir())
    if not skill_dirs:
        return ["skills/ directory contains no skills"]

    for candidate in root.rglob("SKILL.md"):
        rel_parts = candidate.relative_to(root).parts
        if any(part in IGNORED_DIRS for part in rel_parts):
            continue
        if len(rel_parts) != 3 or rel_parts[0] != "skills":
            errors.append(
                f"{candidate.relative_to(root).as_posix()}: "
                "SKILL.md must live only at skills/<name>/SKILL.md"
            )

    seen_names: set[str] = set()
    for skill_dir in skill_dirs:
        skill_errors = validate_skill_dir(skill_dir)
        for msg in skill_errors:
            errors.append(f"skills/{skill_dir.name}: {msg}")
        skill_md = skill_dir / "SKILL.md"
        if skill_md.exists():
            errors.extend(_validate_skill_links(skill_dir, skill_md))
        if skill_dir.name in seen_names:
            errors.append(f"Duplicate skill name: {skill_dir.name}")
        seen_names.add(skill_dir.name)
    return errors


def _load_json(path: Path) -> tuple[Any, str | None]:
    """Parse JSON file and return (data, error_message)."""
    if not path.is_file():
        return None, f"Missing required JSON file: {path.as_posix()}"
    try:
        return json.loads(path.read_text(encoding="utf-8")), None
    except json.JSONDecodeError as exc:
        return None, f"{path.as_posix()}: invalid JSON ({exc})"


def _validate_against_schema(data: Any, schema: dict[str, Any], label: str) -> list[str]:
    """Validate JSON object against a JSON schema and format all errors."""
    cls = jsonschema.validators.validator_for(schema)
    cls.check_schema(schema)
    validator = cls(schema, format_checker=jsonschema.FormatChecker())
    errors: list[str] = []
    for err in sorted(validator.iter_errors(data), key=lambda e: list(e.path)):
        loc = "/".join(str(p) for p in err.path) or "/"
        errors.append(f"{label}: schema violation at '{loc}': {err.message}")
    return errors


def _project_version(root: Path) -> str | None:
    """Read project version string from pyproject.toml."""
    pyproject = root / "pyproject.toml"
    if not pyproject.is_file():
        return None
    match = re.search(
        r'^version\s*=\s*"([^"]+)"',
        pyproject.read_text(encoding="utf-8"),
        re.MULTILINE,
    )
    return match.group(1) if match else None


def _check_relative_asset(root: Path, manifest_label: str, rel_path: str) -> list[str]:
    """Verify a relative asset or directory path exists inside root."""
    cleaned = rel_path.removeprefix("./")
    target = (root / cleaned).resolve()
    try:
        target.relative_to(root.resolve())
    except ValueError:
        return [f"{manifest_label}: path '{rel_path}' escapes repository root"]
    if not target.exists():
        return [f"{manifest_label}: referenced path '{rel_path}' does not exist"]
    return []


def validate_manifests(root: Path) -> list[str]:
    """Validate all plugin/marketplace manifests against schemas and consistency rules."""
    errors: list[str] = []
    schema_dir = root / "schemas" / "vendor"
    schema_targets: list[tuple[str, str | dict[str, Any]]] = [
        ("plugin.json", "agent-plugins-1.0.0.schema.json"),
        (".antigravity-plugin/plugin.json", "antigravity-plugin.schema.json"),
        (".claude-plugin/plugin.json", "claude-code-plugin-manifest.json"),
        (".claude-plugin/marketplace.json", "claude-code-marketplace.json"),
        (".cursor-plugin/plugin.json", "cursor-plugin.schema.json"),
        (".cursor-plugin/marketplace.json", "cursor-marketplace.schema.json"),
        (".codex-plugin/plugin.json", "codex-plugin-manifest.json"),
        (CODEX_MARKETPLACE, CODEX_MARKETPLACE_SCHEMA),
        ("gemini-extension.json", GEMINI_EXTENSION_SCHEMA),
        (".github/plugin/marketplace.json", COPILOT_MARKETPLACE_SCHEMA),
    ]

    parsed: dict[str, dict[str, Any]] = {}
    for rel_manifest, schema_ref in schema_targets:
        manifest_path = root / rel_manifest
        data, load_err = _load_json(manifest_path)
        if load_err:
            errors.append(load_err)
            continue
        if isinstance(schema_ref, str):
            schema_data, schema_err = _load_json(schema_dir / schema_ref)
            if schema_err:
                errors.append(schema_err)
                continue
        else:
            schema_data = schema_ref
        errors.extend(_validate_against_schema(data, schema_data, rel_manifest))
        if isinstance(data, dict):
            parsed[rel_manifest] = data

    pyproject_ver = _project_version(root)
    if pyproject_ver is None or not SEMVER_RE.match(pyproject_ver):
        errors.append("pyproject.toml: missing or non-SemVer project version")

    plugin_manifests = [
        "plugin.json",
        ".antigravity-plugin/plugin.json",
        ".claude-plugin/plugin.json",
        ".cursor-plugin/plugin.json",
        ".codex-plugin/plugin.json",
        "gemini-extension.json",
    ]
    versions: set[str] = set()
    if pyproject_ver:
        versions.add(pyproject_ver)

    for rel in plugin_manifests:
        data = parsed.get(rel)
        if not data:
            continue
        if data.get("name") != EXPECTED_PLUGIN_NAME:
            errors.append(f"{rel}: name must be '{EXPECTED_PLUGIN_NAME}'")
        ver = data.get("version")
        if isinstance(ver, str):
            if not SEMVER_RE.match(ver):
                errors.append(f"{rel}: version '{ver}' is not strict SemVer")
            versions.add(ver)
        else:
            errors.append(f"{rel}: version must be set")

        if rel != "gemini-extension.json":
            if data.get("license") != EXPECTED_LICENSE:
                errors.append(f"{rel}: license must be '{EXPECTED_LICENSE}'")
            if data.get("homepage") != EXPECTED_HOMEPAGE:
                errors.append(f"{rel}: homepage must be '{EXPECTED_HOMEPAGE}'")
            if data.get("repository") != EXPECTED_REPOSITORY:
                errors.append(f"{rel}: repository must be '{EXPECTED_REPOSITORY}'")
            author = data.get("author")
            if not isinstance(author, dict) or author.get("name") != EXPECTED_AUTHOR_NAME:
                errors.append(f"{rel}: author.name must be '{EXPECTED_AUTHOR_NAME}'")

    # Antigravity-specific presentation rules
    ag = parsed.get(".antigravity-plugin/plugin.json")
    if ag:
        display_name = str(ag.get("displayName", ""))
        forbidden_prefixes = ("Antigravity", "Gemini", "Claude", "Cursor")
        if display_name.startswith(forbidden_prefixes) or display_name.endswith(("Plugin", "MCP")):
            errors.append(".antigravity-plugin/plugin.json: displayName violates branding rules")
        if not ag.get("suggestedPrompts"):
            errors.append(
                ".antigravity-plugin/plugin.json: suggestedPrompts recommended (1-3 items)"
            )
        logo = ag.get("logo")
        if isinstance(logo, str):
            errors.extend(_check_relative_asset(root, ".antigravity-plugin/plugin.json", logo))
        else:
            errors.append(".antigravity-plugin/plugin.json: logo is required for Marketplace")

    # Cursor-specific path checks
    cur = parsed.get(".cursor-plugin/plugin.json")
    if cur:
        for key in ("logo", "skills"):
            val = cur.get(key)
            if isinstance(val, str):
                errors.extend(_check_relative_asset(root, ".cursor-plugin/plugin.json", val))

    # Codex-specific directory length caps & assets
    cdx = parsed.get(".codex-plugin/plugin.json")
    if cdx:
        if isinstance(cdx.get("skills"), str):
            errors.extend(
                _check_relative_asset(root, ".codex-plugin/plugin.json", str(cdx["skills"]))
            )
        iface = cdx.get("interface", {})
        if isinstance(iface, dict):
            dn = str(iface.get("displayName", ""))
            sd = str(iface.get("shortDescription", ""))
            if len(dn) > 30:
                errors.append(
                    f".codex-plugin/plugin.json: interface.displayName exceeds 30 chars ({len(dn)})"
                )
            if len(sd) > 30:
                errors.append(
                    ".codex-plugin/plugin.json: "
                    f"interface.shortDescription exceeds 30 chars ({len(sd)})"
                )
            for asset_key in ("logo", "composerIcon"):
                val = iface.get(asset_key)
                if isinstance(val, str):
                    errors.extend(_check_relative_asset(root, ".codex-plugin/plugin.json", val))

    # Marketplace catalogs consistency
    for mkt in (
        ".claude-plugin/marketplace.json",
        ".cursor-plugin/marketplace.json",
        ".github/plugin/marketplace.json",
    ):
        mdata = parsed.get(mkt)
        if not mdata:
            continue
        owner = mdata.get("owner", {})
        if not isinstance(owner, dict) or owner.get("name") != EXPECTED_AUTHOR_NAME:
            errors.append(f"{mkt}: owner.name must be '{EXPECTED_AUTHOR_NAME}'")
        plugins = mdata.get("plugins", [])
        matching = [p for p in plugins if isinstance(p, dict) and p.get("name") == "canon"]
        if len(matching) != 1:
            errors.append(f"{mkt}: must declare exactly one 'canon' entry")
            continue
        entry = matching[0]
        if entry.get("source") != "./":
            errors.append(f"{mkt}: canon source must be './'")
        if "version" in entry:
            versions.add(str(entry["version"]))
        meta = mdata.get("metadata", {})
        if isinstance(meta, dict) and "version" in meta:
            versions.add(str(meta["version"]))

    if len(versions) > 1:
        errors.append(f"Version mismatch across pyproject.toml and manifests: {sorted(versions)}")
    return errors


def validate_svg_assets(root: Path) -> list[str]:
    """Verify assets/logo.svg is safe, square (1:1 viewBox), and free of active scripts."""
    errors: list[str] = []
    svg_path = root / "assets" / "logo.svg"
    if not svg_path.is_file():
        return ["Missing required assets/logo.svg"]

    raw = svg_path.read_text(encoding="utf-8")
    lower = raw.lower()
    if "<!doctype" in lower or "<!entity" in lower:
        return ["assets/logo.svg: DOCTYPE and ENTITY declarations are forbidden"]
    if "javascript:" in lower:
        errors.append("assets/logo.svg: javascript: URIs are forbidden")

    try:
        tree = DefusedET.fromstring(raw)
    except Exception as exc:
        return [f"assets/logo.svg: invalid XML ({exc})"]

    if not tree.tag.endswith("svg"):
        errors.append("assets/logo.svg: root element must be <svg>")

    view_box = tree.attrib.get("viewBox", "")
    parts = view_box.split()
    if len(parts) != 4:
        errors.append("assets/logo.svg: missing 4-part viewBox attribute")
    else:
        try:
            w = float(parts[2])
            h = float(parts[3])
            if w <= 0 or h <= 0 or w != h:
                errors.append(f"assets/logo.svg: viewBox must be square 1:1 (got {w}x{h})")
        except ValueError:
            errors.append(f"assets/logo.svg: non-numeric viewBox '{view_box}'")

    for elem in tree.iter():
        tag_local = elem.tag.rsplit("}", 1)[-1].lower()
        if tag_local == "script":
            errors.append("assets/logo.svg: <script> tags are forbidden")
        for attr_name, attr_val in elem.attrib.items():
            attr_local = attr_name.rsplit("}", 1)[-1].lower()
            val_lower = attr_val.strip().lower()
            if attr_local.startswith("on"):
                errors.append(f"assets/logo.svg: inline event attribute '{attr_name}' forbidden")
            if attr_local in {"href", "src"} and val_lower.startswith(("http://", "https://")):
                errors.append(f"assets/logo.svg: external URL in '{attr_name}' is forbidden")
            if "url(" in val_lower and ("http://" in val_lower or "https://" in val_lower):
                errors.append(f"assets/logo.svg: external URL in '{attr_name}' is forbidden")
    return errors


def _parse_frontmatter(markdown_text: str) -> tuple[dict[str, Any] | None, str | None]:
    """Parse leading YAML frontmatter from a Markdown file."""
    if not markdown_text.startswith("---\n"):
        return None, "missing leading YAML frontmatter"
    end = markdown_text.find("\n---\n", 4)
    if end == -1:
        return None, "unterminated YAML frontmatter"
    raw_yaml = markdown_text[4:end]
    parsed = yaml.safe_load(raw_yaml)
    if not isinstance(parsed, dict):
        return None, "frontmatter must be a YAML mapping"
    return parsed, None


def validate_boundaries(root: Path) -> list[str]:
    """Enforce root layout, AGENTS.md rules, sequential ADRs, and CHANGELOG format."""
    errors: list[str] = []

    for child in sorted(root.iterdir()):
        if child.name.endswith(".egg-info"):
            continue
        if child.name not in ALLOWED_ROOT_ENTRIES:
            errors.append(f"Unexpected root entry '{child.name}'; keep repository layout clean")

    for path in sorted((root / ".agents").rglob("*")):
        rel = path.relative_to(root).as_posix()
        if rel not in {".agents/plugins", CODEX_MARKETPLACE}:
            errors.append(f"Unexpected .agents entry '{rel}'; only {CODEX_MARKETPLACE} is allowed")

    # AGENTS.md governance rules
    agents_md = root / "AGENTS.md"
    if not agents_md.is_file():
        errors.append("Missing required root AGENTS.md")
    else:
        text = agents_md.read_text(encoding="utf-8")
        line_count = len(text.splitlines())
        if line_count > 175:
            errors.append(f"AGENTS.md exceeds concise target ({line_count} > 175 lines)")
        if "run warden" in text.lower():
            errors.append("AGENTS.md must stand alone and never instruct 'run Warden'")
        reviewed_match = re.search(
            r"^Standards last reviewed:\s*(\d{4}-\d{2}-\d{2})\s*$",
            text,
            re.MULTILINE,
        )
        if not reviewed_match:
            errors.append("AGENTS.md missing 'Standards last reviewed: YYYY-MM-DD'")
        if not re.search(r"^Review interval:\s*\S+", text, re.MULTILINE):
            errors.append("AGENTS.md missing 'Review interval: ...'")

    # Sequential ADRs under docs/decisions/
    decisions_dir = root / "docs" / "decisions"
    if not decisions_dir.is_dir():
        errors.append("Missing required docs/decisions/ directory")
    else:
        if not (decisions_dir / "README.md").is_file():
            errors.append("Missing required docs/decisions/README.md")
        if not (decisions_dir / "adr-template.md").is_file():
            errors.append("Missing required docs/decisions/adr-template.md")
        non_adr_docs = {"README.md", "adr-template.md"}
        adr_files = sorted(
            p
            for p in decisions_dir.iterdir()
            if p.is_file() and p.suffix == ".md" and p.name not in non_adr_docs
        )
        if not adr_files:
            errors.append("docs/decisions/ contains no decision records")
        for idx, adr in enumerate(adr_files, start=0):
            prefix = f"{idx:04d}-"
            if not adr.name.startswith(prefix):
                errors.append(f"docs/decisions/{adr.name}: expected sequential prefix '{prefix}'")
            content = adr.read_text(encoding="utf-8")
            fm, fm_err = _parse_frontmatter(content)
            if fm_err or fm is None:
                errors.append(f"docs/decisions/{adr.name}: {fm_err or 'invalid frontmatter'}")
                continue
            if fm.get("status") not in {
                "proposed",
                "accepted",
                "rejected",
                "deprecated",
            } and not str(fm.get("status", "")).startswith("superseded by"):
                errors.append(f"docs/decisions/{adr.name}: invalid ADR status")
            date_val = str(fm.get("date", ""))
            if not ISO_DATE_RE.match(date_val):
                errors.append(f"docs/decisions/{adr.name}: date must be YYYY-MM-DD")
            if "https://" not in content:
                errors.append(f"docs/decisions/{adr.name}: must cite live official source URLs")
            if "Verification date:" not in content:
                errors.append(f"docs/decisions/{adr.name}: must record 'Verification date:'")

    # CHANGELOG.md Keep a Changelog validation
    changelog = root / "CHANGELOG.md"
    if not changelog.is_file():
        errors.append("Missing required CHANGELOG.md")
    else:
        cl_text = changelog.read_text(encoding="utf-8")
        if "## [Unreleased]" not in cl_text:
            errors.append("CHANGELOG.md must include '## [Unreleased]' section")
        for heading in re.findall(r"^## \[([^\]]+)\](.*)$", cl_text, re.MULTILINE):
            tag_name, tail = heading
            if tag_name == "Unreleased":
                continue
            if not re.match(r"^\s*-\s*\d{4}-\d{2}-\d{2}\s*$", tail):
                errors.append(f"CHANGELOG.md: section '[{tag_name}]' must end with ' - YYYY-MM-DD'")
    return errors


def validate_commit_message(message: str) -> list[str]:
    """Validate Conventional Commits 1.0.0 message formatting."""
    lines = [line for line in message.splitlines() if not line.startswith("#")]
    while lines and not lines[-1].strip():
        lines.pop()
    if not lines:
        return ["Commit message is empty"]

    header = lines[0]
    if header.startswith(("Merge ", 'Revert "')):
        return []

    match = CONVENTIONAL_HEADER_RE.match(header)
    if not match:
        return [
            "Commit header must follow Conventional Commits: "
            "<type>[optional (scope)][!]: <description>"
        ]
    if len(header) > 72:
        return [f"Commit header exceeds 72 characters ({len(header)})"]
    desc = match.group(4).strip()
    if not desc:
        return ["Commit description after ':' must not be empty"]
    if len(lines) > 1 and lines[1].strip() != "":
        return ["Second line of commit message must be blank before body"]
    return []


def audit_remote_urls(remote_output: str) -> list[str]:
    """Detect embedded credentials in git remote URLs."""
    errors: list[str] = []
    for line in remote_output.splitlines():
        if EMBEDDED_CREDENTIAL_RE.search(line):
            errors.append("Git remote URL contains embedded credentials")
    return errors


def bump_version(root: Path, new_version: str) -> list[Path]:
    """Synchronize new SemVer version across pyproject.toml and all manifests."""
    if not SEMVER_RE.match(new_version):
        raise ValueError(f"Invalid SemVer version: {new_version}")

    updated: list[Path] = []
    pyproject = root / "pyproject.toml"
    py_text = pyproject.read_text(encoding="utf-8")
    new_py_text, count = re.subn(
        r'^(version\s*=\s*")[^"]+(")',
        rf"\g<1>{new_version}\g<2>",
        py_text,
        count=1,
        flags=re.MULTILINE,
    )
    if count != 1:
        raise RuntimeError("Could not update version in pyproject.toml")
    pyproject.write_bytes(new_py_text.encode("utf-8"))
    updated.append(pyproject)

    manifest_files = [
        "plugin.json",
        ".antigravity-plugin/plugin.json",
        ".claude-plugin/plugin.json",
        ".claude-plugin/marketplace.json",
        ".cursor-plugin/plugin.json",
        ".codex-plugin/plugin.json",
        ".github/plugin/marketplace.json",
        "gemini-extension.json",
    ]
    for rel in manifest_files:
        path = root / rel
        data = json.loads(path.read_text(encoding="utf-8"))
        if "version" in data:
            data["version"] = new_version
        if isinstance(data.get("metadata"), dict) and "version" in data["metadata"]:
            data["metadata"]["version"] = new_version
        if isinstance(data.get("plugins"), list):
            for entry in data["plugins"]:
                if isinstance(entry, dict) and entry.get("name") == EXPECTED_PLUGIN_NAME:
                    entry["version"] = new_version
        path.write_bytes((json.dumps(data, indent=2) + "\n").encode("utf-8"))
        updated.append(path)
    return updated


def _collect_distributable_files(root: Path) -> list[tuple[Path, str]]:
    """Collect deterministic sorted (abs_path, archive_rel_path) tuples for packaging."""
    collected: list[tuple[Path, str]] = []
    for entry in DISTRIBUTABLE_PATHS:
        target = root / entry
        if target.is_file():
            collected.append((target, entry))
        elif target.is_dir():
            for child in sorted(target.rglob("*")):
                if child.is_file():
                    rel = child.relative_to(root).as_posix()
                    collected.append((child, rel))
    return sorted(collected, key=lambda item: item[1])


class _UniqueKeySafeLoader(yaml.SafeLoader):
    """YAML SafeLoader that rejects duplicate mapping keys."""


def _construct_unique_mapping(
    loader: yaml.SafeLoader, node: yaml.nodes.MappingNode, deep: bool = False
) -> dict[Any, Any]:
    """Raise ValueError when duplicate keys appear in a YAML mapping."""
    mapping: dict[Any, Any] = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in mapping:
            raise yaml.constructor.ConstructorError(
                "while constructing a mapping",
                node.start_mark,
                f"found duplicate key {key!r}",
                key_node.start_mark,
            )
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping


_UniqueKeySafeLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,
    _construct_unique_mapping,
)


def validate_yaml_files(root: Path) -> list[str]:
    """Validate all tracked YAML files for syntax and duplicate keys."""
    errors: list[str] = []
    for path in _iter_repo_files(root):
        if path.suffix.lower() not in {".yml", ".yaml"}:
            continue
        rel = path.relative_to(root).as_posix()
        try:
            text = path.read_text(encoding="utf-8")
            list(yaml.load_all(text, Loader=_UniqueKeySafeLoader))
        except (yaml.YAMLError, UnicodeDecodeError) as exc:
            errors.append(f"{rel}: invalid YAML ({exc})")
    return errors


def verify_release_tag(root: Path, tag: str) -> str:
    """Verify release tag matches pyproject.toml, manifests, and CHANGELOG.md; return notes."""
    if not tag.startswith("v"):
        raise ValueError(f"Release tag '{tag}' must start with 'v'")
    version = tag[1:]
    if not SEMVER_RE.match(version):
        raise ValueError(f"Release tag '{tag}' does not contain a valid SemVer version")
    proj_ver = _project_version(root)
    if proj_ver != version:
        raise ValueError(f"Release tag version '{version}' != pyproject.toml '{proj_ver}'")
    manifest_errs = validate_manifests(root)
    if manifest_errs:
        raise ValueError("Manifest validation failed:\n" + "\n".join(manifest_errs))

    changelog = root / "CHANGELOG.md"
    cl_text = changelog.read_text(encoding="utf-8")
    pattern = re.compile(
        rf"^## \[{re.escape(version)}\] - \d{{4}}-\d{{2}}-\d{{2}}\n(.*?)(?=\n## \[|\Z)",
        re.MULTILINE | re.DOTALL,
    )
    match = pattern.search(cl_text)
    if not match:
        raise ValueError(f"CHANGELOG.md missing dated section '## [{version}] - YYYY-MM-DD'")
    notes = match.group(1).strip()
    if not notes:
        raise ValueError(f"CHANGELOG.md section for [{version}] is empty")
    return notes + "\n"


def audit_archive_names(names: list[str]) -> list[str]:
    """Verify release archive contains required files and zero dev/secret leaks."""
    errors: list[str] = []
    required = {
        "LICENSE",
        "NOTICE",
        "README.md",
        "assets/logo.svg",
        "plugin.json",
        "gemini-extension.json",
        ".antigravity-plugin/plugin.json",
        ".claude-plugin/plugin.json",
        ".claude-plugin/marketplace.json",
        ".cursor-plugin/plugin.json",
        ".cursor-plugin/marketplace.json",
        ".codex-plugin/plugin.json",
        CODEX_MARKETPLACE,
        ".github/plugin/marketplace.json",
    }
    name_set = set(names)
    for req in sorted(required):
        if req not in name_set:
            errors.append(f"Archive missing required file: {req}")
    if not any(n.startswith("skills/") and n.endswith("/SKILL.md") for n in names):
        errors.append("Archive contains no skills/*/SKILL.md files")
    for n in names:
        if n.startswith(".agents/") and n != CODEX_MARKETPLACE:
            errors.append(f"Archive contains unexpected .agents entry: {n}")
        for bad in FORBIDDEN_ARCHIVE_PATTERNS:
            if bad in n or n.endswith(bad):
                errors.append(f"Archive contains forbidden dev/secret path: {n}")
    return errors


def _build_spdx_sbom(version: str, files: list[tuple[Path, str]]) -> dict[str, Any]:
    """Build a deterministic SPDX 2.3 JSON SBOM describing distributable files."""
    spdx_files: list[dict[str, Any]] = []
    for idx, (abs_path, rel) in enumerate(files, start=1):
        digest = sha256(abs_path.read_bytes()).hexdigest()
        spdx_files.append(
            {
                "fileName": rel,
                "SPDXID": f"SPDXRef-File-{idx}",
                "checksums": [{"algorithm": "SHA256", "checksumValue": digest}],
                "licenseConcluded": EXPECTED_LICENSE,
                "copyrightText": "Copyright 2026 Jetzed",
            }
        )
    return {
        "spdxVersion": "SPDX-2.3",
        "dataLicense": "CC0-1.0",
        "SPDXID": "SPDXRef-DOCUMENT",
        "name": f"canon-{version}",
        "documentNamespace": f"https://github.com/jetzed/canon/spdx/canon-{version}",
        "creationInfo": {
            "created": "2026-01-01T00:00:00Z",
            "creators": ["Organization: Jetzed", "Tool: canon-packager-1.0"],
        },
        "packages": [
            {
                "name": EXPECTED_PLUGIN_NAME,
                "SPDXID": "SPDXRef-Package-canon",
                "versionInfo": version,
                "downloadLocation": f"{EXPECTED_REPOSITORY}/releases/tag/v{version}",
                "supplier": "Organization: Jetzed",
                "licenseConcluded": EXPECTED_LICENSE,
                "licenseDeclared": EXPECTED_LICENSE,
                "copyrightText": "Copyright 2026 Jetzed",
                "filesAnalyzed": True,
                "hasFiles": [entry["SPDXID"] for entry in spdx_files],
            }
        ],
        "files": spdx_files,
        "relationships": [
            {
                "spdxElementId": "SPDXRef-DOCUMENT",
                "relatedSpdxElement": "SPDXRef-Package-canon",
                "relationshipType": "DESCRIBES",
            }
        ],
    }


def build_and_audit_package(root: Path, out_dir: Path) -> tuple[Path, Path, Path, Path]:
    """Create reproducible archives and SPDX SBOM, audit contents, write checksums."""
    version = _project_version(root)
    if not version:
        raise RuntimeError("Cannot determine project version from pyproject.toml")
    out_dir.mkdir(parents=True, exist_ok=True)
    files = _collect_distributable_files(root)
    prefix = f"canon-{version}"
    tgz_path = out_dir / f"{prefix}.tar.gz"
    zip_path = out_dir / f"{prefix}.zip"
    sbom_path = out_dir / f"{prefix}.spdx.json"
    sums_path = out_dir / "SHA256SUMS.txt"

    with tarfile.open(tgz_path, "w:gz") as tf:
        for abs_path, rel in files:
            info = tf.gettarinfo(str(abs_path), arcname=f"{prefix}/{rel}")
            info.uid = 0
            info.gid = 0
            info.uname = "root"
            info.gname = "root"
            info.mtime = 0
            info.mode = 0o755 if rel.endswith(".sh") else 0o644
            with abs_path.open("rb") as fh:
                tf.addfile(info, fh)

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for abs_path, rel in files:
            zinfo = zipfile.ZipInfo(f"{prefix}/{rel}", date_time=(2026, 1, 1, 0, 0, 0))
            zinfo.external_attr = (0o755 if rel.endswith(".sh") else 0o644) << 16
            zf.writestr(zinfo, abs_path.read_bytes())

    with tarfile.open(tgz_path, "r:gz") as tf:
        tgz_rel_names = [m.name.removeprefix(f"{prefix}/") for m in tf.getmembers()]
    with zipfile.ZipFile(zip_path, "r") as zf:
        zip_rel_names = [n.removeprefix(f"{prefix}/") for n in zf.namelist()]

    audit_errs = audit_archive_names(tgz_rel_names) + audit_archive_names(zip_rel_names)
    if audit_errs:
        raise RuntimeError("Archive audit failed:\n" + "\n".join(audit_errs))

    sbom_doc = _build_spdx_sbom(version, files)
    sbom_path.write_bytes((json.dumps(sbom_doc, indent=2) + "\n").encode("utf-8"))

    lines: list[str] = []
    for artifact in (tgz_path, zip_path, sbom_path):
        digest = sha256(artifact.read_bytes()).hexdigest()
        lines.append(f"{digest}  {artifact.name}")
    sums_path.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
    return tgz_path, zip_path, sbom_path, sums_path
