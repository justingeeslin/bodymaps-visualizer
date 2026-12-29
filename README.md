# pandas-bodymaps

See the [interactive notebook](examples/bodymaps.ipynb) for a worked example with inline output.

Draw four views per gender with one shared scale. The original SVG drawings
are schematic. The example uses invented measurements for illustration.

![Example](examples/touch.png)

Install from the project directory with `python -m pip install .` (Python 3.10+).
Run `python examples/touch.py` to create the original `touch.svg` and a [lower limb detail](examples/touch_sites.svg) (`touch_sites.svg`) using the same illustrative scale in inches.

```python
import pandas as pd
from bodymaps import regions, render

print(regions("female"))
df = pd.DataFrame({
    "gender": ["female", "male", "female", "male"],
    "region": ["hand", "hand", "forearm", "forearm"],
    "value": [0.21, 0.17, 0.45, 0.69],
})
svg = render(df, title="Touch sensitivity", unit="Inches",
             thresholds=[.15, .2, .28, .6, 1.2], output="map.svg")
```

Use one row per gender and region. For repeated measurements, choose an
aggregation such as `df.groupby(["gender","region"], as_index=False).value.mean()`.
Missing values and omitted regions are white on the included drawings.
The same region covers both sides and all applicable views. Panels follow
first appearance. Display the return value with `IPython.display.SVG(svg)`.

By default six equal-width bins span all observed values, darkest first.
A constant dataset uses one color. For comparisons across files, specify
the same increasing thresholds in each call. A threshold starts the next
bin, so [0.2, 0.28) includes 0.2 and excludes 0.28. Supply one more CSS
color than thresholds. Use `colors=bodymaps.BLUES[::-1]` after importing
bodymaps to make high values darker.

## Other gender labels and custom drawings

Pass a complete mapping such as
`templates={"Women":"female", "Men":"male", "Nonbinary":"neutral.svg"}`.
Any group can use any drawing. No identity or anatomy is inferred.

Use trusted, self-contained SVG files with a viewBox. Give each white
shape a data-region attribute or a unique id. Reuse data-region across
views or distinguish left_hand and right_hand. For example:

```xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 200">
  <circle data-region="head" cx="50" cy="25" r="20" fill="white" stroke="gray"/>
</svg>
```

Use simple paths or shapes without stylesheets, external references or
scripts. Unspecified shapes retain their original styling. Keep IDs unique
across templates. A single outline needs subdivision before individual
regions can be colored. Run `python draw.py` to regenerate bundled templates
and `python -m unittest discover -s tests` to test.

## Lower limb experiment

![Illustrative sampling sites](examples/sites.svg)

Use the same `gender`, `region`, and `value` columns as above. Any subset
of these case-sensitive codes automatically selects the lower limb drawings.
See [the runnable example](examples/sites.py) for synthetic scores.

| Code | Experiment site |
|---|---|
| L1 | Proximal thigh near the hip girdle and groin |
| L2 | Proximal anterior thigh |
| L3 | Distal medial thigh |
| L4 | Dorsal interspace between metatarsals 1 and 2 |
| L5 | Dorsal interspaces spanning metatarsals 3 through 5 |
| S1 | Plantar surface over the fifth metatarsal |
| S2 | Posterior thigh, centered on the upper half |

These marks approximate sampling locations. Their outlines do not define
dermatome boundaries. S2 is assumed to be on the posterior thigh for these
measurements. Each value represents a site without laterality. The diagrams
repeat leg sites on both sides and show a representative right foot from
above and below. Render whole-body regions in a separate call.

Use `regions("female_sites")` or `regions("male_sites")` to list codes.
To adjust the placements, edit `draw_sites.py` and run it from the project root.
