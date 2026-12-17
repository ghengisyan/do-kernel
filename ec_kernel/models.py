"""Data model and shared helpers for the EC Kernel.

The payload is plain JSON (validated against ``schema/ec_payload.schema.json``). This module
provides the read-side "data model": the mode vocabulary, timestamp parsing, and a
``Context`` object that indexes holons, sources, events, and the holon tree for the checks.

The f(0)-f(7) vocabulary is pinned to the Function Space mapping; see
``references/F_STEPS.md`` for the terminology note. The kernel's operational distinctions are
kept small and explicit:

* f(1) detection / boundary event (物) is not f(4) action and not learning.
* f(4) is the closure/action step; a cycle may close at f(4) (``rest``) or continue.
* f(5) residual, f(6) new axis, f(7) integration are the learning steps (``wrap``).
* An open snapshot (current mode 1..7 without a closure) is legitimate.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Iterator

MODE_NAMES: tuple[str, ...] = (
    "halt",    # f(0) 坤: pure potential / rest
    "do",      # f(1) 乾: imperative to persist; detection/action begins
    "why",     # f(2) 巽: reason, because-field, subroutines
    "if",      # f(3) 震: conditional variation, search/evaluation
    "then",    # f(4) 离: selection / action / integration (closure point)
    "what",    # f(5) 坎: vulnerability scan, residual comparison
    "now",     # f(6) 兑: self-reflection, new axis / structural revision
    "update",  # f(7) 艮: integration into new state space
)

MODE_LABELS: dict[int, str] = {
    0: "f(0) halt / 坤",
    1: "f(1) do / 乾",
    2: "f(2) why / 巽",
    3: "f(3) if / 震",
    4: "f(4) then / 离",
    5: "f(5) what / 坎",
    6: "f(6) now / 兑",
    7: "f(7) update / 艮",
}

FAILURE_MODES: tuple[str, ...] = (
    "functional_drift",
    "accountability_decoupling",
    "nesting_inversion",
    "calcification",
)

DIAGNOSTICS: tuple[str, ...] = (
    "functionalSubstitution",
    "upwardAccountability",
    "nesting",
)

# A failure mode that is recorded as present must correspond to a diagnostic that did not
# pass. Calcification maps to nesting, but the kernel only warns on that mapping because
# calcification is a dynamic property (subsidiarity) not fully captured by one static test.
FAILURE_MODE_TO_DIAGNOSTIC: dict[str, str] = {
    "functional_drift": "functionalSubstitution",
    "accountability_decoupling": "upwardAccountability",
    "nesting_inversion": "nesting",
    "calcification": "nesting",
}

MODE_STEP_KINDS: tuple[str, ...] = ("start", "ascend", "descend", "return", "rest", "wrap")

STATUS_RANK: dict[str, int] = {"unknown": 0, "alleged": 1, "reported": 2, "verified": 3}

STATUS_VOCABULARY: tuple[str, ...] = ("unknown", "alleged", "reported", "verified")

SCALES: tuple[str, ...] = ("micro", "meso", "macro", "cross-scale")

REGIONS: tuple[str, ...] = ("core", "contested", "periphery")


def parse_timestamp(value: Any) -> datetime | None:
    """Parse an ISO date or datetime string into a naive UTC datetime.

    Accepts ``YYYY-MM-DD`` and ISO 8601 datetimes (including a trailing ``Z`` or an explicit
    offset). If an offset is present the value is converted to UTC and made naive so that
    date-only and offset-aware values are comparable. Returns ``None`` when the value is not
    a parseable date/datetime; checks report ``InvalidTimestamp``.
    """
    if not isinstance(value, str):
        return None
    text = value.strip()
    if not text:
        return None
    if text.endswith(("Z", "z")):
        text = text[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return None
    if parsed.tzinfo is not None:
        from datetime import timezone

        parsed = parsed.astimezone(timezone.utc).replace(tzinfo=None)
    return parsed


def day(value: Any):
    """Return the calendar date of a timestamp string, or ``None``."""
    parsed = parse_timestamp(value)
    return parsed.date() if parsed is not None else None


def has_time_component(value: Any) -> bool:
    """True when *value* is a datetime string that carries a time-of-day part."""
    if not isinstance(value, str):
        return False
    text = value.strip()
    if len(text) <= 10:
        return False
    return "T" in text or " " in text


def compare_timestamps(left: Any, right: Any) -> int | None:
    """Compare two payload timestamps with the documented date/datetime rule.

    * Both carry a time -> compare UTC instants.
    * Either is date-only -> compare calendar dates (a date-only response on the same day as
      a timed event is same-day, not "before").
    * Unparseable input -> ``None`` (the caller reports InvalidTimestamp separately).
    """
    left_ts = parse_timestamp(left)
    right_ts = parse_timestamp(right)
    if left_ts is None or right_ts is None:
        return None
    if not has_time_component(left) or not has_time_component(right):
        left_key, right_key = left_ts.date(), right_ts.date()
    else:
        left_key, right_key = left_ts, right_ts
    if left_key < right_key:
        return -1
    if left_key > right_key:
        return 1
    return 0


def effective_cycle_status(fcycle: dict[str, Any], *, is_open: bool) -> str:
    """Return the effective cycle status: declared value, or open/closed inferred from the snapshot."""
    declared = fcycle.get("cycleStatus")
    if declared in ("open", "dormant", "closed"):
        return str(declared)
    return "open" if is_open else "closed"


def safe_list(value: Any) -> list[Any]:
    return value if isinstance(value, list) else []


def safe_dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def is_blank(value: Any) -> bool:
    """True for None or a whitespace-only string."""
    return value is None or (isinstance(value, str) and not value.strip())


class PayloadError(ValueError):
    """Raised when the payload is structurally unusable by the checks."""


class Context:
    """Read-only index over a schema-valid payload.

    The checks assume schema validation has passed; this object still defends against
    unexpected shapes by using safe accessors so a direct call to a check module (for tests
    or tooling) does not crash on missing optional pieces.
    """

    def __init__(self, payload: dict[str, Any]):
        self.payload = payload
        self.sources: list[dict[str, Any]] = [s for s in safe_list(payload.get("sources")) if isinstance(s, dict)]
        self.holons: list[dict[str, Any]] = [h for h in safe_list(payload.get("holons")) if isinstance(h, dict)]
        self.events: list[dict[str, Any]] = [
            e for e in safe_list(payload.get("boundaryEvents")) if isinstance(e, dict)
        ]

        self.source_by_id: dict[str, dict[str, Any]] = {
            str(s.get("id")): s for s in self.sources if s.get("id") is not None
        }
        self.holon_by_id: dict[str, dict[str, Any]] = {
            str(h.get("id")): h for h in self.holons if h.get("id") is not None
        }
        self.event_by_id: dict[str, dict[str, Any]] = {
            str(e.get("id")): e for e in self.events if e.get("id") is not None
        }
        self.source_ids = set(self.source_by_id)
        self.holon_ids = set(self.holon_by_id)
        self.event_ids = set(self.event_by_id)

        cp = safe_dict(payload.get("corePeriphery"))
        self.core_items: list[dict[str, Any]] = [x for x in safe_list(cp.get("consensusCore")) if isinstance(x, dict)]
        self.phenomena: list[dict[str, Any]] = [
            x for x in safe_list(cp.get("peripheralPhenomena")) if isinstance(x, dict)
        ]
        self.theories: list[dict[str, Any]] = [x for x in safe_list(cp.get("theories")) if isinstance(x, dict)]
        self.theory_by_id: dict[str, dict[str, Any]] = {
            str(t.get("id")): t for t in self.theories if t.get("id") is not None
        }
        self.core_by_id: dict[str, dict[str, Any]] = {
            str(c.get("id")): c for c in self.core_items if c.get("id") is not None
        }
        self.phenomenon_by_id: dict[str, dict[str, Any]] = {
            str(p.get("id")): p for p in self.phenomena if p.get("id") is not None
        }
        self.theory_ids = set(self.theory_by_id)
        self.core_ids = set(self.core_by_id)
        self.phenomenon_ids = set(self.phenomenon_by_id)

    # ---- holon tree helpers -------------------------------------------------------------

    def parent_of(self, holon_id: str) -> str | None:
        holon = self.holon_by_id.get(holon_id)
        if not isinstance(holon, dict):
            return None
        parent = holon.get("parent")
        return str(parent) if parent is not None else None

    def ancestors(self, holon_id: str) -> list[str]:
        """Strict ancestors of *holon_id*, nearest first. Cycle-safe."""
        result: list[str] = []
        seen: set[str] = {holon_id}
        current = self.parent_of(holon_id)
        while current is not None and current not in seen:
            result.append(current)
            seen.add(current)
            current = self.parent_of(current)
        return result

    def is_ancestor(self, ancestor: str, node: str) -> bool:
        """True when *ancestor* is a strict ancestor of *node*."""
        return ancestor in self.ancestors(node)

    def is_ancestor_or_self(self, ancestor: str, node: str) -> bool:
        return ancestor == node or self.is_ancestor(ancestor, node)

    def roots(self) -> list[str]:
        return [hid for hid in self.holon_by_id if self.parent_of(hid) is None]

    def ms_holon_id(self) -> str | None:
        ms = safe_dict(self.payload.get("macrosystemicConsensus")).get("msHolon")
        return str(ms) if ms is not None else None

    def timestamp_ok(self, value: Any) -> bool:
        return parse_timestamp(value) is not None

    def as_of_date(self):
        case = safe_dict(self.payload.get("case"))
        return day(case.get("asOf"))

    def iter_holons(self) -> Iterator[tuple[int, dict[str, Any]]]:
        return enumerate(self.holons)

    def iter_mode_steps(self) -> Iterator[tuple[dict[str, Any], int, dict[str, Any]]]:
        """Yield ``(holon, step_index, step)`` for every recorded mode step."""
        for holon in self.holons:
            fcycle = safe_dict(holon.get("fCycle"))
            for index, step in enumerate(safe_list(fcycle.get("modeHistory"))):
                if isinstance(step, dict):
                    yield holon, index, step


def mode_label(mode: Any) -> str:
    try:
        return MODE_LABELS[int(mode)]
    except (TypeError, ValueError, KeyError):
        return f"f({mode})"
