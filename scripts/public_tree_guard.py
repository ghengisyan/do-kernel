#!/usr/bin/env python3
"""Keep internal working material out of the public Git tree.

This repository is the curated public tree. Research notes, timelines, briefs, writer
inputs/runs, gate reports, critic reviews and old drafts live in the sibling private
workspace (``../DO Kernel-private`` by default), outside Git.

Usage:
    python scripts/public_tree_guard.py --staged     # pre-commit hook
    python scripts/public_tree_guard.py --unpushed   # pre-push hook
    python scripts/public_tree_guard.py --tracked    # audit the tracked tree
    python scripts/public_tree_guard.py --all-commits
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]

# Directory names that mean "working material" wherever they appear.
INTERNAL_DIR_NAMES = {
    "reviews",
    "writer-run",
    "writer-input",
    ".private",
    "private",
    "_internal",
}
# File names that are internal working artifacts in this repository.
INTERNAL_FILE_NAMES = {
    "brief.md",
    "brief.generated.md",
    "writer-note.md",
    "notes.md",
    "timeline.md",
    "kernel-feedback.md",
    "kernel_brief.md",
    "kernel_ledger.md",
    "case-design.md",
    "orientation.md",
    "research-notes.md",
    "social-media-kit.md",
    "persona.md",
    "symmetry-notes.md",
    "critic-review.md",
    "scale-note.md",
    "writing_checks.json",
    "writer-input-manifest.json",
    "lead-response.md",
    "kernel-response.md",
    "CHANGELOG.md",
    "REBUILD.md",
    "AUTHORS.md",
    "STATUS.md",
    "MERGE-NOTE.md",
}
# Public Markdown files allowed inside reports/ec-cases/.
PUBLIC_EC_CASE_DOCS = {"essay.md", "thread.md"}


def internal_reason(path: str) -> str | None:
    """Return why *path* is internal, or None if it looks publishable."""
    p = PurePosixPath(path.replace("\\", "/"))
    parts = p.parts
    if not parts:
        return None
    if any(part in INTERNAL_DIR_NAMES for part in parts):
        return "internal working directory"
    if any(part.startswith("draft-") for part in parts):
        return "draft directory"
    if p.suffix.lower() == ".md":
        if parts[0] == "reports" and len(parts) > 2 and parts[1] == "cases":
            return "case working Markdown belongs in the private workspace"
        if parts[0] == "reports" and len(parts) > 2 and parts[1] == "archive":
            return "report archives belong in the private workspace"
        if parts[0] == "reports" and len(parts) > 2 and parts[1] == "ec-cases":
            if p.name not in PUBLIC_EC_CASE_DOCS:
                return "EC case Markdown other than essay.md/thread.md belongs in the private workspace"
        if parts[0] == "docs" and len(parts) > 2 and parts[1] == "ec":
            if p.name in {"AUTHORS.md", "CHANGELOG.md", "REBUILD.md", "STATUS.md"}:
                return "EC process document belongs in the private workspace"
    if p.name in INTERNAL_FILE_NAMES:
        return "internal working file"
    if len(parts) == 1 and p.name.startswith("Kernel Applied to"):
        return "working paper belongs in the private workspace"
    return None


def violations(paths: list[str]) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    seen: set[str] = set()
    for path in paths:
        path = path.strip()
        if not path or path in seen:
            continue
        seen.add(path)
        reason = internal_reason(path)
        if reason:
            out.append((path, reason))
    return out


def _git(args: list[str]) -> str:
    result = subprocess.run(
        ["git", "-c", "core.quotePath=false", *args],
        cwd=ROOT,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
    )
    if result.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed:\n{result.stderr.strip()}")
    return result.stdout


def _paths(mode: str) -> list[str]:
    if mode == "staged":
        raw = _git(["diff", "--cached", "--name-only", "-z", "--diff-filter=ACMR"])
        return [x for x in raw.split("\0") if x]
    if mode == "tracked":
        raw = _git(["ls-files", "-z"])
        return [x for x in raw.split("\0") if x]
    if mode in {"unpushed", "all-commits"}:
        rev_args = ["HEAD", "--not", "--remotes"] if mode == "unpushed" else ["HEAD"]
        raw = _git(
            [
                "log",
                "--name-only",
                "--pretty=format:",
                "--diff-filter=ACMR",
                "--no-renames",
                *rev_args,
            ]
        )
        return [line for line in raw.splitlines() if line.strip()]
    raise AssertionError(mode)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--staged", action="store_true", help="check added/modified staged paths")
    group.add_argument("--unpushed", action="store_true", help="check paths touched by unpushed commits")
    group.add_argument("--tracked", action="store_true", help="check every tracked path")
    group.add_argument("--all-commits", action="store_true", help="check paths touched by all commits")
    args = parser.parse_args(argv)
    mode = next((m for m in ("staged", "unpushed", "tracked", "all-commits") if getattr(args, m.replace("-", "_"))), None)
    if mode is None:
        parser.print_help()
        return 2
    paths = _paths(mode)
    bad = violations(paths)
    if bad:
        print("Public-tree guard: BLOCKED\n", file=sys.stderr)
        for path, reason in bad:
            print(f"  {path} — {reason}", file=sys.stderr)
        print(
            "\nMove internal working files to ../DO Kernel-private (outside Git) and retry.",
            file=sys.stderr,
        )
        return 1
    print(f"Public-tree guard: OK ({mode}; {len(paths)} paths checked)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
