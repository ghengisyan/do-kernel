#!/usr/bin/env python
"""EC Commentary pipeline (alpha).

A small, dependency-free orchestration layer around the DO Kernel and the CUA publisher:

  watch       fetch the watchlist and write candidate stories
  research    turn a candidate into an inbox case + a research prompt
  audit       run the DO kernel on a case folder
  scope       regenerate story scopes and the philosophy-repo index
  publish     publish/schedule ready queue items through cua-driver
  amplify     change the low-broadcast level
  sync        commit/push the kernel and philosophy repositories
  status      show the current state
  run         one scheduled cycle: watch -> publish ready -> sync (optional)

Default for `publish` is a dry run. Use `--live` to touch the browser. The research/critic
step is intentionally agent-in-the-loop: the prompt is written to the case folder and a DSH
session runs it. This is alpha; distribution is tested, autonomous research is not claimed.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Optional

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG = ROOT / "ec" / "config.json"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import cua_publish  # noqa: E402


def now_iso() -> str:
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def load_config(path: Path | str = DEFAULT_CONFIG) -> dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def save_config(config: dict[str, Any], path: Path | str = DEFAULT_CONFIG) -> None:
    Path(path).write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def repo_path(config: dict[str, Any], key: str) -> Path:
    base = Path(config.get("_root", ROOT))
    return (base / config.get("paths", {}).get(key, "")).resolve()


def ensure_dirs(config: dict[str, Any]) -> None:
    state = repo_path(config, "state")
    state.mkdir(parents=True, exist_ok=True)


def read_json(path: Path, default: Any) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return default


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def slugify(text: str, limit: int = 64) -> str:
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
    return (text or "case")[:limit].strip("-")


# --------------------------------------------------------------------------- watch

def _strip_html(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", text or "")
    return re.sub(r"\s+", " ", text).strip()


def _parse_feed(raw: bytes, kind: str) -> list[dict[str, str]]:
    root = ET.fromstring(raw)
    items: list[dict[str, str]] = []
    if kind == "atom" or root.tag.endswith("feed"):
        ns = {"a": "http://www.w3.org/2005/Atom"}
        for entry in root.findall("a:entry", ns):
            title = entry.findtext("a:title", default="", namespaces=ns)
            link_el = entry.find("a:link", ns)
            link = link_el.get("href", "") if link_el is not None else entry.findtext("a:id", default="", namespaces=ns)
            summary = entry.findtext("a:summary", default="", namespaces=ns)
            published = entry.findtext("a:updated", default="", namespaces=ns)
            items.append({"title": _strip_html(title), "url": link, "summary": _strip_html(summary), "published": published})
    else:
        for item in root.findall(".//item"):
            title = item.findtext("title", default="")
            link = item.findtext("link", default="")
            desc = item.findtext("description", default="")
            pub = item.findtext("pubDate", default="")
            items.append({"title": _strip_html(title), "url": link, "summary": _strip_html(desc), "published": pub})
    return items


def cmd_watch(args: argparse.Namespace, config: dict[str, Any]) -> int:
    ensure_dirs(config)
    watchlist = read_json(repo_path(config, "watchlist"), {})
    feeds = watchlist.get("feeds", [])
    keywords = [str(k).lower() for k in watchlist.get("keywords", [])]
    user_agent = watchlist.get("user_agent", "Mozilla/5.0 (compatible; DOKernelEC/0.1)")
    timeout = int(watchlist.get("timeout_seconds", 15))
    max_items = int(watchlist.get("max_items_per_feed", 8))
    candidate_path = repo_path(config, "state") / "candidates.json"
    existing = read_json(candidate_path, {"version": 1, "candidates": []})
    seen = {str(c.get("url", "")) for c in existing.get("candidates", []) if c.get("url")}
    # include queue links so we never re-add something already queued
    for item in read_json(repo_path(config, "queue"), {}).get("items", []):
        for key in ("link", "url"):
            if item.get(key):
                seen.add(str(item[key]))

    new_candidates: list[dict[str, Any]] = []
    errors: list[str] = []
    for feed in feeds:
        name = feed.get("name", feed.get("url", "feed"))
        url = feed.get("url", "")
        if not url:
            continue
        try:
            req = urllib.request.Request(url, headers={"User-Agent": user_agent, "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml, */*"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read()
            entries = _parse_feed(raw, feed.get("kind", "rss"))[:max_items]
        except Exception as exc:  # network failures are expected; record and continue
            errors.append(f"{name}: {exc}")
            continue
        for entry in entries:
            link = entry.get("url", "").strip()
            if not link or link in seen:
                continue
            blob = f"{entry.get('title', '')} {entry.get('summary', '')}".lower()
            hits = sorted({k for k in keywords if k in blob})
            if not hits:
                continue
            seen.add(link)
            cid = hashlib.sha1(link.encode("utf-8")).hexdigest()[:12]
            cand = {
                "id": f"cand-{cid}",
                "title": entry.get("title", ""),
                "url": link,
                "source": name,
                "published": entry.get("published", ""),
                "summary": entry.get("summary", "")[:600],
                "keyword_hits": hits,
                "fetched_at": now_iso(),
                "status": "candidate",
            }
            new_candidates.append(cand)
            existing.setdefault("candidates", []).append(cand)

    # keep a bounded candidate log (newest first by fetch time, preserving input order)
    existing["candidates"] = existing.get("candidates", [])[-300:]
    existing["updated_at"] = now_iso()
    write_json(candidate_path, existing)
    radar_summary: Optional[dict[str, Any]] = None
    try:
        import ec_radar
        radar_summary = ec_radar.update_from_candidates(candidates=existing.get("candidates", []))
    except Exception as exc:
        radar_summary = {"error": str(exc)}
    payload = {"new": new_candidates, "errors": errors, "total_candidates": len(existing["candidates"]), "radar": radar_summary}
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0 if not errors or new_candidates else 0


# --------------------------------------------------------------------------- research

def _candidate_by_id(config: dict[str, Any], cid: str) -> Optional[dict[str, Any]]:
    data = read_json(repo_path(config, "state") / "candidates.json", {"candidates": []})
    for c in data.get("candidates", []):
        if c.get("id") == cid:
            return c
    return None


def _prompt_for(candidate: dict[str, Any], case_dir: str, *, lens_dir: Optional[str] = None) -> str:
    template_path = ROOT / "ec" / "templates" / "story-prompt.md"
    template = template_path.read_text(encoding="utf-8") if template_path.exists() else "# EC story prompt\n\n{candidate_title}\n{candidate_url}\n"
    prompt = template.format(
        candidate_id=candidate.get("id", ""),
        candidate_title=candidate.get("title", ""),
        candidate_url=candidate.get("url", ""),
        candidate_source=candidate.get("source", ""),
        candidate_summary=candidate.get("summary", ""),
        case_dir=case_dir,
        date=dt.date.today().isoformat(),
    )
    if lens_dir:
        prompt += (
            "\n\n## Multi-lens research already collected\n\n"
            f"The four lenses are in `{lens_dir}`: `lens-deepseek.md` (DeepSeek native search), "
            "`lens-google-gemini.md` (Google AI Overview), `lens-qq-wechat.md` (QQ/元宝 + WeChat public accounts), "
            "`lens-grok-x.md` (Grok/X search). Read all four before choosing the angle. "
            "The strongest EC format is the **lens clash**: what each internet sees, assumes, and cannot see. "
            "Do not average the lenses; use the disagreement as evidence. Label alleged vs verified vs Unknown.\n"
        )
    return prompt


def cmd_research(args: argparse.Namespace, config: dict[str, Any]) -> int:
    ensure_dirs(config)
    candidate: Optional[dict[str, Any]] = None
    if args.url:
        candidate = {
            "id": "cand-" + hashlib.sha1(args.url.encode("utf-8")).hexdigest()[:12],
            "title": args.title or args.url,
            "url": args.url,
            "source": "manual",
            "summary": "",
            "status": "candidate",
        }
    elif args.candidate:
        candidate = _candidate_by_id(config, args.candidate)
        if not candidate:
            print(f"Candidate not found: {args.candidate}", file=sys.stderr)
            return 1
    else:
        print("Provide --candidate ID or --url URL", file=sys.stderr)
        return 1
    slug = args.slug or slugify(f"{dt.date.today().isoformat()}-{candidate.get('title', '')}")
    case_dir = repo_path(config, "cases") / "_inbox" / slug
    case_dir.mkdir(parents=True, exist_ok=True)
    write_json(case_dir / "candidate.json", candidate)
    lens_dir = getattr(args, "lenses_dir", None)
    if getattr(args, "collect_lenses", False):
        import ec_lenses
        lens_result = ec_lenses.collect_all(
            candidate.get("title", ""), slug,
            qq_query=getattr(args, "qq_query", None),
            google_query=getattr(args, "google_query", None),
            grok_query=getattr(args, "grok_query", None),
        )
        lens_dir = lens_result.get("outdir")
        print(json.dumps({"lenses": lens_result}, ensure_ascii=False, indent=2), file=sys.stderr)
    prompt = _prompt_for(candidate, str(case_dir.relative_to(ROOT)), lens_dir=lens_dir)
    (case_dir / "research-prompt.md").write_text(prompt, encoding="utf-8")
    result = {"case_dir": str(case_dir), "prompt": str(case_dir / "research-prompt.md"), "candidate": candidate}
    if args.agent == "dsh":
        dsh = shutil.which("dsh.cmd") or shutil.which("dsh")
        if not dsh:
            print("dsh CLI not found; prompt written but not run.", file=sys.stderr)
            return 1
        print(f"Running DSH headless for {candidate.get('id')} (this is a real model turn; alpha)...", file=sys.stderr)
        proc = subprocess.run([dsh, "--profile", "headless", "-"], input=prompt, cwd=str(ROOT))
        result["headless_exit"] = proc.returncode
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


# --------------------------------------------------------------------------- audit / scope

def _run_kernel(args: list[str], *, check: bool = True) -> int:
    command = [sys.executable, "-m", "do_kernel", *args]
    proc = subprocess.run(command, cwd=str(ROOT))
    if check and proc.returncode != 0:
        raise SystemExit(proc.returncode)
    return proc.returncode


def cmd_audit(args: argparse.Namespace, config: dict[str, Any]) -> int:
    case = Path(args.case)
    if not case.is_absolute():
        case = (ROOT / case).resolve()
    payload = case / "payload_full.json"
    if not payload.exists():
        print(f"payload not found: {payload}", file=sys.stderr)
        return 1
    _run_kernel(["verify", "--payload", str(payload), "--output", str(case / "verify_result.json")])
    _run_kernel(["coord", "--payload", str(payload), "--output", str(case / "coord_result.json")])
    _run_kernel(["suite", "--payload", str(payload), "--all", "--out-dir", str(case / "suite")])
    report = case / "report.md"
    if report.exists():
        _run_kernel(["check-report", "--file", str(report)])
        # Refresh the deterministic brief only if an approved brief exists and no generator output is being overwritten.
        brief = case / "brief.md"
        if brief.exists():
            _run_kernel([
                "brief", "--payload", str(payload), "--sources", str(case / "sources.json"),
                "--core-report", str(case / "verify_result.json"),
                "--coord-report", str(case / "coord_result.json"),
                "--out", str(case / "brief.generated.md"), "--quiet",
            ])
    print(f"Audit complete for {case}")
    return 0


def cmd_scope(args: argparse.Namespace, config: dict[str, Any]) -> int:
    philosophy = repo_path(config, "philosophy_repo")
    cases = repo_path(config, "cases")
    out_json = (ROOT / "reports" / "story-scopes.json")
    out_md = philosophy / "Story Scopes.md"
    return _run_kernel([
        "story-scope", "--cases-dir", str(cases),
        "--philosophy-repo", str(philosophy),
        "--out", str(out_json), "--markdown", str(out_md),
    ])


# --------------------------------------------------------------------------- queue / publish

def _load_queue(config: dict[str, Any]) -> dict[str, Any]:
    return read_json(repo_path(config, "queue"), {"version": 1, "items": []})


def _save_queue(config: dict[str, Any], queue: dict[str, Any]) -> None:
    write_json(repo_path(config, "queue"), queue)


def _queue_item(config: dict[str, Any], qid: str) -> Optional[dict[str, Any]]:
    for item in _load_queue(config).get("items", []):
        if item.get("id") == qid:
            return item
    return None


def _effective_text(item: dict[str, Any], config: dict[str, Any]) -> str:
    text = str(item.get("text", "")).strip()
    link = str(item.get("link", "")).strip()
    levels = config.get("broadcast", {}).get("levels", {})
    level = levels.get(config.get("broadcast", {}).get("level", "low"), {})
    if link and level.get("link_in_opening"):
        text = f"{text}\n{link}".strip()
    return text


def _is_approved(item: dict[str, Any], args: argparse.Namespace, config: dict[str, Any]) -> bool:
    if getattr(args, "approve", False):
        return True
    if item.get("approval") == "auto":
        return True
    return not bool(config.get("security", {}).get("forbid_live_without_approval", True))


def _due(item: dict[str, Any]) -> bool:
    when = item.get("publish_at")
    if not when:
        return True
    try:
        ts = dt.datetime.fromisoformat(str(when))
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=dt.datetime.now().astimezone().tzinfo)
        return dt.datetime.now().astimezone() >= ts
    except ValueError:
        return True


def _verification_ok(item: dict[str, Any]) -> bool:
    """Whether a queue item may go live.

    Items created from an attention brief carry ``verification.required = True`` until
    someone has checked names, roles, dates and numbers against primary records and
    recorded the source ledger with ``queue verify``. Legacy/manual items without a
    ``verification`` block keep the old behaviour (explicit --approve still applies).
    """
    verification = item.get("verification")
    if not isinstance(verification, dict) or not verification.get("required"):
        return True
    return verification.get("status") == "verified"


def cmd_publish(args: argparse.Namespace, config: dict[str, Any]) -> int:
    ensure_dirs(config)
    queue = _load_queue(config)
    level_name = config.get("broadcast", {}).get("level", "low")
    level = config.get("broadcast", {}).get("levels", {}).get(level_name, {})
    log_path = repo_path(config, "state") / "publish_log.json"
    log = read_json(log_path, {"version": 1, "entries": []})
    window: Optional[dict[str, Any]] = None
    if args.live:
        window = cua_publish.find_firefox(args.pid, args.window_id)

    items = queue.get("items", [])
    targets = [i for i in items if i.get("id") == args.item] if args.item else items
    results: list[dict[str, Any]] = []
    for item in targets:
        if item.get("id") == args.item:
            pass
        elif item.get("status") not in {"ready", "draft"} or item.get("kind") == "archive":
            continue
        if item.get("kind") == "archive":
            continue
        if not _due(item):
            results.append({"id": item.get("id"), "skipped": "not due"})
            continue
        if args.live and not _is_approved(item, args, config):
            results.append({"id": item.get("id"), "skipped": "approval required (use --approve)"})
            continue
        if args.live and not _verification_ok(item):
            results.append({
                "id": item.get("id"),
                "skipped": "verification required: run `ec_pipeline.py queue verify --id <id> --sources <ledger>` first",
            })
            continue
        if args.item and item.get("status") not in {"ready", "draft"} and not args.force:
            results.append({"id": item.get("id"), "skipped": f"status={item.get('status')}"})
            continue

        platforms = item.get("platforms") or (["x", "threads"] if item.get("kind") == "receipt" else [])
        if item.get("kind") == "receipt":
            platforms = [p for p in platforms if level.get(p, False)]
        text = _effective_text(item, config)
        item_result: dict[str, Any] = {"id": item.get("id"), "kind": item.get("kind"), "platforms": platforms, "live": args.live, "actions": []}
        try:
            for p in platforms:
                if p == "x":
                    thread = item.get("thread") if isinstance(item.get("thread"), list) else []
                    if level.get("x_threads") and thread:
                        posts = [str(x) for x in thread]
                        link = item.get("link")
                        if link and level.get("link_in_reply") and not any(link in p for p in posts):
                            posts.append(f"Full essay: {link}")
                        r = cua_publish.publish_x_thread(posts, config=config, window=window or {}, live=args.live)
                    else:
                        if not text:
                            raise ValueError("receipt has no text")
                        r = cua_publish.publish_x(text, config=config, window=window or {}, live=args.live)
                elif p == "threads":
                    if not text:
                        raise ValueError("receipt has no text")
                    r = cua_publish.publish_threads(text, config=config, window=window or {}, live=args.live)
                else:
                    continue
                item_result["actions"].append(r)
            sub = item.get("substack")
            if sub:
                body_path = sub.get("body_path") or item.get("report")
                if body_path:
                    bp = Path(body_path)
                    if not bp.is_absolute():
                        bp = (ROOT / bp).resolve()
                    body = bp.read_text(encoding="utf-8-sig") if bp.exists() else str(sub.get("body", ""))
                else:
                    body = str(sub.get("body", ""))
                title = sub.get("title") or item.get("title", "Untitled")
                mode = sub.get("mode") or level.get("substack", "draft")
                if mode == "publish":
                    raise NotImplementedError("Substack publish is not implemented in the alpha adapter; use mode=draft and publish manually")
                r = cua_publish.create_substack_draft(title, body, config=config, window=window or {}, live=args.live)
                item_result["actions"].append(r)
            item_result["ok"] = all(a.get("ok", True) for a in item_result["actions"])
            if args.live and not item_result["actions"]:
                item_result["ok"] = False
                item_result["error"] = "no platform actions selected at this broadcast level"
            if args.live and item_result["ok"]:
                item["status"] = "drafted" if item.get("kind") == "anchor" else "published"
                item["published_at"] = now_iso()
                item["published"] = item_result["actions"]
            elif args.live and item_result["actions"]:
                any_ok = any(a.get("ok") for a in item_result["actions"])
                item["status"] = "partial" if any_ok else "failed"
                item["published_at"] = now_iso()
                item["published"] = item_result["actions"]
                item["error"] = item_result.get("error") or "one or more platform actions failed"
        except Exception as exc:
            item_result["ok"] = False
            item_result["error"] = str(exc)
            if args.live and item_result["actions"]:
                item["status"] = "partial"
                item["published_at"] = now_iso()
                item["published"] = item_result["actions"]
                item["error"] = str(exc)
        results.append(item_result)

    if args.live:
        _save_queue(config, queue)
        log.setdefault("entries", []).append({"at": now_iso(), "level": level_name, "results": results})
        write_json(log_path, log)
    print(json.dumps({"live": args.live, "level": level_name, "results": results}, ensure_ascii=False, indent=2))
    return 0 if all(r.get("ok", True) for r in results if "skipped" not in r) else 1


def cmd_amplify(args: argparse.Namespace, config: dict[str, Any]) -> int:
    levels = config.get("broadcast", {}).get("levels", {})
    if args.level not in levels:
        print(f"Unknown level: {args.level}. Choose: {', '.join(levels)}", file=sys.stderr)
        return 1
    config["broadcast"]["level"] = args.level
    save_config(config)
    print(json.dumps({"level": args.level, "note": levels[args.level].get("note", "")}, ensure_ascii=False, indent=2))
    return 0


def cmd_queue(args: argparse.Namespace, config: dict[str, Any]) -> int:
    queue = _load_queue(config)
    if args.action == "list":
        rows = [
            {k: item.get(k) for k in ("id", "kind", "status", "title", "platforms", "approval", "publish_at", "link")}
            for item in queue.get("items", [])
        ]
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return 0
    if args.action == "add":
        if not args.file:
            print("--file is required for add", file=sys.stderr)
            return 1
        item = json.loads(Path(args.file).read_text(encoding="utf-8-sig"))
        if "id" not in item:
            print("queue item requires an id", file=sys.stderr)
            return 1
        if any(i.get("id") == item["id"] for i in queue.get("items", [])):
            print(f"item already exists: {item['id']}", file=sys.stderr)
            return 1
        queue.setdefault("items", []).append(item)
        _save_queue(config, queue)
        print(f"added {item['id']}")
        return 0
    if args.action == "approve":
        if not args.id:
            print("--id is required for approve", file=sys.stderr)
            return 1
        item = next((i for i in queue.get("items", []) if i.get("id") == args.id), None)
        if not item:
            print(f"not found: {args.id}", file=sys.stderr)
            return 1
        item["approval"] = "human"
        item["approved_at"] = now_iso()
        _save_queue(config, queue)
        print(f"approved {args.id}")
        return 0
    if args.action == "verify":
        if not args.id:
            print("--id is required for verify", file=sys.stderr)
            return 1
        if not args.sources:
            print("--sources is required for verify (path to the source ledger or packet)", file=sys.stderr)
            return 1
        item = next((i for i in queue.get("items", []) if i.get("id") == args.id), None)
        if not item:
            print(f"not found: {args.id}", file=sys.stderr)
            return 1
        item["verification"] = {
            "required": True,
            "status": "verified",
            "sources": args.sources,
            "note": args.note or "",
            "verified_at": now_iso(),
        }
        _save_queue(config, queue)
        print(f"verified {args.id} against {args.sources}")
        return 0
    return 1


def cmd_status(args: argparse.Namespace, config: dict[str, Any]) -> int:
    queue = _load_queue(config)
    items = queue.get("items", [])
    candidates = read_json(repo_path(config, "state") / "candidates.json", {"candidates": []}).get("candidates", [])
    log = read_json(repo_path(config, "state") / "publish_log.json", {"entries": []}).get("entries", [])
    counts: dict[str, int] = {}
    for item in items:
        counts[str(item.get("status", "?"))] = counts.get(str(item.get("status", "?")), 0) + 1
    radar_info: dict[str, Any] = {}
    try:
        import ec_radar
        radar_info = ec_radar.summarize()
    except Exception as exc:
        radar_info = {"error": str(exc)}
    print(json.dumps({
        "status": config.get("status", "alpha"),
        "broadcast_level": config.get("broadcast", {}).get("level", "low"),
        "queue": counts,
        "candidates": len(candidates),
        "radar": radar_info,
        "last_publish": (log[-1] if log else None),
        "paths": {k: str(repo_path(config, k)) for k in ("cases", "queue", "watchlist", "state")},
    }, ensure_ascii=False, indent=2))
    return 0


def cmd_run(args: argparse.Namespace, config: dict[str, Any]) -> int:
    """One scheduled cycle. Watch is free; publish is dry unless --live; sync is opt-in."""
    print("== watch ==")
    watch_args = argparse.Namespace()
    cmd_watch(watch_args, config)
    print("== publish ==")
    pub_args = argparse.Namespace(live=args.live, item=None, approve=args.approve, pid=None, window_id=None, force=False)
    rc = cmd_publish(pub_args, config)
    if args.sync:
        print("== sync ==")
        sync_args = argparse.Namespace(repo="all", message=None, push=args.live)
        cmd_sync(sync_args, config)
    return rc


# --------------------------------------------------------------------------- sync

def cmd_sync(args: argparse.Namespace, config: dict[str, Any]) -> int:
    if args.repo in ("all", "philosophy"):
        # Regenerate the philosophy-facing index before committing it.
        try:
            cmd_scope(argparse.Namespace(), config)
        except SystemExit as exc:
            if exc.code:
                return int(exc.code)
    script = ROOT / "ec" / "scripts" / "github_sync.py"
    command = [sys.executable, str(script)]
    if args.repo:
        command += ["--repo", args.repo]
    if args.message:
        command += ["--message", args.message]
    if args.push:
        command += ["--push"]
    return subprocess.run(command, cwd=str(ROOT)).returncode


def cmd_scope_plus(args: argparse.Namespace, config: dict[str, Any]) -> int:
    return cmd_scope(args, config)


def cmd_lenses(args: argparse.Namespace, config: dict[str, Any]) -> int:
    import ec_lenses
    result = ec_lenses.collect_all(
        args.topic, args.slug or "",
        Path(args.outdir).resolve() if args.outdir else None,
        qq_query=args.qq_query,
        google_query=args.google_query,
        grok_query=args.grok_query,
        deepseek=not args.no_deepseek,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if all(r.get("ok") for r in result.get("results", [])) else 1


def cmd_attention(args: argparse.Namespace, config: dict[str, Any]) -> int:
    import ec_attention
    argv = ["--lens-dir", args.lens_dir, "--topic", args.topic, "--slug", args.slug or "", "--timeout", str(args.timeout)]
    if args.out:
        argv += ["--out", args.out]
    return ec_attention.main(argv)


def cmd_radar(args: argparse.Namespace, config: dict[str, Any]) -> int:
    import ec_radar
    argv = [args.action]
    if getattr(args, "id", None):
        argv += ["--id", args.id]
    if getattr(args, "fetch", False):
        argv += ["--fetch"]
    return ec_radar.main(argv)


def cmd_auto(args: argparse.Namespace, config: dict[str, Any]) -> int:
    """One automated editorial pass: four lenses -> attention brief -> queue item.

    This is the "research + attention" half. Kernel payload/report/critic remains the
    DSH `ec-research` gate; posting remains `publish --live --approve`.
    """
    import ec_attention
    import ec_lenses
    import ec_queue_from_attention

    slug = args.slug or slugify(args.topic)
    outdir = Path(args.outdir).resolve() if args.outdir else None
    lens_result = ec_lenses.collect_all(
        args.topic, slug, outdir,
        qq_query=args.qq_query,
        google_query=args.google_query,
        grok_query=args.grok_query,
        deepseek=not args.no_deepseek,
    )
    lens_dir = Path(lens_result["outdir"])
    print(json.dumps({"lenses": lens_result}, ensure_ascii=False, indent=2), file=sys.stderr)
    att_rc = ec_attention.main([
        "--lens-dir", str(lens_dir), "--topic", args.topic,
        "--slug", slug, "--timeout", str(args.timeout),
    ])
    if att_rc != 0:
        print("Attention brief failed; queue item not created.", file=sys.stderr)
        return att_rc
    brief = lens_dir / "attention-brief.md"
    item_id = args.id or f"{slug}-{dt.date.today().isoformat()}-four-internets"
    q_argv = ["--brief", str(brief), "--slug", slug, "--id", item_id]
    if args.title:
        q_argv += ["--title", args.title]
    if not args.no_queue:
        q_argv += ["--add"]
    q_rc = ec_queue_from_attention.main(q_argv)
    print(json.dumps({
        "topic": args.topic, "slug": slug, "lens_dir": str(lens_dir),
        "attention_brief": str(brief), "queue_item": str(lens_dir / "queue-item.json"),
        "added_to_queue": not args.no_queue, "item_id": item_id,
        "next": "Review the brief; fact-check names, roles, dates and numbers against primary records; run `queue verify --id <id> --sources <ledger>`; then `publish --item <id> --live --approve`. Run the DSH ec-research loop for a DO Kernel case before calling it an anchor.",
    }, ensure_ascii=False, indent=2))
    return q_rc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="EC Commentary pipeline (alpha)")
    parser.add_argument("--config", default=str(DEFAULT_CONFIG))
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("status", help="show pipeline state")
    p.set_defaults(func=cmd_status)

    p = sub.add_parser("watch", help="fetch watchlist feeds into candidate stories")
    p.set_defaults(func=cmd_watch)

    p = sub.add_parser("research", help="create an inbox case and a research prompt")
    p.add_argument("--candidate", help="candidate id from watch")
    p.add_argument("--url", help="manual URL")
    p.add_argument("--title", help="manual title")
    p.add_argument("--slug", help="override case slug")
    p.add_argument("--lenses-dir", help="path to an existing ec_lenses run to include in the research prompt")
    p.add_argument("--collect-lenses", action="store_true", help="run the four lens collectors before writing the prompt")
    p.add_argument("--qq-query", help="Chinese query for the QQ/WeChat lens")
    p.add_argument("--google-query", help="Google query override")
    p.add_argument("--grok-query", help="Grok query override")
    p.add_argument("--agent", choices=["none", "dsh"], default="none", help="optionally run DSH headless (alpha)")
    p.set_defaults(func=cmd_research)

    p = sub.add_parser("lenses", help="collect the four research lenses: DeepSeek, Google/Gemini, QQ/WeChat, Grok/X")
    p.add_argument("--topic", required=True)
    p.add_argument("--slug", default="")
    p.add_argument("--qq-query")
    p.add_argument("--google-query")
    p.add_argument("--grok-query")
    p.add_argument("--outdir")
    p.add_argument("--no-deepseek", action="store_true")
    p.set_defaults(func=cmd_lenses)

    p = sub.add_parser("attention", help="turn a four-lens run into a factual attention brief")
    p.add_argument("--lens-dir", required=True)
    p.add_argument("--topic", required=True)
    p.add_argument("--slug", default="")
    p.add_argument("--out")
    p.add_argument("--timeout", type=int, default=300)
    p.set_defaults(func=cmd_attention)

    p = sub.add_parser("radar", help="Kairos editorial radar: short list of watched topics and triggers")
    p.add_argument("action", choices=["list", "show", "check", "due", "render"])
    p.add_argument("--id", help="topic id for show")
    p.add_argument("--fetch", action="store_true", help="check: run the watch sweep first")
    p.set_defaults(func=cmd_radar)

    p = sub.add_parser("auto", help="one automated pass: four lenses -> attention brief -> queue item")
    p.add_argument("--topic", required=True)
    p.add_argument("--slug", default="")
    p.add_argument("--id", help="queue item id (default: <slug>-<date>-four-internets)")
    p.add_argument("--title", help="queue item title override")
    p.add_argument("--qq-query")
    p.add_argument("--google-query")
    p.add_argument("--grok-query")
    p.add_argument("--outdir")
    p.add_argument("--no-deepseek", action="store_true")
    p.add_argument("--no-queue", action="store_true", help="write the queue item JSON but do not add it")
    p.add_argument("--timeout", type=int, default=300, help="attention headless timeout (seconds)")
    p.set_defaults(func=cmd_auto)

    p = sub.add_parser("audit", help="run verify/coord/suite/check-report on a case folder")
    p.add_argument("--case", required=True)
    p.set_defaults(func=cmd_audit)

    p = sub.add_parser("scope", help="regenerate story scopes and the philosophy index")
    p.set_defaults(func=cmd_scope)

    p = sub.add_parser("publish", help="publish/schedule ready queue items (dry run by default)")
    p.add_argument("--live", action="store_true", help="touch the logged-in browser")
    p.add_argument("--item", help="publish one item by id (includes drafts/archives if forced)")
    p.add_argument("--approve", action="store_true", help="human approval for this invocation")
    p.add_argument("--force", action="store_true", help="with --item: allow non-ready items")
    p.add_argument("--pid", type=int)
    p.add_argument("--window-id", type=int)
    p.set_defaults(func=cmd_publish)

    p = sub.add_parser("amplify", help="change the broadcast level")
    p.add_argument("--level", required=True, choices=["quiet", "low", "medium", "growth", "high"])
    p.set_defaults(func=cmd_amplify)

    p = sub.add_parser("queue", help="list/add/approve/verify queue items")
    p.add_argument("action", choices=["list", "add", "approve", "verify"])
    p.add_argument("--file", help="queue item JSON for add")
    p.add_argument("--id", help="item id for approve/verify")
    p.add_argument("--sources", help="source ledger or packet used for verification (for verify)")
    p.add_argument("--note", help="short verification note (for verify)")
    p.set_defaults(func=cmd_queue)

    p = sub.add_parser("sync", help="commit/push the kernel and philosophy repositories")
    p.add_argument("--repo", default="all", choices=["kernel", "philosophy", "all"])
    p.add_argument("--message")
    p.add_argument("--push", action="store_true")
    p.set_defaults(func=cmd_sync)

    p = sub.add_parser("run", help="one scheduled cycle: watch, publish ready items, optional sync")
    p.add_argument("--live", action="store_true", help="actually post and push")
    p.add_argument("--approve", action="store_true", help="human approval for this run")
    p.add_argument("--sync", action="store_true", help="run the GitHub sync after publishing")
    p.set_defaults(func=cmd_run)

    return parser


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    config = load_config(args.config)
    config["_root"] = str(ROOT)
    try:
        return int(args.func(args, config))
    except KeyboardInterrupt:
        return 130
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        if os.environ.get("EC_DEBUG", "").lower() in {"1", "true", "yes"}:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
