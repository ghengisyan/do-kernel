from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional
from urllib.parse import urlparse

from .prompts import PUBLIC_REPORT_SYSTEM, PUBLIC_REPORT_VERSION

REGISTER_REFERENCE_PATH = Path(__file__).resolve().parents[1] / "references" / "actuarial-constitutionalism.md"
PHILOSOPHY_BRIEF_PATH = Path(__file__).resolve().parents[1] / "references" / "PHILOSOPHY_BRIEF.md"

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

# Antithetical templates that critics flagged in the v0 reports. The pattern is
# anchored on the repeated noun ("problem", "question", "issue") so ordinary
# contrasts such as "the gap is not a communication problem. It is an unfunded
# liability." are left alone. The prompt already forbids the broader family.
ANTITHETICAL_TEMPLATES = [
    re.compile(
        r"\b(?:is|was|are|were)(?:n't|\s+(?:never|not))\s+(?:the\s+)?"
        r"(problem|question|issue)\b[^.!?;:]{0,80}[.!?;:]\s*(?:the\s+)?\1\s+(?:is|was|lies)\b",
        re.IGNORECASE,
    ),
]

# Audit-structure leakage: the reader should see an argument about the case, not
# the analyst's working structure. Patterns are narrow on purpose: "H100" GPUs,
# "H2 2026", "P0 incident", "a legal brief", and "the audit does not decide" are
# ordinary uses and are left alone.
AUDIT_LEAKAGE_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\ball\s+(?:five|four|three|two|six|\d+)\s+(?:welfare\s+)?positions\b", re.IGNORECASE), "all N positions"),
    (re.compile(r"\bthe\s+(?:five|four|three|six|\d+)\s+(?:welfare\s+)?positions\b", re.IGNORECASE), "the N positions"),
    (re.compile(r"\bthe\s+(?:first|second|third|fourth|fifth|sixth|seventh|\d+(?:st|nd|rd|th))\s+(?:welfare\s+)?position\b", re.IGNORECASE), "ordinal position"),
    (re.compile(r"\bposition\s+#?\d+\b", re.IGNORECASE), "numbered position"),
    (re.compile(r"\bwelfare\s+positions\b", re.IGNORECASE), "welfare positions"),
    (re.compile(r"\breport\s+brief\b", re.IGNORECASE), "report brief"),
    (re.compile(r"\bthe\s+brief\s+(?:says|states|shows|lists|flags|records|notes|asks)\b", re.IGNORECASE), "brief reference"),
    (re.compile(r"\bthe\s+coordination\s+(?:layer|audit)\b", re.IGNORECASE), "coordination layer"),
    (re.compile(r"\bthe\s+audit\s+(?:process|pipeline|output)\b", re.IGNORECASE), "audit process"),
    (re.compile(r"\bthe\s+audit'?s\s+(?:findings|verdict|output|method|process|structure|questions)\b", re.IGNORECASE), "audit findings"),
    (re.compile(r"\b(?:the|this)\s+extraction\s+(?:pipeline|pass|stage|layer|step)\b", re.IGNORECASE), "extraction pipeline"),
    (re.compile(r"\bthe\s+(?:validator|rubric)\b", re.IGNORECASE), "audit machinery"),
    (re.compile(r"\bthe\s+kernel\s+(?:found|flags|reports|checks|surfaces|does not|routed|shows)\b", re.IGNORECASE), "kernel"),
    (re.compile(r"\bkernel'?s\s+(?:accounting|verdict|output|report|findings|questions)\b", re.IGNORECASE), "kernel accounting"),
    (re.compile(r"\b(?:DO|Lean)\s+kernel\b", re.IGNORECASE), "kernel"),
]

