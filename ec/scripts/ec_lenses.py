#!/usr/bin/env python
"""EC multi-lens research collector (alpha).

Collects four independent lenses for a topic:

  deepseek  — DeepSeek native web search (DSH headless; bounded)
  google    — Google AI Overview (Gemini) via the outside Firefox lane + vision read
  qq        — QQ/元宝 search in the inside-GFW Edge lane, including WeChat public accounts
  grok      — Grok's X search in the outside Firefox lane

Each lens is kept separate. These lanes are a **lead-finding scan**, not a controlled
comparison or a poll: each lane answers a different prompt in a different product at a
different time. A difference between lanes is a thing to check against primary records,
not a finding. The collector writes Markdown plus raw JSON under
`ec/var/lenses/<date>-<slug>/`.

Usage:
  python ec/scripts/ec_lenses.py collect --topic "Nvidia China chip scandal and Lutnick" `
      --slug nvidia-lutnick --qq-query "英伟达 中国 芯片 卢特尼克"
  python ec/scripts/ec_lenses.py qq --topic ... --qq-query ...
  python ec/scripts/ec_lenses.py google --topic ...
  python ec/scripts/ec_lenses.py grok --topic ...
  python ec/scripts/ec_lenses.py deepseek --topic ...
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path
from typing import Any, Optional

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cua_publish  # noqa: E402


def _now() -> str:
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def _slug(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
    return (s or "topic")[:64].strip("-")


def _dsh_cmd() -> str:
    for candidate in (shutil.which("dsh.cmd"), shutil.which("dsh"), r"C:\Users\gheng\AppData\Roaming\npm\dsh.cmd"):
        if candidate and Path(candidate).exists():
            return candidate
    raise RuntimeError("dsh CLI not found")


def _strip_prefix(text: str) -> str:
    return text.replace("\\n", "\n").strip()


def _run_dsh(prompt: str, *, timeout: int = 240) -> dict[str, Any]:
    """Run one DSH headless turn and return the final text plus receipt lines."""
    cmd = [_dsh_cmd(), "--profile", "headless", "--json", "-"]
    started = time.time()
    try:
        proc = subprocess.run(cmd, input=prompt, cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        return {"ok": False, "error": f"timeout after {timeout}s", "elapsed": round(time.time() - started, 1), "text": ""}
    finals: list[str] = []
    thinking: list[str] = []
    tool_calls: list[str] = []
    for line in (proc.stdout or "").splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        t = ev.get("type")
        if t == "final" and ev.get("text"):
            finals.append(str(ev["text"]))
        elif t == "text" and ev.get("text"):
            finals.append(str(ev["text"]))
        elif t == "thinking" and ev.get("text"):
            thinking.append(str(ev["text"]))
        elif t == "tool_result":
            tool_calls.append(str(ev.get("result", ""))[:200])
    text = finals[-1] if finals else ""
    return {
        "ok": bool(text),
        "text": text,
        "elapsed": round(time.time() - started, 1),
        "exit": proc.returncode,
        "stderr_tail": (proc.stderr or "")[-800:],
        "tool_results": len(tool_calls),
        "thinking_chars": sum(len(t) for t in thinking),
    }


def _find_window(title_substr: str, *, allow_minimized: bool = True) -> dict[str, Any]:
    data = cua_publish.cua_call("list_windows", {}, timeout=30)
    windows = data.get("windows") or data.get("_legacy_windows") or []
    def norm(text: Any) -> str:
        return re.sub(r"[\u200b\u200c\u200d\ufeff]", "", str(text or "")).lower()

    needle = norm(title_substr)
    candidates = [w for w in windows if needle in norm(w.get("title", ""))]
    if not candidates:
        raise RuntimeError(f"no window matching {title_substr!r}; open the browser first")
    on_screen = [w for w in candidates if w.get("is_on_screen") and not w.get("minimized")]
    if on_screen:
        chosen = max(on_screen, key=lambda w: int(w.get("width", 0)) * int(w.get("height", 0)))
    elif allow_minimized:
        chosen = candidates[0]
        cua_publish.cua_call("bring_to_front", {"pid": int(chosen["pid"]), "window_id": int(chosen["window_id"])})
        time.sleep(1.0)
    else:
        raise RuntimeError(f"window matching {title_substr!r} is minimized")
    return {"pid": int(chosen["pid"]), "window_id": int(chosen["window_id"]), "title": str(chosen.get("title", ""))}


def _run_steps(window: dict[str, Any], steps: list[dict[str, Any]], *, timeout: int = 120) -> Any:
    payload = {"pid": window["pid"], "window_id": window["window_id"], "steps": steps}
    return cua_publish.cua_call("run_steps", payload, timeout=timeout)


def _get_tree(window: dict[str, Any], *, max_elements: int = 2500, query: Optional[str] = None) -> str:
    payload: dict[str, Any] = {
        "pid": window["pid"],
        "window_id": window["window_id"],
        "tree_format": "markdown",
        "include_screenshot": False,
        "max_elements": max_elements,
        "timeout_ms": 8000,
    }
    if query:
        payload["query"] = query
    data = cua_publish.cua_call("get_window_state", payload, timeout=90)
    return str(data.get("tree_markdown") or "")


def _navigate(window: dict[str, Any], url: str, *, browser: str) -> None:
    if browser == "edge":
        steps = [
            {"set_value": {"role": "edit", "name": "Address and search bar", "value": url}},
            {"click": {"role": "edit", "name": "Address and search bar"}},
            {"press_key": {"key": "return", "delivery_mode": "foreground"}},
        ]
    else:
        steps = [
            {"set_value": {"role": "combobox", "name": "Search with Google or enter address", "value": url}},
            {"press_key": {"role": "combobox", "name": "Search with Google or enter address", "key": "return", "delivery_mode": "foreground"}},
        ]
    _run_steps(window, steps)


def _new_tab(window: dict[str, Any]) -> None:
    _run_steps(window, [{"hotkey": {"keys": ["ctrl", "t"], "delivery_mode": "foreground"}}])
    time.sleep(1.0)


def _firefox_exe() -> str:
    for candidate in (
        shutil.which("firefox"),
        r"C:\Users\gheng\AppData\Local\Mozilla Firefox\firefox.exe",
        r"C:\Program Files\Mozilla Firefox\firefox.exe",
        r"C:\Program Files (x86)\Mozilla Firefox\firefox.exe",
    ):
        if candidate and Path(candidate).exists():
            return candidate
    raise RuntimeError("firefox.exe not found")


def _open_firefox_window(url: str, title_needle: str, *, wait: float = 8.0) -> dict[str, Any]:
    """Open a dedicated Firefox window (one tab) and return its window handle.

    A dedicated window avoids the Firefox UIA tree's hidden-tab pollution: the tree then
    contains only the lens page.
    """
    subprocess.Popen([_firefox_exe(), "-new-window", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    deadline = time.time() + wait
    last: Optional[dict[str, Any]] = None
    while time.time() < deadline:
        time.sleep(1.0)
        data = cua_publish.cua_call("list_windows", {}, timeout=30)
        windows = data.get("windows") or data.get("_legacy_windows") or []
        matches = [w for w in windows if title_needle.lower() in str(w.get("title", "")).lower()]
        if matches:
            last = max(matches, key=lambda w: int(w.get("width", 0)) * int(w.get("height", 0)))
            cua_publish.cua_call("bring_to_front", {"pid": int(last["pid"]), "window_id": int(last["window_id"])}, timeout=30)
            return {"pid": int(last["pid"]), "window_id": int(last["window_id"]), "title": str(last.get("title", ""))}
    raise RuntimeError(f"new Firefox window did not appear for {url} (title needle {title_needle!r})")


def _close_window(window: dict[str, Any]) -> None:
    try:
        cua_publish.cua_call("hotkey", {"pid": window["pid"], "window_id": window["window_id"], "keys": ["alt", "f4"], "delivery_mode": "foreground"}, timeout=30)
    except Exception:
        pass


def _extract_links(tree: str, *, needle: Optional[str] = None, limit: int = 30) -> list[dict[str, str]]:
    """Parse Hyperlink rows from a UIA markdown tree."""
    out: list[dict[str, str]] = []
    pat = re.compile(r'Hyperlink\s+"(?P<label>(?:[^"\\]|\\.)*)"(?:\s+\[value="(?P<value>[^"]*)"[^\]]*\])?')
    for m in pat.finditer(tree):
        label = m.group("label") or ""
        value = m.group("value") or ""
        if needle and needle not in (label + " " + value):
            continue
        out.append({"label": label, "url": value})
        if len(out) >= limit:
            break
    return out


def _extract_listitems(tree: str, *, min_len: int = 80, limit: int = 8) -> list[str]:
    out: list[str] = []
    pat = re.compile(r'ListItem\s+"(?P<label>(?:[^"\\]|\\.)*)"')
    for m in pat.finditer(tree):
        label = m.group("label") or ""
        if len(label) >= min_len:
            out.append(label)
        if len(out) >= limit:
            break
    return out


# --------------------------------------------------------------------------- DeepSeek

def build_deepseek_prompt(topic: str) -> str:
    today = dt.date.today().isoformat()
    return f"""You are the DeepSeek native-search lens for EC Commentary. Today is {today}. Use web_search and web_fetch, and keep the search bounded (at most 4 web_search calls). Research this topic for a serious, fact-checked public essay:

