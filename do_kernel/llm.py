from __future__ import annotations

import json
import ssl
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Callable, Optional
from urllib.parse import urlsplit

from .config import Settings
from .util import extract_json, make_ssl_context


class LLMError(RuntimeError):
    pass


@dataclass
class LLMClient:
    base_url: str
    api_key: Optional[str]
    model: str
    timeout: float = 120.0
    temperature: float = 0.1
    json_mode: bool = True
    max_retries: int = 3

    def __post_init__(self) -> None:
        base = self.base_url.rstrip("/")
        if urlsplit(base).path in ("", "/"):
            base = base.rstrip("/") + "/v1"
        self.base_url = base

    def complete(
        self,
        system: str,
        user: str,
        *,
        json_mode: Optional[bool] = None,
        temperature: Optional[float] = None,
    ) -> str:
        use_json = self.json_mode if json_mode is None else json_mode
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": self.temperature if temperature is None else temperature,
        }
        if use_json:
            payload["response_format"] = {"type": "json_object"}

        last_error: Optional[Exception] = None
        for attempt in range(max(1, self.max_retries)):
            try:
                return self._request(payload)
            except LLMError as exc:
                last_error = exc
                if getattr(exc, "status", None) == 400 and use_json:
                    # Some OpenAI-compatible servers reject response_format.
                    payload.pop("response_format", None)
                    use_json = False
                    try:
                        return self._request(payload)
                    except LLMError as retry_exc:
                        last_error = retry_exc
                status = getattr(exc, "status", None)
                if status is not None and status not in {429, 500, 502, 503, 504}:
                    raise
                if attempt + 1 < max(1, self.max_retries):
                    time.sleep(min(2 ** attempt, 8))
        assert last_error is not None
        raise last_error

    def complete_json(
        self,
        system: str,
        user: str,
        *,
        json_mode: Optional[bool] = None,
        temperature: Optional[float] = None,
    ) -> Any:
        text = self.complete(system, user, json_mode=json_mode, temperature=temperature)
        try:
            return extract_json(text)
        except ValueError as exc:
            raise LLMError(f"LLM returned invalid JSON: {exc}") from exc

    def _request(self, payload: dict[str, Any]) -> str:
        url = f"{self.base_url}/chat/completions"
        body = json.dumps(payload).encode("utf-8")
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        req = urllib.request.Request(url, data=body, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=self.timeout, context=make_ssl_context()) as resp:
                raw = resp.read()
        except urllib.error.HTTPError as exc:
            detail = ""
            try:
                detail = exc.read().decode("utf-8", "replace")[:800]
            except Exception:
                pass
            err = LLMError(f"LLM HTTP {exc.code}: {detail or exc.reason}")
            setattr(err, "status", exc.code)
            raise err from exc
        except (urllib.error.URLError, TimeoutError, ssl.SSLError, OSError) as exc:
            raise LLMError(f"LLM request failed: {exc}") from exc

        try:
            data = json.loads(raw.decode("utf-8"))
        except Exception as exc:
            raise LLMError(f"LLM returned a non-JSON response: {raw[:300]!r}") from exc

        choices = data.get("choices")
        if not isinstance(choices, list) or not choices:
            raise LLMError(f"LLM response has no choices: {json.dumps(data)[:500]}")
        message = choices[0].get("message") if isinstance(choices[0], dict) else None
        content: Any = message.get("content") if isinstance(message, dict) else None
        if content is None and isinstance(choices[0], dict):
            content = choices[0].get("text")
        if isinstance(content, list):
            parts: list[str] = []
            for part in content:
                if isinstance(part, dict):
                    value = part.get("text", part.get("content"))
                    if isinstance(value, str):
                        parts.append(value)
                elif isinstance(part, str):
                    parts.append(part)
            content = "".join(parts)
        if not isinstance(content, str) or not content.strip():
            raise LLMError(f"LLM returned empty content: {json.dumps(data)[:500]}")
        return content


class ScriptedLLM:
    """Deterministic in-memory LLM client for tests and offline demos."""

    def __init__(self, responses: list[str | Callable[[str, str], str]]):
        self.responses = list(responses)
        self.calls: list[dict[str, str]] = []
        self.index = 0

    def complete(self, system: str, user: str, **_: Any) -> str:
        self.calls.append({"system": system, "user": user})
        if self.index >= len(self.responses):
            raise LLMError("ScriptedLLM ran out of responses")
        response = self.responses[self.index]
        self.index += 1
        if callable(response):
            return response(system, user)
        return response

    def complete_json(self, system: str, user: str, **kwargs: Any) -> Any:
        return extract_json(self.complete(system, user, **kwargs))


def make_llm(settings: Settings) -> LLMClient:
    if not settings.llm_configured():
        raise LLMError(settings.llm_env_hint())
    assert settings.llm_base_url and settings.llm_model
    return LLMClient(
        base_url=settings.llm_base_url,
        api_key=settings.llm_api_key,
        model=settings.llm_model,
        timeout=settings.llm_timeout,
        temperature=settings.llm_temperature,
        json_mode=settings.llm_json_mode,
        max_retries=settings.llm_max_retries,
    )


def llm_description(settings: Settings) -> str:
    return f"{settings.llm_provider}:{settings.llm_model or '?'} @ {settings.llm_base_url or '?'}"
