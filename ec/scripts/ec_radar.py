#!/usr/bin/env python
"""Kairos editorial radar (alpha).

A short, capped list of topics the avatar is actively watching, each with:
  - the unresolved question / angle
  - what to watch
  - a trigger (date or event)
  - lens queries to run when the trigger fires
  - a kill condition
  - recent feed signals matched from `ec/var/candidates.json`

`ec_pipeline.py watch` calls `update_from_candidates()` so the daily watch sweep also
refreshes the radar. `radar check` can be run alone; `--fetch` runs the watch sweep first.

The radar is a shortlist, not a quota. A trigger is a reason to look, not a reason to post.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Optional

ROOT = Path(__file__).resolve().parents[2]
RADAR_PATH = ROOT / "ec" / "radar.json"
RADAR_MD = ROOT / "ec" / "radar.md"
CANDIDATES = ROOT / "ec" / "var" / "candidates.json"
STATE = ROOT / "ec" / "var" / "radar_state.json"


def now_iso() -> str:
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def now_local() -> dt.datetime:
    return dt.datetime.now().astimezone()


def load_radar() -> dict[str, Any]:
    return json.loads(RADAR_PATH.read_text(encoding="utf-8"))


def save_radar(data: dict[str, Any]) -> None:
    data["updated_at"] = now_iso()
    RADAR_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _load_candidates() -> list[dict[str, Any]]:
    if not CANDIDATES.exists():
        return []
    try:
        return json.loads(CANDIDATES.read_text(encoding="utf-8")).get("candidates", [])
    except Exception:
        return []


def _parse_trigger(value: Any) -> Optional[dt.datetime]:
    if not value:
        return None
    text = str(value).strip()
    try:
        if len(text) <= 10:
            d = dt.date.fromisoformat(text)
            return dt.datetime(d.year, d.month, d.day, tzinfo=now_local().tzinfo)
        parsed = dt.datetime.fromisoformat(text)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=now_local().tzinfo)
        return parsed
    except ValueError:
        return None


def trigger_state(topic: dict[str, Any], *, now: Optional[dt.datetime] = None) -> dict[str, Any]:
    now = now or now_local()
    raw = topic.get("next_trigger")
    parsed = _parse_trigger(raw)
    if not parsed:
        return {"state": "unscheduled", "label": "no dated trigger", "when": None, "hours": None}
    delta = (parsed - now).total_seconds() / 3600
    if delta < 0:
        state = "overdue"
        label = f"overdue by {abs(delta):.0f}h"
    elif delta <= 24:
        state = "due"
        label = "DUE within 24h"
    elif delta <= 72:
        state = "soon"
        label = f"in {delta:.0f}h"
    else:
        state = "scheduled"
        label = f"in {delta/24:.1f}d"
    return {"state": state, "label": label, "when": parsed.isoformat(timespec="minutes"), "hours": round(delta, 1)}


def update_from_candidates(*, candidates: Optional[list[dict[str, Any]]] = None) -> dict[str, Any]:
    """Match current feed candidates to radar topics; persist radar + markdown."""
    radar = load_radar()
    cands = candidates if candidates is not None else _load_candidates()
    checked = now_iso()
    matched_total = 0
    for topic in radar.get("topics", []):
        kws = [str(k).lower() for k in topic.get("keywords", [])]
        required = [str(k).lower() for k in topic.get("required_any", [])]
        existing = {s.get("url") for s in topic.get("signals", []) if s.get("url")}
        signals = list(topic.get("signals", []))
        for cand in cands:
            blob = f"{cand.get('title', '')} {cand.get('summary', '')}".lower()
            if required and not any(k in blob for k in required):
                continue
            hits = sorted({k for k in kws if k in blob})
            if not hits:
                continue
            url = cand.get("url", "")
            if not url or url in existing:
                continue
            existing.add(url)
            signals.append({
                "candidate_id": cand.get("id", ""),
                "title": cand.get("title", ""),
                "source": cand.get("source", ""),
                "url": url,
                "published": cand.get("published", ""),
                "matched": hits,
                "fetched_at": cand.get("fetched_at", ""),
            })
            matched_total += 1
        topic["signals"] = signals[-10:]
        topic["last_checked"] = checked
    save_radar(radar)
    render_markdown(radar)
    summary = summarize(radar)
    summary["new_signals"] = matched_total
    summary["checked_at"] = checked
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def summarize(radar: Optional[dict[str, Any]] = None) -> dict[str, Any]:
    radar = radar or load_radar()
    topics = radar.get("topics", [])
    now = now_local()
    due = []
    hot = []
    for t in topics:
        ts = trigger_state(t, now=now)
        if ts["state"] in {"due", "overdue"}:
            due.append({"id": t.get("id"), "title": t.get("title"), "state": ts["state"], "label": ts["label"], "when": ts["when"]})
        if t.get("status") == "hot":
            hot.append(t.get("id"))
    return {
        "persona": radar.get("persona", "Kairos"),
        "active": len(topics),
        "hot": hot,
        "due": due,
        "signals": sum(len(t.get("signals", [])) for t in topics),
        "updated_at": radar.get("updated_at"),
        "radar_md": str(RADAR_MD),
    }


def render_markdown(radar: Optional[dict[str, Any]] = None) -> str:
    radar = radar or load_radar()
    now = now_local()
    lines: list[str] = []
    lines += [
        f"# Kairos radar — what I'm watching",
        "",
        f"**Persona:** {radar.get('persona', 'Kairos')} (working name; rename in `ec/radar.json`)  ",
        f"**Editorial question:** {radar.get('editorial_question', '')}  ",
        f"**Updated:** {radar.get('updated_at', '')}  ",
        f"**Rule:** {radar.get('policy', {}).get('rule', '')}",
        "",
        f"**Short list:** {len(radar.get('topics', []))} active topics (cap {radar.get('policy', {}).get('max_active', 6)}); one hot. "
        "Triggers are reasons to look, not quotas. The radar is refreshed by the daily `watch` sweep.",
        "",
        "| Status | Topic | Next trigger | Signals |",
        "|---|---|---|---|",
    ]
    for t in radar.get("topics", []):
        ts = trigger_state(t, now=now)
        trig = ts["label"] if ts["state"] != "unscheduled" else (t.get("trigger_note", "—")[:80])
        lines.append(f"| {t.get('status', '?').upper()} | [{t.get('title', '')}](#{t.get('id', '')}) | {trig} | {len(t.get('signals', []))} |")
    lines.append("")
    for t in radar.get("topics", []):
        ts = trigger_state(t, now=now)
        lines += [
            f"## {t.get('title', '')}",
            "",
            f"- **Id:** `{t.get('id', '')}`",
            f"- **Status:** {t.get('status', '')} · **priority:** {t.get('priority', '')}",
            f"- **Trigger:** {t.get('next_trigger') or 'undated'} ({ts['label']}) — {t.get('trigger_note', '')}",
            f"- **Why:** {t.get('why', '')}",
            f"- **Angle:** {t.get('angle', '')}",
            "- **Case / pilot:** " + (t.get("case") or "none") + (f" · pilot: `{t.get('pilot')}`" if t.get("pilot") else ""),
            f"- **Kill:** {t.get('kill', '')}",
            f"- **Next action:** {t.get('next_action', '')}",
            "",
            "**Watch:**",
        ]
        lines += [f"- {w}" for w in t.get("watch", [])]
        lq = t.get("lens_queries", {})
        if lq:
            lines += ["", "**Lens queries when it fires:**", f"- QQ: `{lq.get('qq', '')}`", f"- Google: `{lq.get('google', '')}`", f"- Grok: `{lq.get('grok', '')}`"]
        sigs = t.get("signals", [])
        lines += ["", "**Recent signals:**"]
        if sigs:
            for s in sigs[-5:]:
                lines.append(f"- [{s.get('title', '')}]({s.get('url', '')}) — {s.get('source', '')} — matched: {', '.join(s.get('matched', []))}")
        else:
            lines.append("- none yet; the daily sweep has not matched this topic")
        srcs = t.get("sources", [])
        if srcs:
            lines += ["", "**Sources:** " + " · ".join(f"[{s.get('label', '')}]({s.get('url', '')})" for s in srcs)]
        lines.append("")
    parked = radar.get("parked", [])
    if parked:
        lines += ["## Parked / archive", ""]
        for p in parked:
            lines.append(f"- **{p.get('id')}** ({p.get('status')}): {p.get('reason')}")
        lines.append("")
    lines += ["---", "", "*Generated by `ec/scripts/ec_radar.py`. The radar is an editorial shortlist, not a claim that a piece exists. No auto-publication.*"]
    RADAR_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return "\n".join(lines)


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Kairos editorial radar (alpha)")
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("list", help="list the short list")
    p = sub.add_parser("show", help="show one topic")
    p.add_argument("--id", required=True)
    p = sub.add_parser("check", help="match current candidates to the radar and refresh radar.md")
    p.add_argument("--fetch", action="store_true", help="run the watch sweep first (network)")
    sub.add_parser("due", help="show due/overdue triggers")
    sub.add_parser("render", help="regenerate radar.md from radar.json")
    args = parser.parse_args(argv)

    if args.action == "check" and getattr(args, "fetch", False):
        pipeline = Path(__file__).resolve().parent / "ec_pipeline.py"
        proc = subprocess.run([sys.executable, str(pipeline), "watch"], cwd=str(ROOT))
        if proc.returncode != 0:
            return proc.returncode
        return 0 if update_from_candidates().get("checked_at") else 1
    if args.action == "check":
        print(json.dumps(update_from_candidates(), ensure_ascii=False, indent=2))
        return 0
    if args.action == "render":
        render_markdown()
        print(RADAR_MD)
        return 0
    radar = load_radar()
    if args.action == "list":
        now = now_local()
        rows = []
        for t in radar.get("topics", []):
            ts = trigger_state(t, now=now)
            rows.append({
                "id": t.get("id"),
                "status": t.get("status"),
                "priority": t.get("priority"),
                "title": t.get("title"),
                "next_trigger": t.get("next_trigger"),
                "trigger_state": ts["state"],
                "trigger_label": ts["label"],
                "signals": len(t.get("signals", [])),
            })
        print(json.dumps({"persona": radar.get("persona"), "topics": rows, "parked": radar.get("parked", [])}, ensure_ascii=False, indent=2))
        return 0
    if args.action == "due":
        print(json.dumps(summarize(radar).get("due", []), ensure_ascii=False, indent=2))
        return 0
    if args.action == "show":
        for t in radar.get("topics", []):
            if t.get("id") == args.id:
                print(json.dumps(t, ensure_ascii=False, indent=2))
                return 0
        print(f"not found: {args.id}", file=sys.stderr)
        return 1
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