TOPIC: {topic}

Return Markdown under 450 words with exactly these sections:
## DeepSeek native search — verified facts
3-5 bullets. Each bullet: fact + direct URL. Mark anything you could not verify.
## Primary / official documents
Any transcript, filing, court document, agency release, or official statement; direct URL.
## Mainstream framing
What the mainstream English-language coverage assumes; 2-3 sentences.
## Conflicts, gaps, and what is unknown
2-3 bullets. Separate a real conflict from a gap in your search. If two sources disagree about a checkable public fact (a person's current role, a date, a number), check the most recent primary record before listing it as a conflict. Do not speculate about what other lenses might say — answer only from your own searches.
## Three receipt lines
Short, factual, attention-worthy lines that do not overclaim.
## Search receipt
How many web_search/web_fetch calls you used; any blocked sources. Note the date of any fact that may have changed.
"""


def collect_deepseek(topic: str, outdir: Path, *, timeout: int = 240) -> dict[str, Any]:
    outdir = Path(outdir).resolve()
    prompt = build_deepseek_prompt(topic)
    result = _run_dsh(prompt, timeout=timeout)
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "lens-deepseek.json").write_text(json.dumps({"lens": "deepseek", "topic": topic, "at": _now(), **result}, ensure_ascii=False, indent=2), encoding="utf-8")
    text = result.get("text") or f"_DeepSeek lens failed: {result.get('error', 'no output')}_"
    md = f"# Lens: DeepSeek native search\n\n**Topic:** {topic}  \n**Run:** {_now()}  \n**Elapsed:** {result.get('elapsed')}s  \n**Status:** {'ok' if result.get('ok') else 'failed'}\n\n{text}\n"
    (outdir / "lens-deepseek.md").write_text(md, encoding="utf-8")
    return {"lens": "deepseek", "ok": bool(result.get("ok")), "path": str(outdir / "lens-deepseek.md"), "elapsed": result.get("elapsed"), "error": result.get("error")}


# --------------------------------------------------------------------------- Google / Gemini

def collect_google(topic: str, outdir: Path, *, query: Optional[str] = None, timeout: int = 180) -> dict[str, Any]:
    outdir = Path(outdir).resolve()
    q = query or topic
    outdir.mkdir(parents=True, exist_ok=True)
    url = "https://www.google.com/search?q=" + urllib.parse.quote_plus(q)
    ff = _open_firefox_window(url, "Google Search")
    time.sleep(4.0)
    shot = outdir / "google.png"
    shot_payload = {"pid": ff["pid"], "window_id": ff["window_id"], "include_accessibility_tree": False, "screenshot_out_file": str(shot), "max_image_dimension": 1800}
    cua_publish.cua_call("get_window_state", shot_payload, timeout=90)
    tree = _get_tree(ff, max_elements=2500)
    raw_links = _extract_links(tree, limit=120)
    links = [x for x in raw_links if x.get("url", "").startswith("http") and "google.com" not in x.get("url", "")][:20]
    vision_prompt = f"""Read the image at {shot} with read_image. Transcribe ONLY the visible text of the Google AI Overview section (the AI-generated summary), verbatim. If there is no AI Overview, return NO_AI_OVERVIEW. Do not add commentary."""
    vision = _run_dsh(vision_prompt, timeout=timeout)
    ai_text = (vision.get("text") or "").strip()
    md = [f"# Lens: Google AI Overview (Gemini)", "", f"**Query:** {q}  ", f"**Run:** {_now()}  ", ""]
    md += ["## AI Overview (transcribed from the outside Firefox lane)", "", ai_text or "_No AI Overview captured._", ""]
    if links:
        md += ["## Visible result links", ""]
        md += [f"- [{x['label']}]({x['url']})" for x in links if x.get("url")]
        md.append("")
    md += ["## Method note", "", "Google search was run in Firefox (outside the GFW); the AI Overview was read from the captured screenshot by a DSH vision call. The AI Overview is a synthesis, not a primary source; verify its claims against the linked sources."]
    (outdir / "lens-google-gemini.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (outdir / "lens-google-gemini.json").write_text(json.dumps({"lens": "google", "query": q, "at": _now(), "ai_overview": ai_text, "links": links, "vision": {k: vision.get(k) for k in ("ok", "elapsed", "error")}}, ensure_ascii=False, indent=2), encoding="utf-8")
    _close_window(ff)
    return {"lens": "google", "ok": bool(ai_text and "NO_AI_OVERVIEW" not in ai_text), "path": str(outdir / "lens-google-gemini.md"), "ai_chars": len(ai_text), "links": len(links), "vision": vision.get("ok")}


# --------------------------------------------------------------------------- QQ / WeChat (Edge)

def collect_qq(topic: str, outdir: Path, *, qq_query: Optional[str] = None, timeout: int = 180) -> dict[str, Any]:
    outdir = Path(outdir).resolve()
    q = qq_query or topic
    outdir.mkdir(parents=True, exist_ok=True)
    edge = _find_window("Edge")
    _navigate(edge, "https://so.qq.com/", browser="edge")
    time.sleep(4.0)
    _run_steps(edge, [
        {"set_value": {"role": "edit", "name": "输入关键词或问题", "value": q}},
        {"click": {"role": "edit", "name": "输入关键词或问题"}},
        {"press_key": {"key": "return", "delivery_mode": "foreground"}},
    ])
    time.sleep(6.0)
    general_tree = _get_tree(edge, max_elements=3000)
    ai_items = _extract_listitems(general_tree, min_len=80, limit=6)
    general_links = _extract_links(general_tree, limit=30)
    # WeChat public-account tab
    wechat_tree = ""
    wechat_links: list[dict[str, str]] = []
    try:
        _run_steps(edge, [{"click": {"role": "hyperlink", "name": "公众号"}}])
        time.sleep(5.0)
        wechat_tree = _get_tree(edge, max_elements=3000)
        wechat_links = _extract_links(wechat_tree, needle="mp.weixin.qq.com", limit=40)
    except Exception as exc:
        wechat_tree = f"_WeChat tab capture failed: {exc}_"
    # Group WeChat title/snippet links by URL
    grouped: dict[str, list[str]] = {}
    for item in wechat_links:
        grouped.setdefault(item.get("url", ""), []).append(item.get("label", ""))
    wechat_items = []
    for url, labels in grouped.items():
        labels = [l for l in labels if l.strip()]
        wechat_items.append({"url": url, "title": labels[0] if labels else "", "snippet": labels[1] if len(labels) > 1 else ""})
    wechat_items = wechat_items[:8]
    md = [f"# Lens: QQ / 元宝 search + WeChat public accounts (Edge, inside GFW)", "", f"**Query:** {q}  ", f"**Run:** {_now()}  ", ""]
    md += ["## QQ AI summary", ""]
    if ai_items:
        for item in ai_items[:3]:
            md += [item.strip(), ""]
    else:
        md += ["_No AI summary captured; see raw tree._", ""]
    md += ["## WeChat public-account results (公众号)", ""]
    if wechat_items:
        for item in wechat_items:
            md += [f"- [{item['title'] or 'Untitled'}]({item['url']})", f"  - {item['snippet'][:260]}"]
        md.append("")
    else:
        md += ["_No WeChat public-account results captured._", ""]
    md += ["## Visible general result links", ""]
    for item in general_links[:12]:
        if item.get("url") and item["url"].startswith("http"):
            md.append(f"- [{item['label'][:120]}]({item['url']})")
    md += ["", "## Method note", "", "QQ search (so.qq.com, 元宝) was run in Edge on the inside-GFW lane. The AI summary is Tencent's synthesis; WeChat public-account titles/snippets are the publisher frame, not a poll of readers. Treat both as a lens on Chinese-language framing, not as verified fact."]
    (outdir / "lens-qq-wechat.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (outdir / "lens-qq-wechat.json").write_text(json.dumps({"lens": "qq", "query": q, "at": _now(), "ai_items": ai_items, "wechat": wechat_items, "general_links": general_links[:30]}, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"lens": "qq", "ok": bool(ai_items or wechat_items), "path": str(outdir / "lens-qq-wechat.md"), "ai_items": len(ai_items), "wechat": len(wechat_items)}


# --------------------------------------------------------------------------- Grok / X (Firefox)

def collect_grok(topic: str, outdir: Path, *, query: Optional[str] = None, timeout: int = 240) -> dict[str, Any]:
    outdir = Path(outdir).resolve()
    q = query or f"What are people on X saying about {topic}? Summarize the main claims, conflicts, notable posts, and what is unverified. Keep it under 300 words."
    outdir.mkdir(parents=True, exist_ok=True)
    ff = _find_window("Mozilla Firefox")
    _new_tab(ff)
    _navigate(ff, "https://x.com/i/grok", browser="firefox")
    time.sleep(5.0)
    ask_tree = _get_tree(ff, max_elements=3000, query="Ask anything")
    ask_count = ask_tree.count('Edit "Ask anything"')
    nth = max(0, ask_count - 1)
    _run_steps(ff, [
        {"set_value": {"role": "edit", "name": "Ask anything", "nth": nth, "value": q}},
        {"press_key": {"key": "return", "delivery_mode": "foreground"}},
    ])
    # Poll for the answer.
    tree = ""
    answer_items: list[str] = []
    deadline = time.time() + timeout / 1000 if timeout < 1000 else time.time() + timeout
    while time.time() < deadline:
        time.sleep(4.0)
        tree = _get_tree(ff, max_elements=3000)
        keywords = [part.lower() for part in re.findall(r"[A-Za-z]{4,}", topic) if part.lower() not in {"china", "chip", "scandal", "what", "people", "saying"}]
        answer_items = [
            x for x in _extract_listitems(tree, min_len=120, limit=20)
            if not re.search(r"[\u4e00-\u9fff]", x)
            and x.strip() != q.strip()
            and not x.strip().lower().startswith("what are people on x saying")
            and any(k in x.lower() for k in keywords)
        ]
        if answer_items and "Searching X" not in tree:
            break
    # If list items are absent, fall back to long text rows.
    if not answer_items:
        pat = re.compile(r'Text\s+"(?P<label>(?:[^"\\]|\\.){120,})"')
        answer_items = [m.group("label") for m in pat.finditer(tree) if not re.search(r"[\u4e00-\u9fff]", m.group("label"))][-12:]
    md = [f"# Lens: Grok / X search (outside Firefox lane)", "", f"**Query:** {q}  ", f"**Run:** {_now()}  ", ""]
    md += ["## Grok's X synthesis", ""]
    if answer_items:
        for item in answer_items[:8]:
            md += [item.strip(), ""]
    else:
        md += ["_No Grok answer captured; see raw tree._", ""]
    md += ["## Method note", "", "Grok's X-search synthesis is a lens on what is circulating on X, not a representative poll. It may include high-engagement posts and claims; verify claims against primary sources. The raw tree is saved for audit."]
    (outdir / "lens-grok-x.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (outdir / "lens-grok-x.json").write_text(json.dumps({"lens": "grok", "query": q, "at": _now(), "items": answer_items, "tree_tail": tree[-3000:]}, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"lens": "grok", "ok": bool(answer_items), "path": str(outdir / "lens-grok-x.md"), "items": len(answer_items)}


def collect_all(topic: str, slug: str, outdir: Optional[Path] = None, *, qq_query: Optional[str] = None, google_query: Optional[str] = None, grok_query: Optional[str] = None, deepseek: bool = True) -> dict[str, Any]:
    base = outdir or (ROOT / "ec" / "var" / "lenses" / f"{dt.date.today().isoformat()}-{_slug(slug)}")
    base.mkdir(parents=True, exist_ok=True)
    results = []
    if deepseek:
        print("[lens] deepseek ...", file=sys.stderr)
        results.append(collect_deepseek(topic, base))
    print("[lens] google ...", file=sys.stderr)
    results.append(collect_google(topic, base, query=google_query))
    print("[lens] qq ...", file=sys.stderr)
    results.append(collect_qq(topic, base, qq_query=qq_query))
    print("[lens] grok ...", file=sys.stderr)
    results.append(collect_grok(topic, base, query=grok_query))
    (base / "lens-results.json").write_text(json.dumps({
        "topic": topic, "slug": slug, "at": _now(),
        "note": "Lead-finding scan, not a controlled comparison: each lane had a different prompt and product at a different time.",
        "results": results,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"topic": topic, "slug": slug, "outdir": str(base), "results": results}


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="EC multi-lens research collector (alpha)")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("collect", "deepseek", "google", "qq", "grok"):
        p = sub.add_parser(name)
        p.add_argument("--topic", required=True)
        p.add_argument("--slug", default="")
        p.add_argument("--qq-query", help="Chinese query for QQ/WeChat")
        p.add_argument("--google-query")
        p.add_argument("--grok-query")
        p.add_argument("--outdir")
        p.add_argument("--timeout", type=int, default=240)
        p.set_defaults(cmd=name)
    args = parser.parse_args(argv)
    outdir = Path(args.outdir) if args.outdir else None
    slug = args.slug or _slug(args.topic)
    if args.cmd == "collect":
        result = collect_all(args.topic, slug, outdir, qq_query=args.qq_query, google_query=args.google_query, grok_query=args.grok_query)
    else:
        base = outdir or (ROOT / "ec" / "var" / "lenses" / f"{dt.date.today().isoformat()}-{slug}")
        if args.cmd == "deepseek":
            result = collect_deepseek(args.topic, base, timeout=args.timeout)
        elif args.cmd == "google":
            result = collect_google(args.topic, base, query=args.google_query, timeout=args.timeout)
        elif args.cmd == "qq":
            result = collect_qq(args.topic, base, qq_query=args.qq_query, timeout=args.timeout)
        else:
            result = collect_grok(args.topic, base, query=args.grok_query, timeout=args.timeout)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if (result.get("ok") if "ok" in result else all(r.get("ok") for r in result.get("results", []))) else 1


if __name__ == "__main__":
    raise SystemExit(main())
