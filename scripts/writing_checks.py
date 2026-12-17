#!/usr/bin/env python3
"""Mechanical writing gate for an EC Kernel essay.

This is the repository's sanity-check gate, not a substitute for the independent critic or
the human legal/editorial review. It checks the public body for context-window leakage,
framework jargon, missing point and perspective, evidence/format problems, and thread
discipline. See ``writers/sanity-checks.md`` for the rubric and the human gates.

Run from the repository root:

    python scripts/writing_checks.py \
      --writer-note reports/ec-cases/<slug>/writer-note.md \
      --essay reports/ec-cases/<slug>/essay.md \
      --thread reports/ec-cases/<slug>/thread.md \
      --brief reports/ec-cases/<slug>/brief.md \
      --sources reports/ec-cases/<slug>/sources.json \
      --writer writers/lin-suwen.md \
      --out reports/ec-cases/<slug>/writing_checks.json

Exit 0 when no automatic failure is found; 1 when at least one automatic failure is found.
Review flags are reported but do not by themselves fail the gate.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

URL_RE = re.compile(r"https?://[^\s<>\"'\)\]]+", re.IGNORECASE)
MD_LINK_RE = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]+")
ID_RE = re.compile(
    r"\b(?:H|PM|CL|DY|MS|S|E|C|T|U|P)\d{1,3}\b"
)

JARGON: list[tuple[str, re.Pattern[str]]] = [
    ("holon", re.compile(r"\bholon(?:s|ic)?\b", re.I)),
    ("De-Yi", re.compile(r"\bde[- ]?yi\b", re.I)),
    ("德一", re.compile(r"德一")),
    ("pin mu", re.compile(r"\bpin[- ]?mu\b", re.I)),
    ("牝牡", re.compile(r"牝牡")),
    ("stability gradient", re.compile(r"\bstability gradient\b", re.I)),
    ("央化", re.compile(r"央化")),
    ("macrosystemic consensus", re.compile(r"\bmacrosystemic consensus\b", re.I)),
    ("macrosystemic", re.compile(r"\bmacrosystemic\b", re.I)),
    ("f-mode", re.compile(r"\bf\s*(?:\([0-7]\)|[0-7])(?!\w)", re.I)),
    ("selectee", re.compile(r"\bselectees?\b", re.I)),
    ("core selector", re.compile(r"\bcore selector\b", re.I)),
    ("because-field", re.compile(r"\bbecause[- ]?field\b", re.I)),
    ("SISO", re.compile(r"\bSISO\b", re.I)),
    ("现象/现实/理论/论理", re.compile(r"现象|现实|理论|论理")),
    ("The Duke Sees", re.compile(r"\b(?:what )?the duke sees\b", re.I)),
    ("EC Kernel", re.compile(r"\bec kernel\b", re.I)),
    ("payload", re.compile(r"\bpayloads?\b", re.I)),
    ("gap register", re.compile(r"\bgap register\b", re.I)),
    ("schema 0.2", re.compile(r"\bschema\s*0\.2\b", re.I)),
    ("f-cycle", re.compile(r"\bf[- ]?cycle\b", re.I)),
    ("nested stack", re.compile(r"\bnested stack\b", re.I)),
    ("f4-only", re.compile(r"\bf4[- ]only\b", re.I)),
    ("learning closure", re.compile(r"\blearning closure\b", re.I)),
    ("holarchy", re.compile(r"\bholarch(?:y|ies|ical)\b", re.I)),
    ("macro-organism", re.compile(r"\bmacro[- ]?organism\b", re.I)),
    ("dyad", re.compile(r"\bdyads?\b", re.I)),
    ("cybernetics", re.compile(r"\bcybernetic(?:s|al)?\b", re.I)),
    ("ontology", re.compile(r"\bontolog(?:y|ies|ical)\b", re.I)),
]

CONTEXT_FILE_TERMS = [
    "payload.json",
    "verify_result.json",
    "kernel_brief.md",
    "kernel_ledger.md",
    "brief.md",
    "sources.json",
    "notes.md",
    "timeline.md",
    "build_payload.py",
    "EC_KERNEL.md",
    "KEYWORDS.md",
    "F_STEPS.md",
    "sanity-checks.md",
    "staff.json",
    "ec_kernel",
    "kernel/ec",
    "kernel/ECKernel.lean",
    "writer-note.md",
]

PROCESS_TALK = [
    r"\bas i wrote\b",
    r"\bas i said (?:earlier|before|above)\b",
    r"\bin (?:a|my) previous (?:piece|essay|article|post|case)\b",
    r"\bwhen i built\b",
    r"\bthe payload (?:says|shows|has|records|gives)\b",
    r"\bthe kernel (?:proves|shows|found|says|finds|confirms)\b",
    r"\bthe framework (?:shows|reveals|proves|tells us)\b",
    r"\bthis analysis (?:uses|applies|draws on)\b",
    r"\bthe gap register\b",
    r"\bthe verifier\b",
    r"\bverify_result\b",
    r"\bthe brief says\b",
    r"\bper the brief\b",
    r"\bthe research (?:packet|notes)\b",
    r"\bthe EC (?:framework|kernel|method)\b",
    r"\bthe record proves\b",
]

PRIOR_CASES = [
    ("Japan", r"\bJapan(?:ese)?\b"),
    ("Ant Group", r"\bAnt Group\b"),
    ("Jack Ma", r"\bJack Ma\b"),
    ("Jensen", r"\bJensen(?:\s+Huang)?\b"),
    ("Liang", r"\b(?:Jacky )?Liang\b"),
]

AI_CADENCE = [
    r"\bdelv(?:e|ing|ed)\b",
    r"\btapestry\b",
    r"\blandscape\b",
    r"\bpivotal\b",
    r"\bit is worth noting\b",
    r"\bit is important to note\b",
    r"\bin conclusion\b",
    r"\bat its core\b",
    r"\bthe bottom line\b",
    r"\bnot just\b",
    r"\bmore than just\b",
    r"\bnavigat(?:e|ing|ed)\b",
    r"\bunpack(?:s|ing|ed)?\b",
    r"\bunderscor(?:e|es|ing|ed)\b",
    r"\btestament\b",
    r"\brobust\b",
    r"\bseamless\b",
    r"\btransformative\b",
    r"\bin today'?s\b",
    r"\brealm\b",
    r"\bprofound\b",
    r"\bunprecedented\b",
    r"\bnotably\b",
    r"\bultimately\b",
    r"\bcrucially\b",
    r"\bsignificantly\b",
    r"\bin summary\b",
    r"\bthis (?:essay|report)\b",
    r"\bas we have seen\b",
    r"\blet us\b",
    r"\bit is clear that\b",
    r"\barguably\b",
    r"\bmoreover\b",
    r"\bfurthermore\b",
    r"\ba testament to\b",
    r"\bnavigate the (?:complex|landscape)\b",
]

ANTITHETICAL_PATTERNS = [
    r"\bnot\s+(?:a|an|the)\s+[^.;!?]{1,80}?\bbut\s+(?:a|an|the|to)\b",
    r"\b(?:it|this|that)\s+is\s+not\s+[^.;!?]{1,80}?;\s*(?:it|this|that)\s+is\b",
    r"\b(?:it|this|that)\s+is\s+not\s+[^.;!?]{1,80}?\.\s*(?:It|This|That)\s+is\b",
    (
        r"\b(?:is|was|are|were)(?:n't|\s+(?:never|not))\s+(?:the\s+)?"
        r"(problem|question|issue)\b[^.!?;:]{0,80}[.!?;:]\s*(?:the\s+)?\1\s+(?:is|was|lies)\b"
    ),
    r"\b(?:the\s+)?question\s+is\s+not\b",
]

STOCK_SCAFFOLD_PATTERNS = [
    r"\bthe dramatic rival\b",
    r"\bthe quieter (?:rival|temptation)\b",
    r"\bcontains the episode in miniature\b",
    r"\bthe overlap of dates is why\b",
    r"\bthe record can answer a narrower set of questions\b",
    r"\ba boundary to be named\b",
    r"\bnot a riddle to be solved\b",
    r"\bthis is a claim about\b",
    r"\bthe pattern to keep in view\b",
]

QUOTED_SPAN_RE = re.compile(
    r'"[^"]*"|“[^”]*”|‘[^’]*’|`[^`]*`|(?<!\w)\'[^\']{1,80}\'(?!\w)'
)

DE_MONEY_PATTERNS = [
    (
        r"\bde\b(?![-\w])\s+(?:is|are|was|were|becomes?|means|equals?)\s+"
        r"(?:a\s+|an\s+|the\s+)?(?:currency|money|cash|coin|capital|credit|debt|ledger|account)\b"
    ),
    r"\b(?:currency|money|cash|coin)\s+of\s+de\b(?![-\w])",
    r"\bde\b(?![-\w])[- ](?:currency|money|cash|account|balance|ledger|debt|credit|price|market)\b",
    r"\b(?:account|balance|ledger|credit|debt|currency)\s+of\s+de\b(?![-\w])",
    (
        r"\b(?:priced?|prices|pricing|paid|pay|pays|paying|bought|buy|buys|selling|sold|sell|sells|"
        r"denominated|denominate)\s+(?:in\s+|with\s+|for\s+|of\s+|to\s+)?de\b(?![-\w])"
    ),
    r"\bde\b(?![-\w])\s+(?:is\s+)?(?:paid|bought|sold|priced|denominated|spent|owed)\b",
]

UNQUOTED_METAPHOR_RE = re.compile(r"\b(?:underwrit\w*|bills?|buyers? of last resort)\b", re.I)

STOPWORDS = set(
    """a an the and or but if then than that this these those with from into over under after before
    while when where what which who whom whose why how is are was were be been being am do does did
    done have has had will would shall should can could may might must not no nor only also just
    about above across against along among around at by for in of off on out per since through to
    toward up upon via as it its they them their there here we our you your he him his she her
    because so such other some any each every more most less many much few own same""".split()
)

REQUIRED_NOTE_SECTIONS: list[tuple[str, str]] = [
    ("thesis", "POINT_MISSING_THESIS"),
    ("perspective", "POINT_NO_PERSPECTIVE"),
    ("audience", "POINT_MISSING_SECTION"),
    ("stakes", "POINT_MISSING_SECTION"),
    ("what i am arguing against", "POINT_MISSING_SECTION"),
    ("what would change my mind", "POINT_NO_FALSIFIER"),
    ("anchor scene", "POINT_MISSING_SECTION"),
    ("what i will not claim", "POINT_MISSING_SECTION"),
]

NOTE_ALIASES: dict[str, tuple[str, ...]] = {
    "thesis": ("thesis", "the one-sentence thesis"),
    "perspective": ("perspective", "voice", "who is speaking"),
    "audience": ("audience", "reader"),
    "stakes": ("stakes", "what is at stake", "why it matters"),
    "what i am arguing against": (
        "what i am arguing against",
        "what i'm arguing against",
        "the conventional view",
        "opponent",
        "against",
    ),
    "what would change my mind": (
        "what would change my mind",
        "what might change my mind",
        "where i might be wrong",
        "what i might be wrong about",
        "falsifier",
        "falsifiers",
    ),
    "anchor scene": ("anchor scene", "anchor", "anchor receipt", "receipt"),
    "what i will not claim": (
        "what i will not claim",
        "what this will not claim",
        "limits",
        "not claim",
    ),
}


class Report:
    def __init__(self) -> None:
        self.failures: list[dict[str, Any]] = []
        self.flags: list[dict[str, Any]] = []
        self.checks: dict[str, Any] = {}

    def fail(self, code: str, detail: str, excerpt: str = "") -> None:
        self.failures.append({"code": code, "severity": "failure", "detail": detail, "excerpt": excerpt})

    def flag(self, code: str, detail: str, excerpt: str = "") -> None:
        self.flags.append({"code": code, "severity": "review", "detail": detail, "excerpt": excerpt})

    def to_json(self) -> dict[str, Any]:
        return {
            "passed": not self.failures,
            "failureCount": len(self.failures),
            "reviewFlagCount": len(self.flags),
            "failures": self.failures,
            "reviewFlags": self.flags,
            "checks": self.checks,
        }


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def read_json(path: Path) -> Any:
    return json.loads(read_text(path))


def strip_markdown(text: str) -> str:
    """Return text with markdown link targets removed but link text kept."""
    text = MD_LINK_RE.sub(lambda m: m.group(1), text)
    text = URL_RE.sub("", text)
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = re.sub(r"(\*\*|__|\*|_)(.*?)\1", r"\2", text)
    return text


def strip_quoted(text: str) -> str:
    """Remove quoted spans so analogy rules inspect the author's own unquoted prose."""
    return QUOTED_SPAN_RE.sub(" ", text)


