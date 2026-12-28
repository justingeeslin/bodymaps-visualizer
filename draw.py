"""Regenerate the bundled vector drawings."""
from pathlib import Path

def path(region, d):
    return f'<path data-region="{region}" d="{d}"/>\n'

def figure(female, back):
    shoulder, waist, hip = (29, 19, 31) if female else (38, 25, 29)
    s, w, h = shoulder, waist, hip
    half = path("neck","M0 35H9L10 45 16 49H0")
    half += path("chest" if not back else "upper_back",
                 f"M0 49H16Q{s+5} 51 {s} 66L{w+4} 94H0")
    half += path("abdomen" if not back else "lower_back",
                 f"M0 94H{w+4}Q{w-2} 114 {w+4} 132H0")
    half += path("pelvis" if not back else "buttocks",
                 f"M0 132H{w+4}Q{h+2} 148 {h} 166H2L0 164")
    half += path("thigh",f"M2 166H{h}C{h} 187 23 204 24 221H5Q2 202 2 166Z")
    half += path("knee","M5 221H24L23 239H5Q3 230 5 221Z")
    half += path("calf" if back else "shin","M5 239H23C29 256 20 279 19 302H8C10 277 0 257 5 239Z")
    half += path("foot","M8 302H19Q18 311 22 318H6Q9 312 8 302Z")
    half += path("toes" if not back else "heel","M6 318H22Q25 325 20 325H8Q4 325 6 318Z")
    arm = path("upper_arm","M-7 67Q-6 51 7 60Q13 65 11 81L9 113H-6Z")
    arm += path("forearm","M-6 113H9Q13 124 9 138L5 160H-6Q-10 125 -6 113Z")
    arm += path("hand","M-6 160H5Q6 165 15 173Q17 179 8 174L7 179H-7Z")
    arm += path("fingers","M-7 179H7L7 189Q5 193 4 189L3 182V195Q1 198 0 195L-1 183 -2 197Q-5 200 -5 196L-5 183 -7 193Q-10 195 -9 190Z")
    half += f'<g transform="translate({s-11} 0) rotate(-7)">{arm}</g>'
    out = half + f'<g transform="scale(-1 1)">{half}</g>'
    out += path("head","M-14 22C-20 -3 20 -3 14 22Q19 20 13 30Q8 43 0 42Q-8 43 -13 30Q-19 20 -14 22Z")
    if not back:
        out += path("face","M-11 17Q0 11 11 17Q12 38 0 40Q-12 38 -11 17Z")
        out += path("lips","M-5 32Q0 29 5 32Q0 37 -5 32Z")
    return out

def profile(female):
    chest = "Q28 84 13 94" if female else "Q20 78 15 94"
    out = path("neck","M-11 31L6 37 5 50H-17Z")
    out += path("head","M-11 38C-11 28 -25 15 -11 7Q6 -2 15 13L16 23 20 28H16L13 40H6Z")
    out += path("face","M15 13L16 23 20 28H16L13 40H8Q-1 14 15 13Z")
    out += path("lips","M12 32H16L15 35H12Z")
    out += path("upper_back","M-17 50H0V94H-20Q-26 67 -17 50Z")
    out += path("chest",f"M0 50H5L16 72{chest}H0Z")
    out += path("abdomen","M0 94H15Q14 106 17 132H0Z")
    out += path("lower_back","M0 94H-20Q-11 117 -18 132H0Z")
    out += path("buttocks","M0 132H-18Q-33 157 -19 166H0Z")
    out += path("pelvis","M0 132H17L18 166H0Z")
    out += path("thigh","M-19 166H18Q22 183 8 221H-12Z")
    out += path("knee","M-12 221H8Q12 233 6 239H-13Z")
    out += path("calf","M-13 239H-4V302H-12Q-12 287 -19 265Q-21 253 -13 239Z")
    out += path("shin","M-4 239H6L1 302H-4Z")
    out += path("foot","M-12 302H1Q2 313 21 317V325H-10Z")
    out += path("heel","M-12 302L-10 325Q-18 325 -12 302Z")
    out += path("toes","M21 317Q35 322 27 325H21Z")
    out += path("upper_arm","M-17 72C-21 52 6 51 3 71L-2 112H-16Z")
    out += path("forearm","M-16 112H-2Q1 121 1 139L4 160H-6Z")
    out += path("hand","M-6 160H4L10 178H-3Z")
    return out + path("fingers","M-3 178H10L10 188Q8 190 6 184L6 197Q3 202 0 192Z")

for female, name in enumerate(["male", "female"]):
    views = [profile(female), figure(female, False), profile(female), figure(female, True)]
    svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 396 330" fill="white" stroke="#969aa3" stroke-width=".55" stroke-linejoin="round">\n'
    for i, (x, view) in enumerate(zip([30, 128, 225, 327], views)):
        svg += f'<g transform="translate({x} 0) scale({-1 if i==2 else 1} 1)">{view}</g>\n'
    Path(f"bodymaps/templates/{name}.svg").write_text(svg + '</svg>')
