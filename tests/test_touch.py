import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

from examples import touch


class CombinedTouch(unittest.TestCase):
    def test_gender_summaries(self):
        data = touch.measurements()
        for gender, expected in [
            ("male", [4, 3.65, 2.8, 2.9, 2.6, 2.8, 3.5]),
            ("female", [1.85, 2.275, 1.925, 1.185, 1.25, .975, 1.6]),
        ]:
            rows = data[data.gender == gender]
            self.assertEqual(rows.region.tolist(), "L1 L2 L3 L4 L5 S1 S2".split())
            for actual, cm in zip(rows.value, expected):
                self.assertAlmostEqual(actual * 2.54, cm)

    def test_combined_map(self):
        with TemporaryDirectory() as folder:
            touch.main(folder)
            panels = ET.parse(Path(folder, "touch.svg")).findall("{*}svg")
            self.assertEqual(len(panels), 2)
            for panel, band in zip(panels, [5, 4]):
                for region, color in [("face", 3), ("S2", band), ("L1", band)]:
                    shapes = panel.findall(f".//*[@data-region='{region}']")
                    self.assertTrue(shapes)
                    self.assertEqual({s.get("fill") for s in shapes}, {touch.COLORS[color]})
