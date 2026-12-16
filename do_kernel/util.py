from __future__ import annotations

import hashlib
import json
import re
import ssl
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Optional


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", errors="replace")).hexdigest()


def normalize_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def md_cell(value: Any, limit: int = 280) -> str:
    text = normalize_ws(str(value if value is not None else ""))
    text = text.replace("|", "\\|")
    if len(text) > limit:
        text = text[: limit - 1].rstrip() + "…"
    return text or "—"


def preview(text: str, limit: int = 240) -> str:
    text = normalize_ws(text)
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def extract_json(text: str) -> Any:
    """Extract the first JSON value from an LLM response.

    Accepts fenced code blocks and leading/trailing prose.
    """
    if not isinstance(text, str):
        raise ValueError("LLM response is not text")
    raw = text.strip()
    if raw.startswith("\ufeff"):
        raw = raw.lstrip("\ufeff")
    fence = re.search(r"```(?:json)?\s*(.*?)```", raw, re.S | re.I)
    candidates = [raw]
    if fence:
        candidates.insert(0, fence.group(1).strip())

    decoder = json.JSONDecoder()
    last_error: Optional[Exception] = None
    for candidate in candidates:
        for index, char in enumerate(candidate):
            if char not in "{[":
                continue
            try:
                value, _end = decoder.raw_decode(candidate, index)
                return value
            except Exception as exc:  # try the next possible start
                last_error = exc
    raise ValueError(f"Could not find valid JSON in response: {last_error}")


_TOKEN_RE = re.compile(r"[\w\u4e00-\u9fff]+", re.UNICODE)


def tokens(text: str) -> set[str]:
    return {t.lower() for t in _TOKEN_RE.findall(text or "") if t.strip()}


def jaccard(a: Iterable[str], b: Iterable[str]) -> float:
    sa, sb = set(a), set(b)
    if not sa and not sb:
        return 1.0
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def text_similarity(a: str, b: str) -> float:
    return jaccard(tokens(a), tokens(b))


def ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def shorten_block(text: str, max_chars: int) -> str:
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rstrip() + f"\n\n[TRUNCATED: {len(text) - max_chars} more characters omitted]"


def make_ssl_context() -> ssl.SSLContext:
    """Use certifi's CA bundle when available; fall back to Python defaults."""
    try:
        import certifi  # type: ignore

        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()
