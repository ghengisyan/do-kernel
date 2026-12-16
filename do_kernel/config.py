from __future__ import annotations

import os
import shutil
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Optional


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _load_dotenv(path: Path) -> None:
    """Load KEY=VALUE lines from .env without overriding real environment vars."""
    if not path.is_file():
        return
    try:
        text = path.read_text(encoding="utf-8-sig")
    except OSError:
        return
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export ") :].lstrip()
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if not key:
            continue
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        os.environ.setdefault(key, value)


def _env_bool(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _env_int(name: str, default: int) -> int:
    raw = os.environ.get(name)
    if raw is None or not raw.strip():
        return default
    try:
        return int(raw)
    except ValueError:
        return default


def _resolve_llm() -> tuple[Optional[str], Optional[str], Optional[str], str]:
    base_url = os.environ.get("DO_LLM_BASE_URL", "").strip() or None
    api_key = os.environ.get("DO_LLM_API_KEY", "").strip() or None
    model = os.environ.get("DO_LLM_MODEL", "").strip() or None

    if not base_url and os.environ.get("DEEPSEEK_API_KEY"):
        base_url = "https://api.deepseek.com/v1"
        api_key = api_key or os.environ.get("DEEPSEEK_API_KEY")
        model = model or "deepseek-chat"
    elif not base_url and os.environ.get("OPENAI_API_KEY"):
        base_url = "https://api.openai.com/v1"
        api_key = api_key or os.environ.get("OPENAI_API_KEY")
        model = model or "gpt-4o-mini"

    provider = os.environ.get("DO_LLM_PROVIDER", "").strip()
    if not provider:
        if base_url and ("localhost" in base_url or "127.0.0.1" in base_url):
            provider = "local-openai-compatible"
        else:
            provider = "openai-compatible"
    return base_url, api_key, model, provider


def _lean_candidate(project_root: Path) -> Optional[Path]:
    manual = os.environ.get("DO_LEAN_BIN", "").strip()
    if manual:
        return Path(manual)
    sibling = project_root.parent / ".lean" / "elan" / "bin"
    node = sibling / ("lean.exe" if os.name == "nt" else "lean")
    if node.is_file():
        return node
    found = shutil.which("lean")
    return Path(found) if found else None


@dataclass
class Settings:
    project_root: Path
    db_path: Path
    outputs_dir: Path
    kernel_file: Path
    lean_bin: Optional[Path]
    elan_home: Optional[Path]
    llm_base_url: Optional[str]
    llm_api_key: Optional[str]
    llm_model: Optional[str]
    llm_provider: str
    llm_timeout: float
    llm_temperature: float
    llm_json_mode: bool
    llm_max_retries: int
    search_provider: str
    tavily_api_key: Optional[str]
    max_source_chars: int
    max_total_chars: int
    extraction_attempts: int
    auto_trace_max_results: int
    auto_trace_max_sources: int
    lean_timeout: float
    fetch_timeout: float
    user_agent: str

    @classmethod
    def load(cls, project_root: Optional[Path] = None) -> "Settings":
        root = (Path(project_root) if project_root else PROJECT_ROOT).resolve()
        _load_dotenv(root / ".env")

        base_url, api_key, model, provider = _resolve_llm()

        lean = _lean_candidate(root)
        elan_home: Optional[Path] = None
        env_elan = os.environ.get("DO_ELAN_HOME", "").strip() or os.environ.get("ELAN_HOME", "").strip()
        if env_elan:
            elan_home = Path(env_elan)
        sibling_elan = root.parent / ".lean" / "elan"
        if sibling_elan.is_dir():
            elan_home = sibling_elan

        search_provider = os.environ.get("DO_SEARCH_PROVIDER", "").strip().lower()
        if not search_provider:
            # Seznam is used as the keyless fallback because Bing's HTML/RSS endpoint
            # returned results matching only the first query token in live testing.
            search_provider = "tavily" if os.environ.get("TAVILY_API_KEY") else "seznam"

        def env_path(name: str, default: Path) -> Path:
            raw = os.environ.get(name, "").strip()
            return Path(raw) if raw else default

        return cls(
            project_root=root,
            db_path=env_path("DO_KERNEL_DB", root / "var" / "do_kernel.sqlite3"),
            outputs_dir=env_path("DO_KERNEL_OUTPUTS", root / "outputs"),
            kernel_file=env_path("DO_KERNEL_LEAN_FILE", root / "kernel" / "ECKernel.lean"),
            lean_bin=lean,
            elan_home=elan_home,
            llm_base_url=base_url,
            llm_api_key=api_key,
            llm_model=model,
            llm_provider=provider,
            llm_timeout=float(_env_int("DO_LLM_TIMEOUT", 120)),
            llm_temperature=float(os.environ.get("DO_LLM_TEMPERATURE", "0.1") or 0.1),
            llm_json_mode=_env_bool("DO_LLM_JSON_MODE", True),
            llm_max_retries=_env_int("DO_LLM_MAX_RETRIES", 3),
            search_provider=search_provider,
            tavily_api_key=os.environ.get("TAVILY_API_KEY") or None,
            max_source_chars=_env_int("DO_MAX_SOURCE_CHARS", 45000),
            max_total_chars=_env_int("DO_MAX_TOTAL_CHARS", 120000),
            extraction_attempts=_env_int("DO_EXTRACTION_ATTEMPTS", 3),
            auto_trace_max_results=_env_int("DO_AUTO_TRACE_RESULTS", 4),
            auto_trace_max_sources=_env_int("DO_AUTO_TRACE_SOURCES", 4),
            lean_timeout=float(_env_int("DO_LEAN_TIMEOUT", 180)),
            fetch_timeout=float(_env_int("DO_FETCH_TIMEOUT", 30)),
            user_agent=os.environ.get(
                "DO_USER_AGENT",
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) DO-Kernel/1.0",
            ),
        )

    def with_overrides(self, **kwargs) -> "Settings":
        return replace(self, **kwargs)

    def llm_configured(self) -> bool:
        if not self.llm_base_url or not self.llm_model:
            return False
        if self.llm_api_key:
            return True
        # Local servers (Ollama, vLLM, LM Studio) often need no key.
        return any(host in self.llm_base_url for host in ("localhost", "127.0.0.1", "::1"))

    def llm_env_hint(self) -> str:
        return (
            "Set DO_LLM_BASE_URL, DO_LLM_MODEL and DO_LLM_API_KEY in your environment or "
            f"{self.project_root / '.env'} (see .env.example). DeepSeek users can set "
            "DEEPSEEK_API_KEY instead; OpenAI users can set OPENAI_API_KEY."
        )
