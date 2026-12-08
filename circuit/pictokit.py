"""Illustrated-diagram toolkit for the pictorial boat wiring sheet (SG-E1).

Pure Python, no dependencies. Provides:
  * Canvas: layered SVG builder with gradients, text, tags and a wire router that draws hop-over arcs automatically
    wherever a vertical wire crosses a horizontal wire without a junction.
  * Component drawings (solar module, MPPT, battery pack, fuse, shunt, breaker, isolator, controller, motor, ...).
    Every drawing is an ORIGINAL vector illustration of the component's usual form factor; none is copied from a vendor.
  * slot(): if a file circuit/components/<name>.svg|png|jpg exists, it is embedded instead of the drawing. This is the
    hook for real product photos you have the right to use (see circuit/COMPONENTS.md).
"""
import base64, os
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
NAVY, INK, GRY, LGRY = "#1f3a6e", "#1b1f24", "#5b6470", "#9aa3ad"
C = dict(pos="#d62828", neg="#1d2125", u="#f2b705", v="#2e9e3b", w="#1e6fb8", aux="#f08c1a", sig="#8e44ad",
         data="#e0457b", cyan="#1fb5c4", hall="#8a8f98", pv="#d62828")
SERIF = "DejaVu Serif, Georgia, 'Times New Roman', serif"
SANS = "DejaVu Sans, Arial, sans-serif"

DEFS = """
<defs>
 <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#e7ebf0" stroke-width="1"/></pattern>
 <linearGradient id="gMetal" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e6e9ee"/><stop offset="1" stop-color="#9ea6b0"/></linearGradient>
 <linearGradient id="gMetalH" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#aab1ba"/><stop offset=".45" stop-color="#eef0f3"/><stop offset="1" stop-color="#8d95a0"/></linearGradient>
 <linearGradient id="gPV" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2f58a8"/><stop offset="1" stop-color="#14306c"/></linearGradient>
 <linearGradient id="gGreen" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3b8658"/><stop offset="1" stop-color="#1d4d31"/></linearGradient>
 <linearGradient id="gDark" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a3f47"/><stop offset="1" stop-color="#15181c"/></linearGradient>
 <linearGradient id="gSlate" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4b5a70"/><stop offset="1" stop-color="#2a3546"/></linearGradient>
 <linearGradient id="gOrange" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6b21a"/><stop offset="1" stop-color="#de8a00"/></linearGradient>
 <linearGradient id="gRed" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d8423c"/><stop offset="1" stop-color="#a1221e"/></linearGradient>
 <linearGradient id="gBrass" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#9c6a2b"/><stop offset=".5" stop-color="#e2b062"/><stop offset="1" stop-color="#8a5a22"/></linearGradient>
 <linearGradient id="gCyl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8c96a3"/><stop offset=".35" stop-color="#d7dce2"/><stop offset="1" stop-color="#5d6672"/></linearGradient>
 <linearGradient id="gTan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ead9b6"/><stop offset="1" stop-color="#c8aa72"/></linearGradient>
 <linearGradient id="gBlueBoard" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a56b0"/><stop offset="1" stop-color="#173877"/></linearGradient>
 <linearGradient id="gGreenBoard" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#15856b"/><stop offset="1" stop-color="#0b5644"/></linearGradient>
 <filter id="shadow" x="-10%" y="-10%" width="125%" height="125%"><feDropShadow dx="2" dy="4" stdDeviation="3" flood-color="#000" flood-opacity=".22"/></filter>
</defs>"""


