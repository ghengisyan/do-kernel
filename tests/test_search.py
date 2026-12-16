from __future__ import annotations

import unittest

from support import PROJECT_ROOT  # noqa: F401

from do_kernel.search import parse_seznam_html


class SearchTests(unittest.TestCase):
    def test_parse_seznam_html(self) -> None:
        html = (
            '<html><a href="https://search.seznam.cz/about" data-e-a="heading">About Seznam</a>'
            '<a href="https://example.org/a" data-e-a="heading">First <b>result</b></a>'
            '<a href="https://example.org/b" data-e-a="heading">Second result</a>'
            '<a href="/local" data-e-a="heading">Local</a></html>'
        )
        results = parse_seznam_html(html, 10)
        self.assertEqual([r.url for r in results], ["https://example.org/a", "https://example.org/b"])
        self.assertEqual(results[0].title, "First result")
        self.assertEqual(results[0].provider, "seznam")

    def test_parse_seznam_respects_limit(self) -> None:
        html = "".join(
            f'<a href="https://example.org/{i}" data-e-a="heading">Result {i}</a>'
            for i in range(5)
        )
        results = parse_seznam_html(html, 2)
        self.assertEqual(len(results), 2)


if __name__ == "__main__":
    unittest.main()