def scan_de_money_style(text: str, *, where: str, report: Report) -> None:
    unquoted = strip_quoted(text)
    for pattern in DE_MONEY_PATTERNS:
        for match in re.finditer(pattern, unquoted, re.I):
            excerpt = unquoted[max(0, match.start() - 40) : match.end() + 40].replace("\n", " ")
            report.fail(
                "STYLE_DE_MONEY_CONFLATION",
                f"{where} equates de with money/currency/account language",
                excerpt.strip(),
            )
    for match in UNQUOTED_METAPHOR_RE.finditer(unquoted):
        excerpt = unquoted[max(0, match.start() - 40) : match.end() + 40].replace("\n", " ")
        report.flag(
            "STYLE_METAPHOR_UNQUOTED",
            f"{where} uses {match.group(0)!r} unquoted; quote it if it is an analogy, or confirm it is literal finance",
            excerpt.strip(),
        )


def collect_urls(text: str) -> list[str]:
    urls: list[str] = []
    for match in MD_LINK_RE.finditer(text):
        target = match.group(2).strip()
        if target.startswith(("http://", "https://")):
            urls.append(target)
    for match in URL_RE.finditer(text):
        urls.append(match.group(0))
    out: list[str] = []
    seen: set[str] = set()
    for url in urls:
        cleaned = url.strip().strip("<>").rstrip(".,;:")
        if cleaned not in seen:
            seen.add(cleaned)
            out.append(cleaned)
    return out


