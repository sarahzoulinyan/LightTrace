import csv
from pathlib import Path
import tempfile
import unittest

from light_sources import save_sources


class LightSourceTests(unittest.TestCase):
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
