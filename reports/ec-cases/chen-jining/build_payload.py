"""Build payload.json for the Chen Jining EC Kernel case.

Run from the EC Kernel root:
    python examples/chen-jining/build_payload.py

Reads sources.json (same folder) for titles/locators, and emits payload.json.
The payload is hand-authored; this script only guarantees valid JSON and an
exact union for macrosystemicConsensus.f2.msF2Union.
"""

from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
AS_OF = "2026-12-17"
ACCESSED = "2026-12-17"

# ---------------------------------------------------------------------------
# sources (from sources.json; kind/direct mapped by hand)
# ---------------------------------------------------------------------------
OFFICIAL_DIRECT = {
    "S01", "S03", "S04", "S05", "S06", "S08", "S09", "S11", "S12",
    "S13", "S23", "S34", "S39", "S58",
}
ANALYSIS = {"S27", "S28", "S36"}
# S20 is a media reproduction of a court listing, not the court record itself.
COURT = set()
DATASET_DIRECT = {"S61"}
NEWS_OVERRIDE = {"S02", "S07", "S10", "S14", "S15", "S16", "S17", "S18", "S19",
                 "S21", "S22", "S24", "S25", "S26", "S29", "S30", "S31", "S32",
                 "S33", "S35", "S37", "S38", "S40", "S42", "S43", "S44", "S45",
                 "S47", "S48", "S49", "S50", "S51", "S52", "S41", "S46"}


def build_sources():
    raw = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))
    out = []
    for s in raw["sources"]:
        sid = s["id"]
        if sid in OFFICIAL_DIRECT:
            kind, direct = "official_document", True
        elif sid in DATASET_DIRECT:
            kind, direct = "dataset", True
        elif sid in ANALYSIS:
            kind, direct = "analysis", False
        elif sid in COURT:
            kind, direct = "court_record", False
        else:
            kind, direct = "news", False
        out.append({
            "id": sid,
            "title": s["title"],
            "locator": s["url"],
            "kind": kind,
            "direct": direct,
            "accessed": ACCESSED,
            "note": s.get("status", "reported"),
        })
    return out


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def step(mode, at, kind="ascend", trigger=None, reason=None, closure=None, note=None, evidence=None):
    d = {"mode": mode, "at": at, "kind": kind}
    if trigger is not None:
        d["triggerEvent"] = trigger
    if reason is not None:
        d["reason"] = reason
    if closure is not None:
        d["closureId"] = closure
    if note is not None:
        d["note"] = note
    if evidence is not None:
        d["evidence"] = list(evidence)
    return d


def holon(hid, name, level, parent, function, tempo_label, tempo_hours, steps, closures=None, current=None, note=None, cycle_status=None):
    d = {
        "id": hid,
        "name": name,
        "level": level,
        "parent": parent,
        "function": function,
        "tempo": {"label": tempo_label, "periodHours": tempo_hours},
        "fCycle": {
            "currentMode": current if current is not None else steps[-1]["mode"],
            "cycleCount": 0,
            "modeHistory": steps,
            "closures": closures or [],
        },
    }
    if note:
        d["fCycle"]["note"] = note
    if cycle_status:
        d["fCycle"]["cycleStatus"] = cycle_status
    return d


def ev(*ids):
    return list(ids)