def collect_urls_from_json(data: Any) -> set[str]:
    blob = json.dumps(data, ensure_ascii=False)
    return {u.rstrip(".,;:") for u in URL_RE.findall(blob)}


def split_note_sections(text: str) -> dict[str, str]:
    sections: dict[str, str] = {}
    current: str | None = None
    buf: list[str] = []
    for line in text.splitlines():
        match = re.match(r"^\s{0,3}#{2,4}\s+(.+?)\s*$", line)
        if match:
            if current is not None:
                sections[current] = "\n".join(buf).strip()
            current = match.group(1).strip().lower()
            current = re.sub(r"[^a-z0-9' ]+", " ", current).strip()
            buf = []
        elif current is not None:
            buf.append(line)
    if current is not None:
        sections[current] = "\n".join(buf).strip()
    return sections


def find_note_section(sections: dict[str, str], key: str) -> str | None:
    aliases = NOTE_ALIASES.get(key, (key,))
    for alias in aliases:
        for heading, body in sections.items():
            if alias == heading:
                return body
    for alias in aliases:
        for heading, body in sections.items():
            if heading.startswith(("not ", "no ")):
                continue
            if alias in heading:
                return body
    return None


def sentence_terminator_count(text: str) -> int:
    # Ignore decimals/abbreviations; count sentence-ending punctuation runs.
    cleaned = re.sub(r"\b(?:Mr|Mrs|Ms|Dr|Prof|St|No|vs|etc|e\.g|i\.e)\.", "", text)
    cleaned = re.sub(r"\b\d+\.\d+\b", "0", cleaned)
    return len(re.findall(r"[.!?](?:\s|$)", cleaned.strip()))


