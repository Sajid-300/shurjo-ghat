"""Tiny SVG helper used by the circuit-diagram scripts (no dependencies)."""
from xml.sax.saxutils import escape

RED, BLK, BLU, GRN, ORG, GRY, INK = "#c0272d", "#111111", "#1f5fbf", "#1c8a4a", "#d9730d", "#6b7280", "#1b1f24"
FONT = "DejaVu Sans, Arial, sans-serif"


class Svg:
    def __init__(self, w, h, title, subtitle):
        self.w, self.h = w, h
        self.o = []
        self.o.append(f'<rect x="0" y="0" width="{w}" height="{h}" fill="#ffffff"/>')
        self.o.append(f'<rect x="12" y="12" width="{w-24}" height="{h-24}" fill="none" stroke="{INK}" stroke-width="2"/>')
        self.text(36, 56, title, 28, bold=True)
        self.text(36, 84, subtitle, 15, fill=GRY)

    # -- primitives -------------------------------------------------
    def text(self, x, y, s, size=14, bold=False, fill=INK, anchor="start", italic=False):
        w = ' font-weight="700"' if bold else ""
        i = ' font-style="italic"' if italic else ""
        self.o.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"{w}{i}>{escape(s)}</text>')

    def lines(self, x, y, rows, size=13, lead=17, bold_first=False, fill=INK, anchor="start"):
        for k, r in enumerate(rows):
            self.text(x, y + k * lead, r, size, bold=(bold_first and k == 0), fill=fill, anchor=anchor)

    def box(self, x, y, w, h, rows, fill="#f4f6f8", stroke=INK, size=13, title_size=14, dash=None, anchor_center=True, sw=1.8):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
        n = len(rows)
        lead = size + 4
        tot = title_size + (n - 1) * lead + (3 if n > 1 else 0)
        yy = y + h / 2 - tot / 2 + title_size - 3
        for k, r in enumerate(rows):
            if k == 0:
                self.text(x + w / 2, yy, r, title_size, bold=True, anchor="middle")
            else:
                self.text(x + w / 2, yy + 3 + (k) * lead - (lead - title_size) + 0, r, size, anchor="middle")

    def wire(self, pts, color=BLK, w=3, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        p = " ".join(f"{x},{y}" for x, y in pts)
        self.o.append(f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linejoin="round"{d}/>')

    def dot(self, x, y, color=BLK, r=5):
        self.o.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')

    def tag(self, x, y, label, color=BLU):
        self.o.append(f'<circle cx="{x}" cy="{y}" r="13" fill="#fff" stroke="{color}" stroke-width="2"/>')
        self.text(x, y + 5, label, 14, bold=True, fill=color, anchor="middle")

    def fuse(self, x, y, horizontal=True, label=None, color=RED):
        if horizontal:
            self.o.append(f'<rect x="{x-14}" y="{y-7}" width="28" height="14" fill="#fff" stroke="{INK}" stroke-width="1.8"/>')
            self.o.append(f'<line x1="{x-14}" y1="{y}" x2="{x+14}" y2="{y}" stroke="{INK}" stroke-width="1.6"/>')
            if label:
                self.text(x, y - 12, label, 12, anchor="middle")
        else:
            self.o.append(f'<rect x="{x-7}" y="{y-14}" width="14" height="28" fill="#fff" stroke="{INK}" stroke-width="1.8"/>')
            self.o.append(f'<line x1="{x}" y1="{y-14}" x2="{x}" y2="{y+14}" stroke="{INK}" stroke-width="1.6"/>')
            if label:
                self.text(x + 12, y + 4, label, 12)

    def raw(self, s):
        self.o.append(s)

    def save(self, path):
        body = "\n".join(self.o)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
               f'viewBox="0 0 {self.w} {self.h}" font-family="{FONT}">\n{body}\n</svg>\n')
        with open(path, "w", encoding="utf-8") as f:
            f.write(svg)