def _dark(c):
    return "#000"


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.back, self.parts, self.front = [], [], []
        self.wires, self.dots, self.terms = [], [], []

    # ---------------------------------------------------------------- text
    def text(self, x, y, s, size=16, bold=False, fill=INK, anchor="start", italic=False, serif=False, layer="front", spacing=None, halo=False):
        fam = f' font-family="{SERIF}"' if serif else ""
        b = ' font-weight="700"' if bold else ""
        i = ' font-style="italic"' if italic else ""
        sp = f' letter-spacing="{spacing}"' if spacing else ""
        h = ' stroke="#fff" stroke-width="5" stroke-linejoin="round" paint-order="stroke"' if halo else ""
        el = f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"{fam}{b}{i}{sp}{h}>{escape(s)}</text>'
        getattr(self, layer).append(el)

    def label(self, cx, y, title, sub=None, size=24):
        """Component heading in the style of the reference sheet: bold serif title, grey sans subtitle."""
        self.text(cx, y, title, size, bold=True, serif=True, anchor="middle")
        if sub:
            self.text(cx, y + 24, sub, 16, fill=GRY, anchor="middle", serif=True)

    def tag(self, x, y, n, color=NAVY):
        self.front.append(f'<circle cx="{x}" cy="{y}" r="16" fill="{color}" stroke="#fff" stroke-width="2.5"/>')
        self.front.append(f'<text x="{x}" y="{y+6}" font-size="17" font-weight="700" fill="#fff" text-anchor="middle">{n}</text>')

    def zone(self, x, y, w, h, color, title=None, fill="none", dash="12 8"):
        self.back.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{fill}" stroke="{color}" stroke-width="3" stroke-dasharray="{dash}"/>')
        if title:
            self.back.append(f'<text x="{x+18}" y="{y+30}" font-size="20" font-weight="700" fill="{color}" font-family="{SERIF}">{escape(title)}</text>')

    def add(self, svg):
        self.parts.append(svg)

    def dot(self, x, y, color=INK, r=7):
        self.dots.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}" stroke="#fff" stroke-width="2"/>')

    def terminal(self, x, y, color, r=8):
        self.terms.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#c9ced6" stroke="#6b7280" stroke-width="2"/>'
                          f'<circle cx="{x}" cy="{y}" r="{r-4}" fill="{color}"/>')

    # ---------------------------------------------------------------- wires
    def wire(self, pts, color, width=7, dash=None, name=None):
        self.wires.append(dict(pts=pts, color=color, width=width, dash=dash, name=name))

    def _crossings(self, wi, si):
        """Hop positions (y values) on vertical segment si of wire wi where it crosses horizontal wire segments of others."""
        pts = self.wires[wi]["pts"]
        (x0, y0), (x1, y1) = pts[si], pts[si + 1]
        hops = []
        for wj, w in enumerate(self.wires):
            if wj == wi:
                continue
            for sj in range(len(w["pts"]) - 1):
                (a0, b0), (a1, b1) = w["pts"][sj], w["pts"][sj + 1]
                if b0 != b1:
                    continue
                lo, hi = sorted((a0, a1))
                ylo, yhi = sorted((y0, y1))
                if lo + 3 < x0 < hi - 3 and ylo + 3 < b0 < yhi - 3:
                    hops.append(b0)
        return sorted(set(hops), reverse=(y1 < y0))

    def _path(self, wi, r=12):
        pts = self.wires[wi]["pts"]
        d = f"M{pts[0][0]},{pts[0][1]}"
        nh = 0
        for si in range(len(pts) - 1):
            (x0, y0), (x1, y1) = pts[si], pts[si + 1]
            if x0 == x1:
                down = y1 > y0
                for yc in self._crossings(wi, si):
                    d += f" L{x0},{yc - r if down else yc + r} A{r},{r} 0 0 {1 if down else 0} {x0},{yc + r if down else yc - r}"
                    nh += 1
            d += f" L{x1},{y1}"
        return d, nh

    def _emit_wires(self):
        plain, hopped = [], []
        for wi, w in enumerate(self.wires):
            d, nh = self._path(wi)
            dash = f' stroke-dasharray="{w["dash"]}"' if w["dash"] else ""
            el = (f'<path d="{d}" fill="none" stroke="#000" stroke-opacity=".30" stroke-width="{w["width"]+3.5}" stroke-linecap="round" stroke-linejoin="round"{dash}/>'
                  f'<path d="{d}" fill="none" stroke="{w["color"]}" stroke-width="{w["width"]}" stroke-linecap="round" stroke-linejoin="round"{dash}/>'
                  f'<path d="{d}" fill="none" stroke="#fff" stroke-opacity=".25" stroke-width="{max(1.5, w["width"]/4)}" stroke-linecap="round" stroke-linejoin="round" transform="translate(-1,-1)"{dash}/>')
            (hopped if nh else plain).append(el)
        return plain + hopped

    def save(self, path, title_svg=""):
        body = [f'<rect width="{self.w}" height="{self.h}" fill="#ffffff"/>', f'<rect width="{self.w}" height="{self.h}" fill="url(#grid)"/>']
        body += self.back + self._emit_wires() + self.parts + self.terms + self.dots + self.front
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" font-family="{SANS}">'
               f'{DEFS}\n' + "\n".join(body) + "\n</svg>\n")
        with open(path, "w", encoding="utf-8") as f:
            f.write(svg)