def is_negated(text: str, start: int, window: int = 80) -> bool:
    prefix = text[max(0, start - window) : start].lower()
    return bool(
        re.search(
            r"\b(?:not|never|no|without|unproven|unconfirmed|cannot|can't|does not|do not|isn't|wasn't|hasn't|has not)\b",
            prefix,
        )
    )


def content_words(text: str) -> set[str]:
    words = re.findall(r"[a-z0-9][a-z0-9'\-]*", strip_markdown(text).lower())
    return {w for w in words if len(w) >= 4 and w not in STOPWORDS}


def extract_brief_thesis(brief: str) -> str:
    for line in brief.splitlines():
        match = re.search(r"one-sentence thesis[^\n]{0,30}?(?:[:：]|—|–|-)\s*(.+)$", line, re.I)
        if match:
            return match.group(1).strip().strip("*").strip()
    return ""


def check_brief_thesis(brief: str, note: str, report: Report) -> None:
    if re.search(r"\bOption\s+1\b", brief, re.I) or re.search(
        r"Possible points and perspectives|candidate one-sentence theses", brief, re.I
    ):
        report.fail(
            "BRIEF_MULTIPLE_THESES",
            "brief offers a menu of readings/options; it must carry one approved thesis",
        )
    brief_thesis = extract_brief_thesis(brief)
    if not brief_thesis:
        report.fail(
            "BRIEF_NO_SINGLE_THESIS",
            "brief has no extractable 'one-sentence thesis' line",
        )
        return
    note_sections = split_note_sections(note)
    note_thesis = (find_note_section(note_sections, "thesis") or "").strip()
    brief_words = content_words(brief_thesis)
    note_words = content_words(note_thesis)
    common = brief_words & note_words
    report.checks["brief_thesis_words"] = sorted(brief_words)
    report.checks["note_thesis_words"] = sorted(note_words)
    report.checks["thesis_overlap"] = sorted(common)
    if note_words and len(common) < 2:
        report.fail(
            "POINT_THESIS_DRIFT",
            "writer-note thesis does not restate the approved brief thesis",
        )
    elif note_words:
        union = brief_words | note_words
        if union and (len(common) / len(union)) < 0.12:
            report.flag(
                "POINT_THESIS_DRIFT",
                "writer-note thesis shares few substantive terms with the approved brief thesis; verify it is the same claim",
            )


def parse_thread(text: str) -> list[str]:
    items: list[str] = []
    current: list[str] | None = None
    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        match = re.match(r"^\s*(\d+)[.)]\s+(.*)$", line)
        if match is None:
            match = re.match(r"^\s*(?:post|POST)\s*(\d+)\s*[:.\-]\s*(.*)$", line)
        if match:
            if current is not None:
                items.append(" ".join(current).strip())
            current = [match.group(2).strip()]
        elif current is not None:
            stripped = line.strip()
            if stripped:
                current.append(stripped)
    if current is not None:
        items.append(" ".join(current).strip())
    if items:
        return items
    # Fallback: blocks separated by blank lines, ignoring title/heading lines.
    blocks = [b.strip() for b in re.split(r"\n\s*\n", text) if b.strip()]
    out: list[str] = []
    for block in blocks:
        if block.startswith("#"):
            continue
        clean = " ".join(line.strip() for line in block.splitlines() if not line.lstrip().startswith("#"))
        if clean:
            out.append(clean)
    return out


