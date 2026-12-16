#!/usr/bin/env python
"""CUA publishing adapter for EC Commentary.

Drives the already-logged-in Firefox window through cua-driver (the lane Echo's CUA skills
use). Alpha: the mechanics below are tested for native X posts, native Threads posts and
Substack article *drafts*. Substack formatting/publishing and X threads are intentionally
not automatic yet.

Usage:
  python ec/scripts/cua_publish.py --discover
  python ec/scripts/cua_publish.py --platform x --text "..." --live
  python ec/scripts/cua_publish.py --platform threads --text "..." --live
  python ec/scripts/cua_publish.py --platform substack --title "..." --body-file report.md --live

Default is a dry run. `--live` is required to touch the UI.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Optional

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG = ROOT / "ec" / "config.json"


def _cua_exe() -> str:
    exe = shutil.which("cua-driver")
    if exe:
        return exe
    candidates = [
        Path.home() / "AppData/Local/Programs/Python/Python313/Scripts/cua-driver.exe",
        Path.home() / "AppData/Local/Programs/Python/Python313/Lib/site-packages/cua_driver/bin/cua-driver.exe",
    ]
    for c in candidates:
        if c.exists():
            return str(c)
    raise RuntimeError("cua-driver not found on PATH or in the known install locations")


def _run(command: list[str], *, timeout: int = 90) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)


def ensure_daemon() -> None:
    status = _run([_cua_exe(), "status"], timeout=20)
    if "not running" in (status.stdout + status.stderr).lower():
        # Start a hidden daemon. This mirrors Echo's cua-driver autostart lane.
        subprocess.Popen(
            [_cua_exe(), "serve", "--socket", r"\\.\pipe\cua-driver"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        time.sleep(2.0)


def cua_call(tool: str, args: dict[str, Any], *, timeout: int = 90) -> Any:
    ensure_daemon()
    r = _run([_cua_exe(), "call", tool, json.dumps(args, ensure_ascii=False)], timeout=timeout)
    if r.returncode != 0:
        raise RuntimeError(f"cua-driver call {tool} failed: {r.stderr.strip() or r.stdout.strip()}")
    try:
        return json.loads(r.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"cua-driver call {tool} returned non-JSON: {r.stdout[:400]}") from exc


def cua_script(script: str, *, timeout: int = 60000) -> Any:
    ensure_daemon()
    payload = {"script": script, "timeout_ms": timeout}
    r = _run([_cua_exe(), "call", "run_script", json.dumps(payload, ensure_ascii=False)], timeout=max(90, timeout // 1000 + 30))
    if r.returncode != 0:
        raise RuntimeError(f"cua-driver run_script failed: {r.stderr.strip() or r.stdout.strip()}")
    try:
        out = json.loads(r.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"cua-driver run_script returned non-JSON: {r.stdout[:400]}") from exc
    if not out.get("ok", False):
        raise RuntimeError(json.dumps(out, ensure_ascii=False)[:1500])
    return out.get("value")


def find_firefox(pid: Optional[int] = None, window_id: Optional[int] = None) -> dict[str, Any]:
    if pid and window_id:
        return {"pid": int(pid), "window_id": int(window_id), "title": "provided"}
    data = cua_call("list_windows", {}, timeout=30)
    windows = data.get("windows") or data.get("_legacy_windows") or []
    candidates = []
    for w in windows:
        title = str(w.get("title", ""))
        if "Mozilla Firefox" not in title:
            continue
        if w.get("is_on_screen") is False or w.get("minimized"):
            continue
        candidates.append(w)
    if not candidates:
        raise RuntimeError("No on-screen Firefox window found. Open the logged-in Firefox window first.")
    candidates.sort(key=lambda w: int(w.get("width", 0)) * int(w.get("height", 0)), reverse=True)
    w = candidates[0]
    return {"pid": int(w["pid"]), "window_id": int(w["window_id"]), "title": str(w.get("title", ""))}


def _js_select_tab(needle: str) -> str:
    return f"""
const app = await cua.getApp({{pid: WINDOW.pid, windowId: WINDOW.window_id}});
const tabs = await app.query({{role: "TabItem"}});
const needle = {json.dumps(needle)};
let tab = tabs.find(t => (t.label || "").includes(needle));
if (!tab) {{
  const lower = needle.toLowerCase();
  tab = tabs.find(t => (t.label || "").toLowerCase().includes(lower));
}}
if (!tab) throw new Error("tab not found: " + needle + " — candidates: " + tabs.map(t => t.label).join(" | "));
await app.click(tab.element_token);
await cua.sleep(700);
return {{label: tab.label, frame: tab.frame}};
"""


def _js_x_post(text: str, tab_needle: str) -> str:
    return f"""
