"""Nested asynchronous loop checks (德步 / 物 / 现象).

The f-cycle is modelled as a stack of modes:

* ``start`` begins a recorded history at some mode.
* ``ascend`` moves to ``mode + 1`` only; a forward skip is a hard error.
* ``descend`` enters an earlier mode and pushes the enclosing mode (a nested invocation).
* ``return`` (or re-ascending to the saved mode) pops the enclosing mode.
* ``rest`` closes an f(4)-only cycle at f(4) and returns to f(0); it must link an
  ``f4_only`` closure.
* ``wrap`` closes an f(7) learning cycle and returns to f(0); it must link a ``learning``
  closure with f(5)-f(7).

A holon sitting at f(1)..f(7) at the analysis cutoff with no closure is an **open snapshot**,
which is legitimate and becomes a case gap, not an error. ``cycleStatus: "dormant"`` marks an
observer/standing holon whose cycle is not expected to close at this horizon (no open gap).

Timestamps: date-only strings denote the calendar day; offset-aware datetimes are compared as
UTC instants. When either side is date-only, ordering is by calendar date (same day is not
"before"). Load-bearing steps (triggered, descent, rest, wrap) should carry evidence; when
they do not, the kernel records case gap ``CASE-STEP-DATING``.
"""

from __future__ import annotations

import re
from typing import Any

from ..models import (
    Context,
    compare_timestamps,
    day,
    effective_cycle_status,
    is_blank,
    mode_label,
    parse_timestamp,
    safe_dict,
    safe_list,
)
from ..results import ModuleReport
from .common import duplicate_ids, require_holon

MODULE = "nested_loop"

# Language that only a learning closure should claim.
_LEARNING_CLAIM_RE = re.compile(
    r"\b(learned|learning|updated|updates|revised|new axis|new category|structural revision|"
    r"integrated|permanent(?:ly)?)\b",
    re.IGNORECASE,
)


def _scan_for_cycles(ctx: Context) -> list[str]:
    """Return holon ids whose parent chain loops."""
    in_cycle: list[str] = []
    for hid in ctx.holon_by_id:
        seen: set[str] = set()
        current: str | None = hid
        while current is not None:
            if current in seen:
                in_cycle.append(hid)
                break
            seen.add(current)
            current = ctx.parent_of(current)
    return in_cycle


