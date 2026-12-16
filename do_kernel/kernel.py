from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Sequence

from .config import Settings
from .util import extract_json


class KernelError(RuntimeError):
    pass


def _lean_env(settings: Settings) -> dict[str, str]:
    env = os.environ.copy()
    if settings.elan_home:
        env["ELAN_HOME"] = str(settings.elan_home)
        bin_dir = settings.elan_home / "bin"
        if bin_dir.is_dir():
            env["PATH"] = str(bin_dir) + os.pathsep + env.get("PATH", "")
    if settings.lean_bin:
        env["PATH"] = str(settings.lean_bin.parent) + os.pathsep + env.get("PATH", "")
    env.setdefault("LEAN_ABORT_ON_PANIC", "0")
    return env


def kernel_ready(settings: Settings) -> tuple[bool, str]:
    if not settings.kernel_file.is_file():
        return False, f"Lean kernel file not found: {settings.kernel_file}"
    if settings.lean_bin is None or not Path(settings.lean_bin).is_file():
        return False, "Lean executable not found. Set DO_LEAN_BIN or install Lean via elan."
    return True, ""


def _run_lean_command(
    settings: Settings, program: Path, args: Sequence[str], *, label: str
) -> str:
    """Run ``lean --run <program> <args...>`` with the shared env/timeout conventions."""
    assert settings.lean_bin is not None
    cmd = [str(settings.lean_bin), "--run", str(program), *args]
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(program.parent),
            env=_lean_env(settings),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=settings.lean_timeout,
        )
    except subprocess.TimeoutExpired as exc:
        raise KernelError(f"{label} timed out after {settings.lean_timeout}s") from exc
    except OSError as exc:
        raise KernelError(f"Could not start Lean: {exc}") from exc
    if proc.returncode != 0:
        message = (proc.stderr or proc.stdout or "").strip()
        raise KernelError(f"{label} failed (exit {proc.returncode}):\n{message[-6000:]}")
    return proc.stdout.strip()


def run_lean_program(
    settings: Settings, program_path: str | Path, args: Sequence[str] = ()
) -> str:
    """Run an arbitrary self-contained Lean program with ``lean --run``.

    The program is executed with its own directory as the working directory and the
    same environment, timeout, and error conventions as the audit kernel.  Returns the
    stripped stdout on success and raises :class:`KernelError` if the program, the Lean
    executable, or the run itself fails.
    """
    program = Path(program_path).resolve()
    if not program.is_file():
        raise KernelError(f"Lean program not found: {program}")
    if settings.lean_bin is None or not Path(settings.lean_bin).is_file():
        raise KernelError("Lean executable not found. Set DO_LEAN_BIN or install Lean via elan.")
    return _run_lean_command(settings, program, [str(arg) for arg in args], label="Lean program")


def _run_lean(settings: Settings, args: list[str]) -> str:
    ok, why = kernel_ready(settings)
    if not ok:
        raise KernelError(why)
    return _run_lean_command(settings, settings.kernel_file, args, label="Lean kernel")


def _write_payload(directory: Path, index: int, payload: dict[str, Any]) -> Path:
    path = directory / f"payload-{index}.json"
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def run_audit_payload(settings: Settings, payload: dict[str, Any]) -> dict[str, Any]:
    with tempfile.TemporaryDirectory(prefix="dokernel-") as tmp:
        path = _write_payload(Path(tmp), 0, payload)
        stdout = _run_lean(settings, ["audit", str(path)])
    return _parse_audit_output(stdout)


