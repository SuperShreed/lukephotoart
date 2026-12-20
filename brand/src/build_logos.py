"""Builds the refined Luke Photo Art logo options as outlined SVGs.

Usage: python3 -I build_logos.py <out_dir>
Writes one SVG per variant (dot colour left as the literal DOT placeholder
when the name ends in .tpl.svg, else filled with the default red).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from logokit import Face, Run, SVG, corner, fmt  # noqa: E402

F = "/home/claude/lpa/fontpkgs/"
IS_IT = F + "fontsource-instrument-serif-5.3.1/package/files/instrument-serif-latin-400-italic.woff2"
BM_IT = F + "fontsource-variable-bodoni-moda-5.3.1/package/files/bodoni-moda-latin-opsz-italic.woff2"
SG = F + "fontsource-variable-schibsted-grotesk-5.3.1/package/files/schibsted-grotesk-latin-wght-normal.woff2"

serif = Face(IS_IT)
bodoni = Face(BM_IT, {"wght": 440, "opsz": 30})
caps_face = Face(SG, {"wght": 560})
word_face = Face(SG, {"wght": 520})


def dot_from_period(run, idx, ox=0, baseline=0, grow=1.1):
    x0, y0, x1, y1 = run.glyph_ink(idx, ox, baseline)
    d = max(x1 - x0, y1 - y0) * grow
    return (x0 + x1) / 2, y1 - d / 2, d / 2  # sit the round dot on the baseline


# ---------- Option 1: "Luke." with a round full stop -------------------------

def kropka_stacked(face=serif, S=200, caps_ratio=0.18, gap_ratio=0.23):
    svg = SVG()
    word = Run(face, "Luke.", S, skip={4})
    letters = word.ink(which={0, 1, 2, 3})
    svg.add_path(word.path(), letters)
    cx, cy, r = dot_from_period(word, 4, grow=1.04)
    svg.add_circle(cx, cy, r)
    caps = Run(caps_face, "PHOTO ART", S * caps_ratio, space_scale=0.35)
    t = caps.fit_tracking(letters[2] - letters[0])
    print("kropka caps tracking em:", round(t, 3))
    cap_h = caps_face.cap * caps.s
    base = gap_ratio * S + cap_h
    cx0 = caps.ink()[0]
    ox = letters[0] - cx0
    svg.add_path(caps.path(ox, base), caps.ink(ox, base))
    return svg


def kropka_horizontal(face=serif, S=100, caps_ratio=0.25, track=0.2):
    svg = SVG()
    word = Run(face, "Luke.", S, skip={4})
    letters = word.ink(which={0, 1, 2, 3})
    svg.add_path(word.path(), letters)
    cx, cy, r = dot_from_period(word, 4)
    svg.add_circle(cx, cy, r)
    caps = Run(caps_face, "PHOTO ART", S * caps_ratio, tracking_em=track)
    ox = cx + r + 0.2 * S - caps.ink()[0]
    svg.add_path(caps.path(ox, 0), caps.ink(ox, 0))
    return svg


def kropka_mono(face=serif, D=200, ring=True):
    svg = SVG()
    S = D * 0.74
    word = Run(face, "L.", S, skip={1})
    ink_l = word.ink(which={0})
    cx, cy, r = dot_from_period(word, 1, grow=1.18)
    gx0, gy0, gx1, gy1 = ink_l[0], ink_l[1], cx + r, ink_l[3]
    # optical centre: centre of the L+dot group, nudged a touch left for the italic lean
    ox = -(gx0 + gx1) / 2 - D * 0.015
    oy = -(gy0 + gy1) / 2 + D * 0.01
    svg.add_path(word.path(ox, oy), (ink_l[0] + ox, ink_l[1] + oy, ink_l[2] + ox, ink_l[3] + oy))
    svg.add_circle(cx + ox, cy + oy, r)
    if ring:
        svg.add_circle(0, 0, D / 2 - D * 0.012, stroke="currentColor", width=D * 0.012)
    return svg


# ---------- Option 2: "Kadr" – the name in a viewfinder ----------------------

def kadr_word(face=serif, S=180, stroke_ratio=0.026, with_caps=True,
              pad=(0.17, 0.15, 0.15), arm_ratio=0.2, dot_ratio=0.045, boost=0.0):
    svg = SVG()
    word = Run(face, "Luke", S)
    x0, y0, x1, y1 = word.ink()
    svg.add_path(word.path(), (x0, y0, x1, y1), boost=boost * S)
    px, pt, pb = (k * S for k in pad)
    fx0, fy0, fx1, fy1 = x0 - px, y0 - pt, x1 + px, y1 + pb
    arm, w = arm_ratio * S, stroke_ratio * S
    d = corner(fx0, fy0, arm, 1, 1) + " " + corner(fx1, fy1, arm, -1, -1)
    svg.add_stroke(d, (fx0, fy0, fx1, fy1), w)
    r = dot_ratio * S
    svg.add_circle(fx1 - r, fy0 + r, r)
    if with_caps:
        caps = Run(caps_face, "PHOTO ART", S * 0.18, space_scale=0.35)
        print("kadr caps tracking em:", round(caps.fit_tracking(x1 - x0), 3))
        cap_h = caps_face.cap * caps.s
        base = fy1 + 0.2 * S + cap_h
        ci = caps.ink()
        ox = (fx0 + fx1) / 2 - (ci[0] + ci[2]) / 2
        svg.add_path(caps.path(ox, base), caps.ink(ox, base))
    return svg


def kadr_horizontal(face=serif, S=100, stroke_ratio=0.034, caps_ratio=0.25, track=0.2, gap=0.22, **frame):
    svg = kadr_word(face, S, stroke_ratio, with_caps=False, **frame)
    fx1 = svg.box[2]
    caps = Run(caps_face, "PHOTO ART", S * caps_ratio, tracking_em=track)
    base = 0
    ox = fx1 + gap * S - caps.ink()[0]
    svg.add_path(caps.path(ox, base), caps.ink(ox, base))
    return svg


def kadr_mono(face=serif, D=200, stroke_ratio=0.036, s_ratio=0.74, arm_ratio=0.24, dot_ratio=0.06, boost=0.0):
    svg = SVG()
    S = D * s_ratio
    word = Run(face, "L", S)
    x0, y0, x1, y1 = word.ink()
    ox, oy = -(x0 + x1) / 2 - D * 0.01, -(y0 + y1) / 2
    svg.add_path(word.path(ox, oy), (x0 + ox, y0 + oy, x1 + ox, y1 + oy), boost=boost * S)
    h = D / 2 - D * stroke_ratio
    arm, w = D * arm_ratio, D * stroke_ratio
    d = corner(-h, -h, arm, 1, 1) + " " + corner(h, h, arm, -1, -1)
    svg.add_stroke(d, (-h, -h, h, h), w)
    r = D * dot_ratio
    svg.add_circle(h - r - w / 2, -h + r + w / 2, r)
    return svg


# ---------- Option 3: "Trójpodział" – frame + focus point on the thirds -------

def thirds_symbol(D=200, stroke_ratio=0.045, arm_ratio=0.24, r_ratio=0.07, offset=(0, 0)):
    svg = SVG()
    ox, oy = offset
    w = D * stroke_ratio
    h = D / 2 - w / 2
    arm = D * arm_ratio
    d = " ".join([
        corner(ox - h, oy - h, arm, 1, 1), corner(ox + h, oy - h, arm, -1, 1),
        corner(ox - h, oy + h, arm, 1, -1), corner(ox + h, oy + h, arm, -1, -1),
    ])
    svg.add_stroke(d, (ox - h, oy - h, ox + h, oy + h), w)
    svg.add_circle(ox - D / 2 + D * 2 / 3, oy - D / 2 + D / 3, D * r_ratio)
    return svg


def thirds_horizontal(S=100):
    word = Run(word_face, "luke photo art", S, tracking_em=-0.012)
    x0, y0, x1, y1 = word.ink()
    asc = word_face.bounds("l")[3] * word.s
    D = asc * 1.18
    cy = -asc / 2
    svg = thirds_symbol(D, offset=(D / 2, cy))
    ox = D + 0.28 * S - x0
    svg.add_path(word.path(ox, 0), (x0 + ox, y0, x1 + ox, y1))
    return svg


def thirds_stacked(S=100):
    word = Run(word_face, "luke photo art", S, tracking_em=-0.012)
    x0, y0, x1, y1 = word.ink()
    D = 2.1 * S
    svg = thirds_symbol(D, offset=((x0 + x1) / 2, y0 - 0.4 * S - D / 2))
    svg.add_path(word.path(), (x0, y0, x1, y1))
    return svg


VARIANTS = {
    "kropka-stacked": lambda: kropka_stacked(),
    "kropka-horizontal": lambda: kropka_horizontal(),
    "kropka-mono": lambda: kropka_mono(),
    "kropka-mono-noring": lambda: kropka_mono(ring=False),
    "kropka-bodoni-stacked": lambda: kropka_stacked(bodoni),
    "kadr-stacked": lambda: kadr_word(),
    "kadr-horizontal": lambda: kadr_horizontal(),
    "kadr-mono": lambda: kadr_mono(),
    # wersje do małych rozmiarów: grubsze narożniki, większa kropka, większy napis
    # i lekko pogrubione cienkie kreski liter (boost), żeby na ekranie wyglądały płynnie
    "kadr-small": lambda: kadr_horizontal(stroke_ratio=0.05, caps_ratio=0.31, track=0.15, gap=0.2,
                                          pad=(0.14, 0.12, 0.12), arm_ratio=0.22, dot_ratio=0.065,
                                          boost=0.009),
    "kadr-icon": lambda: kadr_mono(stroke_ratio=0.06, s_ratio=0.8, arm_ratio=0.27, dot_ratio=0.085,
                                   boost=0.015),
    "thirds-stacked": lambda: thirds_stacked(),
    "thirds-horizontal": lambda: thirds_horizontal(),
    "thirds-mono": lambda: thirds_symbol(),
}


def build(out_dir, dot="#A62C34"):
    os.makedirs(out_dir, exist_ok=True)
    meta = {}
    for name, fn in VARIANTS.items():
        svg, (w, h) = fn().render(pad=0, square=name.endswith(("mono", "noring", "icon")),
                                  title="Luke Photo Art")
        with open(os.path.join(out_dir, name + ".tpl.svg"), "w") as f:
            f.write(svg)
        with open(os.path.join(out_dir, name + ".svg"), "w") as f:
            f.write(svg.replace('"DOT"', f'"{dot}"'))
        meta[name] = {"w": round(w, 2), "h": round(h, 2)}
    with open(os.path.join(out_dir, "meta.json"), "w") as f:
        json.dump(meta, f, indent=1)
    return meta


if __name__ == "__main__":
    print(json.dumps(build(sys.argv[1]), indent=1))
