#!/usr/bin/env python
"""Minimal Markdown-to-HTML for the Substack editor (alpha).

The CUA adapter cannot reliably set rich links through UIA; a plain Markdown body shows raw
`[text](url)` in Substack. This converter produces HTML suitable for the system clipboard
so a human/agent can paste formatted paragraphs and inline links into the editor.

Handles: paragraphs, **bold**, *italic*, [label](url), and H1/H2. It intentionally does not
attempt tables, lists, images, or code blocks.
"""

from __future__ import annotations

import argparse
import html
import re


def _inline(text: str) -> str:
    text = html.escape(text, quote=False)
    # links first (labels may contain simple text)
    def link(m: re.Match[str]) -> str:
        label = m.group(1)
        url = m.group(2)
        return f'<a href="{html.escape(url, quote=True)}">{label}</a>'
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", link, text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", text)
    return text


def md_to_html(markdown_text: str, *, drop_title: bool = True, drop_deck: bool = True) -> str:
    lines = markdown_text.replace("\r\n", "\n").split("\n")
    while lines and not lines[0].strip():
        lines.pop(0)
    if drop_title and lines and lines[0].startswith("# "):
        lines.pop(0)
        while lines and not lines[0].strip():
            lines.pop(0)
    if drop_deck and lines and lines[0].strip().startswith("*") and lines[0].strip().endswith("*"):
        lines.pop(0)
        while lines and not lines[0].strip():
            lines.pop(0)
    blocks: list[str] = []
    para: list[str] = []
    for line in lines:
        if not line.strip():
            if para:
                blocks.append("<p>" + "<br>".join(_inline(x.strip()) for x in para) + "</p>")
                para = []
            continue
        if line.startswith("## "):
            if para:
                blocks.append("<p>" + "<br>".join(_inline(x.strip()) for x in para) + "</p>")
                para = []
            blocks.append("<h2>" + _inline(line[3:].strip()) + "</h2>")
        elif line.startswith("# "):
            if para:
                blocks.append("<p>" + "<br>".join(_inline(x.strip()) for x in para) + "</p>")
                para = []
            blocks.append("<h2>" + _inline(line[2:].strip()) + "</h2>")
        else:
            para.append(line)
    if para:
        blocks.append("<p>" + "<br>".join(_inline(x.strip()) for x in para) + "</p>")
    return "\n".join(blocks)


def main() -> int:
    parser = argparse.ArgumentParser(description="Markdown → HTML for Substack (alpha)")
    parser.add_argument("input")
    parser.add_argument("--out", help="write HTML here (default stdout)")
    parser.add_argument("--keep-title", action="store_true")
    parser.add_argument("--keep-deck", action="store_true")
    args = parser.parse_args()
    text = open(args.input, encoding="utf-8").read()
    out = md_to_html(text, drop_title=not args.keep_title, drop_deck=not args.keep_deck)
    if args.out:
        open(args.out, "w", encoding="utf-8").write(out)
    else:
        print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