def estimate_thread_chars(post: str) -> int:
    def replace_link(match: re.Match[str]) -> str:
        label = match.group(1)
        return f"{label} {'x' * 23}"

    text = MD_LINK_RE.sub(replace_link, post)
    text = re.sub(r"\[ESSAY\]", "x" * 23, text)
    text = URL_RE.sub("x" * 23, text)
    return len(text.strip())


def scan_banned_terms(
    text: str, *, where: str, report: Report, allowed_terms: set[str]
) -> None:
    found: list[str] = []
    for name, pattern in JARGON:
        if name.lower() in allowed_terms:
            continue
        matches = [m for m in pattern.finditer(text)]
        if matches:
            found.append(name)
            excerpt = text[max(0, matches[0].start() - 30) : matches[0].end() + 30].replace("\n", " ")
            report.fail("JARGON_BANNED", f"{where} uses banned term {name!r}", excerpt.strip())
    report.checks[f"{where}_banned_terms"] = found


def writer_display_name(writer_path: Path) -> str:
    return writer_path.stem.replace("-", " ").replace("_", " ").title()


def split_publication_frame(text: str) -> tuple[str, list[str], str, str, bool]:
    """Split title / byline / body / disclosure footer.

    Returns (title, body_lines, byline, footer, has_separator). The required frame is:
    title line, blank line, byline line, body paragraphs, a horizontal rule line ``---``,
    then the disclosure footer paragraph.
    """
    lines = text.splitlines()
    first = next((i for i, line in enumerate(lines) if line.strip()), None)
    if first is None:
        return "", [], "", "", False
    title = lines[first].strip()
    byline_idx = first + 1
    while byline_idx < len(lines) and not lines[byline_idx].strip():
        byline_idx += 1
    if byline_idx >= len(lines):
        return title, [], "", "", False
    byline = lines[byline_idx].strip()
    sep: int | None = None
    for i in range(byline_idx + 1, len(lines)):
        if re.match(r"^\s*---\s*$", lines[i]):
            sep = i
    if sep is not None:
        body_lines = lines[byline_idx + 1 : sep]
        footer = "\n".join(lines[sep + 1 :]).strip()
        return title, body_lines, byline, footer, True
    return title, lines[byline_idx + 1 :], byline, "", False


def check_publication_frame(
    byline: str,
    footer: str,
    has_separator: bool,
    writer_name: str,
    report: Report,
    *,
    where: str,
) -> None:
    byline_clean = strip_markdown(byline).strip()
    if not re.match(rf"^By\s+{re.escape(writer_name)}\b", byline_clean, re.I):
        report.fail(
            "FORMAT_BYLINE_MISSING",
            f"{where} must begin with the byline 'By {writer_name}' after the title",
            byline_clean[:120],
        )
    low = footer.lower()
    missing: list[str] = []
    if not has_separator:
        missing.append("horizontal rule before footer")
    if "fictional" not in low:
        missing.append("fictional pen name")
    if "ai can make mistakes" not in low:
        missing.append("'AI can make mistakes'")
    if "not a human" not in low or ("ai system" not in low and "ai author" not in low):
        missing.append("AI author is not a human")
    if "github.com/ghengisyan/do-kernel" not in low:
        missing.append("GitHub repo link")
    if "anyone can generate" not in low:
        missing.append("'anyone can generate'")
    if missing:
        report.fail(
            "FORMAT_DISCLOSURE_MISSING",
            f"{where} disclosure footer is missing: {', '.join(missing)}",
            footer[:180],
        )