const app = await cua.getApp({{pid: WINDOW.pid, windowId: WINDOW.window_id}});
const tabs = await app.query({{role: "TabItem"}});
const needle = {json.dumps(tab_needle)};
let tab = tabs.find(t => (t.label || "").includes(needle)) || tabs.find(t => (t.label || "").includes("X"));
if (!tab) throw new Error("X tab not found: " + tabs.map(t => t.label).join(" | "));
await app.click(tab.element_token);
await cua.sleep(700);
const postLinks = await app.query({{role: "Hyperlink", name: "Post"}});
if (!postLinks.length) throw new Error("X Post link not found");
await app.click(postLinks[0].element_token);
await cua.sleep(900);
const edits = await app.query({{role: "Edit", name: "Post text"}});
if (!edits.length) throw new Error("X Post text editor not found");
await app.setValue(edits[0].element_token, {json.dumps(text)});
await cua.sleep(400);
const buttons = await app.query({{role: "Button", name: "Post"}});
if (!buttons.length) throw new Error("X Post button not found");
const button = buttons.find(b => b.enabled !== false) || buttons[0];
await app.click(button.element_token);
await cua.sleep(2500);
const state = await app.getState({{include_screenshot: false, max_elements: 2500, timeout_ms: 5000}});
const tree = state.tree_markdown || "";
return {{ok: tree.includes({json.dumps(text[:40])}) || /Your post was sent|sent/i.test(tree), title: state.window_title || "", tree_tail: tree.slice(-800)}};
"""


def _js_x_thread(texts: list[str], tab_needle: str) -> str:
    return f"""
const app = await cua.getApp({{pid: WINDOW.pid, windowId: WINDOW.window_id}});
const tabs = await app.query({{role: "TabItem"}});
const needle = {json.dumps(tab_needle)};
let tab = tabs.find(t => (t.label || "").includes(needle)) || tabs.find(t => (t.label || "").includes("X"));
if (!tab) throw new Error("X tab not found: " + tabs.map(t => t.label).join(" | "));
await app.click(tab.element_token);
await cua.sleep(700);
const postLinks = await app.query({{role: "Hyperlink", name: "Post"}});
if (!postLinks.length) throw new Error("X Post link not found");
await app.click(postLinks[0].element_token);
await cua.sleep(900);
const texts = {json.dumps(texts)};
let edits = await app.query({{role: "Edit", name: "Post text"}});
if (!edits.length) throw new Error("X Post text editor not found");
await app.setValue(edits[0].element_token, texts[0]);
await cua.sleep(350);
for (let i = 1; i < texts.length; i++) {{
  const addButtons = await app.query({{role: "Button", name: "Add post"}});
  if (!addButtons.length) throw new Error("X Add post button not found at post " + (i + 1));
  await app.click(addButtons[0].element_token);
  await cua.sleep(800);
  edits = await app.query({{role: "Edit", name: "Post text"}});
  if (!edits.length) throw new Error("X thread editor not found at post " + (i + 1));
  await app.setValue(edits[edits.length - 1].element_token, texts[i]);
  await cua.sleep(350);
}}
let buttons = await app.query({{role: "Button", name: "Post all"}});
if (!buttons.length) {{
  buttons = await app.query({{role: "Button", name: "Post"}});
}}
if (!buttons.length) throw new Error("X Post button not found");
const button = buttons.find(b => b.enabled !== false) || buttons[0];
await app.click(button.element_token);
await cua.sleep(4000);
const state = await app.getState({{include_screenshot: false, max_elements: 3000, timeout_ms: 5000}});
const tree = state.tree_markdown || "";
const posted = /Your posts? (?:was|were) sent/i.test(tree) || (tree.includes(texts[0].slice(0, 35)) && !tree.includes("Post all"));
return {{ok: posted, posts: texts.length, title: state.window_title || "", tree_tail: tree.slice(-800)}};
"""


def _js_threads_post(text: str, tab_needle: str) -> str:
    return f"""
