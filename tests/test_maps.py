import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

import pandas as pd
from bodymaps import render, regions


def frame(*rows):
    return pd.DataFrame(rows, columns=["gender", "region", "value"])


class Maps(unittest.TestCase):
    def test_scale(self):
        doc = ET.fromstring(render(frame(("female","hand",1), ("male","hand",2)),
                                   thresholds=[2], colors=["red","blue"]))
        a, b = doc.findall("{*}svg")
        for panel, color in [(a,"red"), (b,"blue")]:
            hands = panel.findall(".//*[@data-region='hand']")
            self.assertEqual(len(hands), 6)
            self.assertEqual({s.get("fill") for s in hands}, {color})

    def test_custom(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)/"body.svg"
            path.write_text('<svg viewBox="0 0 10 10"><path id="left"/></svg>')
            self.assertEqual(regions(path), ["left"])
            svg = render(frame(("group","left",4)), templates={"group":path})
            self.assertIn("All values", svg)
            ET.fromstring(svg)

    def test_missing(self):
        svg = render(frame(("female","hand",None)), thresholds=[1], colors=["red","blue"])
        self.assertEqual(ET.fromstring(svg).find(".//*[@data-region='hand']").get("fill"), "white")

    def test_invalid(self):
        row = ("male","hand",1)
        for df in [frame(row,row), frame(("male","typo",1)), frame(("x","hand",1))]:
            with self.assertRaises(ValueError):
                render(df)
        with self.assertRaises(ValueError):
            render(frame(row), thresholds=[2,1], colors=["red"]*3)
