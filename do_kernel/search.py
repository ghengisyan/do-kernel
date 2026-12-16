from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from html.parser import HTMLParser
from typing import Optional

from .config import Settings
from .util import make_ssl_context, normalize_ws


class SearchError(RuntimeError):
    pass


@dataclass
class SearchResult:
    title: str
    url: str
    snippet: str
    provider: str

    def to_dict(self) -> dict[str, str]:
        return {"title": self.title, "url": self.url, "snippet": self.snippet, "provider": self.provider}


class SearchClient:
    def __init__(
        self,
        *,
        provider: str,
        api_key: Optional[str],
        timeout: float,
        user_agent: str,
    ) -> None:
        self.provider = provider.lower().strip()
        self.api_key = api_key
        self.timeout = timeout
        self.user_agent = user_agent
        if self.provider == "tavily" and not self.api_key:
            raise SearchError("DO_SEARCH_PROVIDER=tavily requires TAVILY_API_KEY")
        if self.provider not in {"tavily", "seznam", "bing"}:
            raise SearchError(f"Unknown search provider: {self.provider!r}")

    def search(self, query: str, max_results: int = 5) -> list[SearchResult]:
        if self.provider == "tavily":
            return self._tavily(query, max_results)
        if self.provider == "seznam":
            return self._seznam(query, max_results)
        return self._bing_rss(query, max_results)

    def _tavily(self, query: str, max_results: int) -> list[SearchResult]:
        body = {
            "api_key": self.api_key,
            "query": query,
            "search_depth": "basic",
            "max_results": max_results,
            "include_answer": False,
            "include_raw_content": False,
        }
        req = urllib.request.Request(
            "https://api.tavily.com/search",
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json", "User-Agent": self.user_agent},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout, context=make_ssl_context()) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = ""
            try:
                detail = exc.read().decode("utf-8", "replace")[:400]
            except Exception:
                pass
            raise SearchError(f"Tavily HTTP {exc.code}: {detail or exc.reason}") from exc
        except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
            raise SearchError(f"Tavily search failed: {exc}") from exc
        results: list[SearchResult] = []
        for item in data.get("results", []):
            if not isinstance(item, dict):
                continue
            url = str(item.get("url", "")).strip()
            if not url:
                continue
            results.append(
                SearchResult(
                    title=normalize_ws(str(item.get("title", ""))),
                    url=url,
                    snippet=normalize_ws(str(item.get("content", ""))),
                    provider="tavily",
                )
            )
        return results[:max_results]

    def _bing_rss(self, query: str, max_results: int) -> list[SearchResult]:
        params = urllib.parse.urlencode({"q": query, "format": "rss", "count": str(max_results)})
        url = f"https://www.bing.com/search?{params}"
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": self.user_agent,
                "Accept": "application/rss+xml,application/xml;q=0.9,*/*;q=0.5",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout, context=make_ssl_context()) as resp:
                data = resp.read()
        except urllib.error.HTTPError as exc:
            raise SearchError(f"Bing HTTP {exc.code}") from exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise SearchError(f"Bing search failed: {exc}") from exc
        try:
            root = ET.fromstring(data)
        except ET.ParseError as exc:
            raise SearchError(f"Could not parse Bing RSS: {exc}") from exc
        results: list[SearchResult] = []
        for item in root.findall(".//item")[:max_results]:
            title = normalize_ws(item.findtext("title") or "")
            link = (item.findtext("link") or "").strip()
            snippet = normalize_ws(item.findtext("description") or "")
            if link:
                results.append(SearchResult(title=title, url=link, snippet=snippet, provider="bing"))
        return results

    def _seznam(self, query: str, max_results: int) -> list[SearchResult]:
        params = urllib.parse.urlencode({"q": query})
        url = f"https://search.seznam.cz/?{params}"
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": self.user_agent,
                "Accept": "text/html,application/xhtml+xml",
                "Accept-Language": "en-US,en;q=0.9",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout, context=make_ssl_context()) as resp:
                raw = resp.read(3_000_000)
        except urllib.error.HTTPError as exc:
            raise SearchError(f"Seznam HTTP {exc.code}") from exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise SearchError(f"Seznam search failed: {exc}") from exc
        return parse_seznam_html(raw.decode("utf-8", errors="replace"), max_results)


class _SeznamParser(HTMLParser):
    """Extract result title links from Seznam's HTML results page."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._in_heading_link = False
        self._href = ""
        self._text: list[str] = []
        self.results: list[tuple[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag != "a" or self._in_heading_link:
            return
        attr = dict(attrs)
        href = attr.get("href") or ""
        if not href.startswith(("http://", "https://")):
            return
        if attr.get("data-e-a") == "heading":
            self._in_heading_link = True
            self._href = href
            self._text = []

    def handle_data(self, data: str) -> None:
        if self._in_heading_link:
            self._text.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self._in_heading_link:
            title = normalize_ws("".join(self._text))
            if title and self._href:
                self.results.append((title, self._href))
            self._in_heading_link = False
            self._href = ""
            self._text = []


def parse_seznam_html(html_text: str, max_results: int) -> list[SearchResult]:
    parser = _SeznamParser()
    try:
        parser.feed(html_text)
        parser.close()
    except Exception as exc:
        raise SearchError(f"Could not parse Seznam results: {exc}") from exc
    results: list[SearchResult] = []
    seen: set[str] = set()
    for title, href in parser.results:
        if href in seen:
            continue
        if "seznam.cz" in urllib.parse.urlparse(href).netloc:
            continue
        seen.add(href)
        results.append(SearchResult(title=title, url=href, snippet="", provider="seznam"))
        if len(results) >= max_results:
            break
    return results


def make_search_client(settings: Settings) -> SearchClient:
    return SearchClient(
        provider=settings.search_provider,
        api_key=settings.tavily_api_key,
        timeout=settings.fetch_timeout,
        user_agent=settings.user_agent,
    )
