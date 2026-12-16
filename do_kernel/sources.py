from __future__ import annotations

import io
import re
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Optional

from .config import Settings
from .models import AuditPayload
from .util import make_ssl_context, normalize_ws, sha256_text, shorten_block, utc_now_iso


class SourceError(RuntimeError):
    pass


@dataclass
class FetchedSource:
    source_id: str
    role: str  # declared | trace
    uri: str
    final_uri: str
    title: str
    content: str
    content_type: str
    fetched_at: str
    sha256: str
    channel: str = "input"
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_record(self) -> dict[str, Any]:
        return {
            "source_id": self.source_id,
            "role": self.role,
            "uri": self.uri,
            "final_uri": self.final_uri,
            "title": self.title,
            "content_type": self.content_type,
            "fetched_at": self.fetched_at,
            "sha256": self.sha256,
            "channel": self.channel,
            "metadata": self.metadata,
            "chars": len(self.content),
        }


class _FallbackHTMLText(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._skip = 0
        self.parts: list[str] = []
        self.title = ""

    def handle_starttag(self, tag: str, attrs: Any) -> None:
        if tag in {"script", "style", "noscript", "svg", "template", "nav", "header", "footer", "aside"}:
            self._skip += 1
        elif tag in {"title"}:
            self._skip_title = True

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style", "noscript", "svg", "template", "nav", "header", "footer", "aside"} and self._skip:
            self._skip -= 1
        if tag in {"p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "section", "article"}:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if self._skip:
            return
        self.parts.append(data)


def is_url(spec: str) -> bool:
    parsed = urllib.parse.urlparse(spec)
    return parsed.scheme in {"http", "https"}


def _decode_bytes(data: bytes, content_type: str, charset: Optional[str]) -> str:
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        pass
    for encoding in [charset, "utf-8", "cp1252", "latin-1"]:
        if not encoding:
            continue
        try:
            return data.decode(encoding)
        except (LookupError, UnicodeDecodeError):
            continue
    return data.decode("utf-8", errors="replace")


def _html_to_text(html_text: str) -> tuple[str, str]:
    title = ""
    try:
        from lxml import html as lxml_html  # type: ignore

        doc = lxml_html.fromstring(html_text)
        title_nodes = doc.xpath("//title")
        if title_nodes:
            title = normalize_ws(title_nodes[0].text_content())
        for node in doc.xpath("//script|//style|//noscript|//svg|//template|//nav|//footer|//aside"):
            node.drop_tree()
        for node in doc.xpath("//header[not(ancestor::article) and not(ancestor::main)]"):
            node.drop_tree()

        candidates: list[Any] = []
        for xpath in ("//main", "//article", "//*[@role='main']"):
            candidates.extend(doc.xpath(xpath))
        keyword_map = ("article", "content", "story", "post", "entry", "main")
        for node in doc.xpath("//div|//section"):
            ident = ((node.get("id") or "") + " " + (node.get("class") or "")).lower()
            if any(keyword in ident for keyword in keyword_map):
                candidates.append(node)

        best_node = None
        best_text = ""
        best_score = 0.0
        for node in candidates:
            candidate_text = normalize_ws(node.text_content())
            if not candidate_text:
                continue
            link_text = "".join(normalize_ws(a.text_content()) for a in node.xpath(".//a"))
            link_density = len(link_text) / max(1, len(candidate_text))
            if link_density > 0.6:
                continue
            score = len(candidate_text) * (1.0 - link_density)
            if score > best_score:
                best_node = node
                best_text = candidate_text
                best_score = score

        body_nodes = doc.xpath("//body")
        body = body_nodes[0] if body_nodes else doc
        body_text = normalize_ws(body.text_content())
        container = body
        text = body_text
        if best_text and (len(best_text) >= 300 or len(best_text) >= 0.6 * max(1, len(body_text))):
            container = best_node
            text = best_text

        # Link-heavy containers are usually menus or related-link sidebars. Keep
        # paragraph/heading text from them when they were selected accidentally.
        if text:
            link_text = "".join(normalize_ws(a.text_content()) for a in container.xpath(".//a"))
            if len(link_text) > 0.45 * len(text):
                filtered: list[str] = []
                for node in container.xpath(".//p|.//h1|.//h2|.//h3|.//h4|.//blockquote|.//li"):
                    node_text = normalize_ws(node.text_content())
                    if not node_text:
                        continue
                    node_link_text = "".join(normalize_ws(a.text_content()) for a in node.xpath(".//a"))
                    if node_link_text and len(node_link_text) > 0.6 * len(node_text):
                        continue
                    filtered.append(node_text)
                filtered_text = normalize_ws(" ".join(filtered))
                if len(filtered_text) >= 200:
                    text = filtered_text
    except Exception:
        parser = _FallbackHTMLText()
        try:
            parser.feed(html_text)
            parser.close()
            text = "".join(parser.parts)
        except Exception:
            text = re.sub(r"(?is)<(script|style).*?</\1>", " ", html_text)
            text = re.sub(r"(?s)<[^>]+>", " ", text)
            title = ""
    if not title:
        match = re.search(r"(?is)<title[^>]*>(.*?)</title>", html_text)
        if match:
            title = normalize_ws(re.sub(r"<[^>]+>", " ", match.group(1)))
    # Keep paragraph breaks roughly intact while collapsing runs of whitespace.
    lines = [normalize_ws(line) for line in text.replace("\r", "\n").split("\n")]
    text = "\n".join(line for line in lines if line)
    return title, text


def _extract_pdf_text(data: bytes) -> str:
    try:
        from pypdf import PdfReader  # type: ignore
    except Exception as exc:  # pragma: no cover - optional dependency path
        raise SourceError(
            "PDF input requires the optional 'pypdf' package (pip install pypdf)."
        ) from exc
    try:
        reader = PdfReader(io.BytesIO(data))
        if reader.is_encrypted:
            try:
                reader.decrypt("")
            except Exception as exc:
                raise SourceError("PDF is encrypted and could not be decrypted.") from exc
        pages = []
        for page in reader.pages[:400]:
            try:
                pages.append(page.extract_text() or "")
            except Exception:
                pages.append("")
        text = "\n\n".join(normalize_ws(p) for p in pages if p.strip())
    except SourceError:
        raise
    except Exception as exc:
        raise SourceError(f"Could not read PDF: {exc}") from exc
    if not text.strip():
        raise SourceError("PDF contained no extractable text (possibly a scan).")
    return text


def fetch_url_bytes(
    url: str,
    *,
    user_agent: str,
    timeout: float,
    max_bytes: int = 30_000_000,
) -> tuple[bytes, str, str, Optional[str]]:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise SourceError(f"Unsupported URL scheme: {parsed.scheme or '(none)'}")
    headers = {
        "User-Agent": user_agent,
        "Accept": "text/html,application/xhtml+xml,application/pdf,text/plain;q=0.9,*/*;q=0.5",
        "Accept-Encoding": "identity",
        "Accept-Language": "en-US,en;q=0.9",
    }
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=make_ssl_context()) as resp:
            data = resp.read(max_bytes + 1)
            if len(data) > max_bytes:
                raise SourceError(f"Remote document exceeds {max_bytes} bytes")
            final_url = resp.geturl()
            content_type = (resp.headers.get("Content-Type", "") or "").lower()
            charset = resp.headers.get_content_charset()
            return data, final_url, content_type, charset
    except SourceError:
        raise
    except urllib.error.HTTPError as exc:
        raise SourceError(f"HTTP {exc.code} fetching {url}") from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise SourceError(f"Could not fetch {url}: {exc}") from exc


def _parse_bytes(
    data: bytes,
    *,
    content_type: str,
    charset: Optional[str],
    filename_hint: str = "",
) -> tuple[str, str, str]:
    """Return (title, text, normalized_content_type)."""
    content_type = (content_type or "").lower()
    is_pdf = "pdf" in content_type or data.lstrip().startswith(b"%PDF") or filename_hint.lower().endswith(".pdf")
    if is_pdf:
        return "", _extract_pdf_text(data), "application/pdf"
    is_html = (
        "html" in content_type
        or "xml" in content_type
        or filename_hint.lower().endswith((".html", ".htm", ".xhtml"))
    )
    if not is_html and filename_hint:
        is_html = False
    if is_html:
        raw_text = _decode_bytes(data, content_type, charset)
        title, text = _html_to_text(raw_text)
        return title, text, "text/html"
    text = _decode_bytes(data, content_type, charset)
    return "", text, content_type or "text/plain"


def load_source(
    spec: str,
    *,
    source_id: str,
    role: str,
    settings: Settings,
    title: Optional[str] = None,
    channel: Optional[str] = None,
) -> FetchedSource:
    fetched_at = utc_now_iso()
    if is_url(spec):
        data, final_url, content_type, charset = fetch_url_bytes(
            spec,
            user_agent=settings.user_agent,
            timeout=settings.fetch_timeout,
        )
        guessed_title, text, normalized_type = _parse_bytes(
            data, content_type=content_type, charset=charset
        )
        actual_title = title or guessed_title or final_url
        channel_name = channel or "url"
        uri = spec
    else:
        path = Path(spec).expanduser()
        if not path.is_file():
            raise SourceError(f"Input file not found: {spec}")
        try:
            data = path.read_bytes()
        except OSError as exc:
            raise SourceError(f"Could not read {path}: {exc}") from exc
        guessed_title, text, normalized_type = _parse_bytes(
            data,
            content_type="",
            charset=None,
            filename_hint=path.name,
        )
        actual_title = title or guessed_title or path.name
        channel_name = channel or "file"
        uri = str(path.resolve())
        final_url = uri

    text = text.strip()
    if not text:
        raise SourceError(f"No extractable text from {spec}")
    return FetchedSource(
        source_id=source_id,
        role=role,
        uri=uri,
        final_uri=final_url,
        title=actual_title,
        content=text,
        content_type=normalized_type,
        fetched_at=fetched_at,
        sha256=sha256_text(text),
        channel=channel_name,
        metadata={"chars": len(text)},
    )


def build_source_blocks(
    sources: list[FetchedSource],
    *,
    max_source_chars: int,
    max_total_chars: int,
) -> str:
    remaining = max_total_chars
    blocks: list[str] = []
    for source in sources:
        header = (
            f"=== SOURCE [{source.source_id}] ({source.role}) ===\n"
            f"Title: {source.title}\n"
            f"URI: {source.final_uri}\n"
            f"Fetched: {source.fetched_at}\n"
            f"Content:"
        )
        if remaining <= 0:
            blocks.append(header + "\n[OMITTED: global context budget exhausted]")
            continue
        limit = min(max_source_chars, remaining)
        body = shorten_block(source.content, limit)
        remaining -= min(len(source.content), limit)
        blocks.append(header + "\n" + body)
    return "\n\n".join(blocks)


def _norm_for_quote(text: str) -> str:
    normalized = unicodedata.normalize("NFKC", text or "")
    normalized = normalized.replace("“", '"').replace("”", '"').replace("‘", "'").replace("’", "'")
    return normalize_ws(normalized).casefold()


def check_evidence(payload: AuditPayload, sources: list[FetchedSource]) -> dict[str, Any]:
    by_id = {s.source_id: s for s in sources}
    warnings: list[dict[str, Any]] = []
    claims_with_evidence = 0
    positions_with_evidence = 0

    def check(target: str, source_id: Optional[str], quote: Optional[str]) -> None:
        if not source_id and not quote:
            return
        if source_id and source_id not in by_id:
            warnings.append(
                {"target": target, "kind": "unknown_source", "detail": f"sourceId {source_id!r} is not in this run"}
            )
            return
        if not source_id:
            warnings.append({"target": target, "kind": "quote_without_source", "detail": "quote has no sourceId"})
            return
        if quote:
            source_text = _norm_for_quote(by_id[source_id].content)
            quote_norm = _norm_for_quote(quote)
            pieces = [p.strip() for p in re.split(r"(?:\.\.\.|…)", quote_norm) if len(p.strip()) >= 8]
            if not pieces:
                pieces = [quote_norm]
            missing = [p for p in pieces if p not in source_text]
            if missing:
                warnings.append(
                    {
                        "target": target,
                        "kind": "quote_not_found",
                        "detail": f"quote was not found verbatim in {source_id}: {missing[0][:160]!r}",
                    }
                )

    for claim in payload.claims:
        if claim.source_id and claim.quote:
            claims_with_evidence += 1
        check(f"claim:{claim.id}", claim.source_id, claim.quote)
    for index, position in enumerate(payload.positions):
        if position.source_id and position.quote:
            positions_with_evidence += 1
        check(f"position:{index}", position.source_id, position.quote)

    return {
        "claims_with_evidence": claims_with_evidence,
        "claims_total": len(payload.claims),
        "positions_with_evidence": positions_with_evidence,
        "positions_total": len(payload.positions),
        "warnings": warnings,
    }
