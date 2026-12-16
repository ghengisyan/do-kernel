from __future__ import annotations

import html
import json
import re
import sqlite3
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

from .config import Settings
from .feedback import VERDICTS, record_feedback
from .learning import consolidate_feedback, lesson_preview
from .llm import LLMError, llm_description, make_llm
from .storage import (
    connect,
    get_active_lesson_version,
    get_run,
    get_sources,
    list_feedback,
    list_lesson_versions,
    list_runs,
)


def _esc(value: Any) -> str:
    return html.escape(str(value if value is not None else ""), quote=True)


def _render_inline(text: str) -> str:
    escaped = html.escape(text)
    escaped = re.sub(
        r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
        lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>',
        escaped,
    )
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", escaped)
    return escaped


def _render_essay(markdown: str) -> str:
    text = (markdown or "").strip()
    if not text:
        return ""
    lines = text.splitlines()
    parts: list[str] = []
    if lines and lines[0].startswith("# "):
        parts.append(f"<h1>{_render_inline(lines[0][2:].strip())}</h1>")
        lines = lines[1:]
    body = "\n".join(lines)
    for block in re.split(r"\n\s*\n", body):
        block = " ".join(line.strip() for line in block.splitlines()).strip()
        if block:
            parts.append(f"<p>{_render_inline(block)}</p>")
    return "\n".join(parts)


