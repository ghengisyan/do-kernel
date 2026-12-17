"""Targeted tests for the nested asynchronous loop checker."""

from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import support  # noqa: E402


class NestedLoopHardTests(unittest.TestCase):
    def test_template_clean(self) -> None:
        result = support.verify(support.template())
        self.assertEqual(set(), support.finding_codes(result, "nested_loop"))

    def test_response_before_event(self) -> None:
        p = support.fresh()
        support.step(p, "H1", 1)["at"] = "2026-10-01"
        support.step(p, "H1", 2)["at"] = "2026-10-02"
        result = support.verify(p)
        self.assertIn("ResponsePrecedesEvent", support.hard_codes(result))
        detail = next(f["detail"] for f in result["hardErrors"] if f["code"] == "ResponsePrecedesEvent")
        self.assertIn("E1", detail)

    def test_response_on_same_day_as_event_is_allowed(self) -> None:
        p = support.fresh()
        # E1 at 09:00 +08; H1 f(2) at 09:30 +08 the same day.
        support.event(p, "E1")["at"] = "2026-10-03T09:00:00+08:00"
        result = support.verify(p)
        self.assertNotIn("ResponsePrecedesEvent", support.hard_codes(result))

    def test_time_of_day_response_before_event_is_flagged(self) -> None:
        p = support.fresh()
        support.event(p, "E1")["at"] = "2026-10-03T10:00:00+08:00"
        result = support.verify(p)
        self.assertIn("ResponsePrecedesEvent", support.hard_codes(result))

    def test_date_only_response_on_same_day_as_timed_event_is_allowed(self) -> None:
        p = support.fresh()
        support.step(p, "H1", 2)["at"] = "2026-10-03"  # date-only, same calendar day as E1
        result = support.verify(p)
        self.assertNotIn("ResponsePrecedesEvent", support.hard_codes(result))
        self.assertNotIn("NonMonotonicHistory", support.hard_codes(result))

    def test_timezone_offsets_are_compared_as_instants(self) -> None:
        # E1 is 2026-10-03T08:00+08:00 = 2026-10-03T00:00Z.
        p = support.fresh()
        support.step(p, "H1", 2)["at"] = "2026-10-02T23:00:00Z"  # before E1 in UTC
        result = support.verify(p)
        self.assertIn("ResponsePrecedesEvent", support.hard_codes(result))
        p = support.fresh()
        support.step(p, "H1", 2)["at"] = "2026-10-03T01:00:00Z"  # after E1 in UTC
        result = support.verify(p)
        self.assertNotIn("ResponsePrecedesEvent", support.hard_codes(result))

    def test_forward_skip_is_rejected(self) -> None:
        p = support.fresh()
        h0 = support.holon(p, "H0")["fCycle"]
        h0["modeHistory"] = [
            {"mode": 0, "at": "2026-10-01", "kind": "start"},
            {"mode": 1, "at": "2026-10-02", "kind": "ascend"},
            {"mode": 4, "at": "2026-10-03", "kind": "ascend"},
        ]
        h0["closures"] = []
        h0["currentMode"] = 4
        h0["cycleCount"] = 0
        h0.pop("cycleStatus", None)
        result = support.verify(p)
        self.assertIn("InvalidAscend", support.hard_codes(result))
        self.assertIn("CASE-OPEN-H0", support.gap_ids(result))

    def test_descend_to_later_mode_is_invalid(self) -> None:
        p = support.fresh()
        support.step(p, "H2", 8)["mode"] = 7  # descend 7 -> 7 is not a descent
        result = support.verify(p)
        self.assertIn("InvalidDescend", support.hard_codes(result))

    def test_descend_requires_trigger_or_reason(self) -> None:
        p = support.fresh()
        step = support.step(p, "H2", 8)
        step.pop("triggerEvent")
        step.pop("reason")
        result = support.verify(p)
        self.assertIn("DescentWithoutTrigger", support.hard_codes(result))

    def test_return_without_descent_is_invalid(self) -> None:
        p = support.fresh()
        h2 = support.holon(p, "H2")["fCycle"]
        del h2["modeHistory"][8]  # drop the descend step, keep the return
        result = support.verify(p)
        self.assertIn("InvalidReturn", support.hard_codes(result))

    def test_rest_requires_f4(self) -> None:
        p = support.fresh()
        h0 = support.holon(p, "H0")["fCycle"]
        del h0["modeHistory"][4]  # drop ascend f(4); rest now starts from f(3)
        result = support.verify(p)
        self.assertIn("InvalidRest", support.hard_codes(result))
        self.assertIn("ClosureModeNotVisited", support.hard_codes(result))

    def test_rest_requires_closure_link(self) -> None:
        p = support.fresh()
        support.step(p, "H0", 5).pop("closureId")
        result = support.verify(p)
        self.assertIn("RestRequiresClosure", support.hard_codes(result))
        self.assertIn("UnlinkedClosure", support.hard_codes(result))

    def test_wrap_requires_closure_link(self) -> None:
        p = support.fresh()
        support.step(p, "H1", 8).pop("closureId")
        result = support.verify(p)
        self.assertIn("WrapRequiresClosure", support.hard_codes(result))
        self.assertIn("UnlinkedClosure", support.hard_codes(result))

    def test_unclosed_descent_blocks_wrap(self) -> None:
        p = support.fresh()
        del support.holon(p, "H2")["fCycle"]["modeHistory"][9]  # remove return
        result = support.verify(p)
        self.assertIn("UnclosedDescent", support.hard_codes(result))
        self.assertIn("InvalidWrap", support.hard_codes(result))

    def test_wrap_without_learning_modes(self) -> None:
        p = support.fresh()
        support.closure(p, "H1", "CL2")["modesRun"] = [1, 2, 3, 4]
        result = support.verify(p)
        self.assertIn("LearningClosureMissingModes", support.hard_codes(result))

    def test_learning_closure_requires_learning_object(self) -> None:
        p = support.fresh()
        support.closure(p, "H2", "CL3")["learning"] = None
        result = support.verify(p)
        self.assertIn("LearningClosureUnsupported", support.hard_codes(result))

    def test_f4_only_closure_cannot_include_learning_modes(self) -> None:
        p = support.fresh()
        support.closure(p, "H0", "CL1")["modesRun"] = [1, 2, 3, 4, 5]
        result = support.verify(p)
        self.assertIn("F4OnlyClosureIncludesLearning", support.hard_codes(result))
        self.assertIn("ClosureModeNotVisited", support.hard_codes(result))

    def test_f4_only_closure_cannot_have_present_residual(self) -> None:
        p = support.fresh()
        support.closure(p, "H0", "CL1")["residual"] = "present"
        result = support.verify(p)
        self.assertIn("F4OnlyClosureWithResidual", support.hard_codes(result))
        self.assertIn("UnresolvedResidual", support.soft_codes(result))
        self.assertIn("CASE-RESIDUAL-H0", support.gap_ids(result))

    def test_closure_time_must_match_step(self) -> None:
        p = support.fresh()
        support.closure(p, "H0", "CL1")["at"] = "2026-10-06"
        result = support.verify(p)
        self.assertIn("ClosureTimeMismatch", support.hard_codes(result))

    def test_unlinked_closure(self) -> None:
        p = support.fresh()
        extra = copy.deepcopy(support.closure(p, "H0", "CL1"))
        extra["id"] = "CL9"
        extra["at"] = "2026-10-06"
        support.holon(p, "H0")["fCycle"]["closures"].append(extra)
        result = support.verify(p)
        self.assertIn("UnlinkedClosure", support.hard_codes(result))

    def test_current_mode_must_match_history(self) -> None:
        p = support.fresh()
        support.holon(p, "H2")["fCycle"]["currentMode"] = 7
        result = support.verify(p)
        self.assertIn("CurrentModeMismatch", support.hard_codes(result))

    def test_cycle_count_must_match_wraps(self) -> None:
        p = support.fresh()
        support.holon(p, "H1")["fCycle"]["cycleCount"] = 2
        result = support.verify(p)
        self.assertIn("CycleCountMismatch", support.hard_codes(result))

    def test_history_must_be_chronological(self) -> None:
        p = support.fresh()
        support.step(p, "H0", 2)["at"] = "2026-10-04"  # after the next step (10-03)
        result = support.verify(p)
        self.assertIn("NonMonotonicHistory", support.hard_codes(result))

    def test_tempo_inversion(self) -> None:
        p = support.fresh()
        support.holon(p, "H1")["tempo"]["periodHours"] = 6  # parent faster than child H0 (12h)
        result = support.verify(p)
        self.assertIn("TempoInversion", support.hard_codes(result))

    def test_central_clock_declared(self) -> None:
        p = support.fresh()
        p["case"]["clockPolicy"] = "central-clock"
        result = support.verify(p)
        self.assertIn("CentralClockDeclared", support.hard_codes(result))

    def test_ms_holon_must_be_root(self) -> None:
        p = support.fresh()
        p["macrosystemicConsensus"]["msHolon"] = "H1"
        result = support.verify(p)
        self.assertIn("MsHolonNotRoot", support.hard_codes(result))

    def test_level_order_root_is_highest(self) -> None:
        p = support.fresh()
        support.holon(p, "H1")["level"] = 2  # equal to parent H2
        result = support.verify(p)
        self.assertIn("LevelOrderViolation", support.hard_codes(result))
        self.assertIn("LevelGap", support.soft_codes(result))

    def test_event_must_ascend(self) -> None:
        p = support.fresh()
        support.event(p, "E2")["toHolon"] = "H0"  # sideways/downward, not an ancestor of H1
        result = support.verify(p)
        self.assertIn("EventDoesNotAscend", support.hard_codes(result))
        self.assertIn("TriggerEventNotUpstream", support.soft_codes(result))

    def test_event_from_self_is_not_an_ascent(self) -> None:
        p = support.fresh()
        support.event(p, "E1")["toHolon"] = "H0"
        result = support.verify(p)
        self.assertIn("EventDoesNotAscend", support.hard_codes(result))

    def test_external_event_is_allowed(self) -> None:
        p = support.fresh()
        support.event(p, "E1")["fromHolon"] = None
        support.event(p, "E1")["toHolon"] = "H1"
        result = support.verify(p)
        self.assertNotIn("EventDoesNotAscend", support.hard_codes(result))
        self.assertNotIn("DanglingHolonRef", support.hard_codes(result))

    def test_event_after_cutoff(self) -> None:
        p = support.fresh()
        support.event(p, "E1")["at"] = "2027-01-01"
        result = support.verify(p)
        self.assertIn("EventAfterCutoff", support.hard_codes(result))
        self.assertIn("ResponsePrecedesEvent", support.hard_codes(result))

    def test_history_after_cutoff(self) -> None:
        p = support.fresh()
        support.step(p, "H0", 4)["at"] = "2027-01-01"
        result = support.verify(p)
        self.assertIn("HistoryAfterCutoff", support.hard_codes(result))

    def test_invalid_timestamp(self) -> None:
        p = support.fresh()
        support.event(p, "E1")["at"] = "not-a-date"
        result = support.verify(p)
        self.assertIn("InvalidTimestamp", support.hard_codes(result))

    def test_dangling_trigger_event(self) -> None:
        p = support.fresh()
        support.step(p, "H1", 2)["triggerEvent"] = "E9"
        result = support.verify(p)
        self.assertIn("DanglingEventRef", support.hard_codes(result))

    def test_dangling_parent(self) -> None:
        p = support.fresh()
        support.holon(p, "H0")["parent"] = "H9"
        result = support.verify(p)
        self.assertIn("DanglingHolonRef", support.hard_codes(result))

    def test_holon_cycle(self) -> None:
        p = support.fresh()
        support.holon(p, "H2")["parent"] = "H0"
        result = support.verify(p)
        self.assertIn("HolonCycle", support.hard_codes(result))


