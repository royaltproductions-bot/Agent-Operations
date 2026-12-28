"""Helper audit 12-27 #2: joined table cells must not become sample rows."""
import unittest

from tools import gambit_commercial as commercial


def evidence(body):
    return {"results": [{"url": "https://example.org/list", "evidence_level": "page_read",
                         "page_text": body}]}


class JoinedFactTests(unittest.TestCase):
    def test_joined_cells_are_dropped(self):
        body = ("Chris Smith London, UK$150K83 dealsPre-SeedArtificial Intelligence "
                "Will Martin Founder and Director, Portfolio VenturesLondon, UK$250K63 dealsEarly "
                "Anna Berg invests at pre-seed in B2B marketplaces across Europe.")
        rows = [{"name": "Chris Smith", "fact": "London, UK$150K83 dealsPre-Seed",
                 "source_url": "https://example.org/list"},
                {"name": "Will Martin", "fact": "Portfolio VenturesLondon, UK$250K63 dealsEarly",
                 "source_url": "https://example.org/list"},
                {"name": "Anna Berg", "fact": "invests at pre-seed in B2B marketplaces across Europe",
                 "source_url": "https://example.org/list"}]
        kept = commercial.verified_samples(rows, evidence(body))
        self.assertEqual(len(kept), 1)
        self.assertTrue(kept[0].startswith("Anna Berg"))

    def test_normal_brand_words_and_currencies_pass(self):
        for fact in ("Leading InsurTech investor with a $250K average check",
                     "Raised US$2M seed round led by HealthTech fund",
                     "Publishes weekly YouTube videos on B2B SaaS growth",
                     "Senior partner at McKinsey covering retail in 2024"):
            self.assertFalse(commercial.sample_fact_is_joined(fact), fact)
        for fact in ("London, UK$150K83 deals", "63 dealsEarly stage", "VenturesLondon office"):
            self.assertTrue(commercial.sample_fact_is_joined(fact), fact)


if __name__ == "__main__":
    unittest.main()
