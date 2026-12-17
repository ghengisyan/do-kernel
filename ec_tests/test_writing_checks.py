"""Tests for the mechanical writing gate."""

from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import writing_checks  # noqa: E402


URLS = [f"https://example.org/source-{i}" for i in range(1, 7)]

BYLINE = "By Lin Suwen (林素问)"

FOOTER = (
    "*Lin Suwen (林素问) is a fictional pen name; the piece was written by an AI system, "
    "not a human. AI can make mistakes — verify claims against the linked sources. "
    "The framework, case packets, and writing pipeline are open source at "
    "[ghengisyan/do-kernel](https://github.com/ghengisyan/do-kernel); anyone can generate "
    "this kind of analysis.*"
)


def make_essay(word_count: int = 2000, extra: str = "") -> str:
    sentence = (
        "The record is careful about what it does not say, and the essay should be too. "
    )
    base = (
        "# The Test Case\n\n"
        f"{BYLINE}\n\n"
        "The public record names a decision, a date, and a gap. "
        f"The [first source]({URLS[0]}) is verified; the [second]({URLS[1]}) is reported. "
        "The reader should leave knowing which part is established and which part is Unknown.\n\n"
    )
    paragraphs = ["The party centre can close a contradiction that no lower level can close."]
    i = 2
    while len(" ".join(paragraphs).split()) < word_count:
        paragraphs.append(sentence.strip())
        if i < len(URLS):
            paragraphs[-1] += f" See the [record]({URLS[i]})."
            i += 1
    if extra:
        paragraphs.append(extra)
    return base + "\n\n".join(paragraphs) + "\n\n---\n\n" + FOOTER + "\n"


def make_thread(n: int = 8) -> str:
    posts = [
        "The public record names a decision, a date, and a gap.",
        "A centre can replace a man and re-label a model. It has not said why.",
        "The inquiry is established. The explanation is not.",
        "The same selector chose the model and later rejected it.",
        "The criterion changed from delivery to discipline.",
        "The cost lands at the edge, not at the centre.",
        "What would change this reading is a direct record of the mechanism.",
        "Read the full essay: [ESSAY]",
    ]
    lines = ["# Thread", "", BYLINE, ""]
    for idx, post in enumerate(posts[:n], start=1):
        lines.append(f"{idx}. {post}")
        lines.append("")
    lines.extend(["---", "", FOOTER])
    return "\n".join(lines) + "\n"


def make_note(thesis: str = "The centre removed a local growth model to re-synchronise it with a central discipline loop.") -> str:
    return f"""# Writer note — the test case

## Thesis
{thesis}

## Perspective
I write as an institutional diagnostician from the examination room, not from the barricade.

## Audience
The smart reader who finds the subject opaque and has never heard of the framework.

## Stakes
The reader should leave able to tell an established fact from an official explanation; the cost lands at the edge.

## What I am arguing against
The conventional story that an inquiry is a purge or a factional victory.

## What would change my mind
A direct record of the decision, a named buyer for the residual, or a source that shows the local model survived.

## Anchor scene
The docket listing and the thirteen-day replacement.

## What I will not claim
No guilt, no motive, no unverified link between the inquiry and the chip case.
"""


def make_brief(extra: str = "") -> str:
    return (
        "# Brief — test case\n\n"
        "**One-sentence thesis:** The centre removed a local growth model to re-synchronise it with a central discipline loop.\n\n"
        "## The question\nWhat happened?\n\n"
        "## Approved cross-links\n\n"
        f"{extra}\n"
        "Brief status: READY FOR WRITER — lin-suwen — Lean result abc123\n"
    )


class WritingCheckTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.files = {
            "note": self.root / "writer-note.md",
            "essay": self.root / "essay.md",
            "thread": self.root / "thread.md",
            "brief": self.root / "brief.md",
            "sources": self.root / "sources.json",
            "out": self.root / "out.json",
        }
        self.files["note"].write_text(make_note(), encoding="utf-8")
        self.files["essay"].write_text(make_essay(), encoding="utf-8")
        self.files["thread"].write_text(make_thread(), encoding="utf-8")
        self.files["brief"].write_text(make_brief(), encoding="utf-8")
        self.files["sources"].write_text(
            json.dumps({"sources": [{"id": f"S{i}", "url": url} for i, url in enumerate(URLS, 1)]}),
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def run_gate(self, *extra: str) -> tuple[int, dict]:
        args = [
            "--writer-note", str(self.files["note"]),
            "--essay", str(self.files["essay"]),
            "--thread", str(self.files["thread"]),
            "--brief", str(self.files["brief"]),
            "--sources", str(self.files["sources"]),
            "--writer", str(ROOT / "writers" / "lin-suwen.md"),
            "--out", str(self.files["out"]),
            *extra,
        ]
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = writing_checks.main(args)
        return code, json.loads(self.files["out"].read_text(encoding="utf-8"))

    def test_clean_fixture_passes(self) -> None:
        code, result = self.run_gate()
        self.assertEqual(0, code, result["failures"])
        self.assertTrue(result["passed"])
        self.assertGreaterEqual(result["checks"]["essay_words"], 1800)

    def test_missing_byline_fails(self) -> None:
        text = make_essay().replace(BYLINE + "\n\n", "", 1)
        self.files["essay"].write_text(text, encoding="utf-8")
        code, result = self.run_gate()
        self.assertEqual(1, code)
        self.assertIn("FORMAT_BYLINE_MISSING", {f["code"] for f in result["failures"]})

    def test_missing_disclosure_fails(self) -> None:
        text = make_essay().replace("\n---\n\n" + FOOTER, "", 1)
        self.files["essay"].write_text(text, encoding="utf-8")
        code, result = self.run_gate()
        self.assertEqual(1, code)
        self.assertIn("FORMAT_DISCLOSURE_MISSING", {f["code"] for f in result["failures"]})

    def test_banned_jargon_fails(self) -> None:
        self.files["essay"].write_text(make_essay(extra="The holon and the f(4) closure."), encoding="utf-8")
        code, result = self.run_gate()
        self.assertEqual(1, code)
        codes = {f["code"] for f in result["failures"]}
        self.assertIn("JARGON_BANNED", codes)

    def test_prior_case_without_approval_fails(self) -> None:
        self.files["essay"].write_text(make_essay(extra="Japan did something similar."), encoding="utf-8")
        code, result = self.run_gate()
        self.assertEqual(1, code)
        self.assertIn("CONTEXT_PRIOR_CASE", {f["code"] for f in result["failures"]})

    def test_unknown_url_fails(self) -> None:
        self.files["essay"].write_text(
            make_essay(extra="See [elsewhere](https://not-allowed.example/x)."), encoding="utf-8"
        )
        code, result = self.run_gate()
        self.assertEqual(1, code)
        self.assertIn("EVIDENCE_URL_NOT_IN_PACKET", {f["code"] for f in result["failures"]})

    def test_heading_and_list_fail(self) -> None:
        text = make_essay(extra="## A heading\n\n- a list item\n\nMore prose.")
        self.files["essay"].write_text(text, encoding="utf-8")
        code, result = self.run_gate()
        self.assertEqual(1, code)
        codes = {f["code"] for f in result["failures"]}
        self.assertIn("FORMAT_HEADINGS", codes)
        self.assertIn("FORMAT_LISTS", codes)

    def test_short_essay_fails(self) -> None:
        self.files["essay"].write_text(make_essay(word_count=300), encoding="utf-8")
        code, result = self.run_gate()
        self.assertEqual(1, code)
        self.assertIn("FORMAT_LENGTH", {f["code"] for f in result["failures"]})

    def test_thread_opening_link_fails(self) -> None:
        self.files["thread"].write_text(make_thread().replace(
            "1. The public record names a decision, a date, and a gap.",
            "1. The public record names a decision. https://example.org/source-1",
        ), encoding="utf-8")
        code, result = self.run_gate()
        self.assertEqual(1, code)
        self.assertIn("FORMAT_THREAD_OPENING_LINK", {f["code"] for f in result["failures"]})

    def test_thread_placeholder_is_a_review_flag_not_a_failure(self) -> None:
        code, result = self.run_gate()
        self.assertEqual(0, code)
        self.assertIn("FORMAT_THREAD_PLACEHOLDER", {f["code"] for f in result["reviewFlags"]})

    def test_missing_thesis_fails(self) -> None:
        note = make_note().replace("## Thesis\n", "## Not the thesis\n")
        self.files["note"].write_text(note, encoding="utf-8")
        code, result = self.run_gate()
        self.assertEqual(1, code)
        self.assertIn("POINT_MISSING_THESIS", {f["code"] for f in result["failures"]})

    def test_thesis_question_fails(self) -> None:
        self.files["note"].write_text(make_note(thesis="Was this a purge or a factional move?"), encoding="utf-8")
        code, result = self.run_gate()
        self.assertEqual(1, code)
        self.assertIn("POINT_THESIS_QUESTION", {f["code"] for f in result["failures"]})

    def test_required_approval_line_checked(self) -> None:
        self.files["brief"].write_text("# Brief\n\nA draft.\n", encoding="utf-8")
        code, result = self.run_gate()
        self.assertEqual(1, code)
        self.assertIn("BRIEF_NOT_APPROVED", {f["code"] for f in result["failures"]})

    def test_option_menu_brief_fails(self) -> None:
        brief = make_brief() + "\n## Possible points and perspectives\n\n### Option 1 — test\nAnother thesis.\n"
        self.files["brief"].write_text(brief, encoding="utf-8")
        code, result = self.run_gate()
        self.assertEqual(1, code)
        self.assertIn("BRIEF_MULTIPLE_THESES", {f["code"] for f in result["failures"]})

    def test_thesis_drift_fails(self) -> None:
        self.files["note"].write_text(
            make_note(thesis="Pandas consume bamboo during seasonal migrations."),
            encoding="utf-8",
        )
        code, result = self.run_gate()
        self.assertEqual(1, code)
        self.assertIn("POINT_THESIS_DRIFT", {f["code"] for f in result["failures"]})

    def test_antithetical_template_fails(self) -> None:
        self.files["essay"].write_text(
            make_essay(extra="This is not a verdict; it is a summary of the public record."),
            encoding="utf-8",
        )
        code, result = self.run_gate()
        self.assertEqual(1, code)
        self.assertIn("FORMAT_ANTITHETICAL", {f["code"] for f in result["failures"]})

    def test_stock_scaffold_fails(self) -> None:
        self.files["essay"].write_text(
            make_essay(extra="The dramatic rival fills that silence with an AI scandal."),
            encoding="utf-8",
        )
        code, result = self.run_gate()
        self.assertEqual(1, code)
        self.assertIn("FORMAT_SCAFFOLD", {f["code"] for f in result["failures"]})

    def test_unquoted_bill_is_a_review_flag(self) -> None:
        self.files["essay"].write_text(make_essay(extra="The bill is real."), encoding="utf-8")
        code, result = self.run_gate()
        self.assertEqual(0, code)
        self.assertIn("STYLE_METAPHOR_UNQUOTED", {f["code"] for f in result["reviewFlags"]})

    def test_quoted_bill_is_not_flagged(self) -> None:
        self.files["essay"].write_text(make_essay(extra='The "bill" is real.'), encoding="utf-8")
        code, result = self.run_gate()
        self.assertEqual(0, code)
        self.assertNotIn("STYLE_METAPHOR_UNQUOTED", {f["code"] for f in result["reviewFlags"]})

    def test_de_money_conflation_fails(self) -> None:
        self.files["essay"].write_text(
            make_essay(extra="De is a currency and the market prices de."),
            encoding="utf-8",
        )
        code, result = self.run_gate()
        self.assertEqual(1, code)
        self.assertIn("STYLE_DE_MONEY_CONFLATION", {f["code"] for f in result["failures"]})

    def test_unquoted_buyer_of_last_resort_is_a_review_flag(self) -> None:
        self.files["essay"].write_text(
            make_essay(extra="The party centre acted as the buyer of last resort."),
            encoding="utf-8",
        )
        code, result = self.run_gate()
        self.assertEqual(0, code)
        self.assertIn("STYLE_METAPHOR_UNQUOTED", {f["code"] for f in result["reviewFlags"]})

    def test_quoted_buyer_of_last_resort_is_not_flagged(self) -> None:
        self.files["essay"].write_text(
            make_essay(extra='The party centre acted as the "buyer of last resort".'),
            encoding="utf-8",
        )
        code, result = self.run_gate()
        self.assertEqual(0, code)
        self.assertNotIn("STYLE_METAPHOR_UNQUOTED", {f["code"] for f in result["reviewFlags"]})


if __name__ == "__main__":
    unittest.main()
