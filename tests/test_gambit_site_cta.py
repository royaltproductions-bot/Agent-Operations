import unittest
from unittest.mock import patch

from tools import gambit_site_resources as sites
SPEC = {
    "status": "ready", "reason": "", "question": "", "brand": "Rouge Studio",
    "eyebrow": "Lipstick collection", "headline": "Colour that stays.",
    "intro": "A concept page for a lipstick range.", "about": "A shade-led product concept.",
    "services_heading": "Find your shade.", "about_heading": "Made for every day.",
    "approach_heading": "From swatch to shelf.", "cta_heading": "Choose your colour.",
    "theme": "rose", "contact_url": "", "contact_label": "",
    "services": [{"title": t, "description": "Shade description."} for t in ("Red", "Nude", "Berry")],
    "steps": [{"title": "Pick", "description": "Pick a shade."},
              {"title": "Buy", "description": "Add it to your bag."}]}


class ProductCallToAction(unittest.TestCase):
    def test_label_without_contact_url_is_kept(self):
        spec = {**SPEC, "contact_url": "", "contact_label": "Shop the shades"}
        with patch.object(sites, "resources_available", return_value=True):
            data = sites.validate_spec(spec, "Lipstick landing page with a purchase call to action.")
        self.assertEqual("Shop the shades", data["contact_label"])
        self.assertEqual("#services", data["contact_url"])
        self.assertFalse(data["contact_enabled"])

    def test_empty_label_falls_back(self):
        spec = {**SPEC, "contact_url": "", "contact_label": ""}
        with patch.object(sites, "resources_available", return_value=True):
            data = sites.validate_spec(spec, "brief")
        self.assertEqual("Explore services", data["contact_label"])


if __name__ == "__main__":
    unittest.main()
