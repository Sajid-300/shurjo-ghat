"""Extra component drawings for the charging-shop sheet (SG-E2). Original vector illustrations, same slot() hook as pictokit."""
from pictokit import *
from pictokit import _wrap


def grid_pole(x, y, w, h):
    def draw():
        px = x + w * 0.62
        s = [f'<g filter="url(#shadow)"><rect x="{px}" y="{y+28}" width="18" height="{h-28}" rx="3" fill="#8a6038" stroke="#4a3118" stroke-width="2.5"/>'
             f'<rect x="{x+14}" y="{y+52}" width="{w-24}" height="12" rx="3" fill="#7a5230" stroke="#4a3118" stroke-width="2.5"/></g>']
        for ix in (x + 32, px + 9, x + w - 24):
            s.append(f'<rect x="{ix-5}" y="{y+38}" width="10" height="16" rx="3" fill="#7fa3c7" stroke="#2c4a6b" stroke-width="2"/>')
            s.append(f'<path d="M{ix},{y+38} C{ix},{y+10} {ix+8},{y+6} {ix+16},{y}" fill="none" stroke="#222" stroke-width="3"/>')
        # pole-mounted transformer
        s.append(f'<g filter="url(#shadow)"><rect x="{x+10}" y="{y+92}" width="{w*0.42}" height="{h*0.34}" rx="10" fill="url(#gMetal)" stroke="#59616c" stroke-width="3"/></g>')
        for k in range(4):
            s.append(f'<line x1="{x+22+k*10}" y1="{y+100}" x2="{x+22+k*10}" y2="{y+86+h*0.34}" stroke="#7f8896" stroke-width="3"/>')
        s.append(f'<rect x="{x+10+w*0.42}" y="{y+120}" width="{px-(x+10+w*0.42)}" height="5" fill="#333"/>')
        s.append(f'<text x="{x+10+w*0.21}" y="{y+h*0.34+110}" font-size="13" font-weight="700" fill="{INK}" text-anchor="middle">11 kV/0.4 kV</text>')
        # service drop to the right
        s.append(f'<path d="M{px+9},{y+60} C{px+30},{y+100} {x+w-10},{y+110} {x+w},{y+h/2}" fill="none" stroke="#222" stroke-width="4"/>')
        return "".join(s)
    return _wrap("grid_pole", x, y, w, h, draw)


def kwh_meter(x, y, w, h):
    def draw():
        cx, cy, r = x + w / 2, y + h * 0.38, w * 0.34
        return (f'<g filter="url(#shadow)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#f3f4f6" stroke="#6b7280" stroke-width="3"/></g>'
                f'<circle cx="{cx}" cy="{cy}" r="{r+8}" fill="#cfd5dc" stroke="#6b7280" stroke-width="2.5"/>'
                f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#dfeaf3" stroke="#8a929c" stroke-width="2"/>'
                f'<rect x="{cx-r*0.78}" y="{cy-r*0.36}" width="{r*1.56}" height="{r*0.72}" rx="4" fill="#a8e6a2" stroke="#0e2b1a" stroke-width="2"/>'
                f'<text x="{cx}" y="{cy+5}" font-size="12.5" font-weight="700" fill="#0e2b1a" text-anchor="middle">0427.6 kWh</text>'
                f'<rect x="{x+12}" y="{y+h-42}" width="{w-24}" height="30" rx="5" fill="#59616c"/>'
                + "".join(f'<circle cx="{x+30+k*(w-60)/3}" cy="{y+h-27}" r="5" fill="#c9ced6" stroke="#2b2f35" stroke-width="1.5"/>' for k in range(4)))
    return _wrap("kwh_meter", x, y, w, h, draw)


def mccb(x, y, w, h, rating="15 kW"):
    def draw():
        s = [f'<g filter="url(#shadow)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="url(#gDark)" stroke="#000" stroke-width="3"/></g>',
             f'<rect x="{x+10}" y="{y+10}" width="{w-20}" height="34" rx="4" fill="#e9ecf0"/>',
             f'<text x="{x+w/2}" y="{y+33}" font-size="15" font-weight="700" fill="{INK}" text-anchor="middle">3P MCCB</text>']
        sw = (w - 36) / 3
        for k in range(3):
            s.append(f'<rect x="{x+14+k*(sw+4)}" y="{y+56}" width="{sw}" height="{h*0.42}" rx="4" fill="#0f1114" stroke="#555b63" stroke-width="2"/>')
        s.append(f'<rect x="{x+12}" y="{y+56+h*0.1}" width="{w-24}" height="16" rx="5" fill="url(#gRed)" stroke="#5a1210" stroke-width="2"/>')
        s.append(f'<text x="{x+w/2}" y="{y+h-14}" font-size="13" font-weight="700" fill="#e8ecf1" text-anchor="middle">sized to {rating}</text>')
        return "".join(s)
    return _wrap("mccb", x, y, w, h, draw)