# ======================================================================= component drawings
def slot(name, x, y, w, h):
    """Embed circuit/components/<name>.(svg|png|jpg) if present, else None."""
    for ext, mime in (("svg", "image/svg+xml"), ("png", "image/png"), ("jpg", "image/jpeg")):
        p = os.path.join(HERE, "components", f"{name}.{ext}")
        if os.path.exists(p):
            b = base64.b64encode(open(p, "rb").read()).decode()
            return f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet" href="data:{mime};base64,{b}"/>'
    return None


def _wrap(name, x, y, w, h, fn):
    return slot(name, x, y, w, h) or fn()


def pv_module(x, y, w, h, name="pv_module", cols=9, rows=4):
    def draw():
        pad = 8
        cw, ch = (w - 2 * pad) / cols, (h - 2 * pad) / rows
        s = [f'<g filter="url(#shadow)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="#cfd4db" stroke="#8c939e" stroke-width="2.5"/>',
             f'<rect x="{x+pad}" y="{y+pad}" width="{w-2*pad}" height="{h-2*pad}" fill="url(#gPV)"/></g>']
        for c in range(1, cols):
            s.append(f'<line x1="{x+pad+c*cw}" y1="{y+pad}" x2="{x+pad+c*cw}" y2="{y+h-pad}" stroke="#aab9e0" stroke-opacity=".55" stroke-width="1.5"/>')
        for r in range(1, rows):
            s.append(f'<line x1="{x+pad}" y1="{y+pad+r*ch}" x2="{x+w-pad}" y2="{y+pad+r*ch}" stroke="#aab9e0" stroke-opacity=".55" stroke-width="1.5"/>')
        for r in range(rows):
            s.append(f'<line x1="{x+pad}" y1="{y+pad+r*ch+ch/2}" x2="{x+w-pad}" y2="{y+pad+r*ch+ch/2}" stroke="#7f95cc" stroke-opacity=".25" stroke-width="1"/>')
        s.append(f'<rect x="{x+w/2-14}" y="{y+h-4}" width="28" height="9" rx="2" fill="#2a2d33"/>')
        return "".join(s)
    return _wrap(name, x, y, w, h, draw)


def mppt(x, y, w, h, lcd="54.4 V   7.3 A"):
    def draw():
        s = [f'<g filter="url(#shadow)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="url(#gGreen)" stroke="#143522" stroke-width="2.5"/></g>']
        for k in range(7):  # side heat-sink ribs
            s.append(f'<line x1="{x+12}" y1="{y+22+k*28}" x2="{x+30}" y2="{y+22+k*28}" stroke="#143522" stroke-width="3" stroke-linecap="round"/>')
            s.append(f'<line x1="{x+w-30}" y1="{y+22+k*28}" x2="{x+w-12}" y2="{y+22+k*28}" stroke="#143522" stroke-width="3" stroke-linecap="round"/>')
        s.append(f'<rect x="{x+52}" y="{y+26}" width="{w-104}" height="62" rx="6" fill="#a8e6a2" stroke="#0e2b1a" stroke-width="3"/>')
        s.append(f'<text x="{x+w/2}" y="{y+66}" font-size="21" font-weight="700" fill="#0e2b1a" text-anchor="middle" font-family="{SERIF}">{lcd}</text>')
        for k in range(4):
            s.append(f'<circle cx="{x+w/2-66+k*44}" cy="{y+114}" r="9" fill="{"#d62828" if k%2==0 else "#1d2125"}" stroke="#0e2b1a" stroke-width="2"/>')
        s.append(f'<rect x="{x+60}" y="{y+140}" width="{w-120}" height="38" rx="5" fill="#e9f3ec" stroke="#0e2b1a" stroke-width="1.5"/>')
        s.append(f'<text x="{x+w/2}" y="{y+157}" font-size="13" font-weight="700" fill="#14452b" text-anchor="middle">150 V · LFP profile</text>')
        s.append(f'<text x="{x+w/2}" y="{y+172}" font-size="11" fill="#14452b" text-anchor="middle">PV in left, battery below</text>')
        return "".join(s)
    return _wrap("mppt", x, y, w, h, draw)