def check_essay(
    essay: str,
    brief: str,
    sources: Any,
    report: Report,
    allowed_terms: set[str],
    allowed_urls_extra: set[str],
    writer_name: str,
) -> None:
    lines = essay.splitlines()
    first_nonempty = next((i for i, line in enumerate(lines) if line.strip()), None)
    if first_nonempty is None:
        report.fail("FORMAT_TITLE", "essay is empty")
        return
    title = lines[first_nonempty].strip()
    if not title.startswith("# ") or title.startswith("## "):
        report.fail("FORMAT_TITLE", "the essay must start with one H1 title line (`# ...`)", title)
    _, body_lines, byline, footer, has_separator = split_publication_frame(essay)
    check_publication_frame(byline, footer, has_separator, writer_name, report, where="essay")
    body = "\n".join(body_lines)
    scan_text = strip_markdown(body)
    title_scan = strip_markdown(title)

    # Format: no further headings, lists, or tables in the body.
    for idx, line in enumerate(body_lines, start=1):
        if re.match(r"^\s{0,3}#{1,6}\s+", line):
            report.fail("FORMAT_HEADINGS", f"essay body has a heading at line {idx}", line.strip()[:120])
        if re.match(r"^\s*(?:[-*+]|\d+[.)])\s+", line):
            report.fail("FORMAT_LISTS", f"essay body has a list item at line {idx}", line.strip()[:120])
        if line.count("|") >= 2 and "---" in line:
            report.fail("FORMAT_LISTS", f"essay body has a table row at line {idx}", line.strip()[:120])

    # Word count of body, excluding the title and markdown link targets.
    words = re.findall(r"[A-Za-z0-9][A-Za-z0-9'’\-]*", scan_text)
    report.checks["essay_words"] = len(words)
    if not (1800 <= len(words) <= 2400):
        report.fail("FORMAT_LENGTH", f"essay body is {len(words)} words; require 1,800–2,400")

    # Context hygiene: banned framework terms in title and body.
    scan_banned_terms(title_scan, where="title", report=report, allowed_terms=allowed_terms)
    scan_banned_terms(scan_text, where="essay", report=report, allowed_terms=allowed_terms)
    scan_de_money_style(title_scan, where="title", report=report)
    scan_de_money_style(scan_text, where="essay", report=report)

    # Unpublished notes / prior cases / internal files / process talk.
    for term in CONTEXT_FILE_TERMS:
        if term.lower() in scan_text.lower() or term.lower() in title_scan.lower():
            report.fail("CONTEXT_INTERNAL_FILE", f"essay mentions internal file/name {term!r}")
    for pattern in PROCESS_TALK:
        if re.search(pattern, scan_text, re.I):
            report.fail("CONTEXT_PROCESS_TALK", f"essay has process/internal talk matching {pattern!r}")

    approved_cross_links = False
    match = re.search(r"^#{1,3}\s*Approved cross-links\s*$", brief, re.I | re.M)
    if match:
        tail = brief[match.end() :]
        next_heading = re.search(r"^#{1,3}\s+", tail, re.M)
        section = tail[: next_heading.start()] if next_heading else tail
        approved_cross_links = bool(URL_RE.search(section))
    for name, pattern in PRIOR_CASES:
        for m in re.finditer(pattern, scan_text):
            if approved_cross_links:
                report.flag("CONTEXT_PRIOR_CASE", f"essay mentions prior case {name!r}; brief has approved cross-links — verify", scan_text[max(0, m.start() - 30) : m.end() + 30].replace("\n", " "))
            else:
                report.fail("CONTEXT_PRIOR_CASE", f"essay mentions prior case {name!r} without an approved cross-link", scan_text[max(0, m.start() - 30) : m.end() + 30].replace("\n", " "))
            break

    for m in ID_RE.finditer(scan_text):
        report.fail("CONTEXT_INTERNAL_ID", f"essay contains an internal ID {m.group(0)!r}", scan_text[max(0, m.start() - 25) : m.end() + 25].replace("\n", " "))

    # Chinese/technical terms outside the ban list.
    cjk_terms = sorted({m.group(0) for m in CJK_RE.finditer(scan_text)})
    report.checks["essay_cjk_terms"] = cjk_terms
    if len(cjk_terms) > 1:
        report.fail("JARGON_TOO_MANY_TERMS", f"essay uses {len(cjk_terms)} Chinese/technical terms: {cjk_terms}")
    elif len(cjk_terms) == 1:
        term = cjk_terms[0]
        idx = scan_text.find(term)
        window = scan_text[max(0, idx - 80) : idx + len(term) + 80]
        if not re.search(r"[A-Za-z]{3,}", window):
            report.fail("JARGON_UNEXPLAINED", f"the Chinese term {term!r} is not glossed in plain English nearby", window)
        else:
            report.flag("JARGON_UNEXPLAINED", f"verify that the Chinese term {term!r} is glossed in plain English at first use", window)

    # URLs: allowlist = sources.json URLs + brief URLs + explicit extra.
    allowed_urls = collect_urls_from_json(sources) | set(collect_urls(brief)) | allowed_urls_extra
    essay_urls = collect_urls(body)
    report.checks["essay_urls"] = len(essay_urls)
    if not essay_urls:
        report.fail("EVIDENCE_NO_LINKS", "essay has no inline source links")
    elif len(essay_urls) < 5:
        report.flag("EVIDENCE_FEW_LINKS", f"essay has only {len(essay_urls)} unique link(s); verify every load-bearing claim is linked")
    for url in essay_urls:
        if url not in allowed_urls:
            report.fail("EVIDENCE_URL_NOT_IN_PACKET", f"essay links a URL not in sources.json or the approved brief: {url}")

    # Evidence labels presence.
    if not re.search(r"\b(?:verified|reported|alleged|unknown)\b", scan_text, re.I):
        report.flag("EVIDENCE_NO_LABELS", "essay does not visibly use verified/reported/alleged/Unknown labels")

    # Explicit overclaim / guilt-as-fact heuristics.
    for pattern in (
        r"\bthe kernel proves\b",
        r"\bproves (?:that )?(?:he|she|they|chen|xi)\b",
        r"\b(?:is|was) guilty\b",
    ):
        for m in re.finditer(pattern, scan_text, re.I):
            if pattern.startswith(r"\b(?:is|was) guilty") and is_negated(scan_text, m.start()):
                continue
            report.fail("EVIDENCE_GUILT_AS_FACT", f"essay uses overclaim/guilt-as-fact language: {m.group(0)!r}")

    for pattern in (
        r"\b(?:the )?real reason\b",
        r"\bhis motive was\b",
        r"\bher motive was\b",
        r"\bbecause (?:he|she|xi) wanted\b",
        r"\bto please (?:xi|the party)\b",
    ):
        if re.search(pattern, scan_text, re.I):
            report.flag("EVIDENCE_MOTIVE_AS_FACT", f"essay may assert motive/real reason: {pattern!r}")

    # Laozi / corpus name-dropping.
    if re.search(r"\b(?:Laozi|Lao Tzu|Daodejing|Tao Te Ching)\b", scan_text):
        report.flag("JARGON_LAOZI_AUTHORITY", "essay names Laozi/the Daodejing; verify it is genuinely the subject and not authority name-dropping")

    # AI cadence and long-sentence readability.
    for pattern in AI_CADENCE:
        if re.search(pattern, scan_text, re.I):
            report.flag("FORMAT_AI_CADENCE", f"essay uses a generic AI phrase matching {pattern!r}")
    for pattern in ANTITHETICAL_PATTERNS:
        for match in re.finditer(pattern, scan_text, re.I):
            excerpt = scan_text[max(0, match.start() - 40) : match.end() + 40].replace("\n", " ")
            report.fail(
                "FORMAT_ANTITHETICAL",
                f"essay uses an antithetical template matching {pattern!r}",
                excerpt.strip(),
            )
    for pattern in STOCK_SCAFFOLD_PATTERNS:
        for match in re.finditer(pattern, scan_text, re.I):
            excerpt = scan_text[max(0, match.start() - 40) : match.end() + 40].replace("\n", " ")
            report.fail(
                "FORMAT_SCAFFOLD",
                f"essay uses stock essay scaffolding matching {pattern!r}",
                excerpt.strip(),
            )
    sentences = re.split(r"(?<=[.!?])\s+", scan_text)
    long_sentences = [s for s in sentences if len(s.split()) > 55]
    report.checks["essay_long_sentences"] = len(long_sentences)
    if long_sentences:
        report.flag("FORMAT_LONG_SENTENCE", f"essay has {len(long_sentences)} sentence(s) over 55 words; check readability")