def mcb(x, y, w, h, rating="16 A", poles=1, tag=None):
    def draw():
        s, mw = [], w / poles
        for k in range(poles):
            mx = x + k * mw
            s.append(f'<g filter="url(#shadow)"><rect x="{mx}" y="{y}" width="{mw-1}" height="{h}" rx="4" fill="#f1f3f6" stroke="#5c636d" stroke-width="2.5"/></g>')
            s.append(f'<rect x="{mx+mw/2-7}" y="{y+10}" width="14" height="{h*0.36}" rx="3" fill="#1f2328"/>')
        s.append(f'<text x="{x+w/2}" y="{y+h*0.66}" font-size="14" font-weight="700" fill="{INK}" text-anchor="middle">C{rating.split()[0]}</text>')
        s.append(f'<text x="{x+w/2}" y="{y+h*0.66+16}" font-size="11" fill="{GRY}" text-anchor="middle">{rating}</text>')
        return "".join(s)
    return _wrap("mcb", x, y, w, h, draw)


def feeder(x, y, w, h):
    """32 A MCB (left) and 30 mA RCD (right) side by side."""
    def draw():
        mw = w * 0.4
        s = [mcb(x, y, mw, h, "32 A")]
        rx = x + mw + 4
        rw = w - mw - 4
        s.append(f'<g filter="url(#shadow)"><rect x="{rx}" y="{y}" width="{rw}" height="{h}" rx="4" fill="#f1f3f6" stroke="#5c636d" stroke-width="2.5"/></g>')
        s.append(f'<rect x="{rx+8}" y="{y+8}" width="{rw-16}" height="{h*0.3}" rx="3" fill="#1f2328"/>')
        s.append(f'<rect x="{rx+rw-24}" y="{y+h*0.5}" width="16" height="16" rx="3" fill="#2a7bd4" stroke="#143a6b" stroke-width="1.5"/>')
        s.append(f'<text x="{rx+rw-16}" y="{y+h*0.5+12}" font-size="11" font-weight="700" fill="#fff" text-anchor="middle">T</text>')
        s.append(f'<text x="{rx+10}" y="{y+h*0.62}" font-size="12" font-weight="700" fill="{INK}">RCD</text>')
        s.append(f'<text x="{rx+10}" y="{y+h*0.62+16}" font-size="11" fill="{GRY}">30 mA</text>')
        return "".join(s)
    return _wrap("feeder", x, y, w, h, draw)


def inverter(x, y, w, h):
    def draw():
        s = [f'<g filter="url(#shadow)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="#e3e7ec" stroke="#6b7480" stroke-width="3"/></g>',
             f'<rect x="{x+14}" y="{y+14}" width="{w-28}" height="{h*0.62}" rx="10" fill="url(#gMetalH)" stroke="#8d95a0" stroke-width="2"/>']
        for k in range(10):
            s.append(f'<line x1="{x+w-92+k*7}" y1="{y+26}" x2="{x+w-92+k*7}" y2="{y+h*0.62}" stroke="#8d95a0" stroke-width="3"/>')
        s.append(f'<rect x="{x+30}" y="{y+30}" width="{w*0.46}" height="{h*0.22}" rx="5" fill="#1b2a22" stroke="#0b0d10" stroke-width="2"/>')
        s.append(f'<text x="{x+30+w*0.23}" y="{y+30+h*0.14}" font-size="18" font-weight="700" fill="#7CFC9A" text-anchor="middle">4.6 kW</text>')
        for k, c in enumerate(("#3ddc6b", "#f2b705", "#d62828")):
            s.append(f'<circle cx="{x+44+k*26}" cy="{y+h*0.46}" r="6" fill="{c}" stroke="#333" stroke-width="1.5"/>')
        s.append(f'<text x="{x+w/2}" y="{y+h*0.72}" font-size="17" font-weight="700" fill="{INK}" text-anchor="middle" font-family="{SERIF}">Solis S5-GR3P5K</text>')
        # DC switch on the side and MC4 pairs underneath
        s.append(f'<rect x="{x+w-54}" y="{y+h*0.66}" width="36" height="{h*0.2}" rx="5" fill="#f2c200" stroke="#6b5200" stroke-width="2"/>')
        s.append(f'<rect x="{x+w-44}" y="{y+h*0.7}" width="16" height="{h*0.12}" rx="3" fill="#c0261f"/>')
        for k in range(4):
            s.append(f'<rect x="{x+36+k*34}" y="{y+h-18}" width="22" height="22" rx="4" fill="#2a2d33" stroke="#000" stroke-width="2"/>')
        s.append(f'<text x="{x+30}" y="{y+h-26}" font-size="11" fill="{GRY}">PV in (MC4)</text>')
        return "".join(s)
    return _wrap("inverter", x, y, w, h, draw)