def pack(x, y, w, h, name, flip=False):
    def draw():
        s = [f'<g filter="url(#shadow)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="url(#gDark)" stroke="#0b0d10" stroke-width="3"/></g>']
        s.append(f'<rect x="{x+w/2-48}" y="{y-16}" width="96" height="22" rx="10" fill="#5d636c" stroke="#2b2f35" stroke-width="2"/>')  # handle
        px_, nx_ = (x + 18, x + w - 64) if not flip else (x + w - 64, x + 18)
        s.append(f'<rect x="{px_}" y="{y-12}" width="46" height="20" rx="4" fill="url(#gRed)" stroke="#5a1210" stroke-width="2"/>')   # + cap
        s.append(f'<rect x="{nx_}" y="{y-12}" width="46" height="20" rx="4" fill="#3a3f47" stroke="#0b0d10" stroke-width="2"/>')  # - cap
        s.append(f'<text x="{px_+23}" y="{y-18}" font-size="16" font-weight="700" fill="#d62828" text-anchor="middle">+</text>')
        s.append(f'<text x="{nx_+23}" y="{y-18}" font-size="18" font-weight="700" fill="{INK}" text-anchor="middle">−</text>')
        s.append(f'<rect x="{x+22}" y="{y+22}" width="{w-44}" height="64" rx="8" fill="url(#gOrange)" stroke="#8a5400" stroke-width="2"/>')
        s.append(f'<text x="{x+w/2}" y="{y+50}" font-size="21" font-weight="700" fill="#1d1300" text-anchor="middle" font-family="{SERIF}">LiFePO4  51.2 V  50 Ah</text>')
        s.append(f'<text x="{x+w/2}" y="{y+74}" font-size="15" fill="#1d1300" text-anchor="middle">16S · 2.56 kWh</text>')
        s.append(f'<text x="{x+w/2}" y="{y+114}" font-size="15" fill="#e8ecf1" text-anchor="middle">smart BMS 50 A / 100 A (10 s) | IP65</text>')
        s.append(f'<text x="{x+w/2}" y="{y+137}" font-size="15" fill="#e8ecf1" text-anchor="middle">GPS lock | quick-lock cradle | ~25 kg</text>')
        s.append(f'<text x="{x+w/2}" y="{y+h-30}" font-size="20" font-weight="700" fill="#fff" text-anchor="middle" font-family="{SERIF}">{escape(name)}</text>')
        for k, c in enumerate(("#3ddc6b", "#3ddc6b", "#f2b705")):
            s.append(f'<circle cx="{x+w-30-k*18}" cy="{y+h-20}" r="5" fill="{c}"/>')
        s.append(f'<rect x="{x+w/2-26}" y="{y+h-6}" width="52" height="14" rx="3" fill="#aeb4bd" stroke="#4a4f57" stroke-width="2"/>')  # BMS port
        return "".join(s)
    return _wrap("battery_pack", x, y, w, h, draw)


def mega_fuse(cx, cy, label="60 A"):
    def draw():
        x, y, w, h = cx - 17, cy - 30, 34, 60
        return (f'<g filter="url(#shadow)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="url(#gTan)" stroke="#6e5a2e" stroke-width="2.5"/>'
                f'<rect x="{x-5}" y="{y-2}" width="{w+10}" height="14" rx="3" fill="url(#gBrass)" stroke="#5d3d12" stroke-width="2"/>'
                f'<rect x="{x-5}" y="{y+h-12}" width="{w+10}" height="14" rx="3" fill="url(#gBrass)" stroke="#5d3d12" stroke-width="2"/></g>'
                f'<circle cx="{cx}" cy="{y+5}" r="3.5" fill="#444"/><circle cx="{cx}" cy="{y+h-5}" r="3.5" fill="#444"/>'
                f'<text x="{cx}" y="{cy+5}" font-size="14" font-weight="700" fill="#2b2210" text-anchor="middle">{label}</text>')
    return _wrap("fuse", cx - 22, cy - 32, 44, 64, draw)


def shunt(cx, cy):
    def draw():
        x, y, w, h = cx - 22, cy - 46, 44, 92
        s = [f'<g filter="url(#shadow)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="url(#gBrass)" stroke="#5d3d12" stroke-width="2.5"/>'
             f'<rect x="{x}" y="{y}" width="{w}" height="20" fill="#4d5560" stroke="#262b31" stroke-width="2"/><rect x="{x}" y="{y+h-20}" width="{w}" height="20" fill="#4d5560" stroke="#262b31" stroke-width="2"/></g>']
        for yy in (y + 10, y + h - 10):
            s.append(f'<circle cx="{cx}" cy="{yy}" r="5.5" fill="#cfd4db" stroke="#262b31" stroke-width="1.5"/><line x1="{cx-3.5}" y1="{yy}" x2="{cx+3.5}" y2="{yy}" stroke="#262b31" stroke-width="1.5"/>')
        for xx in (x - 6, x + w + 6):
            s.append(f'<circle cx="{xx}" cy="{cy}" r="5" fill="#cfd4db" stroke="#262b31" stroke-width="1.5"/>')
        return "".join(s)
    return _wrap("shunt", cx - 30, cy - 46, 60, 92, draw)


