#!/usr/bin/env python
"""EC attention editor (alpha).

Reads a multi-lens research folder (DeepSeek native search, Google AI Overview, QQ/WeChat,
Grok/X) and produces a factual, shareable "four internets" attention brief: hooks, titles,
native receipts, an X thread, a Threads post, and the labels for what is still Unknown.

The brief is seed material for the human editor / `ec-research` loop. It must not invent
facts. It is allowed to be sharp; it is not allowed to be false or to attack private people.

Usage:
  python ec/scripts/ec_attention.py --lens-dir ec/var/lenses/2026-12-16-nvidia-lutnick `
      --topic "Nvidia China chip scandal and Lutnick" --slug nvidia-lutnick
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
from pathlib import Path
from typing import Any, Optional

ROOT = Path(__file__).resolve().parents[2]

LENS_FILES = [
    ("DeepSeek native search", "lens-deepseek.md"),
    ("Google AI Overview (Gemini)", "lens-google-gemini.md"),
    ("QQ / 元宝 + WeChat public accounts", "lens-qq-wechat.md"),
    ("Grok / X search", "lens-grok-x.md"),
]


def _now() -> str:
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def _dsh_cmd() -> str:
    for candidate in (shutil.which("dsh.cmd"), shutil.which("dsh"), r"C:\Users\gheng\AppData\Roaming\npm\dsh.cmd"):
        if candidate and Path(candidate).exists():
            return candidate
    raise RuntimeError("dsh CLI not found")


def _run_dsh(prompt: str, *, timeout: int = 300) -> dict[str, Any]:
    cmd = [_dsh_cmd(), "--profile", "headless", "--json", "-"]
    started = time.time()
    try:
        proc = subprocess.run(cmd, input=prompt, cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": f"timeout after {timeout}s", "text": "", "elapsed": round(time.time() - started, 1)}
    finals: list[str] = []
    for line in (proc.stdout or "").splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") in ("final", "text") and ev.get("text"):
            finals.append(str(ev["text"]))
    return {"ok": bool(finals), "text": finals[-1] if finals else "", "elapsed": round(time.time() - started, 1), "stderr_tail": (proc.stderr or "")[-600:]}


def _read_lenses(lens_dir: Path, *, max_chars: int = 7000) -> str:
    chunks = []
    for title, name in LENS_FILES:
        path = lens_dir / name
        if path.exists():
            text = path.read_text(encoding="utf-8", errors="replace")
            if len(text) > max_chars:
                text = text[:max_chars] + "\n\n[... truncated ...]\n"
            chunks.append(f"## LENS: {title}\n\n{text}")
        else:
            chunks.append(f"## LENS: {title}\n\n_Missing: {path.name}_")
    return "\n\n---\n\n".join(chunks)


def build_prompt(topic: str, lenses_text: str) -> str:
    return f"""You are the attention editor for EC Commentary. You are not writing a press release or an academic paper. You are writing the sharpest true thing that can be said about this story today, in a voice that reads like a cold ledger with a pulse.

TOPIC: {topic}

FOUR-LENS RESEARCH (each lens is what one internet says; they are not equally reliable):
{lenses_text}

THE FORMAT: "FOUR INTERNETS" — the recurring EC format reads one event through four lenses and shows where they agree, where they differ, and what each one cannot see. The hook is a verified tension, not a consensus — and never a manufactured clash.

Write a Markdown attention brief with exactly these sections:

## 1. The Four Internets table
A table with columns: Lens | The story it tells | What it assumes | What it cannot see. Four rows. Use plain language.

## 2. The strongest true tension
One paragraph, under 90 words. Name the promise/claim, the execution trace, and the person or institution that bears the residual. Do not resolve the tension with a fence-sitting line.

## 3. Ten hooks / titles
Numbered. Each under 14 words. They must be factually defensible from the lens notes. At least three should be pure "four internets" hooks; at least two should name a specific number or document. No fake quotes. No "In today's world". No "The truth about". No questions answered only by the article. Mark the top three with ★ and say in one clause why.

## 4. Three X receipts
Each under 280 characters, native to X (no "link in bio" phrasing, no hashtags unless genuinely useful, no @-tagging private people). One should be a cold factual receipt; one should be a lens clash; one should be a question that invites replies without being a poll. Include character counts.

