"""Regression checks for visible publisher-PDF transcription artifacts."""

import unittest

import build_site
from verify_sources import check_rendered_typography


class TypographyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = build_site.read_corpus()
        cls.output = build_site.build()

    def check_mutation(self, page, before, after, expected):
        output = dict(self.output)
        self.assertIn(before, output[page])
        output[page] = output[page].replace(before, after, 1)
        issues = check_rendered_typography(output, self.records)
        self.assertTrue(any(expected in issue for issue in issues), issues)

    def test_reviewed_corpus(self):
        self.assertEqual(check_rendered_typography(self.output, self.records), [])

    def test_table_caption_spacing_and_class(self):
        self.check_mutation(
            "rlcf.html", '<p class="table-caption"><strong>Table 2.</strong>',
            '<p><strong>Table 2</strong> <em>.</em>', "space before punctuation",
        )
        self.check_mutation(
            "rlcf.html", '<p class="table-caption"><strong>Table 2.</strong>',
            '<p><strong>Table 2.</strong>', "numbered table captions",
        )

    def test_opening_parenthesis(self):
        self.check_mutation("kcp.html", "Layer (from Allega", "Layer ( from Allega",
                            "space after opening bracket")

    def test_wrapped_page_range(self):
        self.check_mutation("open-finance.html", "91–114", "91– 114", "space in numerical range")

    def test_closing_parenthesis(self):
        self.check_mutation("kcp.html", "Layer (from Allega, Puzio &amp; Rizzo, 2026)",
                            "Layer (from Allega, Puzio &amp; Rizzo, 2026 )", "space before closing bracket")


if __name__ == "__main__":
    unittest.main()