def breaker(x, y, w, h, rating="50 A"):
    def draw():
        return (f'<g filter="url(#shadow)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#eceff3" stroke="#5c636d" stroke-width="2.5"/>'
                f'<rect x="{x+w/2-16}" y="{y+14}" width="32" height="{h-44}" rx="5" fill="#23272d" stroke="#000" stroke-width="2"/>'
                f'<rect x="{x+w/2-12}" y="{y+16}" width="24" height="{(h-44)/2}" rx="3" fill="#4b525b"/></g>'
                f'<text x="{x+w/2}" y="{y+h-12}" font-size="14" font-weight="700" fill="{INK}" text-anchor="middle">{rating} DC</text>')
    return _wrap("breaker", x, y, w, h, draw)


def key_isolator(x, y, w, h):
    def draw():
        cx, cy = x + w / 2, y + h / 2 - 3
        return (f'<g filter="url(#shadow)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="url(#gRed)" stroke="#5a1210" stroke-width="2.5"/>'
                f'<circle cx="{cx}" cy="{cy}" r="{h*0.33}" fill="#f6c21a" stroke="#1d1300" stroke-width="3"/>'
                f'<rect x="{cx-7}" y="{cy-h*0.28}" width="14" height="{h*0.56}" rx="4" fill="#b32620" stroke="#1d1300" stroke-width="2"/></g>'
                f'<text x="{x+10}" y="{y+h-8}" font-size="11" fill="#fff" font-weight="700">OFF</text><text x="{x+w-10}" y="{y+h-8}" font-size="11" fill="#fff" font-weight="700" text-anchor="end">ON</text>')
    return _wrap("key_isolator", x, y, w, h, draw)


def resistor(x, y, w, h):
    def draw():
        s = [f'<g filter="url(#shadow)"><rect x="{x+10}" y="{y}" width="{w-20}" height="{h}" rx="{h/2.2}" fill="url(#gTan)" stroke="#6e5a2e" stroke-width="2.5"/>'
             f'<rect x="{x}" y="{y+4}" width="16" height="{h-8}" rx="3" fill="url(#gBrass)" stroke="#5d3d12" stroke-width="2"/>'
             f'<rect x="{x+w-16}" y="{y+4}" width="16" height="{h-8}" rx="3" fill="url(#gBrass)" stroke="#5d3d12" stroke-width="2"/></g>']
        for k in range(8):
            xx = x + 28 + k * (w - 56) / 7
            s.append(f'<line x1="{xx}" y1="{y+2}" x2="{xx}" y2="{y+h-2}" stroke="#8a6d33" stroke-width="2"/>')
        return "".join(s)
    return _wrap("resistor", x, y, w, h, draw)


def controller(x, y, w, h):
    def draw():
        s = [f'<g filter="url(#shadow)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="url(#gMetal)" stroke="#59616c" stroke-width="3"/></g>']
        n = 9
        gap = (w - 60) / (n - 1)
        for k in range(n):  # cooling fins
            s.append(f'<rect x="{x+22+k*gap}" y="{y+16}" width="14" height="{h-100}" rx="3" fill="#7f8896" opacity=".8"/>')
        s.append(f'<rect x="{x+40}" y="{y+h-76}" width="{w-80}" height="44" rx="5" fill="#1f242b" stroke="#000" stroke-width="2"/>')
        s.append(f'<text x="{x+w/2}" y="{y+h-48}" font-size="17" font-weight="700" fill="#f1f3f6" text-anchor="middle" font-family="{SERIF}">BLDC  48–60 V  45 A</text>')
        s.append(f'<text x="{x+w/2}" y="{y+h-14}" font-size="13" fill="#2a2f36" text-anchor="middle">+: left top   −: left lower   U V W: right</text>')
        return "".join(s)
    return _wrap("controller", x, y, w, h, draw)