# Bare coordination ids (H0, X0, P0) are caught with small, explicit exemptions so
# ordinary tokens are not over-banned: Nvidia H100/H20 GPUs, "H2 2026" (second half
# of a year), hydrogen H2, "P0 incident" / "P0 priority", and product names "X1 model".
_COORDINATION_ID_ROLE = re.compile(
    r"\b(?:holon|contradiction|promise|buyer\s+of\s+last\s+resort|residual\s+bearer)\s+"
    r"(?:id\s+)?([HXP]\d+)\b",
    re.IGNORECASE,
)
_COORDINATION_ID_PAREN = re.compile(r"\(([HXP]\d+)\)")
_COORDINATION_ID_BARE = re.compile(r"\b([HXP])([0-9])\b")
_GPU_LIKE_TOKENS = {"H10", "H20", "H40", "H100", "H200", "H800"}
_P_OPERATIONAL_WORDS = {
    "incident",
    "incidents",
    "priority",
    "alert",
    "alerts",
    "outage",
    "outages",
    "severity",
    "ticket",
    "tickets",
    "bug",
    "bugs",
    "pager",
    "on-call",
    "oncall",
    "escalation",
    "escalations",
    "escalate",
    "escalated",
    "escalating",
    "sev0",
    "sev1",
}
_X_PRODUCT_FOLLOW = {
    "model",
    "models",
    "chip",
    "chips",
    "series",
    "console",
    "consoles",
    "generation",
    "phone",
    "gpu",
    "gpus",
    "cpu",
    "cpus",
}
_X_PRODUCT_PRECEDE = {"model", "grok", "spacex", "tesla", "project", "series"}
_H_HALF_YEAR_FOLLOW = {
    "outlook",
    "results",
    "earnings",
    "revenue",
    "sales",
    "forecast",
    "quarter",
    "half",
    "period",
    "season",
    "guidance",
    "budget",
    "spending",
    "demand",
    "growth",
    "inflation",
    "gdp",
    "report",
    "reports",
    "figures",
    "numbers",
    "performance",
    "plan",
    "target",
    "estimate",
    "projection",
}
_H_HYDROGEN_FOLLOW = {
    "production",
    "fuel",
    "molecule",
    "economy",
    "supply",
    "storage",
    "electrolysis",
    "infrastructure",
    "market",
    "vehicle",
    "bus",
    "truck",
    "fleet",
    "power",
    "combustion",
    "pipeline",
    "plant",
    "plants",
}


@dataclass
class PublicReportResult:
    markdown: str
    issues: list[str] = field(default_factory=list)
    attempts: int = 1
    model: str = ""
    prompt_version: str = PUBLIC_REPORT_VERSION
    input_mode: str = "primary"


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


def load_philosophy_brief() -> str:
    """Load the operational philosophy framework attached to the report writer."""
    if PHILOSOPHY_BRIEF_PATH.is_file():
        return PHILOSOPHY_BRIEF_PATH.read_text(encoding="utf-8-sig")
    return (
        "A report carries three lenses: (1) the holarchy: lower holons constitute higher "
        "ones, which in return coordinate and protect them; ask what each level provides "
        "and whether the higher level leaves the lower more capable; (2) the De-Yi loop: "
        "authority is earned by performance, tested by functional substitution (what breaks "
        "for the lower rungs if this level is removed?), upward accountability (can the "
        "centre thrive while the lower rungs suffer?), and nesting (does the higher level "
        "enable or suppress lower-level capacity?); (3) the coordination ledger: what was "
        "promised, by whom, to whom, over what horizon, what was redeemed or defaulted, and "
        "who carried the residual. A buyer of last resort closes a contradiction by a rule, "
        "transfer, or mechanism; it is not automatically a loss absorber, residual bearer, "
        "or funded underwriter. Unknown is not failure; do not claim a bond or mechanism "
        "exists without evidence; a price or valuation is not delivered coordination."
    )


