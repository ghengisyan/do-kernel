from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional
from urllib.parse import urlparse

from .prompts import PUBLIC_REPORT_SYSTEM, PUBLIC_REPORT_VERSION

REGISTER_REFERENCE_PATH = Path(__file__).resolve().parents[1] / "references" / "actuarial-constitutionalism.md"

INTERNAL_TERMS = [
    r"\b1L\b",
    r"\b2L\b",
    r"\b1P\b",
    r"\b2P\b",
    r"\bf6_Now\b",
    r"\bf4_Then\b",
    r"\bUnmarkedBoxShift\b",
    r"\bStrippedUnits\b",
    r"\bLawInflatedAs1P\b",
    r"\bUnfundedLiability\b",
    r"\bDO Kernel\b",
    r"\bDiscourse Ontology\b",
    r"\bECKernel\b",
    r"\brisk score\b",
    r"\bpayload\b",
    r"\bJSON\b",
    r"\bquadrant\b",
    r"\bbox[- ]shift\b",
    r"\brun-\d{8}",
    r"\bC\d+\b",
    r"\bT\d+\b",
]

AI_PHRASES = [
    "delve",
    "tapestry",
    "landscape",
    "pivotal",
    "moreover",
    "furthermore",
    "it is important to note",
    "it is worth noting",
    "in conclusion",
    "at its core",
    "the bottom line",
    "not just",
    "more than just",
    "navigate",
    "unpack",
    "underscores",
    "testament",
    "robust",
    "seamless",
    "transformative",
    "in today's",
    "realm",
    "profound",
    "unprecedented",
    "notably",
    "ultimately",
    "crucially",
    "significantly",
    "in summary",
    "this essay",
    "this report",
    "as we have seen",
    "let us",
    "it is clear that",
    "arguably",
]


@dataclass
class PublicReportResult:
    markdown: str
    issues: list[str] = field(default_factory=list)
    attempts: int = 1
    model: str = ""
    prompt_version: str = PUBLIC_REPORT_VERSION


def load_register_reference() -> str:
    if REGISTER_REFERENCE_PATH.is_file():
        return REGISTER_REFERENCE_PATH.read_text(encoding="utf-8-sig")
    return (
        "Actuarial Constitutionalism: treat rules as bets; legitimate authority requires "
        "the upside capturer to underwrite foreseeable failures; use the vocabulary of "
        "declared contract, actual contract, bounded units, confidence bound, named "
        "bottleneck, funded underwriter, unfunded liability, loss absorber, upside "
        "capturer, and sunset trigger."
    )


def _clean_text(text: str) -> str:
    text = (text or "").strip().replace("\r\n", "\n").replace("\r", "\n")
    if text.startswith("```"):
        lines = text.splitlines()
        if len(lines) >= 2 and lines[0].startswith("```") and lines[-1].strip() == "```":
            text = "\n".join(lines[1:-1]).strip()
    return text


def _link_urls(text: str) -> list[str]:
    return re.findall(r"\[[^\]]+\]\((https?://[^)\s]+)\)", text)


def _is_search_engine(url: str) -> bool:
    host = urlparse(url).netloc.lower()
    return any(
        host == term or host.endswith("." + term)
        for term in (
            "google.com",
            "bing.com",
            "duckduckgo.com",
            "search.yahoo.com",
            "yandex.com",
        )
    )


