"""Story-scope artifacts: the bridge from case dossiers to the philosophy corpus.

A story scope is a small, machine-readable companion to a case dossier. It states what
scale the case tests, which kernels it exercises, the new axis it opens, which philosophy
texts it cites, and what kernel additions/updates it proposes. The philosophy repository
can render these scopes into one index so that cases compound instead of being read as
isolated reports.

This module is deliberately dependency-free and does not call an LLM. It validates and
renders; it does not decide whether a case is true or a proposal is good.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable, Optional

STORY_SCOPE_VERSION = 1
ALLOWED_SCOPES = {"macro", "meso", "micro", "cross-scale"}
ALLOWED_KERNELS = {"holon", "promise", "contradiction", "deyi", "suite"}
ALLOWED_PROPOSAL_KINDS = {"add", "update", "test", "retire"}
ALLOWED_PROPOSAL_TARGETS = {
    "core",
    "holon",
    "promise",
    "contradiction",
    "deyi",
    "suite",
    "philosophy",
    "distribution",
}


class StoryScopeError(ValueError):
    """Raised when a story-scope file cannot be loaded or fails validation."""


def story_scope_paths(cases_dir: Path | str) -> list[Path]:
    """Return all story-scope files under *cases_dir*, sorted by case id."""
    root = Path(cases_dir)
    if not root.exists():
        return []
    return sorted(root.glob("*/story-scope.json"))


def _as_list(value: Any) -> list[Any]:
    return value if isinstance(value, list) else []


def validate_story_scope(data: Any, *, path: Optional[Path] = None) -> list[str]:
    """Return a list of human-readable validation issues (empty = valid)."""
    issues: list[str] = []
    where = f" ({path})" if path else ""
    if not isinstance(data, dict):
        return [f"story scope must be a JSON object{where}"]

    required_strings = ["case_id", "title", "scope", "thesis", "new_axis", "status"]
    for key in required_strings:
        value = data.get(key)
        if not isinstance(value, str) or not value.strip():
            issues.append(f"{key}: required non-empty string{where}")

    if data.get("version") not in (None, STORY_SCOPE_VERSION):
        issues.append(f"version: expected {STORY_SCOPE_VERSION}{where}")

    scope = data.get("scope")
    if isinstance(scope, str) and scope not in ALLOWED_SCOPES:
        issues.append(f"scope: must be one of {sorted(ALLOWED_SCOPES)}{where}")

    status = data.get("status")
    if isinstance(status, str) and status not in {"alpha", "beta", "stable", "draft"}:
        issues.append("status: must be one of alpha|beta|stable|draft")

    domains = data.get("domains")
    if not isinstance(domains, list) or not domains or not all(isinstance(x, str) and x.strip() for x in domains):
        issues.append(f"domains: required non-empty list of strings{where}")

    kernels = data.get("kernels")
    if not isinstance(kernels, list) or not kernels:
        issues.append(f"kernels: required non-empty list{where}")
    else:
        bad = [k for k in kernels if k not in ALLOWED_KERNELS]
        if bad:
            issues.append(f"kernels: unknown kernel(s) {bad}{where}")

    refs = data.get("philosophy_refs")
    if not isinstance(refs, list) or not refs:
        issues.append(f"philosophy_refs: required non-empty list{where}")
    else:
        for i, ref in enumerate(refs):
            if not isinstance(ref, dict):
                issues.append(f"philosophy_refs[{i}]: must be an object{where}")
                continue
            if not isinstance(ref.get("path"), str) or not ref["path"].strip():
                issues.append(f"philosophy_refs[{i}].path: required string{where}")
            if not isinstance(ref.get("why"), str) or not ref["why"].strip():
                issues.append(f"philosophy_refs[{i}].why: required string{where}")

    proposals = data.get("kernel_proposals")
    if not isinstance(proposals, list) or not proposals:
        issues.append(f"kernel_proposals: required non-empty list{where}")
    else:
        for i, prop in enumerate(proposals):
            if not isinstance(prop, dict):
                issues.append(f"kernel_proposals[{i}]: must be an object{where}")
                continue
            if prop.get("kind") not in ALLOWED_PROPOSAL_KINDS:
                issues.append(
                    f"kernel_proposals[{i}].kind: must be one of {sorted(ALLOWED_PROPOSAL_KINDS)}{where}"
                )
            if prop.get("target") not in ALLOWED_PROPOSAL_TARGETS:
                issues.append(
                    f"kernel_proposals[{i}].target: must be one of "
                    f"{sorted(ALLOWED_PROPOSAL_TARGETS)}{where}"
                )
            if not isinstance(prop.get("proposal"), str) or not prop["proposal"].strip():
                issues.append(f"kernel_proposals[{i}].proposal: required string{where}")

    falsifiers = data.get("falsifiers")
    if not isinstance(falsifiers, list) or not falsifiers:
        issues.append(f"falsifiers: required non-empty list{where}")

    links = data.get("links")
    if links is not None:
        if not isinstance(links, dict):
            issues.append(f"links: must be an object{where}")
        else:
            for key in ("report", "case"):
                value = links.get(key)
                if value is not None and (not isinstance(value, str) or not value.strip()):
                    issues.append(f"links.{key}: must be a non-empty string{where}")

    return issues


def load_story_scope(path: Path | str) -> dict[str, Any]:
    p = Path(path)
    try:
        data = json.loads(p.read_text(encoding="utf-8-sig"))
    except OSError as exc:
        raise StoryScopeError(f"could not read story scope {p}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise StoryScopeError(f"invalid JSON in story scope {p}: {exc}") from exc
    issues = validate_story_scope(data, path=p)
    if issues:
        raise StoryScopeError("; ".join(issues))
    data.setdefault("version", STORY_SCOPE_VERSION)
    return data


def aggregate_story_scopes(
    cases_dir: Path | str,
    *,
    philosophy_repo: Optional[Path | str] = None,
) -> tuple[list[dict[str, Any]], list[str]]:
    """Load all story scopes and return (scopes, issues).

    ``philosophy_repo`` is optional. When supplied, each referenced philosophy path is
    checked for existence and a warning is appended for missing paths.
    """
    scopes: list[dict[str, Any]] = []
    issues: list[str] = []
    root = Path(cases_dir)
    for path in story_scope_paths(root):
        try:
            scope = load_story_scope(path)
        except StoryScopeError as exc:
            issues.append(str(exc))
            continue
        scopes.append(scope)
    scopes.sort(key=lambda s: (str(s.get("scope", "")), str(s.get("case_id", ""))))

    if philosophy_repo:
        repo = Path(philosophy_repo)
        for scope in scopes:
            for ref in _as_list(scope.get("philosophy_refs")):
                ref_path = repo / str(ref.get("path", ""))
                if not ref_path.exists():
                    issues.append(
                        f"{scope.get('case_id')}: philosophy_ref not found in {repo}: {ref.get('path')}"
                    )
    return scopes, issues


def _md_escape(text: Any) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ").strip()


def _kernel_link(base: str, rel: str) -> str:
    return f"{base.rstrip('/')}/{rel.lstrip('/')}"


def render_story_scopes_markdown(
    scopes: Iterable[dict[str, Any]],
    *,
    kernel_repo_url: str = "https://github.com/ghengisyan/do-kernel",
    generated_note: Optional[str] = None,
) -> str:
    """Render the philosophy-repo-facing story-scope index."""
    scopes = list(scopes)
    lines: list[str] = []
    lines.append("# Story scopes")
    lines.append("")
    lines.append(
        "This index is generated from the `story-scope.json` files in the companion "
        "[DO Kernel](https://github.com/ghengisyan/do-kernel) case dossiers. It maps each "
        "case to the philosophy it uses and to the kernel questions the case proposes to "
        "add, update, test, or retire. It is an **alpha** research artifact: the cases are "
        "arguments, not verdicts, and the proposals are prompts for further work, not "
        "settled doctrine."
    )
    if generated_note:
        lines.append("")
        lines.append(f"_{generated_note}_")
    lines.append("")
    if not scopes:
        lines.append("No story scopes found.")
        lines.append("")
        return "\n".join(lines)

    lines.append("## At a glance")
    lines.append("")
    lines.append("| Case | Scale | Kernels | New axis |")
    lines.append("|---|---|---|---|")
    for scope in scopes:
        case_id = _md_escape(scope.get("case_id", ""))
        title = _md_escape(scope.get("title", ""))
        scope_kind = _md_escape(scope.get("scope", ""))
        kernels = ", ".join(_md_escape(k) for k in _as_list(scope.get("kernels")))
        axis = _md_escape(scope.get("new_axis", ""))
        lines.append(f"| [{title}](#{_anchor(case_id)}) | {scope_kind} | {kernels} | {axis} |")
    lines.append("")

    for scope in scopes:
        case_id = str(scope.get("case_id", ""))
        title = str(scope.get("title", case_id))
        lines.append(f"## {title}")
        lines.append("")
        lines.append(f"**Case id:** `{case_id}`  ")
        lines.append(f"**Scale:** {scope.get('scope', '')}  ")
        lines.append(f"**Domains:** {', '.join(str(x) for x in _as_list(scope.get('domains')))}  ")
        lines.append(f"**Status:** {scope.get('status', 'alpha')}")
        lines.append("")
        lines.append(str(scope.get("thesis", "")).strip())
        lines.append("")
        if scope.get("new_axis"):
            lines.append(f"**New axis:** {str(scope['new_axis']).strip()}")
            lines.append("")

        refs = _as_list(scope.get("philosophy_refs"))
        if refs:
            lines.append("**Philosophy references:**")
            lines.append("")
            for ref in refs:
                ref_path = str(ref.get("path", ""))
                # Links are relative to the philosophy repository root; encode spaces for Markdown.
                encoded = ref_path.replace(" ", "%20")
                lines.append(f"- [{ref_path}]({encoded}) — {str(ref.get('why', '')).strip()}")
            lines.append("")

        proposals = _as_list(scope.get("kernel_proposals"))
        if proposals:
            lines.append("**Kernel proposals:**")
            lines.append("")
            for prop in proposals:
                kind = str(prop.get("kind", "")).strip()
                target = str(prop.get("target", "")).strip()
                proposal = str(prop.get("proposal", "")).strip()
                evidence = str(prop.get("evidence", "")).strip()
                suffix = f" _Evidence: {evidence}_" if evidence else ""
                lines.append(f"- **{kind} / {target}:** {proposal}{suffix}")
            lines.append("")

        falsifiers = _as_list(scope.get("falsifiers"))
        if falsifiers:
            lines.append("**Falsifiers / what would change the reading:**")
            lines.append("")
            for item in falsifiers:
                lines.append(f"- {str(item).strip()}")
            lines.append("")

        links = scope.get("links") if isinstance(scope.get("links"), dict) else {}
        report = links.get("report")
        case_path = links.get("case")
        if report or case_path:
            lines.append("**Companion artifacts:**")
            lines.append("")
            if report:
                lines.append(f"- [Public report]({_kernel_link(kernel_repo_url, 'blob/main/' + report)})")
            if case_path:
                lines.append(f"- [Case dossier]({_kernel_link(kernel_repo_url, 'tree/main/' + case_path)})")
            lines.append("")

    lines.append("---")
    lines.append("")
    lines.append(
        "*Generated by `python -m do_kernel story-scope` from DO Kernel case dossiers. "
        "See [DO Kernel](https://github.com/ghengisyan/do-kernel) for the audit protocol; "
        "the kernel checks structure, not truth.*"
    )
    lines.append("")
    return "\n".join(lines)


def _anchor(text: str) -> str:
    """GitHub-flavoured heading anchor for a case id/title."""
    out = []
    for ch in text.lower():
        if ch.isalnum() or ch in {" ", "-"}:
            out.append("-" if ch == " " else ch)
    return "".join(out).strip("-")


def write_story_scope_bundle(
    cases_dir: Path | str,
    *,
    out_json: Optional[Path | str] = None,
    out_markdown: Optional[Path | str] = None,
    philosophy_repo: Optional[Path | str] = None,
    kernel_repo_url: str = "https://github.com/ghengisyan/do-kernel",
) -> dict[str, Any]:
    """Aggregate, validate, optionally write JSON/Markdown, and return a summary."""
    scopes, issues = aggregate_story_scopes(cases_dir, philosophy_repo=philosophy_repo)
    if out_json:
        p = Path(out_json)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({"version": 1, "scopes": scopes}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if out_markdown:
        p = Path(out_markdown)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(
            render_story_scopes_markdown(scopes, kernel_repo_url=kernel_repo_url),
            encoding="utf-8",
        )
    return {"count": len(scopes), "issues": issues, "cases": [s.get("case_id") for s in scopes]}