def build_report_system_prompt(*, brief_mode: bool = False) -> str:
    """Compose the writer's system prompt with the philosophy brief and AC register.

    Actuarial Constitutionalism supplies the public vocabulary for the repair; the
    philosophy brief supplies the questions the report has to carry. Neither is a
    source for case facts, and the brief (when present) is the analysis to render.
    """
    parts = [PUBLIC_REPORT_SYSTEM.strip()]
    philosophy = load_philosophy_brief().strip()
    if philosophy:
        parts.append(
            "--- PHILOSOPHY BRIEF (framework questions and cautions; not case facts) ---\n"
            + philosophy
        )
    register = load_register_reference().strip()
    if register:
        parts.append(
            "--- ACTUARIAL CONSTITUTIONALISM REGISTER (public vocabulary for the repair; "
            "not the whole theory and not case facts) ---\n"
            + register
        )
    if not brief_mode:
        parts.append(
            "--- LEGACY INPUT NOTE ---\n"
            "No approved report brief was supplied. Treat the primary working document as a "
            "limited record. Use only the framework questions that document can support; do "
            "not invent a coordination layer, a promise ledger, a buyer of last resort, or "
            "test outcomes the record does not contain. Where the record cannot answer a "
            "question, the essay should say so in plain language and stay within what it can "
            "support."
        )
    return "\n\n".join(parts)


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
    document: str,
    *,
    title_hint: Optional[str],
    source_links: Optional[list[dict[str, Any]]],
    brief_mode: bool,
) -> str:
    if brief_mode:
        opening = (
            "Render the approved report brief below as the public report described in the "
            "system prompt. Carry the coordination problem, the levels, what was promised "
            "and what was redeemed or left open, the tests (or their explicit Unknowns), "
            "the buyer of last resort distinct from the loss absorber and the funded "
            "underwriter, and the limits, in plain language."
        )
    else:
        opening = (
            "Rewrite the internal primary document below as the public report described in "
            "the system prompt. This is a legacy working document with no approved report "
            "brief: do not invent coordination analysis it does not contain."
        )
    parts = [opening, "", "Requirements reminder: one title line, then the byline line 'By Kairos Vale', then continuous paragraphs only; use inline links to direct sources; no section labels, lists, tables, or internal tool/audit vocabulary; thesis, support, and conclusion in the natural flow; write as a careful human essayist. End with a horizontal rule and the exact Kairos Vale fictional-AI-author disclosure footer from the system prompt (including 'AI can make mistakes' and the GitHub repo link). Do not turn Unknown into failure, do not invent a bond or mechanism, and do not assert universal negatives the material does not support."]
    if title_hint:
        parts.append(f"\nUse this title if it works: {title_hint}")
    if source_links:
        link_index = format_source_links(source_links)
    elif brief_mode:
        link_index = (
            "(no separate source index supplied; use the direct source URLs in the brief's "
            "source map and turn them into inline Markdown links)"
        )
    else:
        link_index = format_source_links(source_links)
    parts.extend(
        [
            "",
            "DIRECT SOURCE LINK INDEX:",
            link_index,
            "",
        ]
    )
    if brief_mode:
        parts.extend(
            [
                "APPROVED REPORT BRIEF (internal analysis; render its facts, preserve its Unknowns and role distinctions):",
                "<<<BRIEF",
                document.strip(),
                "BRIEF>>>",
            ]
        )
    else:
        parts.extend(
            [
                "PRIMARY DOCUMENT (internal; legacy working paper without a coordination layer; translate its jargon, preserve its facts):",
                "<<<PRIMARY",
                document.strip(),
                "PRIMARY>>>",
            ]
        )
    return "\n".join(parts)


def _coordination_id_leaks(prose: str) -> list[str]:
    """Return coordination ids (H0, X0, P0) that leaked into the public prose.

    Exemptions keep ordinary tokens such as Nvidia H100/H20 GPUs, "H2 2026",
    hydrogen H2, "P0 incident", and product names like "X1 model" from being
    flagged. Role-prefixed ids ("holon H2") are always treated as leaks.
    """
    tokens: list[str] = []

    def add(token: str) -> None:
        token = token.upper()
        if token and token not in tokens:
            tokens.append(token)

    for match in _COORDINATION_ID_ROLE.finditer(prose):
        add(match.group(1))
    for match in _COORDINATION_ID_PAREN.finditer(prose):
        token = match.group(1).upper()
        if token not in _GPU_LIKE_TOKENS:
            add(token)
    for match in _COORDINATION_ID_BARE.finditer(prose):
        prefix, digit = match.group(1).upper(), match.group(2)
        token = prefix + digit
        start, end = match.span()
        before = prose[max(0, start - 60) : start].lower()
        after = prose[end : end + 80].lower()
        if prefix == "H":
            if digit in {"1", "2"}:
                if re.match(r"\s*(?:fy\s*)?(?:19|20)\d{2}\b", after):
                    continue
                if re.match(r"\s*[-/]?\s*(?:19|20)\d{2}\b", after):
                    continue
                if re.match(r"\s*'\d{2}\b", after):
                    continue
                half_year = re.match(r"[\s\-–—]+([a-z][a-z-]*)", after)
                if half_year and half_year.group(1) in _H_HALF_YEAR_FOLLOW:
                    continue
            if digit == "2":
                if re.search(r"(?:green|liquid|blue|gray|grey|hydrogen|clean|renewable)\s+$", before):
                    continue
                follow = re.match(r"[\s\-–—]+([a-z][a-z-]*)", after)
                if follow and follow.group(1) in _H_HYDROGEN_FOLLOW:
                    continue
        elif prefix == "P":
            if digit in {"0", "1", "2", "3"}:
                follow = re.match(r"[\s\-–—]+([a-z][a-z-]*)", after)
                if follow and follow.group(1) in _P_OPERATIONAL_WORDS:
                    continue
                context = before[-80:] + " " + after
                if any(
                    re.search(rf"\b{re.escape(word)}\b", context)
                    for word in _P_OPERATIONAL_WORDS
                ):
                    continue
        elif prefix == "X":
            follow = re.match(r"[\s\-–—]+([a-z][a-z-]*)", after)
            if follow and follow.group(1) in _X_PRODUCT_FOLLOW:
                continue
            precede = re.search(r"([a-z]+)\s+$", before)
            if precede and precede.group(1) in _X_PRODUCT_PRECEDE:
                continue
        add(token)
    return tokens


