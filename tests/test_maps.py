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


class SamplingSites(unittest.TestCase):
    def test_sites(self):
        codes = ["L1", "L2", "L3", "L4", "L5", "S1", "S2"]
        colors = ["red", "orange", "yellow", "green", "blue", "indigo", "violet"]
        genders = ("male", "female")
        data = frame(*[(g, code, (i + j) % 7) for j, g in enumerate(genders)
                       for i, code in enumerate(codes)])
        doc = ET.fromstring(render(data, thresholds=range(1, 7), colors=colors))
        panels = doc.findall("{*}svg")
        self.assertEqual(len(panels), 2)
        for j, panel in enumerate(panels):
            self.assertEqual(regions(genders[j] + "_sites"), codes)
            for i, code in enumerate(codes):
                shapes = panel.findall(f".//*[@data-region='{code}']")
                self.assertEqual(len(shapes), 1 if code in ("L4", "L5", "S1") else 2)
                self.assertEqual({s.get("fill") for s in shapes}, {colors[(i+j) % 7]})

    def test_partial_and_mixed(self):
        doc = ET.fromstring(render(frame(("female", "S2", 1))))
        panel = doc.find("{*}svg")
        self.assertEqual(panel.get("fill"), "white")
        self.assertIsNone(panel.find(".//*[@data-region='L2']").get("fill"))
        with self.assertRaisesRegex(ValueError, "separately"):
            render(frame(("male", "L1", 1), ("male", "thigh", 3)))