const app = await cua.getApp({{pid: WINDOW.pid, windowId: WINDOW.window_id}});
const tabs = await app.query({{role: "TabItem"}});
const needle = {json.dumps(tab_needle)};
const tab = tabs.find(t => (t.label || "").includes(needle)) || tabs.find(t => (t.label || "").includes("Threads"));
if (!tab) throw new Error("Threads tab not found: " + tabs.map(t => t.label).join(" | "));
await app.click(tab.element_token);
await cua.sleep(700);
const newButtons = await app.query({{role: "Button", name: "New thread"}});
if (!newButtons.length) throw new Error("Threads New thread button not found");
await app.click(newButtons[0].element_token);
await cua.sleep(700);
const edits = await app.query({{role: "Edit", name: "Empty text field. Type to compose a new post."}});
if (!edits.length) throw new Error("Threads composer not found");
await app.setValue(edits[0].element_token, {json.dumps(text)});
await cua.sleep(400);
const buttons = await app.query({{role: "Button", name: "Post"}});
if (!buttons.length) throw new Error("Threads Post button not found");
const button = buttons.find(b => b.enabled !== false) || buttons[0];
await app.click(button.element_token);
await cua.sleep(2500);
const state = await app.getState({{include_screenshot: false, max_elements: 3000, timeout_ms: 5000}});
const tree = state.tree_markdown || "";
return {{ok: /Posted|post was sent/i.test(tree) || !tree.includes({json.dumps(text[:40])}), title: state.window_title || "", tree_tail: tree.slice(-800)}};
"""


def _js_substack_draft(title: str, body: str, tab_needle: str) -> str:
    return f"""
