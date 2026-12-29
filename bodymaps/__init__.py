"""Render gender-specific SVG maps from long-form pandas data."""
from bisect import bisect_right
from math import isfinite
from pathlib import Path
import xml.etree.ElementTree as ET

import pandas as pd

ET.register_namespace("", "http://www.w3.org/2000/svg")
TEMPLATES = {key: Path(__file__).parent / "templates" / f"{key}.svg"
             for key in ("male", "female", "male_sites", "female_sites",
                         "male_dermatomes", "female_dermatomes")}
SITES = ("L1", "L2", "L3", "L4", "L5", "S1", "S2")
DERMATOMES = (*SITES, "S3", "S4/5")
BLUES = ("#020331", "#090799", "#1014fa", "#696aff", "#c9cbff", "#f4f4ff")


def _load(template):
    root = ET.parse(TEMPLATES.get(template, template)).getroot()
    if root.tag.split("}")[-1] != "svg" or "viewBox" not in root.attrib:
        raise ValueError("Expected an SVG with a viewBox")
    shapes = {}
    for element in root.iter():
        key = element.get("data-region") or element.get("id")
        if key:
            shapes.setdefault(key, []).append(element)
    return root, shapes


def regions(template="female"):
    """List region names in a bundled template or a trusted SVG file."""
    return sorted(_load(template)[1])


def render(df: pd.DataFrame, *, templates=None, thresholds=None, colors=BLUES,
           title="Body map", unit="", output=None) -> str:
    """Render one panel per gender in first-seen order. See README for schema."""
    if df.empty or not {"gender", "region", "value"} <= set(df.columns):
        raise ValueError("Provide nonempty gender, region and value columns")
    if df[["gender", "region"]].isna().any().any():
        raise ValueError("Missing gender or region")
    data = df.copy()
    mapping = templates
    if mapping is None:
        names = data.region.astype(str).str.strip().str.lower()
        codes = names.str.upper()
        if codes.isin(DERMATOMES).any():
            suffix = "_dermatomes"
            data["region"] = codes
            valid = codes.isin(DERMATOMES)
        elif names.str.startswith("site:").any():
            suffix = "_sites"
            data["region"] = names.str.removeprefix("site:").str.upper()
            valid = names.str.startswith("site:") & data.region.isin(SITES)
        else:
            suffix = ""
            data["region"] = names
            valid = names.notna()
        if not valid.all():
            raise ValueError("Render body regions, dermatomes and site: codes separately. "
                             f"Unexpected regions: {names[~valid].tolist()}")
        mapping = {key: key + suffix for key in ("male", "female")}
    if data.duplicated(["gender", "region"]).any():
        raise ValueError("Aggregate duplicate gender/region pairs before rendering")
    data["value"] = pd.to_numeric(data["value"], errors="raise")
    values = data.value.dropna()
    if not all(map(isfinite, values)):
        raise ValueError("Values must be finite or missing")
    if thresholds is None:
        if values.empty:
            raise ValueError("Provide thresholds for all-missing data")
        lo, hi = float(values.min()), float(values.max())
        if lo == hi:
            thresholds, colors = [], [colors[len(colors)//2]]
        else:
            thresholds = [lo + (hi-lo)*i/len(colors) for i in range(1, len(colors))]
    cuts = list(map(float, thresholds))
    if (len(colors) != len(cuts)+1 or not all(map(isfinite, cuts))
            or cuts != sorted(set(cuts))):
        raise ValueError("Use ascending unique thresholds and one more color")
    labels = ["All values"]
    if cuts:
        labels = [f"Below {cuts[0]:g}"] + [f"[{a:g}, {b:g})" for a,b in zip(cuts,cuts[1:])]
        labels.append(f"≥ {cuts[-1]:g}")
    labels.append("No data")
    panels = list(data.groupby("gender", sort=False, observed=True))
    legend = max(165, 55 + 9*max(map(len, labels + [unit])))
    width = 396*len(panels) + legend
    height = max(419, 120+29*len(labels))
    doc = ET.Element("{http://www.w3.org/2000/svg}svg",
                     width=str(width), height=str(height), viewBox=f"0 0 {width} {height}")
    ET.SubElement(doc, "rect", width="100%", height="100%", fill="white")

    def label(x, y, text, size=14, anchor="middle"):
        ET.SubElement(doc, "text", x=str(x), y=str(y), fill="#191c2d", **{
            "font-family":"DejaVu Sans, sans-serif", "font-size":str(size),
            "text-anchor":anchor}).text = str(text)

    label(width/2, 31, title, 22)
    split = (len(panels)+1)//2
    x = split*396 + 12
    y = (height-29*len(labels))/2 + 22
    label(x, y-12, unit, anchor="start")
    for name, color in zip(labels, [*colors, "white"]):
        ET.SubElement(doc, "rect", x=str(x), y=str(y), width="29", height="29",
                      fill=color, stroke="#aaa", **{"stroke-width":".5"})
        label(x+39, y+20, name, anchor="start")
        y += 29

    for i, (gender, rows) in enumerate(panels):
        if gender not in mapping:
            raise ValueError(f"Provide a template for {gender!r}")
        root, shapes = _load(mapping[gender])
        for region, value in zip(rows.region, rows.value):
            if region not in shapes:
                raise ValueError(f"Unknown region {region!r} for {gender!r}")
            color = "white" if pd.isna(value) else colors[bisect_right(cuts, value)]
            for shape in shapes[region]:
                shape.set("fill", color)
                if "style" in shape.attrib:
                    shape.set("style", shape.get("style") + f";fill:{color}")
        left = i*396 + (legend if i >= split else 0)
        root.attrib.update(x=str(left), y="72", width="396", height="330")
        label(left+198, 60, gender, 16)
        doc.append(root)
    result = ET.tostring(doc, encoding="unicode")
    if output is not None:
        Path(output).write_text(result, encoding="utf-8")
    return result