def _page(title: str, body: str) -> bytes:
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_esc(title)} · DO Kernel</title>
<style>
:root {{ color-scheme: dark; --bg:#0f1115; --panel:#181b22; --line:#2b303a; --fg:#e6e9ef; --muted:#9aa3b2; --accent:#7db4ff; --bad:#ff8a8a; --good:#8fe3a4; }}
* {{ box-sizing: border-box; }}
body {{ margin:0; font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, sans-serif; background:var(--bg); color:var(--fg); }}
a {{ color: var(--accent); }}
header {{ border-bottom:1px solid var(--line); background:#12151b; padding:14px 22px; display:flex; gap:18px; align-items:center; flex-wrap:wrap; }}
header .brand {{ font-weight:700; letter-spacing:.02em; }}
header .sub {{ color:var(--muted); font-size:13px; }}
main {{ max-width:1180px; margin:0 auto; padding:22px; }}
.card {{ background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:18px; margin:0 0 18px; }}
h1,h2,h3 {{ margin-top:0; }}
table {{ border-collapse:collapse; width:100%; font-size:14px; }}
th,td {{ border-bottom:1px solid var(--line); padding:8px 6px; text-align:left; vertical-align:top; }}
th {{ color:var(--muted); font-weight:600; }}
pre {{ white-space:pre-wrap; word-break:break-word; background:#0c0e12; border:1px solid var(--line); border-radius:8px; padding:14px; overflow:auto; font-size:13px; line-height:1.5; }}
label {{ display:block; color:var(--muted); font-size:13px; margin:12px 0 4px; }}
input[type=text], select, textarea {{ width:100%; background:#0d1015; color:var(--fg); border:1px solid var(--line); border-radius:6px; padding:8px; font:inherit; }}
textarea {{ min-height:90px; resize:vertical; }}
button, .button {{ display:inline-block; margin-top:12px; background:#264f85; color:#fff; border:0; border-radius:6px; padding:9px 14px; cursor:pointer; text-decoration:none; font:inherit; }}
button:hover, .button:hover {{ background:#3163a4; }}
.muted {{ color:var(--muted); }}
.badge {{ display:inline-block; border:1px solid var(--line); border-radius:999px; padding:2px 8px; font-size:12px; }}
.bad {{ color:var(--bad); }}
.good {{ color:var(--good); }}
.msg {{ background:#173122; border:1px solid #2b5a3f; color:#c9f3d5; padding:10px 12px; border-radius:8px; margin-bottom:16px; }}
form.inline {{ display:inline; }}
</style></head><body>
<header><div><span class="brand">DO Kernel</span> <span class="sub">Discourse Ontology audit console</span></div>
<a href="/">Runs</a><a href="/learning">Learning</a></header>
<main>{body}</main></body></html>""".encode("utf-8")


def _index_page(conn: sqlite3.Connection) -> bytes:
    rows = list_runs(conn, limit=200)
    if not rows:
        body = (
            "<div class='card'><h1>No audits yet</h1>"
            "<p class='muted'>Run an audit with the CLI:</p>"
            "<pre>python -m do_kernel audit --declared path-or-url --trace trace-file</pre>"
            "<p>This page refreshes from the same SQLite database the CLI uses.</p></div>"
        )
        return _page("Runs", body)
    lines = ["<div class='card'><h1>Audits</h1>", "<table><thead><tr><th>Run</th><th>Topic</th><th>Route</th><th>Risk</th><th>Feedback</th><th>Created</th></tr></thead><tbody>"]
    for row in rows:
        route = row.get("route")
        cls = "bad" if route == "f6_Now" else "good"
        lines.append(
            "<tr><td><a href='/run/{run}'>{run}</a></td><td>{topic}</td>"
            "<td class='{cls}'>{route}</td><td>{risk}</td><td>{fb}</td><td class='muted'>{created}</td></tr>".format(
                run=_esc(row.get("run_id")),
                topic=_esc((row.get("topic") or "")[:160]),
                cls=cls,
                route=_esc(route),
                risk=_esc(row.get("risk_score")),
                fb=_esc(row.get("feedback_count", 0)),
                created=_esc((row.get("created_at") or "")[:19]),
            )
        )
    lines.append("</tbody></table></div>")
    return _page("Runs", "".join(lines))


def _targets_html(run: dict[str, Any]) -> str:
    options = ["<option value='run'>whole run</option>"]
    payload = run.get("payload") or {}
    report = run.get("report") or {}
    for claim in payload.get("claims", []):
        options.append(
            "<option value='claim:{id}'>claim {id} — {text}</option>".format(
                id=_esc(claim.get("id")), text=_esc((claim.get("text") or "")[:120])
            )
        )
    for index, step in enumerate(payload.get("steps", [])):
        options.append(
            "<option value='step:{index}'>step {index} — {p} → {c}</option>".format(
                index=index, p=_esc(step.get("premiseId")), c=_esc(step.get("conclusionId"))
            )
        )
    for index, position in enumerate(payload.get("positions", [])):
        options.append(
            "<option value='position:{index}'>position {index} — {name}</option>".format(
                index=index, name=_esc((position.get("positionName") or "")[:120])
            )
        )
    for index, violation in enumerate(report.get("violations", [])):
        options.append(
            "<option value='violation:{index}'>violation {index} — {kind}</option>".format(
                index=index, kind=_esc(violation.get("kind", "?"))
            )
        )
    return "".join(options)


def _run_page(conn: sqlite3.Connection, run_id: str, message: str = "") -> bytes | None:
    run = get_run(conn, run_id)
    if run is None:
        return None
    sources = get_sources(conn, run_id)
    feedback = list_feedback(conn, run_id=run_id)
    report = run.get("report") or {}
    msg_html = f"<div class='msg'>{_esc(message)}</div>" if message else ""
    verdict_options = "".join(
        f"<option value='{_esc(v)}'>{_esc(v)}</option>"
        for v in sorted(VERDICTS - {"correction"})
    )
    source_rows = "".join(
        "<tr><td>{sid}</td><td>{role}</td><td>{title}</td><td>{uri}</td></tr>".format(
            sid=_esc(s.get("source_id")),
            role=_esc(s.get("role")),
            title=_esc((s.get("title") or "")[:240]),
            uri=_esc((s.get("final_uri") or s.get("uri") or "")[:400]),
        )
        for s in sources
    )
    feedback_html = "".join(
        "<li>#{id} — <b>{verdict}</b> on {target}: {note}</li>".format(
            id=_esc(f.get("id")),
            verdict=_esc(f.get("verdict")),
            target=_esc(f.get("target")),
            note=_esc((f.get("note") or "")[:500]),
        )
        for f in feedback
    )
    route = report.get("routedMode", run.get("route"))
    public = run.get("user_report_md")
    if public:
        public_html = f"<h2>Public report</h2>{_render_essay(public)}"
    else:
        public_html = (
            "<h2>Public report</h2><p class='muted'>No public report has been generated for this run. "
            "Generate one with the CLI <code>report --run</code> command. The internal audit record is below.</p>"
        )
    body = f"""
{msg_html}
<div class="card">
  <h1>{_esc(run.get('topic'))}</h1>
  <p class="muted">Run <code>{_esc(run_id)}</code> · created {_esc(run.get('created_at'))}
  · route <span class="{'bad' if route == 'f6_Now' else 'good'}"><b>{_esc(route)}</b></span>
  · risk score <b>{_esc(report.get('riskScore'))}</b></p>
  <table>
    <tr><th>Claims</th><td>{_esc(report.get('validClaims'))} valid / {_esc(report.get('totalClaims'))} total</td></tr>
    <tr><th>Violations</th><td>unfunded {_esc(report.get('unfundedCount'))}, box shifts {_esc(report.get('boxShiftCount'))},
      stripped units {_esc(report.get('strippedCount'))}, law inflation {_esc(report.get('lawInflatedCount'))},
      broken references {_esc(report.get('brokenReferenceCount'))}</td></tr>
  </table>
</div>
<div class="card">
  <h2>Sources</h2>
  <table><thead><tr><th>ID</th><th>Role</th><th>Title</th><th>URI</th></tr></thead><tbody>{source_rows or '<tr><td colspan="4" class="muted">none</td></tr>'}</tbody></table>
</div>
<div class="card">
  <h2>Record feedback</h2>
  <p class="muted">Feedback is stored immediately and injected into the next extraction. Use the CLI for full corrected-payload submissions.</p>
  <form method="post" action="/feedback">
    <input type="hidden" name="run_id" value="{_esc(run_id)}">
    <label for="target">Target</label>
    <select id="target" name="target">{_targets_html(run)}</select>
    <label for="verdict">Verdict</label>
    <select id="verdict" name="verdict">{verdict_options}</select>
    <label for="note">Reviewer note</label>
    <textarea id="note" name="note" placeholder="What should the extractor do differently next time?"></textarea>
    <button type="submit">Save feedback</button>
  </form>
</div>
<div class="card">{public_html}</div>
<details class="card">
  <summary>Internal audit record (working paper)</summary>
  <pre>{_esc(run.get('ledger_md') or '')}</pre>
</details>
<div class="card">
  <h2>Existing feedback</h2>
  {f"<ul>{feedback_html}</ul>" if feedback_html else "<p class='muted'>No feedback yet.</p>"}
</div>
"""
    return _page(run.get("topic") or run_id, body)


def _learning_page(conn: sqlite3.Connection, message: str = "") -> bytes:
    active = get_active_lesson_version(conn)
    versions = list_lesson_versions(conn)
    msg_html = f"<div class='msg'>{_esc(message)}</div>" if message else ""
    if active:
        lesson_html = "".join(f"<li>{_esc(lesson_preview(l))}</li>" for l in active.get("lessons", []))
        active_html = f"<p>Active version <b>{_esc(active['version'])}</b> ({len(active.get('lessons', []))} lessons)</p><ul>{lesson_html}</ul>"
    else:
        active_html = "<p class='muted'>No active lesson version. Raw feedback is still injected on the next run.</p>"
    rows = "".join(
        "<tr><td>v{version}</td><td>{status}</td><td>{created}</td><td>{summary}</td></tr>".format(
            version=_esc(v.get("version")),
            status=_esc(v.get("status")),
            created=_esc(v.get("created_at")),
            summary=_esc(v.get("summary") or ""),
        )
        for v in versions
    )
    body = f"""
{msg_html}
<div class="card">
  <h1>Learning loop</h1>
  <p class="muted">Human feedback is first injected raw on the next audit. Consolidating it turns the feedback into versioned extraction lessons and marks it as learned.</p>
  <form method="post" action="/learn"><button type="submit">Consolidate feedback now</button></form>
</div>
<div class="card"><h2>Current lessons</h2>{active_html}</div>
<div class="card"><h2>Version history</h2>
  <table><thead><tr><th>Version</th><th>Status</th><th>Created</th><th>Summary</th></tr></thead><tbody>{rows or '<tr><td colspan="4" class="muted">none</td></tr>'}</tbody></table>
</div>
"""
    return _page("Learning", body)


class _Handler(BaseHTTPRequestHandler):
    server_version = "DOKernel/1.0"

    def _settings(self) -> Settings:
        return self.server.settings  # type: ignore[attr-defined]

    def log_message(self, fmt: str, *args: Any) -> None:  # quieter logs
        return

    def _send(self, body: bytes, status: int = 200, content_type: str = "text/html; charset=utf-8") -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _redirect(self, location: str) -> None:
        self.send_response(303)
        self.send_header("Location", location)
        self.end_headers()

    def do_GET(self) -> None:
        settings = self._settings()
        parsed = urllib.parse.urlparse(self.path)
        query = urllib.parse.parse_qs(parsed.query)
        message = (query.get("msg") or [""])[0]
        if parsed.path == "/":
            conn = connect(settings.db_path)
            try:
                self._send(_index_page(conn))
            finally:
                conn.close()
            return
        if parsed.path == "/learning":
            conn = connect(settings.db_path)
            try:
                self._send(_learning_page(conn, message))
            finally:
                conn.close()
            return
        if parsed.path.startswith("/run/"):
            run_id = urllib.parse.unquote(parsed.path[len("/run/") :])
            conn = connect(settings.db_path)
            try:
                page = _run_page(conn, run_id, message)
            finally:
                conn.close()
            if page is None:
                self._send(_page("Not found", "<div class='card'><h1>Run not found</h1></div>"), 404)
            else:
                self._send(page)
            return
        if parsed.path == "/favicon.ico":
            self._send(b"", 204, "image/x-icon")
            return
        self._send(_page("Not found", "<div class='card'><h1>Not found</h1></div>"), 404)

    def do_POST(self) -> None:
        settings = self._settings()
        parsed = urllib.parse.urlparse(self.path)
        length = int(self.headers.get("Content-Length") or 0)
        if length > 1_000_000:
            self._send(_page("Too large", "<div class='card'><h1>Request too large</h1></div>"), 413)
            return
        raw = self.rfile.read(length).decode("utf-8", errors="replace")
        form = urllib.parse.parse_qs(raw)
        conn = connect(settings.db_path)
        try:
            if parsed.path == "/feedback":
                run_id = (form.get("run_id") or [""])[0]
                target = (form.get("target") or [""])[0]
                verdict = (form.get("verdict") or [""])[0]
                note = (form.get("note") or [""])[0]
                try:
                    record_feedback(
                        conn,
                        run_id=run_id,
                        target=target,
                        verdict=verdict,
                        note=note,
                        source="web",
                    )
                    self._redirect(f"/run/{urllib.parse.quote(run_id)}?msg=Feedback+saved")
                except Exception as exc:
                    self._redirect(f"/run/{urllib.parse.quote(run_id)}?msg={urllib.parse.quote('Feedback failed: ' + str(exc))}")
                return
            if parsed.path == "/learn":
                llm = None
                if settings.llm_configured():
                    try:
                        llm = make_llm(settings)
                    except LLMError:
                        llm = None
                result = consolidate_feedback(
                    conn,
                    llm=llm,
                    use_llm=bool(llm),
                    model_name=settings.llm_model or "",
                )
                if result.get("lessons"):
                    msg = f"Activated learning version {result.get('version')} with {len(result['lessons'])} lessons"
                else:
                    msg = "No actionable lessons found"
                self._redirect("/learning?msg=" + urllib.parse.quote(msg))
                return
        finally:
            conn.close()
        self._send(_page("Not found", "<div class='card'><h1>Not found</h1></div>"), 404)


def serve(settings: Settings, *, host: str = "127.0.0.1", port: int = 8765) -> int:
    class Server(ThreadingHTTPServer):
        allow_reuse_address = True
        daemon_threads = True

    server = Server((host, port), _Handler)
    server.settings = settings  # type: ignore[attr-defined]
    actual_port = server.server_address[1]
    print(f"DO Kernel dashboard: http://{host}:{actual_port}")
    print(f"Database: {settings.db_path}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping.")
    finally:
        server.server_close()
    return 0
