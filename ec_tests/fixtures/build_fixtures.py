"""Regenerate the targeted failure fixtures from examples/ec/_template/payload.json.

Each fixture is a deep copy of the template with one targeted mutation. The expected codes
are written to ``expected.json`` and asserted by ``ec_tests/test_fixtures.py``. Run from the
repository root:

    python ec_tests/fixtures/build_fixtures.py

The fixtures are generated artifacts; edit this script and regenerate rather than editing
the large JSON files by hand.
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

from ec_kernel.verify import verify_payload  # noqa: E402


def load_template() -> dict:
    return json.loads((ROOT / "examples" / "ec" / "_template" / "payload.json").read_text(encoding="utf-8"))


def holon(payload: dict, hid: str) -> dict:
    return next(h for h in payload["holons"] if h["id"] == hid)


def step(payload: dict, hid: str, index: int) -> dict:
    return holon(payload, hid)["fCycle"]["modeHistory"][index]


def closure(payload: dict, hid: str, cid: str) -> dict:
    return next(c for c in holon(payload, hid)["fCycle"]["closures"] if c["id"] == cid)


def event(payload: dict, eid: str) -> dict:
    return next(e for e in payload["boundaryEvents"] if e["id"] == eid)


def build() -> dict[str, tuple[dict, dict]]:
    """Return {name: (payload, expected)}."""
    out: dict[str, tuple[dict, dict]] = {}

    def add(name: str, payload: dict, *, hard: list[str], soft: list[str], gaps: list[str] | None = None,
            schema_valid: bool = True) -> None:
        expected = {"schemaValid": schema_valid, "hardCodes": hard, "softCodes": soft, "gapIds": gaps or []}
        out[name] = (payload, expected)

    # 1. parent response precedes the boundary event it cites
    p = load_template()
    step(p, "H1", 1)["at"] = "2026-10-01"  # f1
    step(p, "H1", 2)["at"] = "2026-10-02"  # f2 cites E1 (2026-10-03)
    add("nested_response_before_event", p, hard=["ResponsePrecedesEvent"], soft=[])

    # 2. forward skip: f(1) -> f(4)
    p = load_template()
    h0 = holon(p, "H0")["fCycle"]
    h0["modeHistory"] = [
        {"mode": 0, "at": "2026-10-01", "kind": "start"},
        {"mode": 1, "at": "2026-10-02", "kind": "ascend"},
        {"mode": 4, "at": "2026-10-03", "kind": "ascend"},
    ]
    h0["closures"] = []
    h0["currentMode"] = 4
    h0["cycleCount"] = 0
    h0.pop("cycleStatus", None)
    add("nested_forward_skip", p, hard=["InvalidAscend"], soft=[], gaps=["CASE-OPEN-H0"])

    # 3. f4-only closure with a present residual
    p = load_template()
    closure(p, "H0", "CL1")["residual"] = "present"
    add(
        "nested_f4_only_with_residual",
        p,
        hard=["F4OnlyClosureWithResidual"],
        soft=["UnresolvedResidual"],
        gaps=["CASE-RESIDUAL-H0"],
    )

    # 4. wrap while a descent is still open
    p = load_template()
    h2 = holon(p, "H2")["fCycle"]
    del h2["modeHistory"][9]  # remove the return step
    add("nested_descent_unclosed_wrap", p, hard=["InvalidWrap", "UnclosedDescent"], soft=[])

    # 5. open f(7) snapshot: legitimate, no closure, no error
    p = load_template()
    h2 = holon(p, "H2")["fCycle"]
    h2["modeHistory"] = h2["modeHistory"][:8]  # stop at ascend f(7)
    h2["closures"] = []
    h2["currentMode"] = 7
    h2["cycleCount"] = 0
    h2.pop("cycleStatus", None)
    add(
        "nested_open_snapshot_clean",
        p,
        hard=[],
        soft=[],
        gaps=["CASE-OPEN-H2", "CASE-NODESCENT"],
    )

    # 5b. dormant observer cycle: legitimate, no open-cycle gap
    p = load_template()
    h2 = holon(p, "H2")["fCycle"]
    h2["modeHistory"] = h2["modeHistory"][:8]
    h2["closures"] = []
    h2["currentMode"] = 7
    h2["cycleCount"] = 0
    h2["cycleStatus"] = "dormant"
    add("nested_dormant_cycle", p, hard=[], soft=[], gaps=["CASE-NODESCENT"])

    # 5c. mode-step dating: all step evidence removed
    p = load_template()
    for h in p["holons"]:
        for s in h["fCycle"]["modeHistory"]:
            s.pop("evidence", None)
    add("nested_step_dating_unsourced", p, hard=[], soft=[], gaps=["CASE-STEP-DATING"])

    # 6. pin-mu with no selector
    p = load_template()
    p["pinMu"][0]["selector"] = None
    p["pinMu"][0]["selectorHolon"] = None
    add("pinmu_no_selector", p, hard=["NoSelector"], soft=[])

    # 7. selection without a criterion
    p = load_template()
    p["pinMu"][0]["criterion"] = ""
    add("pinmu_selection_without_criterion", p, hard=["SelectionWithoutCriterion"], soft=[])

    # 8. selector inversion recorded with evidence (soft finding, not an error)
    p = load_template()
    p["pinMu"][0]["direction"] = "variation_selects_core"
    add("pinmu_inversion", p, hard=[], soft=["SelectorInversion"])

    # 8b. external selector: explicit scope, no bypass, no warning, case gap
    p = load_template()
    p["pinMu"][0]["selector"] = "External selector (illustrative)"
    p["pinMu"][0]["selectorHolon"] = None
    p["pinMu"][0]["selectorScope"] = "external"
    add(
        "pinmu_external_selector",
        p,
        hard=[],
        soft=[],
        gaps=["CASE-PINMU-PM1-EXTERNAL"],
    )

    # 9. core merely suppresses variation (soft finding + case gap)
    p = load_template()
    p["stabilityGradient"]["arbitration"]["mode"] = "suppression"
    p["stabilityGradient"]["integrated"] = []
    p["stabilityGradient"]["suppression"] = {
        "status": "pervasive",
        "evidence": ["S1", "S2"],
        "note": "Rejected variations are not recorded.",
    }
    add(
        "gradient_core_merely_suppresses",
        p,
        hard=[],
        soft=["CoreMerelySuppresses"],
        gaps=["CASE-GRAD-SUPPRESSION"],
    )

    # 10. premature consensus: settled while a contradiction is open
    p = load_template()
    p["corePeriphery"]["consensusStatus"] = "settled"
    add("core_premature_consensus", p, hard=["PrematureConsensus"], soft=[])

    # 11. calcified sensor (soft finding + case gap)
    p = load_template()
    p["corePeriphery"]["sensorStatus"] = "calcified"
    add("core_calcified_sensor", p, hard=[], soft=["CalcifiedSensor"], gaps=["CASE-CP-CALCIFIED"])

    # 11b. integrated theory that is still alleged/medium
    p = load_template()
    p["corePeriphery"]["theories"][0]["status"] = "alleged"
    p["corePeriphery"]["theories"][0]["confidence"] = "medium"
    add(
        "core_integrated_alleged",
        p,
        hard=[],
        soft=["IntegratedTheoryAlleged"],
        gaps=["CASE-CP-INTEGRATED-ALLEGED-T1"],
    )

    # 11c. medium-entropy core: soft finding, not a hard error
    p = load_template()
    p["stabilityGradient"]["coreEntropy"] = "medium"
    add("gradient_core_medium_entropy", p, hard=[], soft=["CoreEntropyNotLow"])

    # 12. unowned residual (soft finding + case gap)
    p = load_template()
    p["deYi"]["levels"][0]["residualOwner"] = {
        "status": "unowned",
        "owner": "",
        "ownerHolon": None,
        "residual": "The boundary district carries the monitoring cost with no named owner.",
        "evidence": ["S2", "S3"],
    }
    add("deyi_unowned_residual", p, hard=[], soft=["UnownedResidual"], gaps=["CASE-DEYI-DY1-RESIDUAL"])

    # 12b. distributed residual: represented honestly, gap not warning
    p = load_template()
    p["deYi"]["levels"][0]["residualOwner"] = {
        "status": "distributed",
        "owner": "H1 regional body and H0 frontline unit",
        "ownerHolons": ["H1", "H0"],
        "residual": "The boundary district and the regional body share the monitoring cost; no single owner.",
        "evidence": ["S2", "S3"],
    }
    add("deyi_distributed_residual", p, hard=[], soft=[], gaps=["CASE-DEYI-DY1-RESIDUAL"])

    # 13. failure mode present=true mapped to a passing diagnostic
    p = load_template()
    p["deYi"]["levels"][0]["failureModes"][2]["present"] = True  # nesting_inversion
    add("deyi_failure_contradiction", p, hard=["FailureModeContradictsDiagnostic"], soft=[])

    # 14. one agent f(2) presented as the MS f(2)
    p = load_template()
    f2 = p["macrosystemicConsensus"]["f2"]
    f2["agentF2s"] = [f2["agentF2s"][0]]
    f2["systemicReactions"] = ["R6: transport schedule shifts under the new load"]
    f2["msF2Union"] = [
        "R1: report the stockout upward",
        "R2: reallocate local stock",
        "R6: transport schedule shifts under the new load",
    ]
    add("ms_single_perspective", p, hard=["SinglePerspectiveAsMsF2"], soft=[])

    # 15. union claims completeness but omits a reaction
    p = load_template()
    p["macrosystemicConsensus"]["f2"]["msF2Union"] = p["macrosystemicConsensus"]["f2"]["msF2Union"][:-1]
    add("ms_incomplete_union", p, hard=["IncompleteMsF2"], soft=[])

    # 15b. claimsComplete=false even when the union matches the recorded agents
    p = load_template()
    p["macrosystemicConsensus"]["f2"]["claimsComplete"] = False
    add("ms_claims_complete_false", p, hard=[], soft=[], gaps=["CASE-MS-PERSPECTIVE"])

    # 15c. verified claim in the contested region: interpretive contest, no gap
    p = load_template()
    p["macrosystemicConsensus"]["claims"][1]["status"] = "verified"
    p["macrosystemicConsensus"]["claims"][1]["confidence"] = "high"
    add("ms_contested_verified", p, hard=[], soft=[])

    # 16. foreign why imported without translation
    p = load_template()
    p["macrosystemicConsensus"]["whyImports"][0]["translated"] = False
    add("ms_untranslated_why", p, hard=["UntranslatedForeignWhy"], soft=[])

    # 17. "the kernel proves" language
    p = load_template()
    p["case"]["claimScope"] = "The kernel proves that the allocation rule caused the shortage."
    add("evidence_kernel_proves", p, hard=["KernelProvesPhrase"], soft=[])

    # 18. verified boundary event with no evidence
    p = load_template()
    event(p, "E2")["evidence"] = []
    add("evidence_verified_no_evidence", p, hard=["VerifiedWithoutEvidence"], soft=[])

    # 19. reported boundary event with no evidence
    p = load_template()
    event(p, "E1")["status"] = "reported"
    event(p, "E1")["evidence"] = []
    add("evidence_reported_no_evidence", p, hard=["ReportedWithoutEvidence"], soft=[])

    return out


def main() -> int:
    fixtures = build()
    expected: dict[str, dict] = {}
    for name, (payload, exp) in fixtures.items():
        path = HERE / f"{name}.json"
        path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        expected[name] = exp
        result = verify_payload(payload, payload_label=f"tests/fixtures/{name}.json")
        hard = sorted({f["code"] for f in result["hardErrors"]})
        soft = sorted({f["code"] for f in result["softWarnings"]})
        gaps = [g["id"] for g in result["gapRegister"]]
        status = "OK" if (
            result["schemaValid"] == exp["schemaValid"]
            and all(code in hard for code in exp["hardCodes"])
            and all(code in soft for code in exp["softCodes"])
            and all(gid in gaps for gid in exp["gapIds"])
        ) else "MISMATCH"
        print(f"{status:8} {name}: status={result['structuralStatus']} hard={hard} soft={soft}")
    (HERE / "expected.json").write_text(
        json.dumps(expected, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"wrote {len(fixtures)} fixtures and expected.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
