from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from do_kernel.config import Settings  # noqa: E402


def make_settings(tmp_path: Path) -> Settings:
    base = Settings.load(PROJECT_ROOT)
    return base.with_overrides(
        db_path=tmp_path / "test.sqlite3",
        outputs_dir=tmp_path / "outputs",
    )
