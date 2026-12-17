#!/usr/bin/env python3
"""Prepare the clean writer bundle for an EC case.

The writer receives exactly four files: the approved brief, the approved source packet,
the writer guide, and the sanity-checks gate. This script copies those four into
``reports/ec-cases/<slug>/writer-input/`` and writes a manifest beside it.

It refuses to prepare the bundle unless the brief is marked ready and the Lean result and
Python verify result exist. It never publishes.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Prepare the clean writer input bundle for one EC case.")
    parser.add_argument("--case", required=True, help="case directory, e.g. reports/ec-cases/chen-jining")
    parser.add_argument("--writer", default="lin-suwen", help="writer id from writers/staff.json")
    args = parser.parse_args(argv)

    case = Path(args.case)
    if not case.is_absolute():
        case = (ROOT / case).resolve()
    staff = json.loads((ROOT / "writers" / "staff.json").read_text(encoding="utf-8"))
    writers = {entry["id"]: entry for entry in staff["writers"]}
    if args.writer not in writers:
        print(f"error: unknown writer {args.writer!r}; roster has {sorted(writers)}", file=sys.stderr)
        return 2
    writer = writers[args.writer]
    if not writer.get("public"):
        print(f"error: writer {args.writer!r} is not a public byline", file=sys.stderr)
        return 2

    for required in ("brief.md", "sources.json", "verify_result.json", "lean_result.json"):
        if not (case / required).exists():
            print(f"error: missing {case / required}", file=sys.stderr)
            return 2
    brief = (case / "brief.md").read_text(encoding="utf-8")
    if "Brief status: READY FOR WRITER" not in brief:
        print("error: brief.md is not marked 'Brief status: READY FOR WRITER'", file=sys.stderr)
        return 2
    if "Lean result" not in brief:
        print("error: brief.md does not cite the Lean result", file=sys.stderr)
        return 2

    lean = json.loads((case / "lean_result.json").read_text(encoding="utf-8"))
    payload = case / "payload.json"
    if not payload.exists():
        print(f"error: missing {payload}", file=sys.stderr)
        return 2
    if lean.get("payloadSha256") != sha256(payload):
        print("error: lean_result.json payloadSha256 does not match payload.json", file=sys.stderr)
        return 2
    if lean.get("leanResult", {}).get("counts", {}).get("hardErrors", 0) != 0:
        print("error: lean_result.json reports hard errors; the brief is not ready", file=sys.stderr)
        return 2
    if not lean.get("leanResultSha256"):
        print("error: lean_result.json has no leanResultSha256", file=sys.stderr)
        return 2

    writer_input = case / "writer-input"
    if writer_input.exists():
        shutil.rmtree(writer_input)
    writer_input.mkdir(parents=True)
    copies = {
        case / "brief.md": writer_input / "brief.md",
        case / "sources.json": writer_input / "sources.json",
        ROOT / "writers" / f"{args.writer}.md": writer_input / f"{args.writer}.md",
        ROOT / "writers" / "sanity-checks.md": writer_input / "sanity-checks.md",
    }
    manifest = {
        "case": str(case.relative_to(ROOT)) if case.is_relative_to(ROOT) else str(case),
        "writer": args.writer,
        "series": writer.get("series", []),
        "order": staff["pipeline"]["order"],
        "files": {},
        "note": "These four files are the writer's only inputs. Do not add payload, notes, earlier drafts, or other cases.",
    }
    for src, dst in copies.items():
        shutil.copyfile(src, dst)
        manifest["files"][dst.name] = {
            "source": str(src.relative_to(ROOT)) if src.is_relative_to(ROOT) else str(src),
            "sha256": sha256(dst),
            "bytes": dst.stat().st_size,
        }
    manifest_path = case / "writer-input-manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"prepared": str(writer_input), "manifest": str(manifest_path), "writer": args.writer}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
