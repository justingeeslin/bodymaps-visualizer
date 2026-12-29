"""Build bilateral schematic lower limb territories from shared boundaries."""
from pathlib import Path


def territory(code, path):
    return f'<path data-region="{code}" d="{path}Z"><title>{code}</title></path>'


def view(back, female):
    hip, waist = (51, 36) if female else (45, 41)
    top = f'M0 35H{waist}Q{waist} 48 {hip-3} 60'
    if not back:
        shapes = [
            territory('L1', top + 'Q25 69 0 94'),
            territory('L2', f'M0 94Q25 69 {hip-3} 60Q{hip+6} 95 39 135Q23 117 4 105L2 97'),
            territory('L3', 'M4 105Q23 117 39 135Q35 160 36 176Q21 185 10 187Q9 148 4 105'),
            territory('L4', 'M10 187Q16 186 23 182C18 220 27 248 20 272L15 289Q9 285 13 273C17 243 3 218 10 187'),
            territory('L5', 'M23 182Q30 180 36 176Q44 201 35 228Q28 256 31 273L39 298Q41 308 16 309Q9 308 15 289L20 272C27 248 18 220 23 182'),
            territory('S1', 'M35 228Q35 252 36 273L45 296Q46 303 39 303L39 298L31 273Q28 256 35 228'),
        ]
        labels = [('L1', 60, 19), ('L2', 97, 27), ('L3', 148, 24),
                  ('L4', 213, 15), ('L5', 240, 27), ('S1', 287, 38)]
    else:
        shapes = [
            territory('L1', top + 'Q24 48 0 48'),
            territory('L2', f'M0 48Q24 48 {hip-3} 60Q{hip+5} 92 39 143C26 132 65 58 0 58'),
            territory('S1', 'M0 58C65 58 26 132 39 143L36 176Q20 219 26 278L32 293Q36 305 19 305L18 285Q20 211 10 187L8 149Q16 130 10 110C43 110 46 68 0 68'),
            territory('S2', 'M0 68C46 68 43 110 10 110L4 105L4 103C28 102 26 77 0 77'),
            territory('S3', 'M0 77C26 77 28 102 4 103L2 97L0 95Q15 89 0 84'),
            territory('S4/5', 'M0 84Q15 89 0 95'),
            territory('L3', 'M4 105L10 110Q16 130 8 149'),
            territory('L4', 'M10 187Q20 211 18 285L19 305Q8 305 13 282C17 249 3 218 10 187'),
            territory('L5', 'M36 176Q44 201 35 228Q30 255 35 278L32 293L26 278Q20 219 36 176'),
        ]
        labels = [('S4/5', 89, -4), ('S3', 98, -12), ('S2', 102, 22),
                  ('S1', 157, 24), ('L2', 76, 44), ('L5', 216, 30)]
    x = 96 if not back else 294
    parts = [f'<g transform="translate({x} 0)">']
    for direction in (-1, 1):
        parts.extend([f'<g transform="scale({direction} 1)">', *shapes, '</g>'])
    parts.append(f'<text y="20">{"Posterior" if back else "Anterior"}</text>')
    for code, y, point in labels:
        side = 1 if point > 0 else -1
        end = side * 62
        offset = {'S4/5': -12, 'S3': 13}.get(code, 0)
        parts.extend([f'<path fill="none" stroke="#66758b" d="M{point} {y}L{end} {y+offset}"/>',
                      f'<circle cx="{point}" cy="{y}" r="2" fill="#334560" stroke="white"/>',
                      f'<text x="{side*79}" y="{y+offset+4}">{code}</text>'])
    return '\n'.join(parts + ['</g>'])


for gender in ('male', 'female'):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 396 330" fill="white" stroke="#8391a7" stroke-width=".8" stroke-linejoin="round">',
           '<style>text.territory-label {fill:#253453;stroke:none;font:12px sans-serif;text-anchor:middle}</style>']
    for back in (False, True):
        svg.append(view(back, gender == 'female').replace('<text ', '<text class="territory-label" '))
    Path(f'bodymaps/templates/{gender}_dermatomes.svg').write_text('\n'.join(svg + ['</svg>']))
