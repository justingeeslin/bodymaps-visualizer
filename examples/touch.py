import pandas as pd
from bodymaps import render

# Illustrative values only.
df = pd.DataFrame({
    "region": ["face", "lips", "forearm", "hand", "fingers", "toes", "heel"],
    "male": [.38, .16, .58, .23, .12, .46, .86],
    "female": [.49, .24, .75, .26, .17, .61, .94],
}).melt("region", var_name="gender")

render(df, thresholds=[.15, .2, .28, .6, 1.2], unit="Inches",
       title="BODY MAP   —   SENSITIVITY TO PASSIVE TOUCH", output="touch.svg")