# ---------------------------------------------------------------------------
# holons
# ---------------------------------------------------------------------------
HOLONS = [
    holon(
        "H00", "Macrosystem / 文明 consensus-reality holon", 4, None,
        "Holds the shared map (现实) across party, market, technology and foreign actors; absorbs contradictions no lower holon can resolve.",
        "civilizational / decade cycle", 87600,
        [
            step(0, "2022-10-23", "start", note="After the 20th Congress: a new Politburo, a third-term centre, and a consensus map at rest."),
            step(1, "2024-07-22", note="f(1): Shanghai launches its three leading-industry mother funds, including the RMB22.5bn AI mother fund; AI enters the tracked variables of national growth."),
            step(2, "2025-04-29", note="f(2): Xi's Mo Su Space visit signals the because-field — AI as national showcase, delivered through state-backed capital and local execution."),
            step(3, "2025-10-15", note="f(3): evaluation of the AI/growth model against discipline, security and succession risk; He Weidong's expulsion opens the 2025–26 Politburo removals."),
            step(4, "2026-10-29", note="f(4): the Fifth Plenum selects full and rigorous party self-governance and sets the 21st Congress for H2 2027.", evidence=ev("S12")),
            step(5, "2026-11-24", trigger="E05", note="f(5): residual scan after the Chen inquiry is announced — official map, markets and 2027 preparation.", evidence=ev("S01")),
            step(6, "2026-12-07", trigger="E09", note="f(6): the Zhang appointment and local re-sync propose a revised axis: discipline plus a stabilising industrial administrator, with the five centres retained.", evidence=ev("S09", "S11")),
            step(7, "2026-12-07", note="f(7): the re-labelled map is integrated in the official record; the cycle remains open at the cutoff (no wrap).", evidence=ev("S09", "S11")),
        ],
        note="Higher holon at the slowest tempo; the cycle is an open snapshot at f(7), not a completed learning loop.",
    ),
    holon(
        "H10", "Party centre — Xi/PSC–Politburo", 3, "H00",
        "Final selector of cadres and direction; sets the 2027 line-up; buyer of last resort for contradictions no lower holon can settle.",
        "Congress-to-Congress selector cycle", 43800,
        [
            step(0, "2022-10-23", "start", note="20th Congress; new Politburo; 2027 horizon opens."),
            step(1, "2023-03-15", note="f(1): detection of the post-COVID growth problem and the cadre-vetting question for the new term."),
            step(2, "2024-07-22", note="f(2): the because-field — AI and 'new quality productive forces' as a national growth track, with Shanghai as a candidate showcase."),
            step(3, "2025-04-29", trigger="E01", note="f(3): evaluation of the Shanghai AI model; Xi's Mo Su Space visit is an endorsement signal.", evidence=ev("S08")),
            step(4, "2025-10-15", note="f(4): selection/action — He Weidong's expulsion is announced; the discipline campaign continues.", evidence=ev("S14")),
            step(5, "2026-04-15", note="f(5): residual — the Ma Xingrui and Zhang Youxia cases accumulate; succession and discipline risk rise.", evidence=ev("S14")),
            step(6, "2026-10-29", note="f(6): the Fifth Plenum proposes a new axis — full and rigorous party self-governance, a discipline-first test for the 1970s cohort and the H2 2027 Congress.", evidence=ev("S12")),
            step(1, "2026-11-24", "descend", trigger="E04", reason="Re-enter detection on the hypothesis that the peripheral AI/security/civil-case phenomenon (E04, status unknown) reached the centre; test that hypothesis against the record.", note="The stack holds the enclosing f(6). E04 is unknown; the descent is the EC hypothesis, not an established trigger.", evidence=ev("S01", "S24")),
            step(2, "2026-11-24", note="f(2): the because-field re-opens as a plurality — discipline, security, growth-model risk, succession.", evidence=ev("S24", "S28")),
            step(3, "2026-11-24", note="f(3): evaluation against the Fifth Plenum's discipline framework and the 2027 timetable.", evidence=ev("S12", "S27")),
            step(4, "2026-11-24", note="f(4): selection/action — Xinhua announces the CCDI/NSC inquiry into Chen Jining (19:30 CST).", evidence=ev("S01")),
            step(5, "2026-11-25", note="f(5): residual — local re-sync, market/AI uncertainty, IPO and fund exposure.", evidence=ev("S25", "S30")),
            step(6, "2026-12-07", note="f(6): the replacement of Chen by Zhang Guoqing is announced; the discipline axis and the growth mission are combined.", evidence=ev("S09", "S11")),
            step(7, "2026-12-07", note="f(7): integration into the official map; the cycle is open at the cutoff (no wrap, no closure).", evidence=ev("S09", "S11")),
        ],
        note="Mapping: outer-cycle f(6) = 29 Oct plenum; nested f(4) = 24 Nov announcement; re-ascent to saved f(6) = 7 Dec appointment; open f(7) = re-labelling. The descent f(6)→f(1) re-runs detection on the hypothesis that E04 (unknown) reached the centre, and re-ascends to f(7); it is a nested invocation, not a chronology error. f(7) is incomplete as of 17 Dec (21st Congress H2 2027; case open; listings suspended). On the EC reading only: the record does not establish the trigger or the axis; see E04 and U02.",
    ),
    holon(
        "H20", "External AI / export-control complex", 3, "H00",
        "Cross-border chip flows, export enforcement and market discipline around Nvidia/Megaspeed.",
        "annual external-policy cycle", 8760,
        [
            step(0, "2024-01-15", "start", note="Export-control and Megaspeed scrutiny cycle opens (investigation reported since 2024)."),
            step(1, "2026-11-10", note="f(1): public reporting on Alice Huang and Megaspeed raises the profile of the chip-routing question.", evidence=ev("S45")),
            step(2, "2026-11-12", note="f(2): because-field — Singapore declarations inquiry, US congressional scrutiny, BIS review, Nvidia compliance.", evidence=ev("S58")),
            step(3, "2026-11-23", note="f(3)/f(4): BIS adds seven entities to the Entity List, effective 23 Nov, including Megaspeed and Apex.", evidence=ev("S23")),
            step(4, "2026-12-03", note="f(4): Senate Banking Committee hearing; Nvidia CEO says the company found no evidence of diversion.", evidence=ev("S49", "S50")),
            step(5, "2026-12-14", note="f(5): residual — USTR refuses to loosen chip controls for a tariff-truce extension; truce expires 10 Jan 2027.", evidence=ev("S47")),
            step(6, "2026-12-14", note="f(6): new axis — chip enforcement is decoupled from tariff bargaining.", evidence=ev("S47")),
        ],
        note="External holon; its actions enter the Chinese holons only as environmental events (E02, E11) or as reporting. It is not a child of the Chinese party-state.",
    ),
    holon(
        "H40", "Foreign analytical complex (Western media, think tanks, Taiwanese scholars)", 3, "H00",
        "Interprets the case for Western and regional audiences; generates competing because-fields about succession, discipline and AI.",
        "monthly commentary cycle", 720,
        [
            step(0, "2026-10-29", "start", note="The Fifth Plenum sets the 2027 frame; commentary begins."),
            step(1, "2026-11-24", note="f(1): the Chen announcement is detected.", evidence=ev("S15", "S16")),
            step(2, "2026-11-25", note="f(2): because-fields pluralise — succession/springboard, factional risk, discipline, Nvidia/AI shock, Tsinghua network.", evidence=ev("S15", "S16", "S28")),
            step(3, "2026-12-02", note="f(3): evaluation — Carnegie frames the 'politics of discipline'; analysts weigh the springboard thesis.", evidence=ev("S27")),
            step(4, "2026-12-09", note="f(4): ABC publishes the Nvidia/Megaspeed investigation; SCMP and others assess the Zhang appointment.", evidence=ev("S17", "S36")),
            step(5, "2026-12-14", note="f(5): residual — WSJ's 'Xi frustration' report and 'do less, stay safer' predictions; no official confirmation.", evidence=ev("S24")),
        ],
        note="A holon only in the interpretive sense: a community that coordinates readings. Its because-field is one agent's perspective, not the MS f(2).",
        cycle_status="dormant",
    ),
    holon(
        "H11", "21st National Congress (2027)", 2, "H10",
        "Periodic selection and legitimation event; ratifies the next Central Committee and PSC.",
        "Congress preparation cycle (~2.5 years)", 21900,
        [
            step(0, "2026-10-29", "start", note="The Fifth Plenum decides the 21st Congress will convene in H2 2027."),
            step(1, "2026-11-13", note="f(1): Shanghai's standing committee met on 13 Nov (reported 14 Nov) and deployed work on electing Congress delegates.", evidence=ev("S05", "S57")),
            step(2, "2026-11-24", note="f(2): the Chen inquiry re-opens the candidate field and the vetting question.", evidence=ev("S01")),
            step(3, "2026-12-07", note="f(3): evaluation of the discipline-first criterion and the dual-role Shanghai appointment ahead of the Congress.", evidence=ev("S09", "S11")),
        ],
        note="The Congress itself has not met; the preparation cycle is at f(3) at the cutoff.",
    ),
    holon(
        "H12", "CCDI / NSC", 2, "H10",
        "Discipline and supervision: investigates, re-labels and reports on senior cadres.",
        "quarterly discipline campaign cycle", 2160,
        [
            step(0, "2025-01-15", "start", note="Start of the 2025–26 senior-cadre discipline cycle."),
            step(1, "2025-03-15", note="f(1): He Weidong's last public appearance; absence from public events follows.", evidence=ev("S14")),
            step(2, "2025-07-15", note="f(2): because-field — investigation and expulsion process for He Weidong."),
            step(3, "2025-09-15", note="f(3): evaluation of the case."),
            step(4, "2025-10-15", note="f(4): the defence ministry announces He Weidong's expulsion (October 2025).", evidence=ev("S14")),
            step(0, "2025-10-17", "rest", closure="CL-H12-1", note="f(4)-only closure of the He Weidong cycle; no f(5)–f(7) learning loop is recorded at this holon.", evidence=ev("S14")),
            step(1, "2026-01-15", note="New cycle, f(1): Zhang Youxia placed under investigation (January 2026).", evidence=ev("S14")),
            step(2, "2026-04-15", note="f(2): Ma Xingrui's investigation is announced (April 2026).", evidence=ev("S14")),
            step(3, "2026-11-24", note="f(3): evaluation of the Chen file."),
            step(4, "2026-11-24", trigger="E04", note="f(4): the CCDI/NSC inquiry into Chen Jining is announced.", evidence=ev("S01")),
            step(5, "2026-12-01", note="f(5): residual — no case details; market and fund uncertainty; the case remains open."),
            step(6, "2026-12-07", note="f(6): the discipline-first criterion is applied to the 2027 vetting cycle.", evidence=ev("S12", "S27")),
        ],
        closures=[
            {
                "id": "CL-H12-1",
                "at": "2025-10-17",
                "kind": "f4_only",
                "modesRun": [1, 2, 3, 4],
                "residual": "unknown",
                "claim": "The He Weidong case closed at f(4) with the expulsion announcement; the public record shows the action, and no f(5)–f(7) review at this holon is documented.",
                "evidence": ev("S14"),
                "learning": None,
            }
        ],
        note="One f(4)-only closure demonstrates the closure machinery; the current cycle is open at f(6). Closure evidence is the Reuters timeline (S14); residual effects are recorded as unknown.",
    ),
    holon(
        "H13", "Organization Department", 2, "H10",
        "Cadre vetting, appointment and announcement; implements the selector's choices.",
        "semi-annual cadre-vetting cycle", 4380,
        [
            step(0, "2026-10-29", "start", note="After the Fifth Plenum, the cadre-vetting cycle for the 2027 Congress begins."),
            step(1, "2026-11-24", note="f(1): the Chen announcement opens the Shanghai vacancy.", evidence=ev("S01")),
            step(2, "2026-11-25", note="f(2): because-field — candidates, dual-hat options, continuity of the Shanghai mission."),
            step(3, "2026-12-01", note="f(3): evaluation of Zhang Guoqing as a stabilising, industrial administrator."),
            step(4, "2026-12-07", note="f(4): the appointment is announced by Organization Department head Shi Taifeng.", evidence=ev("S09", "S11")),
            step(5, "2026-12-07", note="f(5): residual — permanent successor and the duration of the dual role remain open."),
        ],
        note="The Organization Department is the selector's delegated instrument; it announced the 7 Dec decision (S11).",
    ),
    holon(
        "H30", "Shanghai party-state complex", 2, "H10",
        "Coordinates growth, security and personnel in China's economic core.",
        "half-year municipal cycle", 4380,
        [
            step(0, "2022-10-28", "start", note="Chen Jining arrives as Shanghai party secretary."),
            step(1, "2023-01-15", note="f(1): post-pandemic recovery and the five-centres agenda."),
            step(2, "2024-07-22", note="f(2): the AI mother fund and future-industries funds open the growth because-field."),
            step(3, "2025-04-29", trigger="E01", note="f(3): Xi's Mo Su Space visit validates the Shanghai AI model.", evidence=ev("S08")),
            step(4, "2026-10-29", note="f(4): the Fifth Plenum's discipline framework is received; the city's mission is restated."),
            step(5, "2026-11-24", trigger="E06", note="f(5): the standing committee pledges support; residual scan begins.", evidence=ev("S03")),
            step(6, "2026-12-07", trigger="E09", note="f(6): Zhang's dual role and the local re-sync propose a revised leadership axis.", evidence=ev("S09", "S11")),
            step(7, "2026-12-07", note="f(7): the cadres meeting integrates the new leadership; the cycle remains open.", evidence=ev("S11")),
        ],
        note="A nested complex: the party committee, government, funds, AI firms and courts are its children. The 7 Dec cadres meeting (E10) is the local integration.",
    ),
    holon(
        "H21", "Nvidia / Megaspeed / Alice Huang corporate chain", 2, "H20",
        "Hardware supply and third-country routing; the peripheral commercial variation.",
        "monthly corporate/compliance cycle", 720,
        [
            step(0, "2026-01-15", "start", note="The Megaspeed/Nvidia compliance cycle is under scrutiny."),
            step(1, "2026-11-10", note="f(1): NYT profile of Alice Huang and Megaspeed raises the public profile of the chain.", evidence=ev("S45")),
            step(2, "2026-11-12", note="f(2): because-field — Singapore declarations inquiry, US congressional scrutiny, corporate internal probe."),
            step(3, "2026-11-23", note="f(3)/f(4): BIS Entity List action (effective 23 Nov).", evidence=ev("S23")),
            step(4, "2026-11-27", note="f(4): Bloomberg reports the GB300 rack at the YRD project and the collateral loan; Nvidia keeps investigating.", evidence=ev("S18", "S19")),
            step(5, "2026-12-03", note="f(5): Senate testimony; Nvidia says it found no evidence of diversion; investigation continues.", evidence=ev("S49", "S50")),
        ],
        note="Alice Huang is mentioned for the documented corporate chain only. US allegations are unproven; she has not been charged; Singapore's MHA records a separate adverse finding (knowingly inaccurate information, stern warning, barred from re-entry) and says it did not investigate her for espionage; Megaspeed rejects reported supply-chain claims. Private-life material is excluded.",
    ),
    holon(
        "H22", "US regulators, courts and legislature (BIS, USTR, Senate, DOJ)", 2, "H20",
        "Export controls, sanctions, hearings and investigations.",
        "quarterly regulatory cycle", 2160,
        [
            step(0, "2026-01-15", "start", note="Export-control and investigation cycle."),
            step(1, "2026-11-10", note="f(1): scrutiny of Megaspeed/Huang intensifies.", evidence=ev("S45")),
            step(2, "2026-11-12", note="f(2): because-field — Entity List, Senate hearing, DOJ review, USTR trade leverage.", evidence=ev("S23", "S43", "S58")),
            step(3, "2026-11-23", note="f(3)/f(4): BIS adds seven entities, including Megaspeed and Apex, effective 23 Nov.", evidence=ev("S23")),
            step(4, "2026-12-03", note="f(4): Senate Banking Committee hearing.", evidence=ev("S49", "S50")),
            step(5, "2026-12-14", note="f(5): residual — USTR keeps chip export controls outside the tariff-truce negotiation.", evidence=ev("S47")),
            step(6, "2026-12-14", note="f(6): new axis — export enforcement is decoupled from trade bargaining; truce expires 10 Jan 2027.", evidence=ev("S47")),
        ],
        note="External selector for the Megaspeed variation (PM7). No official US document links its actions to the Chen inquiry.",
    ),
    holon(
        "H31", "Shanghai Municipal Party Committee (Chen's office)", 1, "H30",
        "Local direction, discipline and 21st Congress delegate work.",
        "monthly standing-committee cycle", 720,
        [
            step(0, "2026-01-05", "start", note="Start of the 2026 municipal cycle."),
            step(1, "2026-11-13", note="f(1): standing committee met on 13 Nov (reported 14 Nov) and deployed 21st Congress delegate-election work.", evidence=ev("S05", "S57")),
            step(2, "2026-11-16", note="f(2): Chen speaks at the citywide anti-corruption rectification meeting; the local because-field includes discipline, growth and Congress preparation.", evidence=ev("S04")),
            step(3, "2026-11-24", note="f(3): evaluation of the central decision as it arrives."),
            step(4, "2026-11-24", trigger="E05", note="f(4): the standing committee holds an expanded meeting and pledges support.", evidence=ev("S03")),
            step(5, "2026-11-25", note="f(5): residual — posts mentioning Chen removed (reported); cadres wait; AI firms uncertain.", evidence=ev("S30")),
            step(6, "2026-12-07", trigger="E09", note="f(6): new axis — dual leadership under Zhang, discipline plus the five centres.", evidence=ev("S09", "S11")),
            step(7, "2026-12-07", note="f(7): the cadres meeting re-syncs the city; the cycle remains open.", evidence=ev("S11")),
        ],
        note="Local re-sync is nested inside the central loop: the 24 Nov expanded meeting responds to E05; the 7 Dec cadres meeting responds to E09. The local f(7) is open.",
    ),
    holon(
        "H32", "Shanghai government / SASAC / Shanghai Guotou / state banks / courts", 1, "H30",
        "Fiscal, financial and legal instruments; funds, lending and adjudication.",
        "two-month administrative cycle", 1440,
        [
            step(0, "2026-09-30", "start", note="Zhu Zhongming elected mayor (30 Sep 2026); new municipal government cycle.", evidence=ev("S39")),
            step(1, "2026-10-29", note="f(1): Fifth Plenum decisions are received."),
            step(2, "2026-11-24", note="f(2): because-field — protect operations, review exposure, support the centre."),
            step(3, "2026-12-04", trigger="E08", note="f(3): CSRC review and IPO suspensions are reported; fund/loan exposure enters evaluation.", evidence=ev("S25", "S26")),
            step(4, "2026-12-07", note="f(4): the government pledges support under Zhang; the review continues.", evidence=ev("S11")),
            step(5, "2026-12-07", note="f(5): residual — collateral valuation, private AI chill, fund/IPO uncertainty."),
        ],
        note="The city's administrative-financial arm; the Songjiang court (H35) is a child.",
    ),
    holon(
        "H33", "Shanghai AI/data complex (Mo Su Space, YRD project, Shuoyao, StepFun, Infinigence, private AI)", 1, "H30",
        "AI capability, projects, collateral and listings.",
        "weekly project/listing cycle", 168,
        [
            step(0, "2024-07-22", "start", note="AI mother fund launched; the Shanghai AI build-out accelerates."),
            step(1, "2025-04-29", trigger="E01", note="f(1): Xi's Mo Su Space visit endorses the hub; firms and districts respond.", evidence=ev("S08")),
            step(2, "2025-05-15", note="f(2): because-field — expand projects, seek green channels, pledge collateral, prepare listings."),
            step(3, "2026-02-05", note="f(3): Future Industries Fund expanded to RMB15bn; project and listing evaluation.", evidence=ev("S32")),
            step(4, "2026-11-24", note="f(4): operations continue; the Songjiang docket sits in the same week; the YRD project is live."),
            step(5, "2026-11-27", note="f(5): Bloomberg reports the GB300 rack and the collateral loan; collateral uncertainty enters the residual.", evidence=ev("S18", "S19")),
            step(6, "2026-12-04", trigger="E08", note="f(6): CSRC review and StepFun/Infinigence IPO suspensions revise the model; the cycle stays open.", evidence=ev("S25", "S26")),
        ],
        note="The fast peripheral loop. The YRD rack is a physical asset that becomes a financial asset (collateral) and then a political phenomenon. This is the sensor chain.",
    ),
    holon(
        "H34", "Shanghai AI funds (Future Industries Fund, AI mother fund)", 1, "H30",
        "Equity investment in AI and future industries.",
        "quarterly deployment cycle", 2160,
        [
            step(0, "2024-07-22", "start", note="AI mother fund (RMB22.5bn) and the three leading-industry funds launch."),
            step(1, "2025-04-29", trigger="E01", note="f(1): Xi's Mo Su Space visit validates the fund-led model.", evidence=ev("S08")),
            step(2, "2026-02-05", note="f(2): Future Industries Fund expands from RMB10bn to RMB15bn; because-field — deploy patient capital.", evidence=ev("S32")),
            step(3, "2026-11-24", note="f(3): evaluation of Chen-linked exposure begins."),
            step(4, "2026-12-04", trigger="E08", note="f(4): response to the reported CSRC review; the fund disputes parts of the reporting.", evidence=ev("S25")),
            step(5, "2026-12-07", note="f(5): residual — approved-but-unrealised investments, portfolio listings and political risk premium."),
        ],
        note="The funds are almost entirely municipal money; their accountability runs upward. Reported approval of RMB5.3bn by end-April and the fund's denial come from Reuters/TechOrange (S25).",
    ),
    holon(
        "H35", "Songjiang District People's Court", 0, "H32",
        "Adjudicates civil disputes; the sensor where the 24 Nov docket sits.",
        "biweekly docket cycle", 336,
        [
            step(0, "2026-10-01", "start", note="A hearing listing is reported for Gao v. Shanghai Shuoyao Technology.", evidence=ev("S20")),
            step(1, "2026-11-24", note="f(1): media reproductions list a pre-contractual liability hearing for Gao v. Shanghai Shuoyao Technology at 09:30; the original notice was not retrieved.", evidence=ev("S20", "S54")),
            step(2, "2026-11-24", note="f(2): because-field — evidence, contract dispute, adjudication; the reproduced listing does not mention Nvidia, Megaspeed or Chen. Occurrence and wider link are Unknown."),
        ],
        note="No judgment is published by the cutoff; the court's own because-field is narrow. The original court notice was not retrieved; the hearing's occurrence and any wider link are Unknown. Any wider significance is inference from timing and corporate records (ABC), not a court finding. Marked dormant: an observer holon with no expected closure at this horizon.",
        cycle_status="dormant",
    ),
]