class NestedLoopSoftAndSnapshotTests(unittest.TestCase):
    def test_tempo_collapse_warning(self) -> None:
        p = support.fresh()
        support.holon(p, "H1")["tempo"]["periodHours"] = 12  # equal to child H0
        result = support.verify(p)
        self.assertIn("TempoCollapse", support.soft_codes(result))
        self.assertNotIn("TempoInversion", support.hard_codes(result))

    def test_no_async_tempo_warning(self) -> None:
        p = support.fresh()
        for holon in p["holons"]:
            holon["tempo"]["periodHours"] = 12
        result = support.verify(p)
        self.assertIn("NoAsyncTempo", support.soft_codes(result))
        self.assertIn("TempoCollapse", support.soft_codes(result))

    def test_f4_only_learning_language_warning(self) -> None:
        p = support.fresh()
        support.closure(p, "H0", "CL1")["claim"] = "The local loop learned and updated its criterion."
        result = support.verify(p)
        self.assertIn("F4OnlyLearningLanguage", support.soft_codes(result))
        self.assertNotIn("F4OnlyClosureIncludesLearning", support.hard_codes(result))

    def test_trigger_event_not_upstream_warning(self) -> None:
        p = support.fresh()
        support.step(p, "H2", 2)["triggerEvent"] = "E1"  # E1 was addressed to H1, not H2
        result = support.verify(p)
        self.assertIn("TriggerEventNotUpstream", support.soft_codes(result))

    def test_open_f7_snapshot_is_legitimate(self) -> None:
        p = support.fresh()
        h2 = support.holon(p, "H2")["fCycle"]
        h2["modeHistory"] = h2["modeHistory"][:8]  # stop at f(7)
        h2["closures"] = []
        h2["currentMode"] = 7
        h2["cycleCount"] = 0
        h2.pop("cycleStatus", None)
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertEqual([], result["softWarnings"])
        self.assertEqual("clean", result["structuralStatus"])
        self.assertIn("CASE-OPEN-H2", support.gap_ids(result))
        open_gap = next(g for g in result["gapRegister"] if g["id"] == "CASE-OPEN-H2")
        self.assertEqual("case", open_gap["source"])
        self.assertIn("open-cycle snapshot", open_gap["gap"])

    def test_open_f5_snapshot_is_legitimate(self) -> None:
        p = support.fresh()
        h2 = support.holon(p, "H2")["fCycle"]
        h2["modeHistory"] = h2["modeHistory"][:6]  # stop at ascend f(5)
        h2["closures"] = []
        h2["currentMode"] = 5
        h2["cycleCount"] = 0
        h2.pop("cycleStatus", None)
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertEqual([], result["softWarnings"])
        self.assertIn("CASE-OPEN-H2", support.gap_ids(result))

    def test_open_descent_snapshot_is_legitimate(self) -> None:
        p = support.fresh()
        h2 = support.holon(p, "H2")["fCycle"]
        h2["modeHistory"] = h2["modeHistory"][:9]  # stop after descend to f(3)
        h2["closures"] = []
        h2["currentMode"] = 3
        h2["cycleCount"] = 0
        h2.pop("cycleStatus", None)
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertEqual([], result["softWarnings"])
        gap = next(g for g in result["gapRegister"] if g["id"] == "CASE-OPEN-H2")
        self.assertIn("nested descent", gap["gap"])

    def test_no_descent_gap(self) -> None:
        p = support.fresh()
        h2 = support.holon(p, "H2")["fCycle"]
        h2["modeHistory"] = h2["modeHistory"][:8]
        h2["closures"] = []
        h2["currentMode"] = 7
        h2["cycleCount"] = 0
        h2.pop("cycleStatus", None)
        result = support.verify(p)
        self.assertIn("CASE-NODESCENT", support.gap_ids(result))