def _antithetical_issues(prose: str) -> list[str]:
    issues: list[str] = []
    for pattern in ANTITHETICAL_TEMPLATES:
        for match in pattern.finditer(prose):
            snippet = " ".join(match.group(0).split())
            issue = f'antithetical template found: "{snippet}"'
            if issue not in issues:
                issues.append(issue)
    return issues


def _audit_leakage_issues(prose: str) -> list[str]:
    issues: list[str] = []
    seen: set[str] = set()
    for pattern, label in AUDIT_LEAKAGE_PATTERNS:
        for match in pattern.finditer(prose):
            if label in seen:
                continue
            seen.add(label)
            snippet = " ".join(match.group(0).split())
            issues.append(f'audit-structure leakage found: {label} ("{snippet}")')
    return issues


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
    for token in _coordination_id_leaks(prose):
        issues.append(f"internal or legacy term found: coordination ID ({token})")
    if re.search(r"\bLean\b", prose):
        issues.append("internal or legacy term found: Lean")
    issues.extend(_audit_leakage_issues(prose))
    issues.extend(_antithetical_issues(prose))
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


def _generate_report(
    document: str,
    *,
    llm,
    title_hint: Optional[str] = None,
    source_links: Optional[list[dict[str, Any]]] = None,
    max_attempts: int = 2,
    temperature: float = 0.6,
    brief_mode: bool = False,
) -> PublicReportResult:
    system = build_report_system_prompt(brief_mode=brief_mode)
    base_user = _user_prompt(
        document,
        title_hint=title_hint,
        source_links=source_links,
        brief_mode=brief_mode,
    )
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
                input_mode="brief" if brief_mode else "primary",
            )
        if attempt < max_attempts:
            keep = (
                "Keep the same facts and links. Do not add analysis outside the brief."
                if brief_mode
                else "Keep the same facts and links."
            )
            current_user = (
                base_user
                + "\n\n=== PREVIOUS DRAFT ===\n"
                + text[:18000]
                + "\n\n=== FIX THESE PROBLEMS AND RETURN THE COMPLETE REPORT AGAIN ==="
                + "\n"
                + "\n".join(f"- {issue}" for issue in issues)
                + f"\n\n{keep} Do not add commentary outside the report."
            )
    return PublicReportResult(
        markdown=last_text,
        issues=last_issues,
        attempts=attempts,
        model=getattr(llm, "model", ""),
        input_mode="brief" if brief_mode else "primary",
    )


def generate_public_report(
    primary_markdown: str = "",
    *,
    llm,
    title_hint: Optional[str] = None,
    source_links: Optional[list[dict[str, Any]]] = None,
    max_attempts: int = 2,
    temperature: float = 0.6,
    brief: Optional[str] = None,
) -> PublicReportResult:
    """Render the public report from a brief or from a legacy primary document.

    When ``brief`` is supplied it is the approved analysis and ``primary_markdown`` is
    ignored. Without a brief, the function keeps the legacy working-paper path so
    existing callers continue to work.
    """
    if brief is not None:
        return _generate_report(
            brief,
            llm=llm,
            title_hint=title_hint,
            source_links=source_links,
            max_attempts=max_attempts,
            temperature=temperature,
            brief_mode=True,
        )
    return _generate_report(
        primary_markdown,
        llm=llm,
        title_hint=title_hint,
        source_links=source_links,
        max_attempts=max_attempts,
        temperature=temperature,
        brief_mode=False,
    )


def generate_public_report_from_brief(
    brief_markdown: str,
    *,
    llm,
    title_hint: Optional[str] = None,
    source_links: Optional[list[dict[str, Any]]] = None,
    max_attempts: int = 2,
    temperature: float = 0.6,
) -> PublicReportResult:
    """Render the public essay from an internal report brief (the normal path).

    The writer receives the brief, the philosophy brief, and the Actuarial
    Constitutionalism register. Passing the brief as ``primary_markdown`` is the
    legacy path and does not attach the same rendering instructions.
    """
    return _generate_report(
        brief_markdown,
        llm=llm,
        title_hint=title_hint,
        source_links=source_links,
        max_attempts=max_attempts,
        temperature=temperature,
        brief_mode=True,
    )
