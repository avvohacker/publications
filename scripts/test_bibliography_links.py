"""Bibliographies cite stable paths; experiment provenance may remain pinned."""

import unittest

import build_site
from verify_sources import check_bibliography_links


class BibliographyLinkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = build_site.read_corpus()
        cls.output = build_site.build()

    def test_published_bibliographies(self):
        self.assertEqual(check_bibliography_links(self.output, self.records), [])

    def test_commit_link_in_bibliography_fails(self):
        output = dict(self.output)
        stable = "https://github.com/ALI-Society/publications/tree/main/software/open-finance"
        self.assertIn(stable, output["open-finance.html"])
        output["open-finance.html"] = output["open-finance.html"].replace(
            stable, stable.replace("/main/", "/96983ef9b26f33f5e14baef99e6f45372ebd2f/")
        )
        self.assertTrue(any("commit-specific" in e for e in check_bibliography_links(output, self.records)))

    def test_historical_experiment_link_in_body_is_allowed(self):
        output = dict(self.output)
        heading = next(line.strip() for line in output['rlcf.html'].splitlines() if '>References</h2>' in line)
        historical = '<p><a href="https://github.com/ALI-Society/IT-ALI-System/blob/28a261ac460a4e36a5cad8e995ad62e79a14661a/empirical-evidence/example.json">Historical raw output</a></p>'
        self.assertIn(heading, output["rlcf.html"])
        output["rlcf.html"] = output["rlcf.html"].replace(heading, historical + heading, 1)
        self.assertEqual(check_bibliography_links(output, self.records), [])

    def test_retrieval_date_in_export_fails(self):
        output = dict(self.output)
        output["references.bib"] += "\n% Crossref records retrieved 2026-12-28.\n"
        self.assertTrue(any("access/retrieval date" in e for e in check_bibliography_links(output, self.records)))

    def test_csl_access_date_field_fails(self):
        output = dict(self.output)
        output["references.csl.json"] += '\n{"accessed":{"date-parts":[[2026,12,28]]}}'
        self.assertTrue(any("access/retrieval date" in e for e in check_bibliography_links(output, self.records)))


if __name__ == "__main__":
    unittest.main()
