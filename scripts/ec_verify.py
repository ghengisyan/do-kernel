#!/usr/bin/env python3
"""Run the Lean EC structural checker and write a hashed wrapper result.

The Lean checker (`kernel/ec/ECChecker.lean`) is authoritative for the
`nested_loop` and `pin_mu` structural findings.  This bridge intentionally does
no structural checking itself: it locates Lean, runs the checker, captures the
exact stdout bytes, parses the JSON result (including when Lean exits 1 because
hard findings were found), hashes the payload and checker output, and writes a
small audit wrapper.

Usage:

    python scripts/ec_verify.py --payload <path> [--out <path>] [--lean <path>]

Exit codes:

    0  checker ran and reported no hard errors
    1  checker ran and reported one or more hard errors
    2  usage, unreadable file, Lean not found, Lean exit 2, empty/non-JSON output
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
KERNEL_FILE = "kernel/ec/ECChecker.lean"
KERNEL_NAME = "EC Kernel (Lean core)"
TOOLCHAIN = "leanprover--lean4---v4.37.0"


def _lean_exe(base: Path) -> Path:
    return base / ("lean.exe" if os.name == "nt" else "lean")


def _exists_maybe_exe(path: Path) -> Path | None:
    if path.is_file():
        return path
    exe = _lean_exe(path)
    if exe.is_file():
        return exe
    return None


def locate_lean(override: str | None = None) -> tuple[Path, dict[str, str]] | None:
    """Locate Lean in the documented order.

    Returns ``(lean_path, process_environment)`` or ``None``.  ``override`` is
    the CLI-only escape hatch (`--lean`).  Otherwise the order is:
    ``DO_LEAN_BIN``, ``shutil.which("lean")``, the sibling
    ``../.lean/elan/toolchains/<toolchain>/bin/lean``, and finally the sibling
    elan shim with ``ELAN_HOME`` set to ``../.lean/elan``.
    """

    env = os.environ.copy()

    if override:
        path = Path(override).expanduser()
        if path.is_file():
            return path, env
        return None

    do_lean = os.environ.get("DO_LEAN_BIN")
    if do_lean:
        path = Path(do_lean).expanduser()
        if path.is_file():
            return path, env
        return None

    which = shutil.which("lean")
    if which:
        return Path(which), env

    sibling_lean = ROOT.parent / ".lean"
    toolchain_lean = _exists_maybe_exe(sibling_lean / "elan" / "toolchains" / TOOLCHAIN / "bin")
    if toolchain_lean is not None:
        return toolchain_lean, env

    elan_bin = sibling_lean / "elan" / "bin"
    shim = _exists_maybe_exe(elan_bin)
    if shim is not None:
        env["ELAN_HOME"] = str(sibling_lean / "elan")
        return shim, env

    return None


def run_lean(
    payload_path: Path,
    lean_override: str | None = None,
) -> tuple[int, bytes, bytes, Path] | None:
    """Run `lean --run kernel/ec/ECChecker.lean <payload>` from the repo root.

    Returns ``(returncode, stdout_bytes, stderr_bytes, lean_path)`` or ``None``
    when Lean cannot be located.
    """

    located = locate_lean(lean_override)
    if located is None:
        return None
    lean_path, env = located
    command = [str(lean_path), "--run", KERNEL_FILE, str(payload_path)]
    proc = subprocess.run(
        command,
        cwd=ROOT,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    return proc.returncode, proc.stdout, proc.stderr, lean_path


def verify(
    payload_path: str | Path,
    *,
    out_path: str | Path | None = None,
    lean_override: str | None = None,
) -> tuple[dict[str, Any], int]:
    """Run the checker and return ``(wrapper, exit_code)``.

    Raises ``RuntimeError`` for all failure modes that the CLI maps to exit 2.
    A checker exit code of 1 is not an error: it means hard findings were found
    and the parsed JSON result is still returned.
    """

    payload_display = str(payload_path)
    payload = Path(payload_path)
    if not payload.is_file():
        raise RuntimeError(f"payload is not a readable file: {payload_display}")

    located = locate_lean(lean_override)
    if located is None:
        raise RuntimeError("Lean was not found (set DO_LEAN_BIN or pass --lean)")

    result = run_lean(payload, lean_override)
    if result is None:
        raise RuntimeError("Lean was not found (set DO_LEAN_BIN or pass --lean)")
    returncode, stdout, stderr, lean_path = result

    if returncode not in (0, 1):
        detail = stderr.decode("utf-8", errors="replace").strip()
        if not detail:
            detail = stdout.decode("utf-8", errors="replace").strip()
        raise RuntimeError(
            f"Lean exited {returncode} for {payload_display} using {lean_path}: {detail or 'no diagnostic'}"
        )
    if not stdout.strip():
        stderr_text = stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(
            f"Lean produced empty stdout for {payload_display}: {stderr_text or 'no diagnostic'}"
        )

    stdout_bytes = stdout
    try:
        parsed = json.loads(stdout_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise RuntimeError(
            f"Lean stdout for {payload_display} is not valid JSON: {exc}"
        ) from exc
    if not isinstance(parsed, dict):
        raise RuntimeError(
            f"Lean stdout for {payload_display} is JSON but not an object"
        )

    payload_bytes = payload.read_bytes()
    wrapper: dict[str, Any] = {
        "tool": "scripts/ec_verify.py",
        "kernel": parsed.get("kernel", KERNEL_NAME),
        "kernelFile": KERNEL_FILE,
        "payload": payload_display,
        "payloadSha256": hashlib.sha256(payload_bytes).hexdigest(),
        "leanResultSha256": hashlib.sha256(stdout_bytes).hexdigest(),
        "leanResult": parsed,
    }

    target = Path(out_path) if out_path is not None else payload.resolve().with_name("lean_result.json")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(wrapper, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return wrapper, returncode


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run the Lean EC checker and write its hashed wrapper result."
    )
    parser.add_argument("--payload", required=True, help="EC payload JSON path")
    parser.add_argument(
        "--out",
        default=None,
        help="wrapper output path (default: lean_result.json next to the payload)",
    )
    parser.add_argument("--lean", default=None, help="explicit path to the Lean executable")
    args = parser.parse_args(argv)

    try:
        wrapper, code = verify(
            args.payload, out_path=args.out, lean_override=args.lean
        )
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    print(json.dumps(wrapper, ensure_ascii=False, indent=2))
    return 0 if code == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