def motor(x, y, w, h):
    def draw():
        cx = x + w
        s = [f'<g filter="url(#shadow)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="url(#gSlate)" stroke="#161c26" stroke-width="3"/>'
             f'<ellipse cx="{cx}" cy="{y+h/2}" rx="30" ry="{h/2}" fill="url(#gMetalH)" stroke="#161c26" stroke-width="3"/></g>']
        for k in range(1, 9):
            s.append(f'<line x1="{x+k*w/9}" y1="{y+4}" x2="{x+k*w/9}" y2="{y+h-4}" stroke="#1b2432" stroke-width="3"/>')
        s.append(f'<rect x="{cx+24}" y="{y+h/2-9}" width="40" height="18" fill="url(#gMetal)" stroke="#59616c" stroke-width="2"/>')
        return "".join(s)
    return _wrap("motor", x, y, w + 30, h, draw)


def drive(px, py):
    """Belt reduction, long-tail shaft and propeller below/right of the motor. (px, py) = small pulley centre."""
    bx, by = px - 40, py + 250
    s = [f'<line x1="{px-24}" y1="{py+30}" x2="{bx-60}" y2="{by-20}" stroke="#262b31" stroke-width="7"/>',
         f'<line x1="{px+22}" y1="{py+22}" x2="{bx+62}" y2="{by-34}" stroke="#262b31" stroke-width="7"/>',
         f'<circle cx="{px}" cy="{py}" r="36" fill="url(#gCyl)" stroke="#2a2f36" stroke-width="4"/><circle cx="{px}" cy="{py}" r="11" fill="#444"/>',
         f'<circle cx="{bx}" cy="{by}" r="78" fill="url(#gCyl)" stroke="#2a2f36" stroke-width="4"/><circle cx="{bx}" cy="{by}" r="30" fill="#8a929d" stroke="#2a2f36" stroke-width="3"/><circle cx="{bx}" cy="{by}" r="9" fill="#333"/>']
    ex, ey = bx + 80, by + 230
    s.append(f'<line x1="{bx}" y1="{by}" x2="{ex}" y2="{ey}" stroke="#aeb6c0" stroke-width="12" stroke-linecap="round"/>')
    s.append(f'<line x1="{bx}" y1="{by}" x2="{ex}" y2="{ey}" stroke="#e8ecf0" stroke-width="4" stroke-linecap="round"/>')
    s.append(f'<path d="M{ex},{ey} l-38,-62 q42,12 74,-8 z" fill="#d6a31b" stroke="#6b4d00" stroke-width="2.5"/>'
             f'<path d="M{ex},{ey} l-52,38 q6,-44 52,-52 z" fill="#c4921a" stroke="#6b4d00" stroke-width="2.5"/>')
    return "".join(s), (bx, by, ex, ey)


def dcdc(x, y, w, h):
    def draw():
        s = [f'<g filter="url(#shadow)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="url(#gSlate)" stroke="#161c26" stroke-width="3"/></g>']
        for k in range(10):
            s.append(f'<line x1="{x+18+k*(w-36)/9}" y1="{y+10}" x2="{x+18+k*(w-36)/9}" y2="{y+34}" stroke="#1b2432" stroke-width="4" stroke-linecap="round"/>')
        s.append(f'<text x="{x+w/2}" y="{y+h/2+12}" font-size="19" font-weight="700" fill="#fff" text-anchor="middle" font-family="{SERIF}">DC-DC 10 A</text>')
        s.append(f'<text x="{x+w/2}" y="{y+h/2+34}" font-size="15" fill="#dfe6f0" text-anchor="middle">51.2 V → 12 V, isolated</text>')
        return "".join(s)
    return _wrap("dcdc", x, y, w, h, draw)


def esp32(x, y, w, h):
    def draw():
        s = [f'<g filter="url(#shadow)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#16181c" stroke="#000" stroke-width="3"/></g>']
        n = 15
        for k in range(n):
            yy = y + 24 + k * (h - 70) / (n - 1)
            for xx in (x - 8, x + w - 4):
                s.append(f'<rect x="{xx}" y="{yy}" width="12" height="9" fill="#d9ad2b" stroke="#6b5200" stroke-width="1"/>')
        s.append(f'<rect x="{x+44}" y="{y+20}" width="{w-88}" height="{h*0.52}" rx="3" fill="url(#gMetal)" stroke="#59616c" stroke-width="2"/>')
        s.append(f'<text x="{x+w/2}" y="{y+20+h*0.26}" font-size="24" font-weight="700" fill="#1b1f24" text-anchor="middle" font-family="{SERIF}">ESP32</text>')
        s.append(f'<text x="{x+w/2}" y="{y+20+h*0.26+24}" font-size="12" fill="#2a2f36" text-anchor="middle">WROOM-32 module</text>')
        ay = y + 20 + h * 0.52 + 12
        s.append(f'<path d="M{x+60},{ay+16} h20 v-12 h20 v12 h20 v-12 h20 v12 h20 v-12 h20 v12 h20" fill="none" stroke="#d9ad2b" stroke-width="3"/>')
        s.append(f'<rect x="{x+w/2-34}" y="{y+h-26}" width="68" height="30" rx="4" fill="url(#gMetal)" stroke="#59616c" stroke-width="2"/>')
        for k, c in enumerate(("#3ddc6b", "#f2b705", "#e0457b")):
            s.append(f'<circle cx="{x+54+k*16}" cy="{y+h-40}" r="5" fill="{c}"/>')
        return "".join(s)
    return _wrap("esp32", x, y, w, h, draw)


