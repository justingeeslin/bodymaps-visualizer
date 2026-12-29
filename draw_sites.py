"""Generate schematic lower-limb sampling diagrams for the experiment."""
from pathlib import Path


def label(x, y, text):
    return (f'<text x="{x}" y="{y}" text-anchor="middle" stroke="none" '
            f'fill="#253453" font-family="DejaVu Sans" font-size="12">{text}</text>')


def legs(x, back, female):
    hip = 48 if female else 43
    waist = 32 if female else 39
    half = f'''<path d="M0 37H{waist} C{waist} 52 {hip} 57 {hip} 89
    C{hip} 123 35 146 36 175 Q36 184 35 191
    C44 222 31 234 30 274 Q40 290 34 295 H13 Q8 293 13 274
    C14 240 1 230 9 192 Q7 182 8 176 C10 153 1 133 2 93 L0 89"/>
    <path fill="none" d="M12 179Q22 186 32 179"/>'''
    if back:
        half += '''<path fill="none" d="M0 62V89Q19 103 40 91"/>
        <ellipse data-region="S2" cx="22" cy="207" rx="10" ry="15"/>'''
    else:
        half += '''<path data-region="L1" d="M3 82 Q18 66 40 61 L42 72 Q20 77 6 94Z"/>
        <ellipse data-region="L2" cx="24" cy="108" rx="13" ry="16"/>
        <path data-region="L3" d="M10 141 Q25 142 19 170 L11 172Z"/>'''
    return (f'<g transform="translate({x} 0)">{half}<g transform="scale(-1 1)">{half}</g></g>'
            + label(x, 22, "Posterior" if back else "Anterior"))


def foot(y, sole):
    toes = ''.join(f'<ellipse cx="{x}" cy="{t}" rx="{r}" ry="{r+2}"/>'
                   for x,t,r in [(-24,10,9),(-7,9,6),(6,12,5),(17,17,5),(27,24,4)])
    sites = ('<ellipse data-region="S1" cx="24" cy="43" rx="7" ry="11"/>'
             if sole else '''<ellipse data-region="L4" cx="-15" cy="38" rx="6" ry="13"/>
             <path data-region="L5" d="M10 29Q20 30 24 36L18 58H8Z"/>''')
    return f'''<g transform="translate(329 {y}) scale({-1 if sole else 1} 1)">
    {toes}
    <path d="M-32 28Q-28 19 -9 20Q27 19 32 39C35 54 23 77 22 105
    C21 139 -21 138 -19 105C-11 74 -40 53 -32 28Z"/>
    {sites}</g>'''


for gender in ("male", "female"):
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 396 330" fill="white" stroke="#8391a7" stroke-width="0.9">']
    for x, back in [(59, False), (196, True)]:
        parts.append(legs(x, back, gender == "female"))
    parts.extend([label(329, 22, "Dorsal"), foot(32, False),
                  label(329, 184, "Plantar"), foot(194, True)])
    for code, x, y, end in [('L1',127,72,92), ('L2',127,108,98),
                             ('L3',127,156,80), ('S2',262,207,230),
                             ('L4',274,70,307), ('L5',379,76,352),
                             ('S1',268,237,297)]:
        start = x + (10 if end > x else -10)
        parts.extend([f'<path d="M{start} {y}H{end}"/>', label(x,y+4,code)])
    parts.append('</svg>')
    Path(f'bodymaps/templates/{gender}_sites.svg').write_text('\n'.join(parts))