def _validate_closure(
    ctx: Context,
    report: ModuleReport,
    *,
    holon_id: str,
    holon_index: int,
    closure: dict[str, Any],
    closure_path: str,
    step: dict[str, Any],
    step_path: str,
    step_kind: str,
    cycle_modes: set[int],
    as_of: Any,
) -> None:
    """Validate one closure linked from a rest/wrap step."""
    cid = str(closure.get("id"))
    closure_ts = parse_timestamp(closure.get("at"))
    step_ts = parse_timestamp(step.get("at"))
    if closure_ts is None:
        report.error(
            "InvalidTimestamp",
            cid,
            f"{closure_path}.at",
            f"closure timestamp {closure.get('at')!r} is not an ISO date or datetime.",
        )
    else:
        if as_of is not None and closure_ts.date() > as_of:
            report.error(
                "ClosureAfterCutoff",
                cid,
                f"{closure_path}.at",
                f"closure {cid} is dated {closure.get('at')} after the analysis cutoff {as_of.isoformat()}.",
            )
        if step_ts is not None and closure_ts.date() != step_ts.date():
            report.error(
                "ClosureTimeMismatch",
                cid,
                f"{closure_path}.at",
                f"closure {cid} is dated {closure.get('at')} but its linked {step_kind} step is dated {step.get('at')}; use the same date.",
            )

    kind = closure.get("kind")
    modes = [m for m in safe_list(closure.get("modesRun")) if isinstance(m, int)]
    residual = closure.get("residual")
    evidence = [e for e in safe_list(closure.get("evidence")) if isinstance(e, str) and e.strip()]
    learning = closure.get("learning")
    claim = closure.get("claim") if isinstance(closure.get("claim"), str) else ""

    missing_visited = sorted(m for m in set(modes) if m not in cycle_modes)
    if missing_visited:
        report.error(
            "ClosureModeNotVisited",
            cid,
            f"{closure_path}.modesRun",
            (
                f"closure {cid} claims mode(s) {missing_visited} that were not visited in the linked "
                f"cycle (visited since the previous rest/wrap: {sorted(cycle_modes)})."
            ),
        )

    if not evidence:
        report.warning(
            "ClosureWithoutEvidence",
            cid,
            f"{closure_path}.evidence",
            f"closure {cid} states a claim without any source id in evidence.",
        )

    if step_kind == "rest":
        if kind != "f4_only":
            report.error(
                "RestClosureMismatch",
                cid,
                f"{closure_path}.kind",
                f"rest closes an f(4)-only cycle and must link a closure of kind 'f4_only'; got {kind!r}.",
            )
            return
        if 4 not in modes or (modes and modes[-1] != 4):
            report.error(
                "RestClosureMismatch",
                cid,
                f"{closure_path}.modesRun",
                "an f4_only closure must include f(4) and end at f(4).",
            )
        if any(m in modes for m in (5, 6, 7)) or learning is not None:
            report.error(
                "F4OnlyClosureIncludesLearning",
                cid,
                f"{closure_path}",
                (
                    "an f4_only closure may not include f(5)-f(7) modes or a learning object; "
                    "use kind='learning' with a wrap if the cycle ran f(5)-f(7)."
                ),
            )
        if residual == "present":
            report.error(
                "F4OnlyClosureWithResidual",
                cid,
                f"{closure_path}.residual",
                (
                    "an f4_only closure cannot record residual='present': a known residual requires "
                    "an f(5)-f(7) learning cycle (or the residual must be recorded as unknown)."
                ),
            )
        elif residual == "unknown":
            report.add_gap(
                f"CASE-RESIDUAL-{holon_id}-{cid}",
                gap=(
                    f"Closure {cid} of {holon_id} records residual='unknown': whether the f(4)-only "
                    "close left a residual is not established."
                ),
                what_would_fill=(
                    "A later residual scan, outcome data, or an explicit statement that no residual "
                    "scan was performed for this cycle."
                ),
                blocks=(f"f4_only closure validity for {cid}",),
                gap_type="empirical",
            )
        if _LEARNING_CLAIM_RE.search(claim):
            report.warning(
                "F4OnlyLearningLanguage",
                cid,
                f"{closure_path}.claim",
                (
                    "the closure is f4_only but its claim uses learning/update language; an f(4)-only "
                    "close does not establish f(5)-f(7) learning."
                ),
            )
        return

    # step_kind == "wrap"
    if kind != "learning":
        report.error(
            "WrapClosureMismatch",
            cid,
            f"{closure_path}.kind",
            f"wrap completes an f(7) learning cycle and must link a closure of kind 'learning'; got {kind!r}.",
        )
        return

    missing_modes = sorted({4, 5, 6, 7} - set(modes))
    if missing_modes or (modes and modes[-1] != 7):
        report.error(
            "LearningClosureMissingModes",
            cid,
            f"{closure_path}.modesRun",
            (
                "a learning closure must include modes 4, 5, 6, 7 and end at f(7); "
                f"missing={missing_modes or 'none'}, last={modes[-1] if modes else 'none'}."
            ),
        )

    if not isinstance(learning, dict):
        report.error(
            "LearningClosureUnsupported",
            cid,
            f"{closure_path}.learning",
            "a learning closure requires a learning object with f5, f6, f7, revised, and evidence.",
        )
        return

    missing_fields = [
        key
        for key in ("f5", "f6", "f7", "revised")
        if is_blank(learning.get(key))
    ]
    learning_evidence = [
        e for e in safe_list(learning.get("evidence")) if isinstance(e, str) and e.strip()
    ]
    if missing_fields or not learning_evidence:
        problems = []
        if missing_fields:
            problems.append(f"blank: {missing_fields}")
        if not learning_evidence:
            problems.append("learning.evidence is empty")
        report.error(
            "LearningClosureUnsupported",
            cid,
            f"{closure_path}.learning",
            "a learning closure must state f5 (residual), f6 (new axis), f7 (integration), "
            "revised (what changed), and cite evidence; " + "; ".join(problems) + ".",
        )