def gps(x, y, w, h):
    def draw():
        return (f'<g filter="url(#shadow)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="url(#gBlueBoard)" stroke="#0e2150" stroke-width="3"/></g>'
                f'<rect x="{x+16}" y="{y+14}" width="{h-48}" height="{h-48}" rx="4" fill="#dcdcd2" stroke="#6b6b5f" stroke-width="2"/>'
                f'<rect x="{x+16+(h-48)/4}" y="{y+14+(h-48)/4}" width="{(h-48)/2}" height="{(h-48)/2}" fill="#bdbdb0" stroke="#7d7d70" stroke-width="1.5"/>'
                f'<rect x="{x+h-18}" y="{y+16}" width="34" height="34" rx="3" fill="#15181c"/><text x="{x+h-1}" y="{y+38}" font-size="9" fill="#d9d9d9" text-anchor="middle">NEO-6M</text>'
                f'<rect x="{x+w-34}" y="{y+16}" width="22" height="46" fill="#d9ad2b" opacity=".85"/>'
                f'<text x="{x+w/2}" y="{y+h-10}" font-size="14" font-weight="700" fill="#fff" text-anchor="middle">GPS module</text>')
    return _wrap("gps", x, y, w, h, draw)


def modem(x, y, w, h):
    def draw():
        return (f'<g filter="url(#shadow)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="url(#gGreenBoard)" stroke="#062c22" stroke-width="3"/></g>'
                f'<rect x="{x+20}" y="{y+18}" width="{h-52}" height="{h-52}" rx="3" fill="#cfd6d2" stroke="#59616c" stroke-width="2"/>'
                f'<text x="{x+20+(h-52)/2}" y="{y+18+(h-52)/2+4}" font-size="11" font-weight="700" fill="#1b1f24" text-anchor="middle">SIM7600</text>'
                f'<rect x="{x+h-18}" y="{y+22}" width="46" height="62" rx="3" fill="url(#gTan)" stroke="#6e5a2e" stroke-width="2"/>'
                f'<text x="{x+h+5}" y="{y+58}" font-size="11" fill="#3a2f12" text-anchor="middle">SIM</text>'
                f'<circle cx="{x+w-30}" cy="{y+30}" r="9" fill="#d9ad2b" stroke="#6b5200" stroke-width="2"/><circle cx="{x+w-30}" cy="{y+66}" r="9" fill="#d9ad2b" stroke="#6b5200" stroke-width="2"/>'
                f'<text x="{x+w/2}" y="{y+h-10}" font-size="14" font-weight="700" fill="#fff" text-anchor="middle">4G modem (SIM)</text>')
    return _wrap("modem", x, y, w, h, draw)


def throttle(x, y):
    def draw():
        return (f'<g filter="url(#shadow)"><rect x="{x}" y="{y+110}" width="170" height="64" rx="8" fill="url(#gDark)" stroke="#000" stroke-width="3"/>'
                f'<rect x="{x+68}" y="{y+30}" width="26" height="90" rx="6" fill="url(#gMetalH)" stroke="#59616c" stroke-width="2.5"/>'
                f'<circle cx="{x+81}" cy="{y+22}" r="24" fill="url(#gRed)" stroke="#5a1210" stroke-width="3"/></g>'
                f'<line x1="{x+20}" y1="{y+142}" x2="{x+150}" y2="{y+142}" stroke="#7c848f" stroke-width="2" stroke-dasharray="4 5"/>')
    return _wrap("throttle", x, y, 170, 174, draw)


