"""EC Kernel alpha: nested asynchronous f-cycle verification for Evolutionary Cybernetics.

EC Kernel checks the coordination structure and evidence discipline of a case payload. It
does not establish truth, motive, guilt, or legitimacy, and it does not publish anything.
The kernel is a method; the essay is authored by Lin Suwen (林素问).
"""

from __future__ import annotations

from .paths import PayloadError, load_payload
from .verify import verify_payload
from .version import (
    DISCLAIMER,
    KERNEL_NAME,
    KERNEL_STATUS,
    KERNEL_VERSION,
    SCHEMA_VERSION,
)

__all__ = [
    "DISCLAIMER",
    "KERNEL_NAME",
    "KERNEL_STATUS",
    "KERNEL_VERSION",
    "SCHEMA_VERSION",
    "PayloadError",
    "load_payload",
    "verify_payload",
]

__version__ = KERNEL_VERSION