# ---------------------------------------------------------------------------
# boundary events
# ---------------------------------------------------------------------------
BOUNDARY = [
    {
        "id": "E01", "at": "2025-04-29", "fromHolon": "H33", "toHolon": "H10",
        "kind": "signal",
        "description": "Xi Jinping visits Shanghai's Mo Su Space AI community with Chen Jining; the Shanghai AI model is publicly endorsed as a national showcase.",
        "status": "verified", "evidence": ev("S08"),
        "note": "Convention: the model has no top-down endorsement event. Xi's visit is recorded as a signal ascending from the Shanghai hub to the centre (H33→H10) and read as an endorsement in both directions; this is a schema limitation, noted in case.limits and kernel-feedback.",
    },
    {
        "id": "E02", "at": "2026-11-23", "fromHolon": None, "toHolon": "H10",
        "kind": "externality",
        "description": "US BIS adds seven entities in Singapore, Malaysia and Thailand to the Entity List, effective 23 November, including Megaspeed International and Apex Enterprise Solutions; no official document links the action to Chen's inquiry.",
        "status": "verified", "evidence": ev("S23"),
        "note": "External shock entering the party centre's sensorium the day before the announcement.",
    },
    {
        "id": "E03", "at": "2026-11-24", "fromHolon": "H35", "toHolon": "H32",
        "kind": "phenomenon",
        "description": "Media reproductions of a Shanghai court hearing listing report a pre-contractual liability hearing, Gao v. Shanghai Shuoyao Technology, at 09:30 on 24 November in Songjiang District; the original court notice was not retrieved; whether the hearing occurred and any wider link are Unknown.",
        "status": "reported", "evidence": ev("S20", "S54", "S17"),
        "note": "Reported: two media reproductions of a hearing listing agree; the original notice was not retrieved. Occurrence, case substance and any wider Nvidia/Chen link are Unknown. The link is ABC's inference from timing and corporate records, not a court finding. Status 'reported' under schema 0.2 (supported by reporting/reproduced document, not a retrieved primary record).",
    },
    {
        "id": "E04", "at": "2026-11-24", "fromHolon": "H33", "toHolon": "H10",
        "kind": "phenomenon",
        "description": "The periphery is assembled at the centre: GB300 rack at the YRD project, RMB96m collateral loan, Megaspeed/Alice Huang corporate links, Songjiang docket, CSRC/IPO exposure and the Shanghai AI funds. No official document states that these triggered the inquiry.",
        "status": "unknown", "evidence": ev("S17", "S18", "S24", "S25", "S20"),
        "note": "Recorded as the boundary event the inquiry would respond to if the Nvidia/AI/security account is correct. Its occurrence as the trigger is Unknown; the phenomenon itself is reported. The central descent cites E04 only as a hypothesis.",
    },
    {
        "id": "E05", "at": "2026-11-24", "fromHolon": "H10", "toHolon": "H00",
        "kind": "signal",
        "description": "Xinhua announces the CCDI/NSC inquiry into Chen Jining for suspected serious violations of discipline and law; the official reality is re-labelled; Shanghai platforms remove posts mentioning Chen (reported).",
        "status": "verified", "evidence": ev("S01", "S30", "S03"),
        "note": "The central f(4) action as a public signal; the announcement is also the moment the new f(6) axis is publicly applied.",
    },
    {
        "id": "E06", "at": "2026-11-24", "fromHolon": "H31", "toHolon": "H10",
        "kind": "signal",
        "description": "The Shanghai Municipal Party Standing Committee holds an expanded meeting the same evening and unanimously pledges support for the central decision.",
        "status": "verified", "evidence": ev("S03"),
        "note": "Local re-sync: the city's map is updated to match the centre's label within hours.",
    },
    {
        "id": "E07", "at": "2026-11-27", "fromHolon": "H33", "toHolon": "H00",
        "kind": "phenomenon",
        "description": "Bloomberg reports that a GB300 NVL72 rack is installed at the Yangtze River Delta Project and was pledged by Shanghai Shuoyao as collateral for a RMB96m loan from Shanghai Innovation Bank; the report is public across the macrosystem.",
        "status": "reported", "evidence": ev("S18", "S19"),
        "note": "The report exists and is verified as a report; the underlying filing facts were reviewed by Bloomberg, not independently by this analysis.",
    },
    {
        "id": "E08", "at": "2026-12-04", "fromHolon": "H33", "toHolon": "H10",
        "kind": "signal",
        "description": "Reuters reports that the CSRC is reviewing Chen-linked tech investments and that StepFun and Infinigence have suspended Hong Kong IPO plans; the Future Industries Fund says parts of the reporting do not match the facts.",
        "status": "reported", "evidence": ev("S25", "S26"),
        "note": "Reported with unnamed sources; the fund's denial is recorded in the phenomenon and in the source packet.",
    },
    {
        "id": "E09", "at": "2026-12-07", "fromHolon": "H10", "toHolon": "H00",
        "kind": "signal",
        "description": "The CPC Central Committee announces that Zhang Guoqing, Politburo member and Vice-Premier, will concurrently serve as Shanghai party secretary; the public map is re-labelled again.",
        "status": "verified", "evidence": ev("S09", "S10"),
        "note": "Replacement and re-sync: the 2027 selector's order is fulfilled by the Organization Department (E10).",
    },
    {
        "id": "E10", "at": "2026-12-07", "fromHolon": "H30", "toHolon": "H10",
        "kind": "signal",
        "description": "At the Shanghai citywide leading-cadres meeting, Shi Taifeng announces the central decision; Zhang Guoqing and Mayor Zhu Zhongming pledge support and cooperation.",
        "status": "verified", "evidence": ev("S11"),
        "note": "Local re-sync completes the visible part of the cycle; the case and the 2027 Congress remain open.",
    },
    {
        "id": "E11", "at": "2026-12-14", "fromHolon": None, "toHolon": "H10",
        "kind": "externality",
        "description": "The US Trade Representative confirms it will not loosen chip export controls to secure an extension of the tariff truce, which expires on 10 January 2027.",
        "status": "reported", "evidence": ev("S47"),
        "note": "Trade-policy reporting; the primary USTR text was not retrieved. Context for the external loop, not a claim about Chen.",
    },
]

# ---------------------------------------------------------------------------
# pin mu
# ---------------------------------------------------------------------------
PIN_MU = [
    {
        "id": "PM1",
        "selector": "Party centre (Politburo/PSC and Organization Department)",
        "selectorHolon": "H10",
        "selectee": "Chen Jining as a technocratic variation",
        "selecteeHolon": "H31",
        "direction": "stable_core_selects_variation",
        "criterion": "Technical competence, delivery and political reliability: a scientist-administrator who could run a strategic city and the AI agenda.",
        "criterionEvidence": ev("S06", "S08", "S15"),
        "outcome": "selected",
        "selected": ["Chen Jining as a technocratic variation"],
        "rejected": [],
        "pending": [],
        "capture": {"status": "not_observed", "evidence": ev("S15", "S16", "S28"), "note": "No evidence that the selectee controlled the selector; the selection is documented through appointment and endorsement."},
        "evidence": ev("S06", "S08", "S15", "S16"),
        "note": "The criterion is inferred from the career and the 2025 endorsement; it is not an official statement of the selector's reasons.",
    },
    {
        "id": "PM2",
        "selector": "Party centre (Politburo/PSC, CCDI/NSC and Organization Department)",
        "selectorHolon": "H10",
        "selectee": "Chen Jining as incumbent Shanghai party secretary",
        "selecteeHolon": "H31",
        "direction": "stable_core_selects_variation",
        "criterion": "Official: suspected serious violations of discipline and law (S01). Analysts add succession risk, factional exposure, AI/chip-file risk and Tsinghua-network entanglement (S15, S16, S24, S28).",
        "criterionEvidence": ev("S01", "S15", "S16", "S24", "S28"),
        "outcome": "rejected",
        "selected": [],
        "rejected": ["Chen Jining as incumbent Shanghai party secretary"],
        "pending": ["The specific grounds and outcome of the CCDI/NSC inquiry", "Whether the inquiry ends in expulsion/prosecution or closure"],
        "capture": {"status": "not_observed", "evidence": ev("S14", "S15", "S28"), "note": "No evidence of selector capture; the official cause remains Unknown."},
        "evidence": ev("S01", "S03", "S09", "S11"),
        "note": "The same selector that selected the variation rejects it when the criterion changes. The record does not say which criterion was decisive.",
    },
    {
        "id": "PM3",
        "selector": "Party centre (Xi's endorsement and national AI policy)",
        "selectorHolon": "H10",
        "selectee": "Shanghai AI model (Mo Su Space, state-backed funds, green channels, IPO pipeline)",
        "selecteeHolon": "H33",
        "direction": "stable_core_selects_variation",
        "criterion": "National technological self-reliance and 'new quality productive forces': a showcase AI hub delivered through state-backed capital.",
        "criterionEvidence": ev("S08", "S17", "S33"),
        "outcome": "selected",
        "selected": ["Shanghai AI model (Mo Su Space, state-backed funds, green channels, IPO pipeline)"],
        "rejected": [],
        "pending": ["The exposed IPO pipeline, fund investments and collateral model under review"],
        "capture": {"status": "not_observed", "evidence": ev("S08", "S17", "S25"), "note": "No evidence that the AI firms captured the selector; the endorsement is documented."},
        "evidence": ev("S08", "S17", "S33"),
        "note": "Selected as a growth model and later placed partly under review; the mission is retained while the exposure is contained.",
    },
    {
        "id": "PM4",
        "selector": "CPC Central Committee (announced by the Organization Department)",
        "selectorHolon": "H10",
        "selectee": "Zhang Guoqing as dual-hatted Shanghai party secretary",
        "selecteeHolon": "H31",
        "direction": "stable_core_selects_variation",
        "criterion": "Industrial and state-asset management, regional stabilisation and reliability; a dual role to buy time before 2027.",
        "criterionEvidence": ev("S35", "S36", "S37"),
        "outcome": "selected",
        "selected": ["Zhang Guoqing as dual-hatted Shanghai party secretary"],
        "rejected": [],
        "pending": ["Permanent Shanghai party secretary after Zhang", "Whether the dual role ends before the 21st Congress"],
        "capture": {"status": "not_observed", "evidence": ev("S35", "S36"), "note": "Analyst reading of the dual role; no evidence of capture."},
        "evidence": ev("S09", "S11", "S35", "S36"),
        "note": "Zhang keeps the Vice-Premiership and Politburo seat (SCMP); the dual role is read as a stabilisation move before 2027.",
    },
    {
        "id": "PM5",
        "selector": "Party centre succession selector (PSC/Politburo, 21st Congress)",
        "selectorHolon": "H10",
        "selectee": "The Shanghai party secretary post as a pipeline variation",
        "selecteeHolon": "H31",
        "direction": "stable_core_selects_variation",
        "criterion": "Visibility and delivery in the economic core; the historical record is that eight of the last ten Shanghai bosses reached the PSC.",
        "criterionEvidence": ev("S16"),
        "outcome": "mixed",
        "selected": ["The Shanghai party secretary post as a pipeline variation"],
        "rejected": ["The inference that the post guarantees PSC entry"],
        "pending": ["The permanent occupant's 2027 prospects"],
        "capture": {"status": "not_observed", "evidence": ev("S15", "S16", "S29"), "note": "The springboard is an analyst pattern, not a rule with a guaranteed outcome."},
        "evidence": ev("S15", "S16", "S29"),
        "note": "The post selects and is selected: it is a high-visibility variation in the pipeline and a risky one for its occupant.",
    },
    {
        "id": "PM6",
        "selector": "Party centre (Fifth Plenum and CCDI/NSC)",
        "selectorHolon": "H10",
        "selectee": "Discipline-first selection criterion for the 2027 cohort",
        "selecteeHolon": "H12",
        "direction": "stable_core_selects_variation",
        "criterion": "Full and rigorous party self-governance; loyalty and discipline; vetting of the 1970s cohort for the next term.",
        "criterionEvidence": ev("S12", "S27"),
        "outcome": "selected",
        "selected": ["Discipline-first selection criterion for the 2027 cohort"],
        "rejected": ["The view that technocratic delivery alone suffices for promotion"],
        "pending": ["Whether the discipline axis governs the 2027 PSC line-up", "Whether the 'seven up, eight down' norm still binds"],
        "capture": {"status": "not_observed", "evidence": ev("S12", "S27", "S28"), "note": "The axis is proposed by the core; the analysts' factional readings are not evidence of capture."},
        "evidence": ev("S12", "S13", "S27", "S28", "S01"),
        "note": "This is the f(6) axis of the central loop; the Chen inquiry is an application of it.",
    },
    {
        "id": "PM7",
        "selector": "US export-control apparatus (BIS/Commerce, Senate, DOJ) — an external selector outside the Chinese core",
        "selectorHolon": "H22",
        "selectorScope": "external",
        "selectee": "Megaspeed/Apex third-country chip-routing variation",
        "selecteeHolon": "H21",
        "direction": "stable_core_selects_variation",
        "criterion": "Compliance with US export controls; risk of diversion of advanced computing commodities to unauthorised end uses or users.",
        "criterionEvidence": ev("S23", "S17"),
        "outcome": "rejected",
        "selected": [],
        "rejected": ["Megaspeed/Apex third-country chip-routing variation"],
        "pending": ["Whether the Shanghai rack/Shuoyao exposure is resolved", "Whether Alice Huang is charged"],
        "capture": {"status": "not_observed", "evidence": ev("S23", "S43"), "note": "No evidence of capture; the selector is an external holon (H22), outside the Chinese core."},
        "evidence": ev("S17", "S18", "S23"),
        "note": "A second selection relation at the external holon; it is not part of the Chinese core's selector. Schema 0.2's selectorScope='external' records this and produces the case gap CASE-PINMU-PM7-EXTERNAL instead of a SelectorOutsideDeclaredCore warning.",
    },
]