def fr_switch(cx, cy):
    def draw():
        return (f'<g filter="url(#shadow)"><circle cx="{cx}" cy="{cy}" r="44" fill="url(#gMetal)" stroke="#59616c" stroke-width="3.5"/>'
                f'<circle cx="{cx}" cy="{cy}" r="32" fill="#2a2f36" stroke="#111" stroke-width="2"/>'
                f'<rect x="{cx-9}" y="{cy-24}" width="18" height="48" rx="6" fill="#c6ccd4" stroke="#111" stroke-width="2"/></g>'
                f'<text x="{cx}" y="{cy-52}" font-size="13" font-weight="700" fill="{INK}" text-anchor="middle">F</text>'
                f'<text x="{cx}" y="{cy+66}" font-size="13" font-weight="700" fill="{INK}" text-anchor="middle">R</text>')
    return _wrap("fr_switch", cx - 48, cy - 56, 96, 130, draw)


def charger(x, y, w, h):
    def draw():
        big = w >= 170
        f1, f2 = (15, 14) if big else (12, 11.5)
        m = 16 if big else 10
        s = [f'<g filter="url(#shadow)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="url(#gMetal)" stroke="#59616c" stroke-width="3"/></g>']
        for k in range(8):
            s.append(f'<line x1="{x+18}" y1="{y+16+k*8}" x2="{x+w-18}" y2="{y+16+k*8}" stroke="#7f8896" stroke-width="3"/>')
        s.append(f'<rect x="{x+m}" y="{y+h-62}" width="{w-2*m}" height="44" rx="5" fill="#1f242b"/>')
        s.append(f'<text x="{x+w/2}" y="{y+h-42}" font-size="{f1}" font-weight="700" fill="#f1f3f6" text-anchor="middle">LFP charger</text>')
        s.append(f'<text x="{x+w/2}" y="{y+h-24}" font-size="{f2}" fill="#f1f3f6" text-anchor="middle">58.4 V  20 A</text>')
        s.append(f'<circle cx="{x+w-24}" cy="{y+h-70}" r="5" fill="#3ddc6b"/>')
        return "".join(s)
    return _wrap("charger", x, y, w, h, draw)


def source_box(x, y, w, h):
    def draw():
        s = [f'<g filter="url(#shadow)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="url(#gOrange)" stroke="#8a5400" stroke-width="3"/></g>']
        s.append(f'<circle cx="{x+w/2-34}" cy="{y+44}" r="16" fill="#fff3b0" stroke="#8a5400" stroke-width="2"/>')
        for k in range(8):
            import math
            a = k * math.pi / 4
            s.append(f'<line x1="{x+w/2-34+math.cos(a)*22}" y1="{y+44+math.sin(a)*22}" x2="{x+w/2-34+math.cos(a)*30}" y2="{y+44+math.sin(a)*30}" stroke="#fff3b0" stroke-width="3"/>')
        s.append(f'<rect x="{x+w/2+2}" y="{y+26}" width="56" height="36" fill="url(#gPV)" stroke="#cfd4db" stroke-width="2.5"/>')
        s.append(f'<text x="{x+w/2}" y="{y+h-32}" font-size="16" font-weight="700" fill="#1d1300" text-anchor="middle">Roof solar + grid</text>')
        s.append(f'<text x="{x+w/2}" y="{y+h-12}" font-size="13" fill="#1d1300" text-anchor="middle">net-metered shop</text>')
        return "".join(s)
    return _wrap("shop_source", x, y, w, h, draw)


def diesel(x, y, w, h):
    def draw():
        s = [f'<g filter="url(#shadow)"><rect x="{x}" y="{y+30}" width="{w*0.62}" height="{h-30}" rx="10" fill="url(#gMetal)" stroke="#59616c" stroke-width="3"/>'
             f'<circle cx="{x+w*0.74}" cy="{y+h*0.56}" r="{h*0.34}" fill="url(#gCyl)" stroke="#59616c" stroke-width="3"/>'
             f'<rect x="{x+w*0.12}" y="{y+4}" width="{w*0.2}" height="34" rx="4" fill="url(#gRed)" stroke="#5a1210" stroke-width="2.5"/></g>',
             f'<circle cx="{x+w*0.74}" cy="{y+h*0.56}" r="{h*0.12}" fill="#59616c"/>',
             f'<rect x="{x+w*0.36}" y="{y-6}" width="14" height="40" fill="#6a717b" stroke="#333" stroke-width="2"/>']
        for k in range(6):
            s.append(f'<line x1="{x+18+k*w*0.09}" y1="{y+44}" x2="{x+18+k*w*0.09}" y2="{y+h-14}" stroke="#7f8896" stroke-width="3"/>')
        return "".join(s)
    return _wrap("diesel", x, y, w, h, draw)


def sun_label(c, x, y):
    pass