def dc_isolator(x, y, w, h):
    def draw():
        cx, cy = x + w / 2, y + h * 0.46
        return (f'<g filter="url(#shadow)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#d4d9df" stroke="#59616c" stroke-width="3"/></g>'
                f'<rect x="{cx-30}" y="{cy-30}" width="60" height="60" rx="8" fill="#f2c200" stroke="#6b5200" stroke-width="2.5"/>'
                f'<rect x="{cx-9}" y="{cy-27}" width="18" height="54" rx="5" fill="#c0261f" stroke="#4a0f0c" stroke-width="2"/>'
                f'<text x="{x+12}" y="{y+h-12}" font-size="11" font-weight="700" fill="{INK}">OFF</text>'
                f'<text x="{x+w-12}" y="{y+h-12}" font-size="11" font-weight="700" fill="{INK}" text-anchor="end">ON</text>'
                f'<rect x="{x+w-34}" y="{y+8}" width="24" height="16" rx="3" fill="#6b7280"/><text x="{x+w-22}" y="{y+20}" font-size="10" font-weight="700" fill="#fff" text-anchor="middle">SPD</text>')
    return _wrap("dc_isolator", x, y, w, h, draw)


def roof_array(x, y, pw, ph, cols=4, rows=2, gap=8):
    """cols x rows portrait modules on a pair of rails. Returns svg."""
    def draw():
        s = []
        W_, H_ = cols * pw + (cols - 1) * gap, rows * ph + (rows - 1) * gap
        s.append(f'<rect x="{x-12}" y="{y-10}" width="{W_+24}" height="{H_+34}" rx="10" fill="#c8ccd2" stroke="#8c939e" stroke-width="2.5" stroke-dasharray="10 6"/>')
        for r in range(rows):
            for c in range(cols):
                s.append(pv_module(x + c * (pw + gap), y + r * (ph + gap), pw, ph, cols=6, rows=12))
        return "".join(s)
    return slot("roof_array", x, y, cols * pw, rows * ph) or draw()


def earth_pit(x, y, w, h):
    def draw():
        cx = x + w / 2
        s = [f'<g filter="url(#shadow)"><rect x="{x}" y="{y}" width="{w}" height="{h*0.42}" rx="6" fill="#9aa1ab" stroke="#4a4f57" stroke-width="3"/></g>',
             f'<text x="{cx}" y="{y+h*0.28}" font-size="16" font-weight="700" fill="#fff" text-anchor="middle">EARTH PIT</text>',
             f'<rect x="{cx-5}" y="{y+h*0.42}" width="10" height="{h*0.38}" fill="url(#gBrass)" stroke="#5d3d12" stroke-width="2"/>']
        gy = y + h * 0.84
        for k, ww in enumerate((46, 32, 18)):
            s.append(f'<line x1="{cx-ww/2}" y1="{gy+k*9}" x2="{cx+ww/2}" y2="{gy+k*9}" stroke="#1d7a3c" stroke-width="4" stroke-linecap="round"/>')
        return "".join(s)
    return _wrap("earth_pit", x, y, w, h, draw)


def cabinet(x, y, w, h, fill="#eef1f5"):
    return (f'<g filter="url(#shadow)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{fill}" stroke="#7a828d" stroke-width="3.5"/></g>'
            f'<rect x="{x+10}" y="{y+10}" width="{w-20}" height="{h-20}" rx="10" fill="none" stroke="#c5cad2" stroke-width="2" stroke-dasharray="3 7"/>')
