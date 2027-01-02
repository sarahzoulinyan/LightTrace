import csv
from pathlib import Path
import tempfile
import unittest

from light_sources import load_sources, save_sources, sqm_color, sqm_intensity


class PreviewTests(unittest.TestCase):
    def test_grid_intensities_are_bounded(self):
        self.assertEqual([sqm_intensity(v) for v in (12, 16, 19, 22, 26)], [1, 1, 0.5, 0, 0])

    def test_color_stays_within_palette(self):
        self.assertEqual(sqm_color(12), "#ff0000")
        self.assertEqual(sqm_color(19), "#b20000")
        self.assertEqual(sqm_color(26), "#640000")


class LightSourceTests(unittest.TestCase):
    def test_rejects_latitudes_outside_utm_coverage(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "sources.csv")
            for latitude in (-81, 85):
                with self.assertRaisesRegex(ValueError, "UTM"):
                    save_sources(path, [(latitude, 0)], [16], [0.03], [0.1], ["original"])
                path.write_text(f"Latitude,Longitude,sqm_value2,C1,C2,profile\n{latitude},0,16,0,0,test\n")
                with self.assertRaisesRegex(ValueError, "line 2"):
                    load_sources(path)

    def test_invalid_export_does_not_replace_a_readable_session(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "sources.csv")
            save_sources(path, [(29, -82)], [16], [0.03], [0.1], ["original"])
            before = load_sources(path)
            for value in (float("nan"), float("inf")):
                with self.assertRaises(ValueError):
                    save_sources(path, [(29, -82)], [value], [0.03], [0.1], ["original"])
                self.assertEqual(load_sources(path), before)

    def test_rejects_ambiguous_columns_and_extra_cells(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "sources.csv")
            header = "Latitude,Longitude,sqm_value2,C1,C2,profile"
            path.write_text(header + ",Latitude\n")
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                load_sources(path)
            path.write_text(header + "\n29,-82,16,0.03,0.1,original,extra\n")
            with self.assertRaisesRegex(ValueError, "line 2"):
                load_sources(path)

    def test_session_round_trip_and_invalid_row(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "sources.csv")
            save_sources(path, [(29, -82)], [16.25], [0.03], [0.1], ["custom, 1"])
            self.assertEqual(load_sources(path), [((29, -82), 16.25, 0.03, 0.1, "custom, 1")])
            with path.open("a") as saved:
                saved.write("29,-82,nan,0.03,0.1,original\n")
            with self.assertRaisesRegex(ValueError, "line 3"):
                load_sources(path)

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