# ---------------------------------------------------------------------------
# stability gradient
# ---------------------------------------------------------------------------
STABILITY = {
    "coreSelectorHolon": "H10",
    "coreSelectorName": "Party centre (Politburo/PSC, CCDI/NSC and Organization Department) operating the discipline-first 2027 selection map",
    "coreEntropy": "low",
    "periphery": [
        {"id": "P1", "name": "Chen Jining / Shanghai party committee", "holon": "H31", "entropy": "medium",
         "variation": "Technocratic delivery, AI-hub growth and personal networks.", "evidence": ev("S06", "S08", "S15", "S29")},
        {"id": "P2", "name": "Shanghai AI/data complex", "holon": "H33", "entropy": "high",
         "variation": "Projects, chip supply, collateral loans and IPO timing.", "evidence": ev("S17", "S18", "S25")},
        {"id": "P3", "name": "Shanghai AI funds", "holon": "H34", "entropy": "medium",
         "variation": "Fund deployment, future-industries bets and listed portfolio.", "evidence": ev("S25", "S32", "S33")},
        {"id": "P4", "name": "Nvidia/Megaspeed/Alice Huang chain", "holon": "H21", "entropy": "high",
         "variation": "Third-country routing, the NVL72 rack and large cross-border deals.", "evidence": ev("S17", "S18", "S23", "S45")},
        {"id": "P5", "name": "2027 candidate field", "holon": "H11", "entropy": "high",
         "variation": "PSC aspirants, age norms and factional speculation.", "evidence": ev("S15", "S16", "S27", "S28")},
        {"id": "P6", "name": "Shanghai growth model", "holon": "H30", "entropy": "medium",
         "variation": "Green channels, state-backed IPO pipeline and the five centres.", "evidence": ev("S11", "S17")},
    ],
    "arbitration": {
        "mechanism": "CCDI/NSC inquiry plus central appointment (Organization Department) plus local re-sync meetings, within the Fifth Plenum's discipline framework.",
        "criteria": ["discipline and law", "political reliability", "growth/security balance", "2027 succession", "stability of the Shanghai economic core"],
        "mode": "mixed",
        "evidence": ev("S01", "S03", "S09", "S11", "S12", "S27"),
    },
    "integrated": [
        {"variation": "Shanghai's growth and AI mission (five centres; high-quality development)",
         "into": "H10/H30 shared map under Zhang Guoqing",
         "how": "Zhang's 7 Dec speech retains the five centres and the development mission while asserting discipline; Mayor Zhu pledges support.",
         "evidence": ev("S11")},
        {"variation": "Discipline-first selection axis (Fifth Plenum Decision)",
         "into": "H10 2027 selector",
         "how": "The Fifth Plenum adopts the self-governance Decision; the Chen inquiry and the replacement are framed as applications of the discipline norm.",
         "evidence": ev("S12", "S27", "S28")},
        {"variation": "Zhang Guoqing's industrial and state-asset management profile",
         "into": "H30 leadership",
         "how": "Appointed concurrently; retains the Vice-Premiership; analysts read the dual role as stabilisation before 2027.",
         "evidence": ev("S09", "S35", "S36")},
    ],
    "suppression": {
        "status": "some",
        "evidence": ev("S01", "S03", "S09", "S11", "S30"),
        "note": "Containment of Chen's network, removal of posts, and a review of the exposed IPO/collateral model; no evidence of systematic suppression of the private AI sector beyond reported risk aversion.",
    },
    "gradientDirection": "core_to_periphery",
    "evidence": ev("S01", "S11", "S12", "S15", "S17", "S27", "S30"),
    "note": "Low-entropy core relative to the periphery; the core selects, rejects and re-labels while integrating the growth mission. The gradient is nested rather than one-way: the periphery's risk (rack, collateral, security) also feeds back into the core.",
}