def check_thread(
    thread: str, report: Report, allowed_terms: set[str], writer_name: str
) -> None:
    title, post_lines, byline, footer, has_separator = split_publication_frame(thread)
    if not title.startswith("# Thread"):
        report.fail("FORMAT_TITLE", "thread must start with a `# Thread — <title>` line", title[:120])
    check_publication_frame(byline, footer, has_separator, writer_name, report, where="thread")
    posts = parse_thread("\n".join(post_lines))
    report.checks["thread_posts"] = len(posts)
    if not (8 <= len(posts) <= 10):
        report.fail("FORMAT_THREAD_COUNT", f"thread has {len(posts)} posts; require 8–10")
    if posts:
        first = posts[0]
        if URL_RE.search(first) or MD_LINK_RE.search(first) or "[ESSAY]" in first:
            report.fail("FORMAT_THREAD_OPENING_LINK", "the opening thread post contains a link or link placeholder", first[:140])
    for idx, post in enumerate(posts, start=1):
        count = estimate_thread_chars(post)
        if count > 280:
            report.fail("FORMAT_THREAD_LENGTH", f"thread post {idx} is ~{count} characters (limit 280 incl. t.co)", post[:140])
        scan = strip_markdown(post)
        scan_banned_terms(scan, where=f"thread-{idx}", report=report, allowed_terms=allowed_terms)
        scan_de_money_style(scan, where=f"thread-{idx}", report=report)
        for term in CONTEXT_FILE_TERMS:
            if term.lower() in scan.lower():
                report.fail("CONTEXT_INTERNAL_FILE", f"thread post {idx} mentions internal file/name {term!r}")
        for pattern in PROCESS_TALK:
            if re.search(pattern, scan, re.I):
                report.fail("CONTEXT_PROCESS_TALK", f"thread post {idx} has process/internal talk")
        for m in ID_RE.finditer(scan):
            report.fail("CONTEXT_INTERNAL_ID", f"thread post {idx} contains internal ID {m.group(0)!r}")
    if "[ESSAY]" in thread:
        report.flag("FORMAT_THREAD_PLACEHOLDER", "[ESSAY] placeholder present; replace only after the essay is published")


