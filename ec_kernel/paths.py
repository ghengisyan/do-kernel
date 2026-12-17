"""Filesystem locations for the alpha package.

The kernel is designed to run from a checkout with ``python -m ec_kernel``; the schema and
template live beside the package. If the package is installed without the repository data
files, ``schema`` and ``template`` commands report the missing path clearly rather than
silently inventing content.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

PACKAGE_DIR = Path(__file__).resolve().parent
REPO_ROOT = PACKAGE_DIR.parent
SCHEMA_PATH = REPO_ROOT / "schema" / "ec_payload.schema.json"
TEMPLATE_PATH = REPO_ROOT / "examples" / "ec" / "_template" / "payload.json"
REFERENCES_DIR = REPO_ROOT / "references" / "ec"
KEYWORDS_DOC_PATH = REFERENCES_DIR / "KEYWORDS.md"


class PayloadError(ValueError):
    """Raised when a payload or schema file cannot be loaded or parsed."""


def load_json(path: str | Path, *, what: str = "JSON file") -> Any:
    """Load a JSON document with a clear error message."""
    target = Path(path)
    if not target.exists():
        raise PayloadError(f"{what} not found: {target}")
    try:
        return json.loads(target.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:  # pragma: no cover - message quality only
        raise PayloadError(f"{what} is not valid JSON ({target}): {exc}") from exc
    except OSError as exc:  # pragma: no cover - environment dependent
        raise PayloadError(f"cannot read {what} ({target}): {exc}") from exc


def load_payload(path: str | Path) -> dict[str, Any]:
    """Load a payload and require a JSON object at the top level."""
    data = load_json(path, what="payload")
    if not isinstance(data, dict):
        raise PayloadError(f"payload must be a JSON object: {path}")
    return data


def load_template() -> dict[str, Any]:
    """Load the synthetic template payload shipped with the repository."""
    data = load_json(TEMPLATE_PATH, what="template payload")
    if not isinstance(data, dict):
        raise PayloadError(f"template payload must be a JSON object: {TEMPLATE_PATH}")
    return data
