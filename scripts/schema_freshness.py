"""Compare reviewed plugin schemas with their sources without updating the checkout."""

from __future__ import annotations

import re
from contextlib import closing
from hashlib import sha256
from http.client import HTTPException, HTTPSConnection
from pathlib import Path
from urllib.parse import urlsplit

# SchemaStore can lag behind the Codex manifest it describes.
CODEX_MANIFEST = (
    "https://raw.githubusercontent.com/openai/codex/main/codex-rs/plugin/src/manifest.rs"
)
CODEX_MANIFEST_SHA256 = "c65095113414f8f2a261ebf57faada52c8cdfe24a07baa46877afc914a81873e"
SOURCE_ROW = re.compile(r"^\| `([\w.-]+\.json)` \| `([^`]+)` \|", re.MULTILINE)
SOURCE_HOSTS = {"agent-plugins.org", "antigravity.google", "raw.githubusercontent.com"}


def schema_sources(vendor: Path) -> dict[str, str]:
    """Read the vendor registry; require one approved HTTPS source per file."""
    rows = SOURCE_ROW.findall((vendor / "README.md").read_text(encoding="utf-8"))
    sources = dict(rows)
    files = {path.name for path in vendor.glob("*.json")}
    if not files or len(rows) != len(sources) or files != sources.keys():
        raise ValueError("schemas/vendor/README.md must list every JSON file exactly once")
    for name, url in rows:
        parsed = urlsplit(url)
        if (
            parsed.scheme != "https"
            or parsed.netloc not in SOURCE_HOSTS
            or not parsed.path
            or parsed.query
            or parsed.fragment
        ):
            raise ValueError(f"{name}: expected an approved HTTPS source")
    return sources


def _upstream_digest(url: str) -> str:
    """Stream the response over TLS; redirects must be reviewed like other source changes."""
    parsed = urlsplit(url)
    with closing(HTTPSConnection(parsed.netloc, timeout=20)) as conn:
        conn.request("GET", parsed.path)
        with conn.getresponse() as response:
            if response.status != 200:
                raise OSError(f"HTTP {response.status}")
            digest = sha256()
            while chunk := response.read(65536):
                digest.update(chunk)
            return digest.hexdigest()


def check_schema_freshness(root: Path) -> list[str]:
    """Report all source changes separately from retrieval failures."""
    vendor = root / "schemas" / "vendor"
    try:
        sources = schema_sources(vendor)
    except (OSError, ValueError) as exc:
        return [str(exc)]

    checks = [
        (name, url, sha256((vendor / name).read_bytes()).hexdigest())
        for name, url in sources.items()
    ]
    checks.append(("Codex manifest.rs", CODEX_MANIFEST, CODEX_MANIFEST_SHA256))
    errors = []
    for name, url, expected in checks:
        try:
            actual = _upstream_digest(url)
        except (HTTPException, OSError) as exc:
            errors.append(f"{name}: cannot fetch {url}: {exc}")
            continue
        if expected != actual:
            errors.append(f"{name}: upstream changed at {url} (SHA-256 {expected} -> {actual})")
        else:
            print(f"Unchanged: {name}")
    return errors