# ---------------------------------------------------------------------------
# core-periphery
# ---------------------------------------------------------------------------
CORE_PERIPHERY = {
    "consensusCore": [
        {"id": "C1", "proposition": "Chen Jining was a Politburo member, Shanghai party secretary and technocrat (Tsinghua president, environmental protection minister, Beijing mayor).",
         "confidence": "high", "status": "verified", "evidence": ev("S06", "S07")},
        {"id": "C2", "proposition": "Shanghai's AI hub was endorsed at the highest level: Xi visited Mo Su Space on 29 Apr 2025 with Chen; the city's mission is the five centres and high-quality development.",
         "confidence": "high", "status": "verified", "evidence": ev("S08", "S11")},
        {"id": "C4", "proposition": "After 24 November the official position is that Chen is under CCDI/NSC investigation for suspected serious violations of discipline and law; the central decision is correct; discipline has no restricted zone; Shanghai's mission continues under Zhang Guoqing.",
         "confidence": "high", "status": "verified", "evidence": ev("S01", "S03", "S09", "S11")},
        {"id": "C5", "proposition": "The Fifth Plenum adopted the party-self-governance Decision and set the 21st Congress for H2 2027; leadership messaging places discipline at the centre of the coming cycle.",
         "confidence": "high", "status": "verified", "evidence": ev("S12", "S27", "S28")},
        {"id": "C6", "proposition": "The official record gives no details of the conduct alleged and states no link to Nvidia, Megaspeed, the Shuoyao loan, the AI funds or the 2027 succession.",
         "confidence": "high", "status": "verified", "evidence": ev("S01", "S24")},
        {"id": "C7", "proposition": "Chen Jining has not been expelled or formally removed from the Politburo; he is under investigation and was replaced as Shanghai party secretary on 7 December 2026.",
         "confidence": "high", "status": "verified", "evidence": ev("S01", "S09", "S11")},
    ],
    "peripheralPhenomena": [
        {"id": "P0", "description": "Official announcement: CCDI/NSC inquiry into Chen Jining for suspected serious violations of discipline and law, with no details (24 Nov 2026).",
         "confidence": "high", "status": "verified", "evidence": ev("S01", "S40")},
        {"id": "P1", "description": "NYT profile of Alice Huang and Megaspeed; Singapore's MHA says there is insufficient evidence on possible inaccurate declarations, but records that she knowingly provided inaccurate information, received a stern warning and was barred from re-entry, and says she was not investigated for espionage (10–12 Nov 2026); US scrutiny of chip routing.",
         "confidence": "medium", "status": "reported", "evidence": ev("S44", "S45", "S58")},
        {"id": "P2", "description": "US BIS Entity List action effective 23 Nov 2026 against Megaspeed, Apex, Swiftdata and four other entities, citing significant risk of diversion.",
         "confidence": "high", "status": "verified", "evidence": ev("S23")},
        {"id": "P3", "description": "Songjiang hearing listing, Gao v. Shanghai Shuoyao Technology: media reproductions of the court listing report a hearing at 09:30 on 24 Nov 2026; the listing does not mention Nvidia, Megaspeed or Chen; the original notice was not retrieved; occurrence, case substance and any wider link are Unknown.",
         "confidence": "medium", "status": "reported", "evidence": ev("S20", "S54")},
        {"id": "P4", "description": "A GB300 NVL72 rack at the Yangtze River Delta Project was pledged by Shuoyao as collateral for a RMB96m loan from Shanghai Innovation Bank; ABC links Shuoyao and the unit to Megaspeed's former executive and controlling shareholder, Alice Huang, via Chinese corporate records; Shuoyao said in a public statement that it is one of Megaspeed's service providers and that the relationship is limited to ordinary commercial cooperation; Megaspeed rejected reported claims about its supply-chain practices and says Huang left in August 2025.",
         "confidence": "medium", "status": "reported", "evidence": ev("S17", "S18", "S19", "S21", "S53", "S56", "S59", "S60")},
        {"id": "P5", "description": "Reuters: the CSRC is reviewing Chen-linked tech investments; StepFun and Infinigence suspend Hong Kong IPO plans; the Future Industries Fund disputes parts of the reporting.",
         "confidence": "medium", "status": "reported", "evidence": ev("S25", "S26")},
        {"id": "P6", "description": "WSJ, via secondary summaries: Xi's frustration with Shanghai's AI development helped bring Chen down; AI executives were summoned; no official has linked the inquiry to AI.",
         "confidence": "low", "status": "alleged", "evidence": ev("S24", "S25")},
        {"id": "P7", "description": "Reports of risk aversion and a private-AI 'deep freeze' in Shanghai after Chen's replacement as Shanghai party secretary.",
         "confidence": "low", "status": "reported", "evidence": ev("S37", "S17")},
        {"id": "P8", "description": "Analyst commentary offering competing explanations: succession/springboard risk (Chen widely seen as a PSC contender; eight of the last ten Shanghai bosses reached the PSC), factional competition, Tsinghua-network entanglement and 'clearing the ground' before 2027.",
         "confidence": "low", "status": "alleged", "evidence": ev("S15", "S16", "S27", "S28", "S29")},
        {"id": "P9", "description": "Timeline of Chen's final public weeks: 13 Nov standing committee on Congress delegates (reported 14 Nov; eleven days before the announcement); 16 Nov anti-corruption meeting; 18 Nov Roche meeting; 19 Nov COSCO inspection; 23 Nov discipline-commission site still carrying the report (reported).",
         "confidence": "high", "status": "verified", "evidence": ev("S04", "S05", "S57", "S29", "S31", "S51")},
    ],
    "theories": [
        {"id": "T1", "proposition": "Official discipline-and-law account: the inquiry is a discipline/law matter and the official wording is the whole public explanation at this stage. This is the official account, not a finding that the conduct occurred or that the official account is the whole truth.",
         "fromPhenomena": ["P0"], "confidence": "high", "status": "verified", "evidence": ev("S01", "S27"), "state": "integrated"},
        {"id": "T2", "proposition": "AI/Nvidia/security account: the YRD rack, collateral loan, Megaspeed links and US blacklist exposed a diversion or security problem that triggered central action.",
         "fromPhenomena": ["P1", "P2", "P4", "P5"], "confidence": "medium", "status": "alleged", "evidence": ev("S17", "S18", "S23", "S24"), "state": "contested"},
        {"id": "T3", "proposition": "Succession/factional account: Chen was a PSC contender and springboard risk; the removal reshapes the 2027 line-up and network balance.",
         "fromPhenomena": ["P8"], "confidence": "low", "status": "alleged", "evidence": ev("S15", "S16", "S28", "S29"), "state": "contested"},
        {"id": "T4", "proposition": "Growth-model risk account: state-backed AI funds, green channels, collateral lending and the IPO pipeline created financial and compliance risk that the centre moved to contain.",
         "fromPhenomena": ["P4", "P5", "P7"], "confidence": "medium", "status": "alleged", "evidence": ev("S17", "S25", "S37"), "state": "contested"},
        {"id": "T5", "proposition": "Leader-frustration account (WSJ): Xi's unhappiness with Shanghai's AI development was a direct cause.",
         "fromPhenomena": ["P6"], "confidence": "low", "status": "alleged", "evidence": ev("S24", "S25"), "state": "candidate"},
        {"id": "T6", "proposition": "Discipline-as-2027-vetting account (Carnegie): the inquiry is part of a discipline machine that vets the 1970s cohort for the 21st Congress.",
         "fromPhenomena": ["P0", "P8"], "confidence": "medium", "status": "alleged", "evidence": ev("S12", "S27", "S28"), "state": "candidate"},
        {"id": "T7", "proposition": "Truth-of-violations account: Chen committed the serious violations alleged, as a future CCDI case report would establish. The record does not establish this.",
         "fromPhenomena": ["P0"], "confidence": "low", "status": "unknown", "evidence": ev(), "state": "candidate"},
    ],
    "pathToCore": [
        {"id": "PT1", "from": "P0", "via": "T1", "to": "C4",
         "mechanism": "The announcement is itself the public re-labelling; T1 (the official discipline-and-law account) is consolidated into C4 as the stated official position, with no detail. This consolidates the account, not the truth of the conduct; T7 remains Unknown.",
         "status": "completed", "evidence": ev("S01", "S27")},
        {"id": "PT2", "from": "P4", "via": "T2", "to": "C4",
         "mechanism": "The AI/Nvidia/security account has not been consolidated into the official core; it remains reported and contested; no official document links it to the inquiry.",
         "status": "open", "evidence": ev("S17", "S18", "S24")},
        {"id": "PT3", "from": "P8", "via": "T3", "to": "C4",
         "mechanism": "Succession/factional accounts circulate in reporting and analysis but are not part of the official explanation; no official document addresses them.",
         "status": "open", "evidence": ev("S15", "S16", "S28")},
        {"id": "PT4", "from": "P4", "via": "T4", "to": "C4",
         "mechanism": "The growth-model risk account is not consolidated; the centre retains the mission while reviewing the model, and the fund disputes parts of the reporting.",
         "status": "open", "evidence": ev("S17", "S25", "S37")},
        {"id": "PT5", "from": "P6", "via": "T5", "to": "C4",
         "mechanism": "WSJ's leader-frustration report is unverified and has no official confirmation; it has not been consolidated into the core.",
         "status": "blocked", "evidence": ev("S24", "S25")},
        {"id": "PT6", "from": "P8", "via": "T6", "to": "C5",
         "mechanism": "The discipline-as-vetting account is partially reflected in the Fifth Plenum Decision and leadership messaging; whether it governs the 2027 selection is not yet observed.",
         "status": "open", "evidence": ev("S12", "S27", "S28")},
    ],
    "contradictions": [
        {"id": "X1", "claims": ["T1", "T2"], "status": "open",
         "handling": "Kept open: the official discipline account and the AI/Nvidia/security account both fit the timing; no official document links them; the record does not adjudicate.",
         "evidence": ev("S01", "S17", "S18", "S24")},
        {"id": "X2", "claims": ["T1", "T3"], "status": "open",
         "handling": "Kept open: discipline versus succession/factional readings; officials do not address factional claims and analysts cannot verify them.",
         "evidence": ev("S01", "S15", "S16", "S28")},
        {"id": "X3", "claims": ["C2", "T4"], "status": "open",
         "handling": "Kept open: the Shanghai AI hub as national showcase versus the state-backed growth model as risk; the centre retains the mission while reviewing the model.",
         "evidence": ev("S08", "S17", "S25", "S37")},
    ],
    "consensusStatus": "contested",
    "confidenceGradient": "core_high_periphery_low",
    "sensorStatus": "active",
    "absorption": {
        "status": "selective",
        "evidence": ev("S11", "S12", "S25", "S27"),
        "note": "The growth/AI mission and the discipline axis are retained; Chen's network is contained; the AI/Nvidia explanation is not absorbed into the official core. Analyst warnings of over-absorption of the discipline frame are noted but not established.",
    },
    "evidence": ev("S01", "S11", "S12", "S15", "S17", "S18", "S23", "S25", "S27", "S28"),
    "note": "The event is settled; the explanation is contested. The official core is silent exactly where the periphery is loudest. The confidence gradient is core-high/periphery-low for the event, with a causal hollow at the core.",
}