class CycleStatusAndDatingTests(unittest.TestCase):
    def _open_h2(self, p: dict) -> dict:
        h2 = support.holon(p, "H2")["fCycle"]
        h2["modeHistory"] = h2["modeHistory"][:8]
        h2["closures"] = []
        h2["currentMode"] = 7
        h2["cycleCount"] = 0
        return h2

    def test_closed_status_on_mid_cycle_snapshot_is_error(self) -> None:
        p = support.fresh()
        h2 = self._open_h2(p)  # inherits cycleStatus 'closed' from the template
        self.assertEqual("closed", h2["cycleStatus"])
        result = support.verify(p)
        self.assertIn("CycleStatusMismatch", support.hard_codes(result))

    def test_open_status_at_rest_is_error(self) -> None:
        p = support.fresh()
        support.holon(p, "H0")["fCycle"]["cycleStatus"] = "open"
        result = support.verify(p)
        self.assertIn("CycleStatusMismatch", support.hard_codes(result))

    def test_dormant_cycle_has_no_open_gap(self) -> None:
        p = support.fresh()
        h2 = self._open_h2(p)
        h2["cycleStatus"] = "dormant"
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertEqual([], result["softWarnings"])
        self.assertNotIn("CASE-OPEN-H2", support.gap_ids(result))
        self.assertEqual(1, result["counts"]["dormantCycles"])
        self.assertEqual(0, result["counts"]["openCycles"])

    def test_invalid_cycle_status_direct(self) -> None:
        p = support.fresh()
        support.holon(p, "H2")["fCycle"]["cycleStatus"] = "sleeping"
        report = support.run_module("nested_loop", p)
        self.assertIn("InvalidCycleStatus", support.report_codes(report, "error"))

    def test_step_dating_gap_when_load_bearing_step_unsourced(self) -> None:
        p = support.fresh()
        support.step(p, "H1", 8).pop("evidence")  # wrap step
        result = support.verify(p)
        self.assertEqual([], result["hardErrors"])
        self.assertEqual([], result["softWarnings"])
        self.assertIn("CASE-STEP-DATING", support.gap_ids(result))
        self.assertEqual(1, result["counts"]["loadBearingStepsUnsourced"])

    def test_template_load_bearing_steps_are_evidenced(self) -> None:
        result = support.verify(support.template())
        self.assertNotIn("CASE-STEP-DATING", support.gap_ids(result))
        self.assertEqual(6, result["counts"]["loadBearingSteps"])
        self.assertEqual(0, result["counts"]["loadBearingStepsUnsourced"])

    def test_step_dating_fixture_all_unsourced(self) -> None:
        import json

        payload = json.loads(
            (support.FIXTURES_DIR / "nested_step_dating_unsourced.json").read_text(encoding="utf-8")
        )
        result = support.verify(payload)
        self.assertEqual([], result["hardErrors"])
        self.assertEqual([], result["softWarnings"])
        self.assertIn("CASE-STEP-DATING", support.gap_ids(result))


if __name__ == "__main__":
    unittest.main()