## 5. X thread (8 posts)
Eight numbered posts, each under 280 characters. Post 1 must stand alone as a hook. Posts 2-4 deliver the record; posts 5-6 deliver the lens clash; post 7 names the Unknown; post 8 closes with a line that makes people want to follow the next receipt. Do not invent a Substack URL; if an essay is not yet published, say "full audit in the repo" only if that is true.

## 6. Threads post
One post under 480 characters, native to Threads: more conversational than X, one sharp idea, no forced question at the end.

## 7. Substack title + deck
Title under 12 words; deck under 30 words. The title should be the strongest lens-clash frame.

## 8. What must be labeled Unknown
Three bullets, each naming the exact claim and the missing record. This is what keeps the piece from overclaiming.

## 9. The one receipt to anchor it
One number, document, or exact text, with its source. If there is no anchor, say so and say what would be needed.

## 10. What would make this blow up — and what would make it dishonest
Two short columns or two lists:
- Blow up: the three moves that would make this spread (specific, not "be controversial").
- Dishonest: three moves to refuse, even if they would spread.
Do not use the words "viral" or "engagement" in this section.

## 11. The next three receipts
Three follow-up story seeds this lens run opens, each with one line on which lens to use next. This is how the series compounds.

Rules:
- The record wins. Attribute every claim; distinguish verified / alleged / Unknown.
- No fabricated numbers, quotes, dates, or documents. No defamation or harassment of private individuals. Sharp about institutions and public officials is allowed and expected.
- Do not quote the name of any minor or private victim.
- Do not turn a death or violent tragedy into a "content" opportunity; if the story involves one, the tone is restrained.
- "famous" is not a reason to say something false. The format is the differentiator; the record is the moat.
- The four lens files are dated snapshots from four different tools, each given a different query and each summarised by a model. A difference between them is a lead to check, not proof that "four internets" disagree. Say whether a difference is one of date, query, coverage, or frame.
- Resolve checkable facts before calling them Unknown. If two sources disagree about a public fact — a person's current role, a date, a number — check the most recent primary record (company release or filing, official notice, court document, transcript) before writing "Unknown". Two documents written on different dates are not a contradiction if something happened in between. Do not build a hook on a conflict you have not tried to resolve. Use web_search / web_fetch to check any status, figure or date you intend to put in a hook or thread; if you cannot check it, label it "needs verification", not "Unknown".
- Date-stamp facts that may have changed. An item from an older lens is background, not current fact; say so or leave it out. A stale AI summary or a WeChat headline is not a current fact.
- This brief is seed material, not a publishable essay and not a fact-check. List the claims that still need a source check; do not present a lens synthesis as verified.
"""


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="EC attention editor (alpha)")
    parser.add_argument("--lens-dir", required=True)
    parser.add_argument("--topic", required=True)
    parser.add_argument("--slug", default="")
    parser.add_argument("--out", help="output file (default: <lens-dir>/attention-brief.md)")
    parser.add_argument("--timeout", type=int, default=300)
    args = parser.parse_args(argv)
    lens_dir = Path(args.lens_dir).resolve()
    if not lens_dir.exists():
        print(f"lens dir not found: {lens_dir}", file=sys.stderr)
        return 1
    lenses_text = _read_lenses(lens_dir)
    prompt = build_prompt(args.topic, lenses_text)
    (lens_dir / "attention-prompt.md").write_text(prompt, encoding="utf-8")
    result = _run_dsh(prompt, timeout=args.timeout)
    out = Path(args.out).resolve() if args.out else lens_dir / "attention-brief.md"
    if result.get("ok"):
        out.write_text(f"# Attention brief — {args.topic}\n\n**Run:** {_now()}  \n**Source lenses:** `{lens_dir}`  \n\n{result['text']}\n", encoding="utf-8")
    else:
        out.write_text(f"# Attention brief — {args.topic}\n\n**FAILED:** {result.get('error') or 'no output'}\n\nPrompt saved at `{lens_dir / 'attention-prompt.md'}`.\n", encoding="utf-8")
    payload = {"topic": args.topic, "slug": args.slug, "at": _now(), "lens_dir": str(lens_dir), "ok": bool(result.get("ok")), "elapsed": result.get("elapsed"), "out": str(out), "error": result.get("error")}
    (lens_dir / "attention-result.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
