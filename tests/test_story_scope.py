from __future__ import annotations

import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

from do_kernel.cli import main as cli_main
from do_kernel.story_scope import (
    StoryScopeError,
    aggregate_story_scopes,
    load_story_scope,
    render_story_scopes_markdown,
    validate_story_scope,
    write_story_scope_bundle,
)


def sample_scope(case_id: str = "example", **overrides):
    data = {
        "version": 1,
        "case_id": case_id,
        "title": "Example Case",
        "scope": "macro",
        "domains": ["fiscal"],
        "kernels": ["holon", "promise", "contradiction", "deyi"],
        "thesis": "A promise has a visible buyer and an unowned residual.",
        "new_axis": "Temporal deferral.",
        "philosophy_refs": [{"path": "README.md", "why": "The corpus root."}],
        "kernel_proposals": [
            {"kind": "add", "target": "contradiction", "proposal": "Add a residual-horizon test."}
        ],
        "falsifiers": ["A funded residual would close the finding."],
        "status": "alpha",
        "links": {"report": "reports/example.md", "case": "reports/cases/example"},
    }
    data.update(overrides)
    return data


class StoryScopeTests(unittest.TestCase):
    def test_valid_scope(self):
        self.assertEqual(validate_story_scope(sample_scope()), [])

    def test_missing_fields_are_reported(self):
        data = sample_scope()
        data.pop("philosophy_refs")
        data["scope"] = "planetary"
        issues = validate_story_scope(data)
        self.assertTrue(any("scope" in issue for issue in issues))
        self.assertTrue(any("philosophy_refs" in issue for issue in issues))

    def test_invalid_proposal_target(self):
        data = sample_scope()
        data["kernel_proposals"][0]["target"] = "vibes"
        issues = validate_story_scope(data)
        self.assertTrue(any("kernel_proposals[0].target" in issue for issue in issues))

    def test_aggregate_and_render(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case = root / "cases" / "example"
            case.mkdir(parents=True)
            (case / "story-scope.json").write_text(json.dumps(sample_scope()), encoding="utf-8")
            (root / "README.md").write_text("# corpus\n", encoding="utf-8")
            scopes, issues = aggregate_story_scopes(root / "cases", philosophy_repo=root)
            self.assertEqual(issues, [])
            md = render_story_scopes_markdown(scopes, kernel_repo_url="https://example.test/kernel")
            self.assertIn("Example Case", md)
            self.assertIn("Philosophy references", md)
            self.assertIn("Kernel proposals", md)
            self.assertIn("https://example.test/kernel/blob/main/reports/example.md", md)

    def test_missing_philosophy_ref_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case = root / "cases" / "example"
            case.mkdir(parents=True)
            (case / "story-scope.json").write_text(json.dumps(sample_scope()), encoding="utf-8")
            _, issues = aggregate_story_scopes(root / "cases", philosophy_repo=root)
            self.assertTrue(any("philosophy_ref not found" in issue for issue in issues))

    def test_cli_writes_bundle(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case = root / "cases" / "example"
            case.mkdir(parents=True)
            (case / "story-scope.json").write_text(json.dumps(sample_scope()), encoding="utf-8")
            (root / "README.md").write_text("# corpus\n", encoding="utf-8")
            out = root / "scopes.json"
            md = root / "scopes.md"
            buf = StringIO()
            with redirect_stdout(buf):
                rc = cli_main([
                    "story-scope", "--cases-dir", str(root / "cases"),
                    "--philosophy-repo", str(root),
                    "--out", str(out), "--markdown", str(md),
                ])
            self.assertEqual(rc, 0)
            self.assertTrue(out.exists())
            self.assertTrue(md.exists())
            self.assertIn("Story scopes OK: 1 case", buf.getvalue())
            loaded = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(loaded["scopes"][0]["case_id"], "example")

    def test_load_error_is_wrapped(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "story-scope.json"
            path.write_text("{not json", encoding="utf-8")
            with self.assertRaises(StoryScopeError):
                load_story_scope(path)


if __name__ == "__main__":
    unittest.main()