const app = await cua.getApp({{pid: WINDOW.pid, windowId: WINDOW.window_id}});
const tabs = await app.query({{role: "TabItem"}});
const needle = {json.dumps(tab_needle)};
const tab = tabs.find(t => (t.label || "").includes(needle)) || tabs.find(t => (t.label || "").includes("Substack")) || tabs.find(t => (t.label || "").includes("Dashboard"));
if (!tab) throw new Error("Substack dashboard tab not found: " + tabs.map(t => t.label).join(" | "));
await app.click(tab.element_token);
await cua.sleep(700);
let creates = await app.query({{role: "Button", name: "Create"}});
if (!creates.length) {{
  const bars = await app.query({{role: "ComboBox", name: "Search with Google or enter address"}});
  if (bars.length) {{
    await app.setValue(bars[0].element_token, "https://ghengisyan.substack.com/publish/posts");
    await app.pressKey("return", bars[0]);
    await cua.sleep(1800);
    creates = await app.query({{role: "Button", name: "Create"}});
  }}
}}
if (!creates.length) throw new Error("Substack Create button not found");
await app.click(creates[0].element_token);
await cua.sleep(700);
const articles = await app.query({{role: "MenuItem", name: "Article"}});
if (!articles.length) throw new Error("Substack Article menu item not found");
await app.click(articles[0].element_token);
await cua.sleep(2200);
let titles = await app.query({{role: "Edit", name: "title"}});
if (!titles.length) titles = await app.query({{role: "Edit", name: "Add a title..."}});
if (!titles.length) {{
  const allEdits = await app.query({{role: "Edit"}});
  titles = allEdits.filter(e => /title/i.test((e.label || "") + " " + (e.name || "")));
}}
if (!titles.length) throw new Error("Substack title field not found");
let titleSet = false;
for (const t of [...titles].reverse()) {{
  try {{ await app.setValue(t.element_token, {json.dumps(title)}); titleSet = true; break; }} catch (e) {{}}
}}
if (!titleSet) throw new Error("could not set Substack title (no writable title field)");
let bodies = await app.query({{role: "Edit", name: "Start writing..."}});
if (!bodies.length) {{
  const allEdits = await app.query({{role: "Edit"}});
  bodies = allEdits.filter(e => /start writing|body/i.test((e.label || "") + " " + (e.name || "")));
}}
if (!bodies.length) throw new Error("Substack body field not found");
let bodySet = false;
for (const b of [...bodies].reverse()) {{
  try {{ await app.setValue(b.element_token, {json.dumps(body)}); bodySet = true; break; }} catch (e) {{}}
}}
if (!bodySet) throw new Error("could not set Substack body (no writable body field)");
await cua.sleep(2500);
const state = await app.getState({{include_screenshot: false, max_elements: 1200, timeout_ms: 5000}});
const tree = state.tree_markdown || "";
return {{ok: tree.includes({json.dumps(title[:40])}) || /Saved/i.test(tree), title: state.window_title || "", tree_tail: tree.slice(-800)}};
"""


def _bind_js(js: str, window: dict[str, Any]) -> str:
    return "const WINDOW = " + json.dumps({"pid": window["pid"], "window_id": window["window_id"]}) + ";\n" + js


def publish_x(text: str, *, config: dict[str, Any], window: dict[str, Any], live: bool = False) -> dict[str, Any]:
    if len(text) > 280:
        raise ValueError(f"X text is {len(text)} chars; keep native receipt <= 280 or use publish_x_thread.")
    if not live:
        return {"platform": "x", "ok": True, "dry_run": True, "chars": len(text), "text": text}
    js = _bind_js(_js_x_post(text, config["platforms"]["x"].get("tab_needle", "X")), window)
    return {"platform": "x", "ok": True, "dry_run": False, **cua_script(js)}


def publish_x_thread(texts: list[str], *, config: dict[str, Any], window: dict[str, Any], live: bool = False) -> dict[str, Any]:
    if not texts:
        raise ValueError("thread has no posts")
    if len(texts) > 12:
        raise ValueError("X thread is longer than 12 posts")
    for i, text in enumerate(texts, start=1):
        if len(text) > 280:
            raise ValueError(f"X thread post {i} is {len(text)} chars; keep each <= 280")
    if not live:
        return {"platform": "x", "thread": True, "ok": True, "dry_run": True, "posts": len(texts), "chars": [len(t) for t in texts], "texts": texts}
    js = _bind_js(_js_x_thread(texts, config["platforms"]["x"].get("tab_needle", "X")), window)
    return {"platform": "x", "thread": True, "ok": True, "dry_run": False, **cua_script(js)}


def publish_threads(text: str, *, config: dict[str, Any], window: dict[str, Any], live: bool = False) -> dict[str, Any]:
    if len(text) > 500:
        raise ValueError(f"Threads text is {len(text)} chars; keep native receipt <= 500 or use a thread (not implemented).")
    if not live:
        return {"platform": "threads", "ok": True, "dry_run": True, "chars": len(text), "text": text}
    js = _bind_js(_js_threads_post(text, config["platforms"]["threads"].get("tab_needle", "Threads")), window)
    return {"platform": "threads", "ok": True, "dry_run": False, **cua_script(js)}


def create_substack_draft(title: str, body: str, *, config: dict[str, Any], window: dict[str, Any], live: bool = False) -> dict[str, Any]:
    if not live:
        return {"platform": "substack", "ok": True, "dry_run": True, "title": title, "chars": len(body)}
    js = _bind_js(_js_substack_draft(title, body, config["platforms"]["substack"].get("tab_needle", "Dashboard")), window)
    return {"platform": "substack", "ok": True, "dry_run": False, **cua_script(js)}


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="CUA publishing adapter (alpha)")
    parser.add_argument("--config", default=str(DEFAULT_CONFIG))
    parser.add_argument("--discover", action="store_true")
    parser.add_argument("--platform", choices=["x", "threads", "substack"])
    parser.add_argument("--text", help="native text for X/Threads")
    parser.add_argument("--title", help="Substack title")
    parser.add_argument("--body-file", help="Substack body file")
    parser.add_argument("--live", action="store_true", help="actually touch the logged-in browser")
    parser.add_argument("--pid", type=int)
    parser.add_argument("--window-id", type=int)
    args = parser.parse_args(argv)

    config = json.loads(Path(args.config).read_text(encoding="utf-8"))
    if args.discover:
        print(json.dumps(find_firefox(args.pid, args.window_id), ensure_ascii=False, indent=2))
        return 0
    if not args.platform:
        parser.error("--platform is required unless --discover is used")
    window = find_firefox(args.pid, args.window_id)
    result: dict[str, Any]
    if args.platform == "x":
        if not args.text:
            parser.error("--text is required for X")
        result = publish_x(args.text, config=config, window=window, live=args.live)
    elif args.platform == "threads":
        if not args.text:
            parser.error("--text is required for Threads")
        result = publish_threads(args.text, config=config, window=window, live=args.live)
    else:
        if not args.title or not args.body_file:
            parser.error("--title and --body-file are required for Substack")
        body = Path(args.body_file).read_text(encoding="utf-8-sig")
        result = create_substack_draft(args.title, body, config=config, window=window, live=args.live)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