def check_writer_note(note: str, report: Report) -> None:
    if not note.strip():
        report.fail("POINT_MISSING_NOTE", "writer-note.md is empty or missing")
        return
    sections = split_note_sections(note)
    for key, code in REQUIRED_NOTE_SECTIONS:
        body = find_note_section(sections, key)
        if body is None:
            report.fail(code, f"writer-note.md is missing required section {key!r}")
        elif len(body.strip()) < 8:
            report.fail(code, f"writer-note.md section {key!r} is empty or too short")
    thesis = find_note_section(sections, "thesis")
    if thesis:
        thesis = " ".join(thesis.split())
        if thesis.endswith("?") or "?" in thesis[-3:]:
            report.fail("POINT_THESIS_QUESTION", "the thesis is a question, not a claim", thesis[:160])
        if sentence_terminator_count(thesis) > 1:
            report.fail("POINT_THESIS_NOT_ONE_SENTENCE", "the thesis must be one sentence", thesis[:160])
        if len(thesis.split()) < 5:
            report.fail("POINT_THESIS_TOO_SHORT", "the thesis is too short to be a claim", thesis[:160])
    perspective = find_note_section(sections, "perspective")
    if perspective and len(perspective.split()) < 8:
        report.fail("POINT_NO_PERSPECTIVE", "the perspective section is too thin to establish who is speaking")
    falsifier = find_note_section(sections, "what would change my mind")
    if falsifier and len(falsifier.split()) < 6:
        report.fail("POINT_NO_FALSIFIER", "the falsifier section is too thin")
    report.checks["writer_note_sections"] = sorted(sections)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Mechanical writing gate for an EC Kernel essay.")
    parser.add_argument("--writer-note", required=True, help="path to writer-note.md")
    parser.add_argument("--essay", required=True, help="path to essay.md")
    parser.add_argument("--thread", required=True, help="path to thread.md")
    parser.add_argument("--brief", required=True, help="path to the approved brief.md")
    parser.add_argument("--sources", required=True, help="path to sources.json")
    parser.add_argument("--writer", required=True, help="path to the writer guide, e.g. writers/lin-suwen.md")
    parser.add_argument("--out", help="optional path to write the JSON report")
    parser.add_argument("--allow-url", action="append", default=[], help="additional approved URL")
    parser.add_argument("--allow-term", action="append", default=[], help="editor-approved term (exact name as in the gate)")
    args = parser.parse_args(argv)

    report = Report()
    paths = {
        "writer-note": Path(args.writer_note),
        "essay": Path(args.essay),
        "thread": Path(args.thread),
        "brief": Path(args.brief),
        "sources": Path(args.sources),
        "writer": Path(args.writer),
    }
    missing = [f"{name}: {path}" for name, path in paths.items() if not path.exists()]
    for line in missing:
        report.fail("FORMAT_MISSING_FILE", f"required input missing — {line}")
    if missing:
        result = report.to_json()
        if args.out:
            Path(args.out).write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 1

    note = read_text(paths["writer-note"])
    essay = read_text(paths["essay"])
    thread = read_text(paths["thread"])
    brief = read_text(paths["brief"])
    writer_guide = read_text(paths["writer"])
    sources = read_json(paths["sources"])

    report.checks["writer"] = str(paths["writer"])
    report.checks["writer_mentions"] = {
        "lin_suwen": "Lin Suwen" in writer_guide,
        "kairos_vale": "Kairos Vale" in writer_guide,
        "yan_yan": "Yan Yan" in writer_guide,
    }

    if "Brief status: READY FOR WRITER" not in brief:
        report.fail("BRIEF_NOT_APPROVED", "brief lacks the exact 'Brief status: READY FOR WRITER' line")
    if not re.search(r"Lean result", brief):
        report.fail("BRIEF_NOT_APPROVED", "brief does not reference the Lean result hash")

    allowed_terms = {t.strip().lower() for t in args.allow_term}
    allowed_urls_extra = {u.strip() for u in args.allow_url}

    check_writer_note(note, report)
    check_brief_thesis(brief, note, report)
    writer_name = writer_display_name(paths["writer"])
    check_essay(essay, brief, sources, report, allowed_terms, allowed_urls_extra, writer_name)
    check_thread(thread, report, allowed_terms, writer_name)

    result = report.to_json()
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
