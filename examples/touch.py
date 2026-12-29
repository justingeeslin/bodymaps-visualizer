import pandas as pd
from bodymaps import render

# Illustrative values only.
df = pd.DataFrame({
    "region": ["face", "lips", "forearm", "hand", "fingers", "toes", "heel"],
    "male": [.38, .16, .58, .23, .12, .46, .86],
    "female": [.49, .24, .75, .26, .17, .61, .94],
}).melt("region", var_name="gender")

# Synthetic thresholds in inches for the additional sampling sites.
sites = pd.DataFrame({
    "region": ["L1", "L2", "L3", "L4", "L5", "S1", "S2"],
    "male": [.34, .68, .52, .23, .37, .18, .82],
    "female": [.25, .56, .63, .19, .29, .14, .58],
}).melt("region", var_name="gender")

scale = dict(thresholds=[.15, .2, .28, .6, 1.2], unit="Inches")
render(df, **scale, title="BODY MAP   —   SENSITIVITY TO PASSIVE TOUCH",
       output="touch.svg")
render(sites.assign(region="site:" + sites.region), **scale, title="LOWER LIMB   —   SENSITIVITY TO PASSIVE TOUCH",
       output="touch_sites.svg")

# Illustrate territory shading with the same synthetic scores.
render(sites, **scale, title="LOWER LIMB   —   DERMATOMES",
       output="touch_dermatomes.svg")
