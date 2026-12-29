"""Combine Zeagler's passive-touch bands and Kumar et al. (2023), Table 3."""
from pathlib import Path
import xml.etree.ElementTree as ET

import pandas as pd
from bodymaps import BLUES, TEMPLATES, render

# DOI 10.4103/amhs.amhs_65_23, p. 217. Gender columns are medians in cm.
# The mean ± SD column in Table 3 pools genders and is not used here.
KUMAR = pd.DataFrame([
    # code   female R/L    male R/L
    ("L1", 1.75, 1.95, 4.30, 3.70),
    ("L2", 2.25, 2.30, 4.10, 3.20),
    ("L3", 1.90, 1.95, 2.50, 3.10),
    ("L4", 1.27, 1.10, 2.70, 3.10),
    ("L5", 1.20, 1.30, 2.50, 2.70),
    ("S1", 0.95, 1.00, 2.90, 2.70),
    ("S2", 1.75, 1.45, 3.40, 3.60),
], columns=["region", "female_R", "female_L", "male_R", "male_L"])

# https://www.clintzeagler.com/wp-content/uploads/2017/08/passive-forpapers-1024x408.jpg
# Visual transcription, zero-based from darkest to lightest. Use dominant
# bands for coarse SVG shapes. White background is ambiguous, so leave it blank.
CUTS = [.15, .20, .28, .60, 1.20]
# Give the lightest band a visible tint to distinguish it from missing data.
COLORS = (*BLUES[:-1], "#e7e8ff")
ZEAGLER = pd.DataFrame([
    # view       region     male female
    ("front", "head",       4, 4),
    ("front", "face",       3, 3),
    ("front", "lips",       2, 2),
    ("front", "forearm",    3, 3),
    ("front", "hand",       2, 2),
    ("front", "fingers",    0, 0),
    ("back",  "forearm",    4, 4),
    ("back",  "hand",       3, 3),
    ("back",  "fingers",    3, 3),
    ("side",  "face",       3, 3),
    ("side",  "lips",       2, 2),
    ("side",  "forearm",    3, 3),
    ("side",  "hand",       2, 2),
    ("side",  "fingers",    0, 0),
    ("side",  "toes",       3, 3),
    ("side",  "heel",       4, 4),
], columns=["view", "region", "male", "female"])


def measurements():
    frames = []
    for gender in ("male", "female"):
        cm = KUMAR[[gender + "_R", gender + "_L"]].mean(axis=1)
        frames.append(pd.DataFrame(dict(region=KUMAR.region, gender=gender,
                                        cm=cm, value=cm / 2.54)))
    return pd.concat(frames, ignore_index=True)


def combine(panel, gender):
    """Fit rendered front/back territory paths into the whole-body drawing."""
    body = ET.parse(TEMPLATES[gender]).getroot()
    views = dict(zip(("front", "back"), panel.findall("{*}g"), strict=True))
    for group, name in zip(body, ("side", "front", "side", "back"), strict=True):
        for row in ZEAGLER[ZEAGLER.view == name].itertuples():
            for shape in group.findall(f".//*[@data-region='{row.region}']"):
                shape.set("fill", COLORS[getattr(row, gender)])
        if name == "side":
            continue
        # Replace pelvis through feet. Keep the arms in the foreground.
        for parent in list(group.iter()):
            for shape in list(parent):
                if shape.get("data-region") in {
                    "pelvis", "buttocks", "thigh", "knee", "calf", "shin",
                    "foot", "toes", "heel",
                }:
                    parent.remove(shape)
        # Match the waist at y=132 and feet at y=325 in draw.py.
        sx = 23 / 36 if gender == "female" else 29 / 41
        legs = ET.Element("g", transform=f"translate(0 132) scale({sx} .705) translate(0 -35)")
        legs.extend(views[name].findall("{*}g"))
        group.insert(0, legs)
    panel[:] = list(body)


def main(output_dir="."):
    output_dir = Path(output_dir)
    df = measurements()
    scale = dict(thresholds=CUTS, colors=COLORS, unit="Inches")
    render(df.assign(region="site:" + df.region), **scale,
           title="Kumar et al.   /   Sampling sites · average of side medians",
           output=output_dir / "touch_sites.svg")
    svg = render(df, **scale, title="Kumar et al.   /   Dermatome estimates · average of side medians",
                 output=output_dir / "touch_dermatomes.svg")
    doc = ET.fromstring(svg)
    for panel, gender in zip(doc.findall("{*}svg"), df.gender.unique(), strict=True):
        combine(panel, gender)
    doc.find("{*}text").text = "Passive touch and lower limb two-point discrimination"
    width = int(doc.get("width"))
    doc.set("height", "590")
    doc.set("viewBox", f"0 0 {width} 590")
    doc.find("{*}rect").set("height", "590")

    def label(x, y, text, size=13):
        ET.SubElement(doc, "text", x=str(x), y=str(y), fill="#253453", **{
            "text-anchor": "middle", "font-family": "DejaVu Sans", "font-size": str(size)
        }).text = text

    label(width/2, 426, "Kumar et al. (2023)   /   Two-point discrimination in cm   ·   Average of right and left medians", 16)
    for i, name in enumerate(["Region", "Male", "Female"]):
        label(94, 454 + 22*i, name)
    for i, row in enumerate(KUMAR.itertuples()):
        x = 221 + i*107
        label(x, 454, row.region)
        for j, gender in enumerate(("male", "female")):
            cm = df.loc[(df.region == row.region) & (df.gender == gender), "cm"].item()
            label(x, 476 + 22*j, f"{cm:.3f}".rstrip("0").rstrip("."))
    label(width/2, 536, "Zeagler   ·   Approximate passive-touch bands on the head, arms and profile feet.")
    label(width/2, 559, "Kumar et al., Table 3   ·   Site values converted to inches and extended across schematic front and back territories.")
    (output_dir / "touch.svg").write_text(ET.tostring(doc, encoding="unicode"), encoding="utf-8")


if __name__ == "__main__":
    main()