# ---------------------------------------------------------------------------
# de-yi
# ---------------------------------------------------------------------------
DE_YI = {
    "levels": [
        {
            "id": "DY1",
            "holon": "H10",
            "coordinationFunction": "Final selection of cadres and direction; absorbs contradictions (succession, security, growth) that no lower holon can resolve.",
            "de": "Capacity to put a Politburo-level city leader under investigation and replace him as party secretary within days, retain the stated growth/AI mission, and re-label the official map without systemic breakdown.",
            "yi": "Party-state continuity across the 2027 horizon: Shanghai's leadership changed, the city's mission retained, the discipline framework extended.",
            "participation": [
                {"who": "Shanghai Municipal Party Committee, municipal government, AI firms and state banks",
                 "how": "Receive the decision, pledge support and continue operations; their participation runs upward through reporting and loyalty, not through choice of the selector.",
                 "evidence": ev("S03", "S11")},
                {"who": "CCDI/NSC and Organization Department",
                 "how": "Investigate and implement the replacement; the discipline arm and the cadre arm carry the centre's decision.",
                 "evidence": ev("S01", "S09", "S11")},
            ],
            "diagnostics": {
                "functionalSubstitution": {
                    "finding": "partial",
                    "basis": "The buyer function is observable: the centre ended a Politburo-level uncertainty within days and kept the city's administration running. No removal experiment or comparison case measures whether the lower holons would have suffered less without it; the counterfactual is qualitative.",
                    "removalCounterfactual": "Without a central buyer, the contradiction between the Shanghai growth model and the discipline/security exposure would have no final adjudicator; the likely harm is prolonged uncertainty in the AI/IPO pipeline and a leadership vacuum, but this is inferred, not measured.",
                    "evidence": ev("S01", "S03", "S09", "S11"),
                },
                "upwardAccountability": {
                    "finding": "partial",
                    "basis": "The centre depends on the lower rungs for growth, tax, compliance and the AI ecosystem, and the 2027 legitimacy of the selectors depends on delivery and order. But the dependence is not enforced by an external sanction, and the centre can remove a local leader without local accountability.",
                    "dependence": "The centre's growth and AI agenda depends on Shanghai's firms, banks and officials; the Fifth Plenum's discipline Decision depends on cadre compliance; the 2027 selection depends on the wider party accepting the result.",
                    "evidence": ev("S11", "S12", "S27", "S37"),
                },
                "nesting": {
                    "finding": "partial",
                    "basis": "The centre retained the city's growth mission and its AI agenda (enabling lower-level De), but the removal and the reported risk aversion may suppress local initiative and private AI; the record shows both enabling and stress.",
                    "lowerDe": "Shanghai's officials retain operational authority under Zhang; state-backed AI firms keep their mission; private AI faces a reported deep freeze and risk aversion; the exposed IPO pipeline is suspended.",
                    "evidence": ev("S11", "S25", "S37"),
                },
            },
            "failureModes": [
                {"mode": "functional_drift", "present": False, "evidence": ev("S01", "S09"), "note": "The buyer function was exercised; no evidence of a functionless survival."},
                {"mode": "accountability_decoupling", "present": "unknown", "evidence": ev("S11", "S27", "S37"), "note": "The centre can act without local accountability; whether its dependence on lower-rung growth is structurally enforced is not observable."},
                {"mode": "nesting_inversion", "present": "unknown", "evidence": ev("S25", "S37"), "note": "Reported risk aversion and IPO suspensions are stress indicators; systematic inversion is not established."},
                {"mode": "calcification", "present": False, "evidence": ev("S09", "S12"), "note": "Fast replacement and an explicit new discipline axis; no refusal to adapt recorded."},
            ],
            "buyerOfLastResort": {
                "status": "named", "holon": "H10",
                "description": "The contradiction between Shanghai's growth/AI model and the discipline/security/succession risk cannot be resolved at H30/H31: a Politburo member's exposure and the 2027 selection risk require the centre's final decision.",
                "arisesAtHolon": "H30",
                "contradictionsAbsorbed": ["Shanghai growth model versus discipline/security exposure", "2027 succession risk and the springboard", "local De versus upward accountability"],
                "evidence": ev("S01", "S03", "S09", "S11"),
                "note": "The CSRC review is reported (S25/S26) and is not counted as a verified act of the party centre; it is carried in the residual evidence.",
            },
            "residualOwner": {
                "status": "distributed",
                "owner": "Shanghai AI firms, state-backed banks, the funds, the Shanghai party-state and the 2027 candidate field",
                "ownerHolons": ["H33", "H32", "H34", "H31", "H11"],
                "residual": "IPO timing lost; collateral/loan exposure; risk aversion in private AI; Shanghai's reduced political pipeline; uncertainty over the 2027 selection rules.",
                "evidence": ev("S15", "S25", "S26", "S37"),
                "note": "Distributed residual under schema 0.2: carried by the AI complex (H33), banks (H32), funds (H34), the Shanghai party-state (H31) and the 2027 candidate field (H11). The essay's 'no single formal owner; it is carried at the edge' is the same claim in prose.",
            },
            "note": "Diagnostics are partial, not passes: the replacement and accountability counterfactuals are not measured. The buyer is named (inquiry, replacement, stated mission) and the residual is distributed, not unowned. The reported CSRC review is not a verified buyer act.",
        },
        {
            "id": "DY2",
            "holon": "H31",
            "coordinationFunction": "Translate central direction into local growth, the AI hub, foreign-investment confidence and political order in China's economic core.",
            "de": "Chen's local De: delivered growth, the AI hub, foreign business confidence and the five centres; functional and measurable in the AI ecosystem and investor sentiment.",
            "yi": "Local unity of party committee, municipal government, SOEs, banks, AI firms and foreign investors around the Shanghai growth model.",
            "participation": [
                {"who": "AI firms and unicorns (Mo Su Space, StepFun, Infinigence, the YRD project)",
                 "how": "Received state-backed capital, green channels, project approvals and political sponsorship.",
                 "evidence": ev("S08", "S17")},
                {"who": "Foreign businesses and investors",
                 "how": "Responded to Chen's pro-investment posture; Reuters cites the LVMH pavilion as a symbol of foreign-investor confidence.",
                 "evidence": ev("S16")},
                {"who": "CCDI/NSC and the central leadership",
                 "how": "Selected, endorsed (Xi's visit), then investigated; the local De was constituted upward.",
                 "evidence": ev("S08", "S01")},
            ],
            "diagnostics": {
                "functionalSubstitution": {
                    "finding": "partial",
                    "basis": "Removing the local head produced measurable effects (IPO suspensions, risk aversion, uncertainty), but those effects confuse the party committee with the state-backed capital structure and the central review; no clean counterfactual exists.",
                    "removalCounterfactual": "Without the Shanghai party committee's coordination, the AI funding/project/IPO pipeline loses its political node; firms delay listings and banks reassess exposure. The record shows a chill after the removal but cannot isolate the committee's contribution from the CSRC review and market conditions.",
                    "evidence": ev("S03", "S25", "S26", "S37"),
                },
                "upwardAccountability": {
                    "finding": "partial",
                    "basis": "The local leadership depends on the centre for its persistence; its authority is delegated from above and can be revoked within days. Dependence exists, but it runs upward; local accountability to firms, banks or residents is not structurally enforced.",
                    "dependence": "The Shanghai committee depends on the centre for appointment, policy space and the 2027 framework; the centre depends on Shanghai for growth and the AI showcase.",
                    "evidence": ev("S01", "S06", "S08", "S09"),
                },
                "nesting": {
                    "finding": "partial",
                    "basis": "Enabled state-backed AI firms and funds, but created dependence and collateral risk; private AI and bank balance sheets were exposed; a chill is reported.",
                    "lowerDe": "State-backed firms received capital and green channels; private AI faces risk aversion; banks hold potentially illiquid GPU collateral; district officials face stronger risk constraints.",
                    "evidence": ev("S17", "S25", "S37"),
                },
            },
            "failureModes": [
                {"mode": "functional_drift", "present": False, "evidence": ev("S08", "S17"), "note": "The local growth and AI function was active."},
                {"mode": "accountability_decoupling", "present": "unknown", "evidence": ev("S01", "S09"), "note": "The local model depends on upward protection; whether it is decoupled from local accountability is a structural reading, not a recorded fact."},
                {"mode": "nesting_inversion", "present": "unknown", "evidence": ev("S25", "S37"), "note": "Evidence of chill, but not of systematic suppression."},
                {"mode": "calcification", "present": False, "evidence": ev("S17", "S25"), "note": "The model was expanding, not refusing to adapt; the review is central."},
            ],
            "buyerOfLastResort": {
                "status": "named", "holon": "H10",
                "description": "The contradiction between the Shanghai growth model and the discipline/security exposure cannot be resolved at H31; it is bought by the centre.",
                "arisesAtHolon": "H31",
                "contradictionsAbsorbed": ["local De versus upward accountability", "growth versus risk"],
                "evidence": ev("S01", "S03", "S11"),
            },
            "residualOwner": {
                "status": "distributed",
                "owner": "Shanghai AI firms, banks and the city's political pipeline",
                "ownerHolons": ["H33", "H32", "H31"],
                "residual": "Suspended listings, collateral revaluation, a private-AI chill and a damaged springboard reputation.",
                "evidence": ev("S25", "S37"),
                "note": "Distributed across firms, banks and the city's political pipeline.",
            },
            "note": "Chen's local De was real but upward-constituted; the nesting test is partial because the model both enabled state-backed firms and exposed private AI and banks.",
        },
        {
            "id": "DY3",
            "holon": "H33",
            "coordinationFunction": "Build models, compute and data-centre capacity; attract state-backed capital; list on public markets.",
            "de": "Technical delivery and growth: the hub's ability to attract talent, capital and political sponsorship.",
            "yi": "The Shanghai AI ecosystem: firms, compute, projects and listings.",
            "participation": [
                {"who": "Shanghai state (funds, banks, green channels)",
                 "how": "Capital, collateral lending and approvals.",
                 "evidence": ev("S17", "S25")},
                {"who": "Nvidia/Megaspeed",
                 "how": "Hardware supply and third-country routing; the rack is the collateral and the compliance question.",
                 "evidence": ev("S18", "S23")},
            ],
            "diagnostics": {
                "functionalSubstitution": {
                    "finding": "partial",
                    "basis": "Firms and projects depend on state-backed capital and chip supply; removing the AI complex would harm the hub, but the counterfactual (a different financing model) is not observed.",
                    "removalCounterfactual": "Without the state-backed AI complex, Shanghai's model and IPO pipeline would shrink; the record cannot separate the firms' function from the state's capital.",
                    "evidence": ev("S17", "S33"),
                },
                "upwardAccountability": {
                    "finding": "unknown",
                    "basis": "The firms depend on the state and on markets; whether that dependence is structurally enforced in a way that makes their De accountable to lower rungs (employees, clients, private investors) is not shown in the record.",
                    "whatWouldResolve": "Cap-table and contract data, post-review investment decisions, and evidence on employee/client representation.",
                    "evidence": ev("S17", "S25", "S37"),
                },
                "nesting": {
                    "finding": "partial",
                    "basis": "Firms enable their employees and the local ecosystem; the state-backed model may crowd out private AI and tie firms to political cycles.",
                    "lowerDe": "Engineering capacity is enabled; private competitors face a state-backed advantage; the listing pipeline is frozen.",
                    "evidence": ev("S17", "S25", "S37"),
                },
            },
            "failureModes": [
                {"mode": "functional_drift", "present": False, "evidence": ev("S17", "S33"), "note": "The AI function is active."},
                {"mode": "accountability_decoupling", "present": "unknown", "evidence": ev("S25", "S37"), "note": "The firms' accountability to the state and to markets is not enough to assess decoupling from lower rungs."},
                {"mode": "nesting_inversion", "present": "unknown", "evidence": ev("S25", "S37"), "note": "Crowding-out of private AI is reported, not established."},
                {"mode": "calcification", "present": "unknown", "evidence": ev("S17", "S25"), "note": "The listing model is under review; whether the ecosystem can adapt without state backing is open."},
            ],
            "buyerOfLastResort": {
                "status": "named", "holon": "H10",
                "description": "The contradiction between the firms' growth/IPO expectations and the security/compliance exposure cannot be resolved at H33/H30; the centre and the state-backed funds absorb it by suspending listings and reviewing investments.",
                "arisesAtHolon": "H33",
                "contradictionsAbsorbed": ["IPO timing versus compliance review", "collateral value versus chip controls"],
                "evidence": ev("S25", "S26", "S18"),
            },
            "residualOwner": {
                "status": "named",
                "owner": "StepFun, Infinigence, private AI firms and their investors, including Shanghai state capital",
                "ownerHolon": "H33",
                "residual": "Suspended listings, delayed capital, collateral uncertainty and a hiring/investment chill.",
                "evidence": ev("S25", "S26", "S37"),
            },
            "note": "The fast peripheral loop bears the first-order residual; its because-field is narrow (listings, exposure) but its exposure feeds the centre.",
        },
        {
            "id": "DY4",
            "holon": "H34",
            "coordinationFunction": "Allocate patient capital to AI and future industries; signal state support; select portfolio firms.",
            "de": "Capacity to fund early-stage and hard-tech AI and attract co-investors: the RMB22.5bn AI mother fund and the RMB15bn Future Industries Fund.",
            "yi": "The state-guided AI capital ecosystem.",
            "participation": [
                {"who": "Municipal government and Shanghai Guotou",
                 "how": "Capital and mandate; the fund is almost entirely municipal money.",
                 "evidence": ev("S33", "S34")},
                {"who": "Portfolio firms and co-investors",
                 "how": "Applications, co-investment and listing plans.",
                 "evidence": ev("S25", "S33")},
            ],
            "diagnostics": {
                "functionalSubstitution": {
                    "finding": "partial",
                    "basis": "The funds perform a capital-allocation function that private markets did not fully supply for hard-tech AI; removing them would shrink early-stage capital, but the counterfactual is not measured.",
                    "removalCounterfactual": "Without the funds, hard-tech AI in Shanghai would rely on private capital; the observed IPO pipeline and state-backed firms suggest a gap, but no comparison is available.",
                    "evidence": ev("S17", "S26", "S33"),
                },
                "upwardAccountability": {
                    "finding": "partial",
                    "basis": "The funds depend on a municipal and party mandate and are almost entirely municipal money; their accountability runs upward, not to private LPs or the portfolio's lower rungs.",
                    "dependence": "Fund deployment depends on municipal and central policy and political sponsorship; portfolio firms depend on the fund; the fund is now under reported CSRC review.",
                    "evidence": ev("S25", "S32", "S33"),
                },
                "nesting": {
                    "finding": "partial",
                    "basis": "The funds enable portfolio firms with capital and credibility but tie them to political cycles and review risk; private AI may be crowded out.",
                    "lowerDe": "Portfolio firms get capital and signalling; private AI faces a state-backed advantage and a chill.",
                    "evidence": ev("S25", "S26", "S37"),
                },
            },
            "failureModes": [
                {"mode": "functional_drift", "present": False, "evidence": ev("S33", "S34"), "note": "The funds are active."},
                {"mode": "accountability_decoupling", "present": "unknown", "evidence": ev("S25", "S32"), "note": "Upward accountability is clear; whether that amounts to decoupling from lower rungs is not established."},
                {"mode": "nesting_inversion", "present": "unknown", "evidence": ev("S25", "S37"), "note": "Crowding-out is a risk, not a recorded finding."},
                {"mode": "calcification", "present": False, "evidence": ev("S25", "S32"), "note": "The fund's mandate is under review, not refusing to adapt."},
            ],
            "buyerOfLastResort": {
                "status": "named", "holon": "H10",
                "description": "The contradiction between the fund's portfolio/IPO expectations and the review/security risk is absorbed by the centre and the fund through suspension and review.",
                "arisesAtHolon": "H34",
                "contradictionsAbsorbed": ["portfolio/IPO expectations versus review risk"],
                "evidence": ev("S25", "S26"),
            },
            "residualOwner": {
                "status": "named",
                "owner": "Shanghai municipal state capital, fund LPs and portfolio firms",
                "ownerHolon": "H34",
                "residual": "Approved-but-unrealised investments, portfolio valuation/listing delays and a political risk premium.",
                "evidence": ev("S25", "S26", "S32"),
            },
            "note": "The fund is a delegated capital allocator inside the Shanghai party-state complex; its key weakness is upward accountability without independent lower-rung voice.",
        },
    ],
    "evidence": ev("S01", "S03", "S09", "S11", "S12", "S25", "S27", "S33", "S37"),
    "note": "Diagnostics are partial or unknown where the counterfactuals are not observable; failure modes marked unknown are carried into the gap register. The buyer is the party centre at every level; the residual is carried at the periphery.",
}

