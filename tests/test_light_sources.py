import csv
from pathlib import Path
import tempfile
import unittest

from light_sources import save_sources, sqm_color


class PreviewTests(unittest.TestCase):
    def test_color_stays_within_palette(self):
        self.assertEqual(sqm_color(12), "#ff0000")
        self.assertEqual(sqm_color(19), "#b20000")
        self.assertEqual(sqm_color(26), "#640000")


class LightSourceTests(unittest.TestCase):
    def test_failed_save_keeps_previous_session(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "sources.csv")
            path.write_text("previous session")
            with self.assertRaises(ValueError):
                save_sources(path, [(29, -82)], [16], [0.03], [0.1], [])
            self.assertEqual(path.read_text(), "previous session")
            self.assertEqual(list(Path(folder).iterdir()), [path])

    def test_custom_source_preserves_existing_profiles_when_saved(self):
        profiles = ["profile_2", "original"]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "sources.csv")
            save_sources(path, [(29, -82), (30, -81)], [16, 17],
                         [0.03, 0.1], [0.1, 0.3], profiles)
            with path.open() as saved:
                rows = list(csv.DictReader(saved))
        self.assertEqual([row["profile"] for row in rows], profiles)
        self.assertEqual([row["Latitude"] for row in rows], ["29", "30"])