def run_audit_payloads(settings: Settings, payloads: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if len(payloads) == 1:
        return [run_audit_payload(settings, payloads[0])]
    with tempfile.TemporaryDirectory(prefix="dokernel-") as tmp:
        directory = Path(tmp)
        paths = [_write_payload(directory, i, payload) for i, payload in enumerate(payloads)]
        stdout = _run_lean(settings, ["audit", *[str(p) for p in paths]])
    return _parse_audit_array(stdout)


def _parse_audit_output(stdout: str) -> dict[str, Any]:
    if not stdout:
        raise KernelError("Lean kernel produced no output")
    try:
        value = extract_json(stdout)
    except ValueError as exc:
        raise KernelError(f"Lean kernel output was not JSON: {stdout[:1000]!r}") from exc
    if isinstance(value, list):
        if len(value) != 1 or not isinstance(value[0], dict):
            raise KernelError(f"Unexpected Lean audit output: {stdout[:1000]!r}")
        return value[0]
    if isinstance(value, dict):
        return value
    raise KernelError(f"Unexpected Lean audit output: {stdout[:1000]!r}")


def _parse_audit_array(stdout: str) -> list[dict[str, Any]]:
    if not stdout:
        raise KernelError("Lean kernel produced no output")
    try:
        value = extract_json(stdout)
    except ValueError as exc:
        raise KernelError(f"Lean kernel output was not JSON: {stdout[:1000]!r}") from exc
    if isinstance(value, dict):
        return [value]
    if isinstance(value, list) and all(isinstance(item, dict) for item in value):
        return value
    raise KernelError(f"Unexpected Lean audit output: {stdout[:1000]!r}")


def run_contract(settings: Settings, contract: dict[str, Any]) -> dict[str, Any]:
    with tempfile.TemporaryDirectory(prefix="dokernel-") as tmp:
        path = Path(tmp) / "contract.json"
        path.write_text(json.dumps(contract, ensure_ascii=False, indent=2), encoding="utf-8")
        stdout = _run_lean(settings, ["contract", str(path)])
    if not stdout:
        raise KernelError("Lean kernel produced no output")
    try:
        value = extract_json(stdout)
    except ValueError as exc:
        raise KernelError(f"Lean contract output was not JSON: {stdout[:1000]!r}") from exc
    if not isinstance(value, dict):
        raise KernelError(f"Unexpected Lean contract output: {stdout[:1000]!r}")
    return value


_COORD_REPORT_FIELDS = (
    "topic",
    "asOf",
    "routedMode",
    "violations",
    "holonCount",
    "contradictionCount",
    "promiseCount",
    "deyiCount",
    "unassignedBuyerCount",
    "unassignedDefaultCount",
    "unknownDeYiTestCount",
)


def _parse_coord_output(stdout: str) -> dict[str, Any]:
    if not stdout:
        raise KernelError("Lean kernel produced no output")
    try:
        value = extract_json(stdout)
    except ValueError as exc:
        raise KernelError(f"Lean kernel output was not JSON: {stdout[:1000]!r}") from exc
    if not isinstance(value, dict):
        raise KernelError(f"Unexpected Lean coord output: {stdout[:1000]!r}")
    missing = [field for field in _COORD_REPORT_FIELDS if field not in value]
    if missing or not isinstance(value.get("violations"), list):
        raise KernelError(
            "Unexpected Lean coord output shape "
            f"(missing {missing or ['violations list']}): {stdout[:1000]!r}"
        )
    return value


def run_coord_payload(settings: Settings, payload: dict[str, Any]) -> dict[str, Any]:
    """Run the Lean ``coord`` audit on an in-memory payload dict."""
    with tempfile.TemporaryDirectory(prefix="dokernel-") as tmp:
        path = _write_payload(Path(tmp), 0, payload)
        stdout = _run_lean(settings, ["coord", str(path)])
    return _parse_coord_output(stdout)


def run_coord_file(settings: Settings, payload_path: str | Path) -> dict[str, Any]:
    """Run the Lean ``coord`` audit on an existing payload JSON file."""
    path = Path(payload_path).resolve()
    stdout = _run_lean(settings, ["coord", str(path)])
    return _parse_coord_output(stdout)


def run_coord(
    settings: Settings, payload: dict[str, Any] | str | Path
) -> dict[str, Any]:
    """Run the Lean ``coord`` audit on a payload dict or a payload JSON file path."""
    if isinstance(payload, dict):
        return run_coord_payload(settings, payload)
    return run_coord_file(settings, payload)