# ---------------------------------------------------------------------------
# macrosystemic consensus
# ---------------------------------------------------------------------------
AGENT_F2 = [
    {"agentHolon": "H10", "reactions": [
        "R1: Open the CCDI/NSC inquiry and announce Chen's removal (24 Nov 2026).",
        "R2: Appoint Zhang Guoqing concurrently as Shanghai party secretary (7 Dec 2026).",
        "R3: Retain the five-centres growth and AI mission while asserting discipline.",
        "R4: Keep the 21st Congress timetable and the discipline-vetting axis.",
    ], "evidence": ev("S01", "S09", "S11", "S12")},
    {"agentHolon": "H12", "reactions": [
        "R5: Investigate and verify the alleged violations; disclose no details until the case is concluded.",
        "R6: Apply the no-restricted-zones norm to a Politburo member.",
        "R7: Use the case as a signal in 2027 cadre vetting.",
    ], "evidence": ev("S01", "S27", "S28")},
    {"agentHolon": "H31", "reactions": [
        "R8: Pledge support at the 24 Nov standing-committee meeting.",
        "R9: Re-sync under Zhang at the 7 Dec cadres meeting.",
        "R10: Protect the city's AI mission and administrative continuity.",
    ], "evidence": ev("S03", "S11")},
    {"agentHolon": "H33", "reactions": [
        "R11: Suspend or delay Hong Kong IPO plans.",
        "R12: Preserve operations and seek clarity; reduce exposure to review.",
    ], "evidence": ev("S25", "S26")},
    {"agentHolon": "H32", "reactions": [
        "R13: Continue municipal operations and pledge support under the new leadership.",
        "R14: Reassess bank exposure to GPU collateral and state-backed AI investments.",
    ], "evidence": ev("S11", "S18", "S25")},
    {"agentHolon": "H34", "reactions": [
        "R15: Review fund portfolios and Chen-linked investments; dispute parts of the reporting.",
    ], "evidence": ev("S25", "S26")},
    {"agentHolon": "H21", "reactions": [
        "R16: Nvidia keeps investigating Megaspeed and cooperating; says it found no evidence of diversion.",
    ], "evidence": ev("S49", "S50")},
    {"agentHolon": "H22", "reactions": [
        "R17: Enforce export controls (Entity List effective 23 Nov 2026).",
        "R18: Hold Senate scrutiny of Nvidia and Megaspeed; keep chip-export relief separate from the tariff truce.",
    ], "evidence": ev("S23", "S47", "S49")},
    {"agentHolon": "H40", "reactions": [
        "R19: Read the removal as succession/factional risk and a broken Shanghai springboard.",
        "R20: Read it as discipline/anti-corruption normalisation and 2027 vetting.",
        "R21: Read it as the Nvidia/AI security shockwave.",
        "R22: Predict risk aversion and 'do less, stay safer'.",
    ], "evidence": ev("S15", "S16", "S17", "S24", "S27", "S28")},
]

SYSTEMIC = [
    "S1: Risk aversion among local officials and private AI investors; delayed decisions.",
    "S2: IPO delays and re-pricing of state-backed AI assets.",
    "S3: Uncertainty over GPU collateral and bank exposure.",
    "S4: A chill in private AI finance; possible shift of AI activity to other cities or jurisdictions.",
    "S5: A narrowed 2027 candidate field and speculation about the PSC line-up.",
    "S6: US-China trade-truce and export-control uncertainty (truce expiring 10 Jan 2027).",
    "S7: A self-reinforcing discipline and vetting cycle ahead of the 21st Congress.",
    "S8: Reputational risk for Shanghai's springboard model and for the tech-friendly local state.",
]

# exact union, in a stable order
MS_F2_UNION = []
for a in AGENT_F2:
    for r in a["reactions"]:
        MS_F2_UNION.append(r)
MS_F2_UNION.extend(SYSTEMIC)

MACRO = {
    "msHolon": "H00",
    "siso": {
        "input": {
            "description": "Sovereign inputs: the Fifth Plenum's discipline Decision and 2027 Congress timetable; the party centre's selection and replacement decisions; Shanghai's state-backed AI model and funds; US export controls and the Entity List; market and security reporting.",
            "status": "verified",
            "evidence": ev("S01", "S09", "S12", "S17", "S23", "S25"),
        },
        "output": {
            "description": "Sovereign outputs: the inquiry and the appointment; the re-labelled 2027 discipline axis; an open case; suspended IPOs and a reported CSRC review; the retained five-centres mission; unresolved collateral and 2027 uncertainty.",
            "status": "verified",
            "evidence": ev("S01", "S09", "S11", "S25", "S26"),
        },
        "constraint": "Output sovereignty cannot exceed input sovereignty: the centre can announce, replace and re-label; it cannot yet publish the grounds, close the case, restore the IPO window, make the collateral liquid, or settle the 2027 line-up.",
    },
    "claims": [
        {"id": "MS1", "statement": "The 21st National Congress will convene in H2 2027; the Fifth Plenum adopted a resolution on full and rigorous party self-governance and placed discipline at the centre of the coming cycle.",
         "region": "core", "confidence": "high", "status": "verified", "evidence": ev("S12", "S27")},
        {"id": "MS2", "statement": "A Politburo member and Shanghai party secretary is under CCDI/NSC investigation for suspected serious violations of discipline and law; the central decision is officially supported; the city's mission continues under Zhang Guoqing.",
         "region": "core", "confidence": "high", "status": "verified", "evidence": ev("S01", "S03", "S09", "S11")},
        {"id": "MS3", "statement": "The official record gives no details of the conduct alleged and states no link to Nvidia, Megaspeed, the Shuoyao loan, the AI funds or the 2027 succession.",
         "region": "core", "confidence": "high", "status": "verified", "evidence": ev("S01", "S24")},
        {"id": "MS4", "statement": "Western reporting and analysts infer connections to the Nvidia/Megaspeed security file, the Shanghai AI growth model, succession/factional competition, or a combination; none is confirmed by officials.",
         "region": "contested", "confidence": "medium", "status": "alleged", "evidence": ev("S15", "S16", "S17", "S24", "S28")},
        {"id": "MS5", "statement": "Shanghai's state-backed AI firms and funds face heightened scrutiny; StepFun and Infinigence suspended Hong Kong IPO plans; the Future Industries Fund disputes parts of the reporting.",
         "region": "contested", "confidence": "medium", "status": "alleged", "evidence": ev("S25", "S26")},
        {"id": "MS6", "statement": "A GB300 NVL72 rack at the Yangtze River Delta Project was pledged as collateral for a RMB96m loan from Shanghai Innovation Bank; corporate links run to Megaspeed and Alice Huang.",
         "region": "contested", "confidence": "medium", "status": "alleged", "evidence": ev("S17", "S18", "S19")},
        {"id": "MS7", "statement": "The US Entity List action of 23 November and the Senate/USTR scrutiny are part of the external chip-control context; no official document links them to Chen's inquiry.",
         "region": "core", "confidence": "high", "status": "verified", "evidence": ev("S23", "S47", "S49")},
        {"id": "MS8", "statement": "Analysts expect risk aversion and a 'do less, stay safer' response; private AI faces a reported chill. These are predictions and reports, not measured outcomes.",
         "region": "periphery", "confidence": "low", "status": "alleged", "evidence": ev("S17", "S37")},
        {"id": "MS9", "statement": "Alice Huang is the subject of a reported US foreign-agent investigation; she has not been charged. Singapore found insufficient evidence on possible inaccurate declarations, but recorded that she knowingly provided inaccurate information, received a stern warning and was barred from re-entry, and says it did not investigate her for espionage; Megaspeed rejects reported supply-chain claims. US intelligence-link allegations remain unproven.",
         "region": "periphery", "confidence": "low", "status": "alleged", "evidence": ev("S42", "S43", "S44", "S45", "S58", "S59", "S60")},
    ],
    "regions": {
        "core": ["MS1", "MS2", "MS3", "MS7"],
        "contested": ["MS4", "MS5", "MS6"],
        "periphery": ["MS8", "MS9"],
    },
    "f2": {
        "basis": "union",
        "agentF2s": AGENT_F2,
        "systemicReactions": SYSTEMIC,
        "msF2Union": MS_F2_UNION,
        "claimsComplete": False,
        "evidence": ev("S01", "S09", "S11", "S12", "S15", "S16", "S17", "S23", "S24", "S25", "S26", "S27", "S28", "S37", "S47"),
        "note": "The MS because-field is the union of nine agent f(2)s plus eight systemic reactions. claimsComplete is false: the record cannot rule out unreported reactions, especially the CCDI's internal because-field, the centre's actual trigger and the 2027 selector's criteria. The kernel emits no PerspectiveTruncation gap when the recorded union is exact and claimsComplete is false; U14 supplies that gap explicitly. No single agent's f(2) is presented as the MS f(2).",
    },
    "whyImports": [
        {"id": "W1", "why": "Purge / factional struggle: Chen's replacement as Shanghai party secretary is read as a political purge or a factional move against a rival.",
         "origin": "Western headlines and analysts (CNN, ABC, BBC Chinese, NCCU roundtable).",
         "translated": True,
         "translation": "Translated into selection terms: the centre is re-weighting discipline and political reliability against technocratic delivery before 2027. A faction is one possible f(2) (network/succession), not the MS f(2); the framing alone does not explain the local re-sync, the IPO/fund residual or the Congress timetable.",
         "evidence": ev("S15", "S16", "S28", "S30")},
        {"id": "W2", "why": "Xi's frustration with Shanghai's AI build-out was a direct cause.",
         "origin": "Wall Street Journal, reported via TechTimes and TechOrange, citing people familiar.",
         "translated": True,
         "translation": "Translated as a leader-personalisation of one agent's because-field; it can explain the timing of an inquiry but not its institutional form (CCDI/NSC, discipline wording, dual-role replacement, 2027 axis). It is treated as unverified and not as the MS because-field.",
         "evidence": ev("S24", "S25")},
        {"id": "W3", "why": "Serious violations of discipline and law.",
         "origin": "CCDI/Xinhua official announcement.",
         "translated": True,
         "translation": "Translated as the CCDI/NSC because-field: an internal discipline/law audit of specific conduct. It is the official reason, with no public detail, and one agent's f(2) rather than the full MS f(2).",
         "evidence": ev("S01", "S27")},
        {"id": "W4", "why": "Nvidia spy scandal / chip diversion: Chen's replacement is read as a consequence of the Nvidia/Megaspeed security file.",
         "origin": "US security reporting and enforcement (ABC, NYT, BIS, Senate).",
         "translated": True,
         "translation": "Translated as an external export-control/security loop: the US selector rejects the peripheral routing variation. The link to Chen's inquiry is inference, not an official finding; the BIS action precedes the announcement by one day and is not cited by Chinese officials.",
         "evidence": ev("S17", "S18", "S23", "S45")},
        {"id": "W5", "why": "The decline of the Tsinghua system.",
         "origin": "BBC Chinese; contested by NCCU scholars.",
         "translated": True,
         "translation": "Translated as a network/faction variation; NCCU scholars note that more Peking University alumni were promoted under Chen Xi, so the network claim is contested. It is one hypothesis, not verified.",
         "evidence": ev("S28", "S29", "S52")},
    ],
    "evidence": ev("S01", "S09", "S11", "S12", "S15", "S17", "S23", "S25", "S27", "S28"),
    "note": "The MS claim is a consensus claim with evidence and region. The core holds the event and the political response; the explanation is contested; the periphery holds market/security reports and analyst predictions. SISO holds: the centre cannot output more than its inputs allow.",
}