def extract_direct_links(markdown: str) -> list[dict[str, str]]:
    source: list[dict[str, str]] = []
    seen: set[str] = set()
    for label, url in re.findall(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", markdown):
        if url in seen or _is_search_engine(url):
            continue
        seen.add(url)
        source.append({"label": label.strip(), "url": url})
    return source


def format_source_links(source_links: Optional[list[dict[str, Any]]]) -> str:
    if not source_links:
        return "(no separate source index; use direct links embedded in the primary document)"
    lines: list[str] = []
    for item in source_links:
        if not isinstance(item, dict):
            continue
        url = str(item.get("url") or item.get("final_uri") or item.get("uri") or "").strip()
        if not url:
            continue
        label = str(item.get("label") or item.get("source_id") or item.get("title") or "").strip()
        title = str(item.get("title") or "").strip()
        if title and label and label != title:
            display = f"{label} — {title}"
        else:
            display = label or title or url
        lines.append(f"- {display}: {url}")
    return "\n".join(lines) if lines else "(no direct source URLs were supplied)"


def _user_prompt(
    primary_markdown: str,
    *,
    title_hint: Optional[str],
    source_links: Optional[list[dict[str, Any]]],
) -> str:
    parts = [
        "Rewrite the following internal primary document as the public report described in the system prompt.",
        "",
        "Requirements reminder: one title line, then continuous paragraphs only; use inline links to direct sources; no section labels, lists, tables, or internal tool jargon; thesis, support, conclusion in the natural flow; write as a careful human essayist.",
    ]
    if title_hint:
        parts.append(f"\nUse this title if it works: {title_hint}")
    parts.extend(
        [
            "",
            "DIRECT SOURCE LINK INDEX:",
            format_source_links(source_links),
            "",
            "PRIMARY DOCUMENT (internal; translate its jargon, preserve its facts):",
            "<<<PRIMARY",
            primary_markdown.strip(),
            "PRIMARY>>>",
        ]
    )
    return "\n".join(parts)


def validate_public_report(markdown: str) -> list[str]:
    text = _clean_text(markdown)
    issues: list[str] = []
    if not text:
        return ["empty report"]

    lines = text.splitlines()
    nonempty = [(i, line) for i, line in enumerate(lines) if line.strip()]
    if not nonempty:
        return ["empty report"]
    first_index, first_line = nonempty[0]
    if not first_line.startswith("# "):
        issues.append("the first line must be a single '# ' title")
    for index, line in enumerate(lines):
        if re.match(r"^\s{0,3}#{1,6}\s", line):
            if index != first_index or not line.startswith("# "):
                issues.append("only one title heading is allowed; no section headings")
                break
    if len([line for line in lines if line.startswith("# ")]) > 1:
        issues.append("more than one title heading")
    if re.search(r"(?m)^\s*(?:[-*+]|\d+[.)])\s+\S", text):
        issues.append("bulleted or numbered lists are not allowed")
    if re.search(r"(?m)^\s*\|", text):
        issues.append("tables are not allowed")
    if "```" in text:
        issues.append("code fences are not allowed")
    if re.search(r"(?m)^\s*>\s?", text):
        issues.append("blockquotes are not allowed")

    # Paragraph count after the title.
    body = "\n".join(lines[first_index + 1 :]).strip()
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
    if len(paragraphs) < 2:
        issues.append("the report must contain multiple paragraphs")

    urls = _link_urls(text)
    direct = [u for u in urls if not _is_search_engine(u)]
    if len(direct) < 2:
        issues.append("the report needs inline links to direct source material")
    if any(_is_search_engine(u) for u in urls):
        issues.append("search-engine result links must not be used as citations")

    # Remove link targets before checking prose for internal identifiers.
    prose = re.sub(r"\]\([^)]+\)", "]", text)
    for pattern in INTERNAL_TERMS:
        if re.search(pattern, prose, flags=re.IGNORECASE if pattern.startswith(r"\b") else 0):
            issues.append(f"internal or legacy term found: {pattern}")
    if re.search(r"\bLean\b", prose):
        issues.append("internal or legacy term found: Lean")
    lowered = prose.lower()
    found_ai = [phrase for phrase in AI_PHRASES if phrase in lowered]
    if found_ai:
        issues.append("AI-style phrases found: " + ", ".join(found_ai))

    words = re.findall(r"\b[\w'-]+\b", text)
    if len(words) < 300:
        issues.append("report is too short")
    if len(words) > 2600:
        issues.append("report is too long")
    return issues


def generate_public_report(
    primary_markdown: str,
    *,
    llm,
    title_hint: Optional[str] = None,
    source_links: Optional[list[dict[str, Any]]] = None,
    max_attempts: int = 2,
    temperature: float = 0.6,
) -> PublicReportResult:
    register_reference = load_register_reference()
    system = (
        PUBLIC_REPORT_SYSTEM
        + "\n\n--- REGISTER REFERENCE (vocabulary and standards only; not case facts) ---\n"
        + register_reference
    )
    base_user = _user_prompt(primary_markdown, title_hint=title_hint, source_links=source_links)
    current_user = base_user
    last_text = ""
    last_issues: list[str] = ["report generation failed"]
    attempts = 0
    for attempt in range(1, max(1, max_attempts) + 1):
        attempts = attempt
        raw = llm.complete(
            system,
            current_user,
            json_mode=False,
            temperature=temperature,
        )
        text = _clean_text(raw)
        issues = validate_public_report(text)
        last_text, last_issues = text, issues
        if not issues:
            return PublicReportResult(
                markdown=text,
                issues=[],
                attempts=attempt,
                model=getattr(llm, "model", ""),
            )
        if attempt < max_attempts:
            current_user = (
                base_user
                + "\n\n=== PREVIOUS DRAFT ===\n"
                + text[:18000]
                + "\n\n=== FIX THESE PROBLEMS AND RETURN THE COMPLETE REPORT AGAIN ==="
                + "\n"
                + "\n".join(f"- {issue}" for issue in issues)
                + "\n\nKeep the same facts and links. Do not add commentary outside the report."
            )
    return PublicReportResult(
        markdown=last_text,
        issues=last_issues,
        attempts=attempts,
        model=getattr(llm, "model", ""),
    )
