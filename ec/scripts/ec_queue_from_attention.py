#!/usr/bin/env python
"""Turn an attention brief into a queue item (alpha).

Parses the X thread, Threads post, title, and Unknowns from `attention-brief.md` and writes
a ready-for-approval queue item. It does not publish.

Usage:
  python ec/scripts/ec_queue_from_attention.py --brief ec/var/lenses/<run>/attention-brief.md `
      --slug nvidia-lutnick --id nvidia-lutnick-2026-12-16 --add
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path
from typing import Any, Optional

ROOT = Path(__file__).resolve().parents[2]


def _now() -> str:
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def _section(text: str, heading: str) -> str:
    m = re.search(rf"^##\s+{re.escape(heading)}[^\n]*\n(.*?)(?=^##\s+|\Z)", text, flags=re.M | re.S)
    return m.group(1).strip() if m else ""


def parse_brief(text: str) -> dict[str, Any]:
    # X thread: numbered posts; continuation lines are indented / non-numbered.
    thread_section = _section(text, "5. X thread")
    posts: list[str] = []
    for line in thread_section.splitlines():
        m = re.match(r"^\s*(\d+)\.\s+(.*)$", line)
        if m:
            posts.append(m.group(2).strip())
        elif posts and line.strip() and not re.match(r"^\s*_\d+\s*characters?_\s*$", line, re.I):
            posts[-1] = (posts[-1] + " " + line.strip()).strip()
    posts = [re.sub(r"\s+", " ", p).strip() for p in posts if p.strip()]
    # Threads post: everything in section 6 that isn't a character count.
    threads_section = _section(text, "6. Threads post")
    threads_lines = [
        l.strip() for l in threads_section.splitlines()
        if l.strip() and not re.match(r"^_\d+\s*characters?_\s*$", l.strip(), re.I)
    ]
    threads_text = " ".join(threads_lines)
    threads_text = re.sub(r"\s+", " ", threads_text).strip()
    title_m = re.search(r"\*\*Title:\*\*\s*(.+)", text)
    deck_m = re.search(r"\*\*Deck:\*\*\s*(.+)", text)
    unknown = _section(text, "8. What must be labeled Unknown")
    unknown_lines = [l.strip("- ").strip() for l in unknown.splitlines() if l.strip()]
    anchor = _section(text, "9. The one receipt to anchor it")
    return {
        "x_thread": posts,
        "threads": threads_text,
        "substack_title": title_m.group(1).strip() if title_m else "",
        "substack_deck": deck_m.group(1).strip() if deck_m else "",
        "unknown": unknown_lines,
        "anchor": anchor,
    }


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Attention brief → queue item (alpha)")
    parser.add_argument("--brief", required=True)
    parser.add_argument("--slug", default="")
    parser.add_argument("--id", dest="item_id", default="")
    parser.add_argument("--title", default="")
    parser.add_argument("--out", help="write queue item JSON here")
    parser.add_argument("--add", action="store_true", help="add the item to ec/queue.json")
    args = parser.parse_args(argv)
    brief_path = Path(args.brief).resolve()
    parsed = parse_brief(brief_path.read_text(encoding="utf-8"))
    slug = args.slug or brief_path.parent.name
    item_id = args.item_id or f"{slug}-{dt.date.today().isoformat()}-four-internets"
    title = args.title or parsed["substack_title"] or f"Four Internets — {slug}"
    # Short native text for Threads / fallback; X uses the thread.
    threads_text = parsed["threads"] or (parsed["x_thread"][0] if parsed["x_thread"] else "")
    item: dict[str, Any] = {
        "id": item_id,
        "kind": "receipt",
        "status": "draft",
        "approval": "human",
        "title": title,
        "platforms": ["x", "threads"],
        "text": threads_text,
        "thread": parsed["x_thread"],
        "link": "",
        "source": str(brief_path),
        "notes": "Draft 'Four Internets' receipt from an attention brief (seed material, not a fact-check). Check names, roles, dates and numbers against primary records and run `ec_pipeline.py queue verify --id <id> --sources <ledger>` before publishing. No Substack link yet; do not invent one.",
        "verification": {
            "required": True,
            "status": "pending",
            "note": "Attention brief only. Resolve checkable facts against primary records and record the source ledger with `queue verify`.",
        },
        "unknown": parsed["unknown"],
        "anchor": parsed["anchor"],
        "substack": {
            "title": parsed["substack_title"] or title,
            "deck": parsed["substack_deck"],
            "mode": "draft",
            "body": "DRAFT OUTLINE — replace with the full essay before publishing.\n\n" + "\n\n".join(parsed["unknown"]),
        },
        "created_at": _now(),
    }
    out = Path(args.out).resolve() if args.out else brief_path.parent / "queue-item.json"
    out.write_text(json.dumps(item, ensure_ascii=False, indent=2), encoding="utf-8")
    result = {"item": str(out), "id": item_id, "x_posts": len(parsed["x_thread"]), "threads_chars": len(threads_text), "x_chars": [len(p) for p in parsed["x_thread"]]}
    if args.add:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import ec_pipeline
        config = ec_pipeline.load_config()
        config["_root"] = str(ROOT)
        queue = ec_pipeline._load_queue(config)
        if any(i.get("id") == item_id for i in queue.get("items", [])):
            print(f"item already exists: {item_id}", file=sys.stderr)
            return 1
        queue.setdefault("items", []).append(item)
        ec_pipeline._save_queue(config, queue)
        result["added"] = True
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