# ---------------------------------------------------------------------------
# unknowns
# ---------------------------------------------------------------------------
UNKNOWNS = [
    {"id": "U01", "question": "What conduct is alleged against Chen Jining, when did it occur, and what is the likely outcome of the inquiry?",
     "whyUnresolved": "The CCDI/Xinhua announcement gives no details; no case report, charge or trial exists as of 17 December 2026.",
     "whatWouldResolve": "A CCDI case report or expulsion notice, a procuratorate indictment, or a court record.",
     "module": "case", "type": "empirical"},
    {"id": "U02", "question": "Which boundary event triggered the central inquiry: the Nvidia/Megaspeed/Shuoyao file, a pre-existing audit, succession risk, or a combination?",
     "whyUnresolved": "No official explanation; WSJ, ABC and analysts infer; the record shows timing, not the trigger.",
     "whatWouldResolve": "A CCDI case description, an official briefing, or documentary evidence of the decision; on-record sourcing.",
     "module": "nested_loop", "type": "empirical"},
    {"id": "U03", "question": "What is the substance of the Songjiang Gao v. Shuoyao case, and is the Nvidia rack involved?",
     "whyUnresolved": "Only the hearing listing and ABC's inference are available; no complaint or judgment was retrieved.",
     "whatWouldResolve": "The court complaint, docket or judgment, lender filings and party submissions.",
     "module": "core_periphery", "type": "empirical"},
    {"id": "U04", "question": "Is the CSRC reviewing Chen-linked investments, and what will happen to the StepFun and Infinigence listings and the Future Industries Fund?",
     "whyUnresolved": "Reuters cites unnamed sources; the fund disputes parts of the reporting; no CSRC statement has been retrieved.",
     "whatWouldResolve": "A CSRC statement or decision, exchange filings, fund disclosures, and IPO resumption or lapse.",
     "module": "core_periphery", "type": "empirical"},
    {"id": "U05", "question": "What was the actual selection criterion for Chen's rejection: discipline/law, loyalty or succession risk, AI/Nvidia risk, or a combination?",
     "whyUnresolved": "The official record states only discipline and law; analysts disagree; the selector's internal discussion is not public.",
     "whatWouldResolve": "The CCDI case report, the 2027 personnel outcomes, and credible on-record accounts.",
     "module": "pin_mu", "type": "empirical"},
    {"id": "U06", "question": "Will 'discipline and political reliability' become the dominant promotion criterion for the 1970s cohort and the 2027 PSC?",
     "whyUnresolved": "The Fifth Plenum Decision and Carnegie analysis indicate the axis, but the 2027 line-up is not yet observed.",
     "whatWouldResolve": "The 21st Congress PSC and Politburo composition and 2027–28 promotion patterns.",
     "module": "pin_mu", "type": "institutional"},
    {"id": "U07", "question": "Will Zhang Guoqing's dual role endure, and who becomes permanent Shanghai party secretary?",
     "whyUnresolved": "The appointment is described as concurrent; no end date is given; analysts read it as temporary.",
     "whatWouldResolve": "A subsequent appointment or removal, or personnel changes at the 21st Congress or 2028 NPC.",
     "module": "stability_gradient", "type": "institutional"},
    {"id": "U08", "question": "Do banks mark down GPU collateral, and does lending against server racks freeze?",
     "whyUnresolved": "A collateral loan is reported, but no data on marks, covenants or lending volumes exists in the record.",
     "whatWouldResolve": "Bank disclosures, regulator data, insolvency or court filings, and industry credit data.",
     "module": "de_yi", "type": "empirical"},
    {"id": "U09", "question": "Does the Shanghai AI model change under review (green channels, state-backed IPOs, collateral lending), or continue?",
     "whyUnresolved": "The centre retains the mission and a review is reported; no policy document specifies the change.",
     "whatWouldResolve": "Municipal and CSRC policy documents, fund investment data and IPO decisions over the next two quarters.",
     "module": "de_yi", "type": "empirical"},
    {"id": "U10", "question": "What is the official explanation for the inquiry, and will it be published?",
     "whyUnresolved": "CCDI practice generally publishes case details after an investigation; the case is unresolved.",
     "whatWouldResolve": "A CCDI expulsion or prosecution report, or an official briefing.",
     "module": "macrosystemic_consensus", "type": "empirical"},
    {"id": "U11", "question": "What is the evidentiary status of the US allegations about Alice Huang and the Megaspeed investigation?",
     "whyUnresolved": "A US foreign-agent investigation is reported (CBS/Anadolu); Huang has not been charged; Singapore found insufficient evidence on the declarations offences but recorded knowingly inaccurate information, a stern warning and a re-entry bar, and says it did not investigate espionage; Megaspeed rejects reported supply-chain claims.",
     "whatWouldResolve": "US charging documents, court filings or official findings.",
     "module": "pin_mu", "type": "empirical"},
    {"id": "U12", "question": "What is the actual effect on private AI finance and official risk-taking in Shanghai?",
     "whyUnresolved": "Analyst warnings and reports describe a chill or 'do less, stay safer' response; no measured data is available.",
     "whatWouldResolve": "Investment and registration data, interviews and IPO data over the next two quarters.",
     "module": "de_yi", "type": "empirical"},
    {"id": "U13", "question": "Does this EC reading impose a coherence on the record that the record does not have?",
     "whyUnresolved": "The holon tree, because-fields and selection criteria are analyst constructions; the independent critic reviewed the frame but did not test it against an alternative case.",
     "whatWouldResolve": "Independent critic review and comparison with a case where a Politburo member was removed without a discipline, security or succession nexus.",
     "module": "nested_loop", "type": "reflexive"},
    {"id": "U14", "question": "Which reactions in the macrosystemic because-field are not captured by the nine recorded agent f(2)s — especially the CCDI's internal because-field, the centre's actual trigger and the 2027 selector's criteria?",
     "whyUnresolved": "claimsComplete is false; those internal reactions are not public. The kernel emits no case gap when claimsComplete is false and the recorded union is exact; this Unknown supplies the gap explicitly.",
     "whatWouldResolve": "Internal CCDI/centre records, on-record accounts of the decision, and the 2027 selection record.",
     "module": "macrosystemic_consensus", "type": "empirical"},
]

# ---------------------------------------------------------------------------
# falsifiers
# ---------------------------------------------------------------------------
FALSIFIERS = [
    {"id": "F1", "claim": "The inquiry is best read as a central re-selection action responding to a peripheral phenomenon (the AI/chip/collateral/fund complex), not as a wholly independent pre-existing audit.",
     "test": "A documented decision or referral timeline showing the inquiry was initiated before the BIS action (23 Nov), the Songjiang listing (24 Nov), the Bloomberg rack report (27 Nov) and the CSRC/IPO events (4 Dec); or an official case description locating the alleged conduct wholly outside the Shanghai AI complex. (Old conduct unrelated to AI is a weaker test: it is compatible with a peripheral trigger.)",
     "wouldShow": "The periphery-triggered reading is weakened or falsified; the inquiry would be a pre-existing or unrelated discipline case."},
    {"id": "F2", "claim": "The Nvidia/Megaspeed/Shuoyao chain is connected to the inquiry.",
     "test": "Separate tests, because an ordinary Songjiang judgment removes only the docket rung: (a) a Songjiang judgment showing an ordinary consumer/supplier dispute with no Nvidia rack; (b) Shuoyao/lender filings showing the rack/loan is unrelated to the YRD project or to Megaspeed; (c) a CSRC statement that no Chen-linked review exists; (d) a CCDI record that does not refer to the Nvidia file.",
     "wouldShow": "Each test removes one rung of the chain; if all hold, the AI/Nvidia account is not part of the case and the link was a timing artefact or reporting inference."},
    {"id": "F3", "claim": "The discipline-first axis is being applied to 2027 selection.",
     "test": "A 21st Congress PSC and Politburo dominated by 1960s-born technocrats with no discipline-linked vetting, or visible application of the old age norm without reference to discipline.",
     "wouldShow": "Discipline is not the dominant selection axis; delivery, faction or age dominate."},
    {"id": "F4", "claim": "The Shanghai AI model is under review and exposed firms and banks bear the residual.",
     "test": "StepFun and Infinigence list in Hong Kong by mid-2027 with CSRC approval and no Chen-linked review, while fund deployment continues at trend.",
     "wouldShow": "The freeze is short-lived; the residual is smaller than the analysis claims."},
    {"id": "F5", "claim": "The party centre is the buyer of last resort for this contradiction.",
     "test": "A record showing the Shanghai party committee or municipal government resolved the contradiction locally without central intervention.",
     "wouldShow": "The buyer attribution is wrong; a lower holon absorbed it."},
    {"id": "F6", "claim": "Zhang Guoqing's dual role buys time before the 2027 Congress.",
     "test": "A permanent Shanghai party secretary appointed within weeks, or Zhang rotated or removed before the Congress.",
     "wouldShow": "The appointment was a short bridge, not a stabilisation strategy."},
    {"id": "F7", "claim": "The WSJ 'Xi frustration' report is a factor in the inquiry.",
     "test": "An official denial, or a documented CCDI timeline that excludes AI-related complaints; or on-record sources contradicting the WSJ.",
     "wouldShow": "The leader-frustration because-field is unsupported; structural accounts gain."},
    {"id": "F8", "claim": "The US allegations about Alice Huang are not established.",
     "test": "A US indictment or conviction on foreign-agent or export-control charges.",
     "wouldShow": "The allegations gain legal status; the essay's caution and the source labels would need revision."},
    {"id": "F9", "claim": "The official record is silent on the cause and no official has linked the inquiry to AI or Nvidia.",
     "test": "A CCDI, Xinhua or Shanghai release, or an official briefing, explicitly stating that the conduct involved AI, the AI funds, chips or Nvidia.",
     "wouldShow": "The official-silence claim is false; the core would contain a causal statement."},
]

# ---------------------------------------------------------------------------
# case
# ---------------------------------------------------------------------------
CASE = {
    "id": "chen-jining-2026",
    "title": "The Plain Questions of Shanghai: Chen Jining, the Nvidia periphery, and the 2027 selection",
    "topic": "Nested asynchronous selection: the CCDI/NSC inquiry into a Politburo member and Shanghai party secretary, the Shanghai AI/data periphery, and the 21st Party Congress.",
    "asOf": AS_OF,
    "analyst": "Lin Suwen (林素问), EC case team; pen name",
    "scale": "cross-scale",
    "coordinationQuestion": "How does a party centre that is both the final selector and the buyer of last resort re-label its 2027 selection map when a peripheral AI/chip phenomenon reaches the centre — and who carries the residual?",
    "claimScope": "A structural and evidence-disciplined reading of the public record. On the EC reading — a hypothesis the record does not establish — it claims: (1) the 24 Nov announcement is a nested f(4) action inside a central cycle whose outer f(6) was the Fifth Plenum (29 Oct) and whose re-ascent to f(6)/open f(7) was the 7 Dec replacement; (2) the because-field is plural and the MS f(2) is a union; (3) the Shanghai AI model is a selected-then-reviewed variation; (4) the residual is distributed across the periphery and the 2027 horizon. It does not claim: guilt, motive, the actual trigger, the outcome, or that the structural check establishes truth or legitimacy.",
    "clockPolicy": "local-tempos",
    "limits": [
        "The inquiry is unresolved; this is not a determination of criminal or disciplinary liability.",
        "No claim that the inquiry is caused by Nvidia, the AI funds, the Songjiang case or the 2027 succession; those are competing, unconfirmed because-fields.",
        "Tempo values are order-of-magnitude proxies, not measured clocks.",
        "Holon boundaries (for example, treating the external technology complex as a macrosystem constituent) are analytic choices, not legal facts.",
        "Some facts rest on reporting that uses unnamed sources; they are labelled alleged or unknown, and conflicts are recorded in sources.json.",
        "The kernel checks the submitted structure and evidence discipline; it does not establish truth, motive, guilt or legitimacy.",
        "Mode-step dates are analyst periodisation except where evidence is attached; the anchored dates (Fifth Plenum, 13 Nov meeting, 24 Nov announcement, 27 Nov Bloomberg report, 4 Dec Reuters report, 7 Dec appointment) carry sources; other step dates are heuristic.",
        "E01 records a top-down endorsement (Xi's Mo Su Space visit) as an upward signal because the schema has no top-down endorsement event; read it as a signal in both directions.",
        "PM7's selector is an external holon (H22) outside the Chinese core; schema 0.2's selectorScope='external' records this and the kernel emits CASE-PINMU-PM7-EXTERNAL (a gap, not a warning).",
        "The residual is distributed across H33, H34, H32, H31 and the 2027 field; schema 0.2's residualOwner.status='distributed' and ownerHolons list the carriers.",
        "Payload schema is 0.2: E03/P3 and other reporting-based claims use status='reported' (supported by reporting or a reproduced document, not a retrieved primary record); this replaces the r1 'verified + IndirectOnlyEvidence' workaround.",
        "Chen Jining is under investigation and was replaced as Shanghai party secretary; he has not been expelled or formally removed from the Politburo.",
    ],
    "evidenceStandard": "Direct official or legal sources for verified claims; professional reporting labelled reported or alleged; Unknown carried as first-class with what would resolve it. No 'Unknown' evidence tokens; no motive or guilt assertions; no 'the kernel proves' language.",
}

# ---------------------------------------------------------------------------
# emit
# ---------------------------------------------------------------------------
payload = {
    "schemaVersion": "0.2",
    "case": CASE,
    "sources": build_sources(),
    "holons": HOLONS,
    "boundaryEvents": BOUNDARY,
    "pinMu": PIN_MU,
    "stabilityGradient": STABILITY,
    "corePeriphery": CORE_PERIPHERY,
    "deYi": DE_YI,
    "macrosystemicConsensus": MACRO,
    "unknowns": UNKNOWNS,
    "falsifiers": FALSIFIERS,
}

out = HERE / "payload.json"
out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"wrote {out} ({out.stat().st_size} bytes)")
print(f"holons={len(HOLONS)} events={len(BOUNDARY)} pinMu={len(PIN_MU)} unknown={len(UNKNOWNS)} falsifiers={len(FALSIFIERS)}")