def check_nested_loop(ctx: Context, report: ModuleReport) -> None:
    payload = ctx.payload
    case = safe_dict(payload.get("case"))
    as_of = day(case.get("asOf"))

    # ---- local tempos / no central clock -------------------------------------------------
    clock_policy = case.get("clockPolicy")
    if clock_policy != "local-tempos":
        report.error(
            "CentralClockDeclared",
            "case",
            "$.case.clockPolicy",
            (
                f"clockPolicy is {clock_policy!r}; EC requires local tempos with no central clock "
                "(use 'local-tempos')."
            ),
        )

    # ---- holon identifiers ---------------------------------------------------------------
    for hid, indices in duplicate_ids(ctx.holons).items():
        report.error(
            "DuplicateId",
            hid,
            f"$.holons[{indices[0]}].id",
            f"holon id {hid!r} appears {len(indices)} times (indices {indices}).",
        )

    # ---- parent references, cycles, roots ------------------------------------------------
    for index, holon in enumerate(ctx.holons):
        hid = str(holon.get("id"))
        parent = holon.get("parent")
        if parent is not None:
            if str(parent) == hid:
                report.error(
                    "HolonCycle",
                    hid,
                    f"$.holons[{index}].parent",
                    f"holon {hid} is its own parent.",
                )
            elif str(parent) not in ctx.holon_by_id:
                report.error(
                    "DanglingHolonRef",
                    hid,
                    f"$.holons[{index}].parent",
                    f"parent {parent!r} is not a declared holon.",
                )
    for hid in _scan_for_cycles(ctx):
        report.error(
            "HolonCycle",
            hid,
            f"$.holons",
            f"holon {hid} sits on a parent cycle; the holon tree must be acyclic.",
        )

    roots = ctx.roots()
    if not roots:
        report.error("NoRoot", "holons", "$.holons", "no root holon (parent=null) is declared.")
    elif len(roots) > 1:
        report.error(
            "MultipleRoots",
            "holons",
            "$.holons",
            f"exactly one root (the macrosystem) is required; found roots {roots}.",
        )

    ms_id = ctx.ms_holon_id()
    if ms_id is not None:
        if ms_id not in ctx.holon_by_id:
            report.error(
                "DanglingHolonRef",
                ms_id,
                "$.macrosystemicConsensus.msHolon",
                f"msHolon {ms_id!r} is not a declared holon.",
            )
        else:
            if ctx.parent_of(ms_id) is not None:
                report.error(
                    "MsHolonNotRoot",
                    ms_id,
                    "$.macrosystemicConsensus.msHolon",
                    f"msHolon {ms_id} has parent {ctx.parent_of(ms_id)}; the macrosystem must be the unique root.",
                )
            elif len(roots) == 1 and roots[0] != ms_id:
                report.error(
                    "MsHolonNotRoot",
                    ms_id,
                    "$.macrosystemicConsensus.msHolon",
                    f"msHolon {ms_id} is not the unique root {roots[0]}.",
                )

    # ---- levels and tempo ordering -------------------------------------------------------
    periods: list[float | None] = []
    for index, holon in enumerate(ctx.holons):
        hid = str(holon.get("id"))
        tempo = safe_dict(holon.get("tempo"))
        period = tempo.get("periodHours")
        periods.append(float(period) if isinstance(period, (int, float)) and not isinstance(period, bool) else None)
        parent = holon.get("parent")
        if parent is None or str(parent) not in ctx.holon_by_id:
            continue
        parent_holon = ctx.holon_by_id[str(parent)]
        child_level = holon.get("level")
        parent_level = parent_holon.get("level")
        if isinstance(child_level, int) and isinstance(parent_level, int):
            if child_level >= parent_level:
                report.error(
                    "LevelOrderViolation",
                    hid,
                    f"$.holons[{index}].level",
                    (
                        f"child {hid} level {child_level} must be lower than parent "
                        f"{parent_holon.get('id')} level {parent_level}; the root is the highest level "
                        "and level 0 is the lowest analyzed holon."
                    ),
                )
            elif parent_level != child_level + 1:
                report.warning(
                    "LevelGap",
                    hid,
                    f"$.holons[{index}].level",
                    (
                        f"child {hid} level {child_level} is not one rung below parent level "
                        f"{parent_level}; levels normally decrease by 1 per rung."
                    ),
                )
        parent_tempo = safe_dict(parent_holon.get("tempo"))
        parent_period = parent_tempo.get("periodHours")
        if (
            isinstance(period, (int, float))
            and not isinstance(period, bool)
            and isinstance(parent_period, (int, float))
            and not isinstance(parent_period, bool)
        ):
            if float(parent_period) < float(period):
                report.error(
                    "TempoInversion",
                    hid,
                    f"$.holons[{index}].tempo.periodHours",
                    (
                        f"parent {parent_holon.get('id')} period {parent_period}h is faster than "
                        f"child {hid} period {period}h; higher holons must not be faster than their children."
                    ),
                )
            elif float(parent_period) == float(period):
                report.warning(
                    "TempoCollapse",
                    hid,
                    f"$.holons[{index}].tempo.periodHours",
                    (
                        f"parent {parent_holon.get('id')} and child {hid} share period {period}h; "
                        "the tempos are not differentiated (check for a de facto shared clock)."
                    ),
                )

    if len(ctx.holons) >= 2 and all(p is not None for p in periods):
        if len(set(periods)) == 1:
            report.warning(
                "NoAsyncTempo",
                "holons",
                "$.holons",
                (
                    "all holons declare the same tempo period; the model then has no asynchronous "
                    "tempo difference across levels."
                ),
            )

    # ---- boundary events ----------------------------------------------------------------
    for eid, indices in duplicate_ids(ctx.events).items():
        report.error(
            "DuplicateId",
            eid,
            f"$.boundaryEvents[{indices[0]}].id",
            f"boundary event id {eid!r} appears {len(indices)} times (indices {indices}).",
        )

    for index, event in enumerate(ctx.events):
        eid = str(event.get("id"))
        path = f"$.boundaryEvents[{index}]"
        event_ts = parse_timestamp(event.get("at"))
        if event_ts is None:
            report.error(
                "InvalidTimestamp",
                eid,
                f"{path}.at",
                f"event timestamp {event.get('at')!r} is not an ISO date or datetime.",
            )
        elif as_of is not None and event_ts.date() > as_of:
            report.error(
                "EventAfterCutoff",
                eid,
                f"{path}.at",
                f"boundary event {eid} is dated {event.get('at')} after the analysis cutoff {as_of.isoformat()}.",
            )

        from_h = event.get("fromHolon")
        to_h = event.get("toHolon")
        to_ok = require_holon(ctx, report, to_h, subject=eid, path=f"{path}.toHolon", role="toHolon")
        if from_h is not None:
            from_ok = require_holon(
                ctx, report, from_h, subject=eid, path=f"{path}.fromHolon", role="fromHolon"
            )
            if from_ok is not None and to_ok is not None:
                if from_ok == to_ok:
                    report.error(
                        "EventDoesNotAscend",
                        eid,
                        f"{path}.toHolon",
                        f"boundary event {eid} stays at {to_ok}; it must ascend to a higher holon.",
                    )
                elif not ctx.is_ancestor(to_ok, from_ok):
                    report.error(
                        "EventDoesNotAscend",
                        eid,
                        f"{path}.toHolon",
                        (
                            f"boundary event {eid} goes from {from_ok} to {to_ok}, but {to_ok} is not an "
                            f"ancestor of {from_ok}; 现象 must ascend to a higher holon."
                        ),
                    )

        if event.get("status") == "unknown":
            report.add_gap(
                f"CASE-EVENT-{eid}",
                gap=f"Boundary event {eid} is recorded with status='unknown': its occurrence or content is not established.",
                what_would_fill="A direct record confirming the event, or a statement that it cannot be confirmed.",
                blocks=(f"boundary event {eid}",),
                gap_type="empirical",
            )

    # ---- f-cycles ------------------------------------------------------------------------
    any_descent = False
    total_steps = 0
    total_unsourced = 0
    load_bearing_steps = 0
    unsourced_load_bearing = 0

    for holon_index, holon in enumerate(ctx.holons):
        hid = str(holon.get("id"))
        fcycle = safe_dict(holon.get("fCycle"))
        steps = [s for s in safe_list(fcycle.get("modeHistory")) if isinstance(s, dict)]
        closures_raw = [c for c in safe_list(fcycle.get("closures")) if isinstance(c, dict)]
        closures_by_id: dict[str, dict[str, Any]] = {}
        closure_index_by_id: dict[str, int] = {}
        for index, closure in enumerate(closures_raw):
            cid = closure.get("id")
            if cid is not None:
                closures_by_id[str(cid)] = closure
                closure_index_by_id[str(cid)] = index
        for cid, indices in duplicate_ids(closures_raw).items():
            report.error(
                "DuplicateId",
                cid,
                f"$.holons[{holon_index}].fCycle.closures[{indices[0]}].id",
                f"closure id {cid!r} appears {len(indices)} times in holon {hid}.",
            )

        base = f"$.holons[{holon_index}].fCycle"
        if not steps:
            report.error(
                "EmptyModeHistory",
                hid,
                f"{base}.modeHistory",
                f"holon {hid} has no recorded f-cycle history; a start step is required.",
            )
            continue

        mode: int | None = None
        stack: list[int] = []
        wraps = 0
        cycle_modes: set[int] = set()
        linked: set[str] = set()
        previous_at: Any = None

        for step_index, step in enumerate(steps):
            step_path = f"{base}.modeHistory[{step_index}]"
            kind = step.get("kind")
            target = step.get("mode")
            at_value = step.get("at")
            step_ts = parse_timestamp(at_value)
            if step_ts is None:
                report.error(
                    "InvalidTimestamp",
                    hid,
                    f"{step_path}.at",
                    f"mode step timestamp {at_value!r} is not an ISO date or datetime.",
                )
            else:
                if as_of is not None and step_ts.date() > as_of:
                    report.error(
                        "HistoryAfterCutoff",
                        hid,
                        f"{step_path}.at",
                        f"mode step at {at_value} is after the analysis cutoff {as_of.isoformat()}.",
                    )
                cmp_previous = (
                    compare_timestamps(at_value, previous_at) if previous_at is not None else None
                )
                if cmp_previous is not None and cmp_previous < 0:
                    report.error(
                        "NonMonotonicHistory",
                        hid,
                        f"{step_path}.at",
                        f"mode step at {at_value} precedes the previous step; modeHistory must be chronological.",
                    )
                previous_at = at_value

            if not isinstance(target, int) or isinstance(target, bool) or not (0 <= target <= 7):
                report.error(
                    "InvalidStep",
                    hid,
                    f"{step_path}.mode",
                    f"mode must be an integer 0..7; got {target!r}.",
                )
                continue

            total_steps += 1
            step_evidence = [
                e for e in safe_list(step.get("evidence")) if isinstance(e, str) and e.strip()
            ]
            if not step_evidence:
                total_unsourced += 1
            is_load_bearing = step.get("kind") in {"descend", "rest", "wrap"} or not is_blank(
                step.get("triggerEvent")
            )
            if is_load_bearing:
                load_bearing_steps += 1
                if not step_evidence:
                    unsourced_load_bearing += 1

            trigger = step.get("triggerEvent")
            if trigger is not None:
                event = ctx.event_by_id.get(str(trigger))
                if event is None:
                    report.error(
                        "DanglingEventRef",
                        hid,
                        f"{step_path}.triggerEvent",
                        f"triggerEvent {trigger!r} is not a declared boundary event.",
                    )
                else:
                    cmp_event = compare_timestamps(at_value, event.get("at"))
                    if cmp_event is not None and cmp_event < 0:
                        report.error(
                            "ResponsePrecedesEvent",
                            hid,
                            step_path,
                            (
                                f"mode step at {at_value} precedes the cited boundary event {trigger} "
                                f"at {event.get('at')}; a response cannot precede the event it cites."
                            ),
                        )
                    event_to = event.get("toHolon")
                    if (
                        event_to is not None
                        and str(event_to) in ctx.holon_by_id
                        and not ctx.is_ancestor_or_self(str(event_to), hid)
                    ):
                        report.warning(
                            "TriggerEventNotUpstream",
                            hid,
                            step_path,
                            (
                                f"step cites boundary event {trigger} addressed to {event_to}, which is "
                                f"neither {hid} nor an ancestor of {hid}; verify the event actually reached this holon."
                            ),
                        )

            if step_index == 0:
                if kind != "start":
                    report.error(
                        "InvalidStartStep",
                        hid,
                        f"{step_path}.kind",
                        f"the first mode step must be kind='start'; got {kind!r}.",
                    )
                mode = target
                cycle_modes = {target}
                continue

            if kind == "start":
                report.error(
                    "InvalidStartStep",
                    hid,
                    f"{step_path}.kind",
                    "kind='start' may only appear as the first mode step.",
                )
                mode = target
                cycle_modes.add(target)
                continue

            if kind == "ascend":
                expected = (mode + 1) if mode is not None else None
                if mode == 7 or target != expected:
                    report.error(
                        "InvalidAscend",
                        hid,
                        step_path,
                        (
                            f"ascend from f({mode}) to f({target}); an ascend must move to the next "
                            "mode, and f(7) must wrap or descend rather than ascend."
                        ),
                    )
                else:
                    if stack and target == stack[-1]:
                        stack.pop()
                mode = target
                cycle_modes.add(target)

            elif kind == "descend":
                any_descent = True
                if mode is None or not (0 <= target < mode):
                    report.error(
                        "InvalidDescend",
                        hid,
                        step_path,
                        f"descend from f({mode}) to f({target}); a descent must enter an earlier mode.",
                    )
                if is_blank(step.get("triggerEvent")) and is_blank(step.get("reason")):
                    report.error(
                        "DescentWithoutTrigger",
                        hid,
                        step_path,
                        "a descend step must cite a triggerEvent or give a reason for re-entering an earlier mode.",
                    )
                if mode is not None:
                    stack.append(mode)
                mode = target
                cycle_modes.add(target)

            elif kind == "return":
                if not stack:
                    report.error(
                        "InvalidReturn",
                        hid,
                        step_path,
                        "return without a matching open descent.",
                    )
                elif target != stack[-1]:
                    report.error(
                        "InvalidReturn",
                        hid,
                        step_path,
                        (
                            f"return to f({target}) does not match the saved enclosing mode "
                            f"f({stack[-1]})."
                        ),
                    )
                else:
                    stack.pop()
                mode = target
                cycle_modes.add(target)

            elif kind == "rest":
                if mode != 4:
                    report.error(
                        "InvalidRest",
                        hid,
                        step_path,
                        (
                            f"rest closes an f(4)-only cycle and must start from f(4); current mode "
                            f"is f({mode})."
                        ),
                    )
                if target != 0:
                    report.error(
                        "InvalidRest",
                        hid,
                        step_path,
                        f"rest must land at f(0); got f({target}).",
                    )
                if stack:
                    report.error(
                        "UnclosedDescent",
                        hid,
                        step_path,
                        (
                            f"rest at f({mode}) while a descent to f({stack[-1]}) is still open; "
                            "close the descent with return or re-ascend first."
                        ),
                    )
                closure_id = step.get("closureId")
                if is_blank(closure_id):
                    report.error(
                        "RestRequiresClosure",
                        hid,
                        f"{step_path}.closureId",
                        "a rest step must link a closureId (the f4_only closure of this cycle).",
                    )
                else:
                    cid = str(closure_id)
                    closure = closures_by_id.get(cid)
                    if closure is None:
                        report.error(
                            "DanglingClosureRef",
                            hid,
                            f"{step_path}.closureId",
                            f"closureId {cid!r} is not a closure declared on holon {hid}.",
                        )
                    else:
                        linked.add(cid)
                        c_index = closure_index_by_id.get(cid, 0)
                        _validate_closure(
                            ctx,
                            report,
                            holon_id=hid,
                            holon_index=holon_index,
                            closure=closure,
                            closure_path=f"$.holons[{holon_index}].fCycle.closures[{c_index}]",
                            step=step,
                            step_path=step_path,
                            step_kind="rest",
                            cycle_modes=cycle_modes,
                            as_of=as_of,
                        )
                mode = 0
                stack = []
                cycle_modes = {0}

            elif kind == "wrap":
                if mode != 7:
                    report.error(
                        "InvalidWrap",
                        hid,
                        step_path,
                        (
                            f"wrap completes an f(7) learning cycle and must start from f(7); current "
                            f"mode is f({mode})."
                        ),
                    )
                if target != 0:
                    report.error(
                        "InvalidWrap",
                        hid,
                        step_path,
                        f"wrap must land at f(0); got f({target}).",
                    )
                if stack:
                    report.error(
                        "UnclosedDescent",
                        hid,
                        step_path,
                        (
                            f"wrap at f({mode}) while a descent to f({stack[-1]}) is still open; "
                            "return to f(7) before wrapping."
                        ),
                    )
                closure_id = step.get("closureId")
                if is_blank(closure_id):
                    report.error(
                        "WrapRequiresClosure",
                        hid,
                        f"{step_path}.closureId",
                        "a wrap step must link a closureId (the learning closure of this cycle).",
                    )
                else:
                    cid = str(closure_id)
                    closure = closures_by_id.get(cid)
                    if closure is None:
                        report.error(
                            "DanglingClosureRef",
                            hid,
                            f"{step_path}.closureId",
                            f"closureId {cid!r} is not a closure declared on holon {hid}.",
                        )
                    else:
                        linked.add(cid)
                        c_index = closure_index_by_id.get(cid, 0)
                        _validate_closure(
                            ctx,
                            report,
                            holon_id=hid,
                            holon_index=holon_index,
                            closure=closure,
                            closure_path=f"$.holons[{holon_index}].fCycle.closures[{c_index}]",
                            step=step,
                            step_path=step_path,
                            step_kind="wrap",
                            cycle_modes=cycle_modes,
                            as_of=as_of,
                        )
                wraps += 1
                mode = 0
                stack = []
                cycle_modes = {0}

            else:
                report.error(
                    "InvalidStepKind",
                    hid,
                    f"{step_path}.kind",
                    f"unknown mode step kind {kind!r}; expected one of start, ascend, descend, return, rest, wrap.",
                )
                mode = target
                cycle_modes.add(target)

        # closures that no rest/wrap links
        for cid, closure in closures_by_id.items():
            if cid not in linked:
                report.error(
                    "UnlinkedClosure",
                    cid,
                    f"$.holons[{holon_index}].fCycle.closures[{closure_index_by_id.get(cid, 0)}]",
                    (
                        f"closure {cid} is not linked from any rest or wrap step of holon {hid}; every "
                        "closure must be the closure of exactly one rest/wrap."
                    ),
                )

        # currentMode must equal the last recorded mode
        last_mode = steps[-1].get("mode") if steps else None
        current_mode = fcycle.get("currentMode")
        if current_mode != last_mode:
            report.error(
                "CurrentModeMismatch",
                hid,
                f"{base}.currentMode",
                (
                    f"currentMode is {current_mode!r} but the last modeHistory mode is {last_mode!r}; "
                    "currentMode must equal the last recorded mode."
                ),
            )

        declared_cycle_count = fcycle.get("cycleCount")
        if declared_cycle_count is not None and declared_cycle_count != wraps:
            report.error(
                "CycleCountMismatch",
                hid,
                f"{base}.cycleCount",
                (
                    f"cycleCount is {declared_cycle_count!r} but {wraps} wrap transition(s) are "
                    "recorded; cycleCount counts completed f(0)-f(7) cycles."
                ),
            )

        # cycleStatus: open (default for a mid-cycle snapshot), dormant, or closed
        is_snapshot = bool(isinstance(last_mode, int) and (last_mode != 0 or stack))
        declared_cycle_status = fcycle.get("cycleStatus")
        if declared_cycle_status is not None and declared_cycle_status not in {
            "open",
            "dormant",
            "closed",
        }:
            report.error(
                "InvalidCycleStatus",
                hid,
                f"{base}.cycleStatus",
                (
                    f"cycleStatus is {declared_cycle_status!r}; expected one of open, dormant, "
                    "closed, or omit it."
                ),
            )
        elif declared_cycle_status == "closed" and is_snapshot:
            report.error(
                "CycleStatusMismatch",
                hid,
                f"{base}.cycleStatus",
                (
                    f"cycleStatus is 'closed' but {hid} is at {mode_label(last_mode)} at the cutoff "
                    "with no rest/wrap closure."
                ),
            )
        elif declared_cycle_status in {"open", "dormant"} and not is_snapshot:
            report.error(
                "CycleStatusMismatch",
                hid,
                f"{base}.cycleStatus",
                (
                    f"cycleStatus is {declared_cycle_status!r} but {hid} is at rest (f(0), empty "
                    "descent stack) at the cutoff; use 'closed' or omit cycleStatus."
                ),
            )
        effective_status = effective_cycle_status(fcycle, is_open=is_snapshot)

        # open snapshot: legitimate, recorded as a case gap, never an error.
        # A dormant snapshot (observer/standing holon) is also legitimate and does not add an
        # open-cycle gap; the brief/counts show it as dormant.
        if is_snapshot and effective_status == "open":
            if stack:
                detail = (
                    f"{hid} is at {mode_label(last_mode)} at the cutoff with a nested descent to "
                    f"f({stack[-1]}) still open (stack {stack}); this is a legitimate snapshot."
                )
            else:
                detail = (
                    f"{hid} is at {mode_label(last_mode)} at the cutoff with no rest/wrap closure; "
                    "this is a legitimate open-cycle snapshot."
                )
            report.add_gap(
                f"CASE-OPEN-{hid}",
                gap=detail,
                what_would_fill=(
                    f"Later records showing {hid} completing the cycle (rest with an f4_only closure, "
                    "or wrap with an f5-f7 learning closure), or confirmation that it remained open."
                ),
                blocks=(f"f-cycle closure for {hid}",),
                gap_type="empirical",
            )

        # residual recorded as present but no learning closure on this holon
        residual_present = [
            c for c in closures_raw if isinstance(c, dict) and c.get("residual") == "present"
        ]
        has_learning = any(isinstance(c, dict) and c.get("kind") == "learning" for c in closures_raw)
        if residual_present and not has_learning:
            cid = str(residual_present[0].get("id"))
            report.warning(
                "UnresolvedResidual",
                cid,
                f"$.holons[{holon_index}].fCycle.closures",
                (
                    f"holon {hid} records a present residual in closure {cid} but has no learning "
                    "closure (f5-f7) addressing it; a residual cannot be closed by f(4) alone."
                ),
            )
            report.add_gap(
                f"CASE-RESIDUAL-{hid}",
                gap=(
                    f"Holon {hid} records residual='present' in closure {cid} without a learning "
                    "closure; the residual is unresolved at the cutoff."
                ),
                what_would_fill=(
                    "An f(5)-f(7) learning closure (residual, new axis, integration) or a later "
                    "record showing the residual was carried by a named owner."
                ),
                blocks=(f"residual closure for {hid}",),
                gap_type="empirical",
            )

    # ---- f-step dating -------------------------------------------------------------------
    if total_steps and (unsourced_load_bearing > 0 or total_unsourced == total_steps):
        report.add_gap(
            "CASE-STEP-DATING",
            gap=(
                f"{unsourced_load_bearing} of {load_bearing_steps} load-bearing mode steps "
                "(triggered, descent, rest, wrap) and "
                f"{total_unsourced} of {total_steps} mode steps carry no evidence. Mode-step dates "
                "are analyst periodisation except where a step (or its cited event) is evidenced."
            ),
            what_would_fill=(
                "Evidence on the load-bearing steps dating the trigger, descent, closure or rest, "
                "and a case.limits statement disclosing which step dates are periodisation."
            ),
            blocks=("f-step dating", "cycle periodisation"),
            gap_type="empirical",
        )

    # ---- evidence of nesting -------------------------------------------------------------
    if not any_descent and len(ctx.holons) >= 2:
        report.add_gap(
            "CASE-NODESCENT",
            gap=(
                "No descent to an earlier f-mode is recorded anywhere in the case; higher holons "
                "responding by nested re-entry is unverified."
            ),
            what_would_fill=(
                "A record of a holon descending to an earlier mode in response to a boundary event "
                "(and returning), or an explicit statement that no descent was observed."
            ),
            blocks=("nesting evidence",),
            gap_type="empirical",
        )
