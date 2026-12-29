"""Illustrative scores only. Replace with measured values."""
import pandas as pd
from bodymaps import render

df = pd.DataFrame({
    "region": ["L1", "L2", "L3", "L4", "L5", "S1", "S2"],
    "male": [1, 3, 5, 2, 4, 3, 2],
    "female": [3, 2, 4, 1, 3, 5, 4],
}).melt("region", var_name="gender")

df["region"] = "site:" + df["region"]
render(df, thresholds=[2, 3, 4, 5, 6], unit="Example score",
       title="Lower limb sampling sites", output="sites.svg")
