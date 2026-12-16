#!/usr/bin/env python
"""GitHub update mechanism for the alpha EC stack.

Commits and (with --push) pushes the DO Kernel repository and the companion philosophy
repository. Default is a read-only dry run. Refuses obvious secrets and requires the alpha
status markers to be present.

Usage:
  python ec/scripts/github_sync.py                 # dry run, both repos
  python ec/scripts/github_sync.py --push          # commit + push both
  python ec/scripts/github_sync.py --repo philosophy --push
  python ec/scripts/github_sync.py --push --message "..."
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Optional

ROOT = Path(__file__).resolve().parents[2]
PHILOSOPHY = (ROOT.parent / "Laozi Inspired Philosophy").resolve()
SECRET_PATTERNS = (".env", "credential", "cookie", "secret", "token", "apikey", "api_key", "ec/var/", "automation-proof/", "id_rsa", "id_ed25519")
ALPHA_MARKERS = ("Status: ALPHA", "status: alpha", "Status: alpha")


def _git(repo: Path, args: list[str], *, check: bool = False) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or proc.stdout.strip() or f"git {' '.join(args)} failed")
    return proc


def _status(repo: Path) -> list[str]:
    out = _git(repo, ["status", "--porcelain"]).stdout
    return [line for line in out.splitlines() if line.strip()]


def _changed_paths(repo: Path, status_lines: list[str]) -> list[str]:
    paths = []
    for line in status_lines:
        # porcelain: " M path", "?? path", "R  old -> new"
        path = line[3:].strip()
        if " -> " in path:
            path = path.split(" -> ", 1)[1].strip()
        paths.append(path)
    return paths


def _scan_secrets(repo: Path, paths: list[str]) -> list[str]:
    bad = []
    for p in paths:
        norm = p.replace("\\", "/").lower()
        if any(pattern in norm for pattern in SECRET_PATTERNS):
            bad.append(p)
        if norm.endswith((".sqlite3", ".sqlite3-wal", ".sqlite3-shm")):
            bad.append(p)
    return sorted(set(bad))


def _check_alpha(repo: Path, name: str) -> list[str]:
    issues = []
    status = repo / "STATUS.md"
    if name == "kernel":
        if not status.exists():
            issues.append("STATUS.md missing")
        readme = repo / "README.md"
        text = readme.read_text(encoding="utf-8", errors="replace") if readme.exists() else ""
        if not any(marker in text for marker in ALPHA_MARKERS):
            issues.append("README.md does not carry the ALPHA status banner")
        elif "alpha" not in text.lower() and "ALPHA" not in text:
            issues.append("README.md alpha marker is ambiguous")
    return issues


def sync_repo(repo: Path, name: str, *, message: Optional[str], push: bool, dry_run: bool) -> dict[str, Any]:
    result: dict[str, Any] = {"repo": name, "path": str(repo), "push": push, "dry_run": dry_run}
    if not repo.exists():
        return {**result, "ok": False, "error": "repository directory not found"}
    if not (repo / ".git").exists():
        return {**result, "ok": False, "error": "not a git repository"}
    alpha_issues = _check_alpha(repo, name)
    if alpha_issues:
        return {**result, "ok": False, "error": "alpha status check failed", "issues": alpha_issues}
    status_lines = _status(repo)
    paths = _changed_paths(repo, status_lines)
    secrets = _scan_secrets(repo, paths)
    if secrets:
        return {**result, "ok": False, "error": "refusing to commit possible secrets/state", "paths": secrets}
    if not status_lines:
        return {**result, "ok": True, "changed": [], "committed": False, "pushed": False, "note": "nothing to commit"}
    if dry_run:
        return {**result, "ok": True, "changed": paths, "committed": False, "pushed": False, "dry_run": True}
    default_message = (
        "EC alpha: add Japan and Liang dossiers, story scopes, and distribution pipeline"
        if name == "kernel"
        else "Add Story Scopes index for DO Kernel cases"
    )
    _git(repo, ["add", "-A"], check=True)
    _git(repo, ["commit", "-m", message or default_message], check=True)
    commit = _git(repo, ["rev-parse", "--short", "HEAD"]).stdout.strip()
    pushed = False
    if push:
        proc = _git(repo, ["push", "origin", "HEAD"])
        if proc.returncode != 0:
            return {**result, "ok": False, "changed": paths, "commit": commit, "pushed": False, "error": proc.stderr.strip() or proc.stdout.strip()}
        pushed = True
    return {**result, "ok": True, "changed": paths, "committed": True, "commit": commit, "pushed": pushed}


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Alpha GitHub sync for DO Kernel and the philosophy corpus")
    parser.add_argument("--repo", choices=["kernel", "philosophy", "all"], default="all")
    parser.add_argument("--message", help="commit message")
    parser.add_argument("--push", action="store_true", help="commit and push (default: dry run)")
    parser.add_argument("--dry-run", action="store_true", help="explicit dry run")
    args = parser.parse_args(argv)
    dry_run = args.dry_run or not args.push
    targets = []
    if args.repo in ("all", "kernel"):
        targets.append((ROOT, "kernel"))
    if args.repo in ("all", "philosophy"):
        targets.append((PHILOSOPHY, "philosophy"))
    results = [sync_repo(repo, name, message=args.message, push=args.push, dry_run=dry_run) for repo, name in targets]
    ok = all(r.get("ok", False) for r in results)
    print(json.dumps({"ok": ok, "dry_run": dry_run, "results": results}, ensure_ascii=False, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
