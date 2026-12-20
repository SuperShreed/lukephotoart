"""Small toolkit for building outlined (path-only) logo SVGs from OFL fonts.

Fonts are shaped with HarfBuzz (kerning included) and drawn with fontTools,
so the resulting SVG needs no web font and renders identically everywhere.
"""
import io
import math

import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont


def fmt(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


class Face:
    def __init__(self, path, loc=None):
        tt = TTFont(path)
        if loc and "fvar" in tt:
            tt = instantiateVariableFont(tt, loc)
        tt.flavor = None
        buf = io.BytesIO()
        tt.save(buf)
        data = buf.getvalue()
        self.tt = TTFont(io.BytesIO(data))
        self.gs = self.tt.getGlyphSet()
        self.upm = self.tt["head"].unitsPerEm
        self.order = self.tt.getGlyphOrder()
        self.hbfont = hb.Font(hb.Face(data))
        os2 = self.tt["OS/2"]
        self.cap = getattr(os2, "sCapHeight", 0) or self.bounds("H")[3]
        self.xh = getattr(os2, "sxHeight", 0) or self.bounds("x")[3]

    def gname(self, ch):
        return self.tt.getBestCmap()[ord(ch)]

    def bounds(self, name_or_char):
        name = name_or_char if name_or_char in self.gs else self.gname(name_or_char)
        bp = BoundsPen(self.gs)
        self.gs[name].draw(bp)
        return bp.bounds

    def shape(self, text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hbfont, buf, {"kern": True, "liga": False})
        return [(self.order[i.codepoint], p.x_offset, p.y_offset, p.x_advance)
                for i, p in zip(buf.glyph_infos, buf.glyph_positions)]


class Run:
    """A line of outlined text. Coordinates are SVG px, y grows downwards."""

    def __init__(self, face, text, size, tracking_em=0.0, skip=(), space_scale=1.0):
        self.face, self.text, self.size = face, text, size
        self.space_scale = space_scale
        self.s = size / face.upm
        self.glyphs = face.shape(text)
        self.tracking = tracking_em * face.upm
        self.skip = set(skip)  # indexes of glyphs to measure but not draw

    def layout(self, ox=0.0, baseline=0.0):
        """Return list of (name, x_px, y_px, ink_bbox_px or None)."""
        out, pen = [], 0.0
        n = len(self.glyphs)
        for i, (name, dx, dy, adv) in enumerate(self.glyphs):
            gx = ox + (pen + dx) * self.s
            gy = baseline - dy * self.s
            b = self.face.bounds(name)
            ink = None
            if b:
                ink = (gx + b[0] * self.s, gy - b[3] * self.s, gx + b[2] * self.s, gy - b[1] * self.s)
            out.append((i, name, gx, gy, ink))
            if name == "space":
                adv *= self.space_scale
            pen += adv + (self.tracking if i < n - 1 else 0)
        return out

    def ink(self, ox=0.0, baseline=0.0, which=None):
        boxes = [g[4] for g in self.layout(ox, baseline) if g[4] and (which is None or g[0] in which)]
        return (min(b[0] for b in boxes), min(b[1] for b in boxes),
                max(b[2] for b in boxes), max(b[3] for b in boxes))

    def path(self, ox=0.0, baseline=0.0):
        parts = []
        for i, name, gx, gy, ink in self.layout(ox, baseline):
            if i in self.skip or not ink:
                continue
            pen = SVGPathPen(self.face.gs, ntos=fmt)
            self.face.gs[name].draw(TransformPen(pen, (self.s, 0, 0, -self.s, gx, gy)))
            parts.append(pen.getCommands())
        return " ".join(parts)

    def glyph_ink(self, index, ox=0.0, baseline=0.0):
        for i, name, gx, gy, ink in self.layout(ox, baseline):
            if i == index:
                return ink
        raise IndexError(index)

    def fit_tracking(self, target_width):
        """Set tracking so the ink width equals target_width (px)."""
        self.tracking = 0
        x0, _, x1, _ = self.ink()
        gaps = len(self.glyphs) - 1
        self.tracking = (target_width - (x1 - x0)) / (gaps * self.s)
        return self.tracking / self.face.upm


def corner(x, y, arm, dx, dy):
    """An L-shaped viewfinder corner whose outer point is (x, y); dx/dy = +1/-1 direction of arms."""
    return f"M{fmt(x + dx * arm)} {fmt(y)} H{fmt(x)} V{fmt(y + dy * arm)}"


class SVG:
    def __init__(self):
        self.items = []  # (kind, markup, bbox)

    def add_path(self, d, bbox, fill="currentColor", boost=0.0):
        """boost > 0: obrys w kolorze wypełnienia – pogrubia cienkie kreski (wersje do małych rozmiarów)."""
        if boost:
            self.items.append(f'<path d="{d}" fill="{fill}" stroke="{fill}" stroke-width="{fmt(boost)}" stroke-linejoin="round"/>')
            h = boost / 2
            bbox = (bbox[0] - h, bbox[1] - h, bbox[2] + h, bbox[3] + h)
        else:
            self.items.append(f'<path d="{d}" fill="{fill}"/>')
        self._grow(bbox)

    def add_stroke(self, d, bbox, width, color="currentColor", cap="square"):
        self.items.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{fmt(width)}" stroke-linecap="{cap}"/>')
        h = width / 2
        self._grow((bbox[0] - h, bbox[1] - h, bbox[2] + h, bbox[3] + h))

    def add_circle(self, cx, cy, r, fill="DOT", stroke=None, width=0):
        if stroke:
            self.items.append(f'<circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(r)}" fill="none" stroke="{stroke}" stroke-width="{fmt(width)}"/>')
            r += width / 2
        else:
            self.items.append(f'<circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(r)}" fill="{fill}"/>')
        self._grow((cx - r, cy - r, cx + r, cy + r))

    def _grow(self, b):
        if not hasattr(self, "box"):
            self.box = list(b)
        else:
            self.box = [min(self.box[0], b[0]), min(self.box[1], b[1]), max(self.box[2], b[2]), max(self.box[3], b[3])]

    def render(self, pad=0.0, square=False, box=None, title=None):
        x0, y0, x1, y1 = box or self.box
        x0, y0, x1, y1 = x0 - pad, y0 - pad, x1 + pad, y1 + pad
        w, h = x1 - x0, y1 - y0
        if square:
            side = max(w, h)
            x0 -= (side - w) / 2
            y0 -= (side - h) / 2
            w = h = side
        vb = f"{fmt(x0)} {fmt(y0)} {fmt(w)} {fmt(h)}"
        t = f"<title>{title}</title>" if title else ""
        body = "".join(self.items)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">{t}{body}</svg>', (w, h))
