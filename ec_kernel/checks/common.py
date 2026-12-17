"""Small helpers shared by the EC Kernel check modules."""

from __future__ import annotations

import re
from typing import Any, Iterable

from ..models import Context
from ..results import ModuleReport


def gap_slug(value: Any) -> str:
    """Make a safe, deterministic fragment for a case-gap id."""
    text = re.sub(r"[^A-Za-z0-9_.-]+", "-", str(value)).strip("-")
    return text or "item"


def duplicate_ids(items: Iterable[Any], key: str = "id") -> dict[str, list[int]]:
    """Return ids that appear more than once, mapped to their item indices."""
    seen: dict[str, list[int]] = {}
    for index, item in enumerate(items):
        if isinstance(item, dict) and item.get(key) is not None:
            seen.setdefault(str(item[key]), []).append(index)
    return {item_id: indices for item_id, indices in seen.items() if len(indices) > 1}


def require_holon(
    ctx: Context,
    report: ModuleReport,
    holon_id: Any,
    *,
    subject: str,
    path: str,
    role: str,
) -> str | None:
    """Check that *holon_id* names a declared holon; report ``DanglingHolonRef`` otherwise."""
    if holon_id is None or (isinstance(holon_id, str) and not holon_id.strip()):
        report.error(
            "DanglingHolonRef",
            subject,
            path,
            f"{role} is empty; it must name a declared holon.",
        )
        return None
    hid = str(holon_id)
    if hid not in ctx.holon_by_id:
        report.error(
            "DanglingHolonRef",
            subject,
            path,
            f"{role} {hid!r} is not a declared holon (declared: {sorted(ctx.holon_ids)}).",
        )
        return None
    return hid


def nonempty_list(value: Any) -> list[Any]:
    return value if isinstance(value, list) and value else []


def evidence_list(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    return [str(item) for item in value if isinstance(item, str) and item.strip()]
