"""2D drawings (DXF + PDF) of the charging-station roof array. Run: python station_2d.py
SG-S1 roof plan 1:50, SG-S2 section A-A with tilt and shadow distance 1:25, SG-S3 south elevation and sun table 1:25."""
import math
from ezdxf.enums import TextEntityAlignment as TA
from dxf_common import Sheet
from params import *

G = station_geometry(); t = math.radians(TILT)
mm = 1000.0
MW, ML, MT = MOD_W*mm, MOD_L*mm, MOD_T*mm
FOOT, RISE, GAP, PITCH, ROWW = G['foot']*mm, G['rise']*mm, G['gap']*mm, G['pitch']*mm, G['row_w']*mm
RX, RY = ROOF_X*mm, ROOF_Y*mm
XOFF = (RX-ROWW)/2; YOFF = (RY-G['depth']*mm)/2
FH = FRONT_H*mm
def f0(v): return f"{v:,.0f}"

def sun_table():
    rows = []
    for hh, lab in ((45, "09:00"), (30, "10:00"), (15, "11:00"), (0, "12:00")):
        alt, az = sun_alt_az(h=hh)
        prof = math.degrees(math.atan(math.tan(math.radians(alt))/max(math.cos(math.radians(az)), 1e-9)))
        need = RISE/math.tan(math.radians(prof))
        rows.append((lab, alt, az, prof, need))
    return rows

def tilt_gap(tilt_deg):
    rise = ML*math.sin(math.radians(tilt_deg)); foot = ML*math.cos(math.radians(tilt_deg))
    alt, az = sun_alt_az()
    gap = rise/math.tan(math.radians(alt))*math.cos(math.radians(az))
    return rise, foot, gap, 2*foot+gap

# =====================================================================  SG-S1  roof plan
def sheet1():
    S = 50; sh = Sheet(S, "SG-S1", "Charging-station roof array: plan", "8 x 615 Wp modules, 4.92 kWp, 15 deg tilt, facing true south")
    ox, oy = 28*S, 100*S
    sh.rect(ox, oy, RX, RY, "OUTLINE"); sh.rect(ox+100, oy+100, RX-200, RY-200, "THIN")   # parapet 100 thick
    sh.text("RCC roof slab (nominal 6.0 x 6.6 m) with 100 mm parapet", (ox, oy+RY+16*S), 2.5)
    n = 0
    for r in range(N_ROWS):
        yl = oy+YOFF+r*PITCH
        for k in range(N_PER_ROW):
            n += 1; x0 = ox+XOFF+k*(MW+MOD_GAP*mm)
            sh.rect(x0, yl, MW, FOOT, "PV")
            for i in range(1, 6): sh.line((x0+MW*i/6, yl), (x0+MW*i/6, yl+FOOT), "PVCELL")
            sh.text(f"M{n}", (x0+MW/2, yl+FOOT*0.55), 3.2, align=TA.MIDDLE_CENTER, bold=True, layer="TEXT")
        for xr in (XOFF+250, XOFF+ROWW/2, XOFF+ROWW-250):       # rafters under the modules
            sh.line((ox+xr, yl+150*math.cos(t)), (ox+xr, yl+FOOT-150*math.cos(t)), "HIDDEN")
        sh.text("high (N) edge", (ox-3*S, yl+FOOT-2*S), 2.0, align=TA.MIDDLE_RIGHT)
        sh.text("low (S) edge", (ox-3*S, yl+2*S), 2.0, align=TA.MIDDLE_RIGHT)
    # dimensions: bottom chain and total
    yb = oy
    sh.dim((ox, oy), (ox+XOFF, oy), -10*S, 0); sh.dim((ox+XOFF, oy), (ox+XOFF+ROWW, oy), -10*S, 0)
    sh.dim((ox+XOFF+ROWW, oy), (ox+RX, oy), -10*S, 0); sh.dim((ox, oy), (ox+RX, oy), -20*S, 0)
    # module width and gap on top of the back row
    ytop = oy+YOFF+PITCH+FOOT
    sh.dim((ox+XOFF, ytop), (ox+XOFF+MW, ytop), 8*S, 0)
    # right-hand vertical chain
    xr = ox+RX
    ys = [oy, oy+YOFF, oy+YOFF+FOOT, oy+YOFF+PITCH, oy+YOFF+PITCH+FOOT, oy+RY]
    for a, b in zip(ys[:-1], ys[1:]): sh.dim((xr, a), (xr, b), 30*S, 90)
    sh.dim((xr, oy), (xr, oy+RY), 44*S, 90)
    sh.north_arrow((ox-28*S, oy+RY-12*S), 12)
    # right side notes
    nx = 205*S; ny = 280*S
    lines = [("DESIGN BASIS", True),
        ("Array: 8 x LONGi LR7-72HTH-615M (615 Wp, 2382 x 1134 x 30 mm), 4.92 kWp at STC", False),
        ("Layout: 2 rows x 4 modules in portrait, one string of 8 in series", False),
        ("String: Voc 421 V (435 V at 10 C cell), Vmp 355 V, into one Solis S5-GR3P5K 5 kW inverter", False),
        ("System: on-grid, net-metered, no battery (hybrid Solis S6-EH1P6K-L-PLUS only as upgrade)", False),
        ("Site: Hajirhat Bazar Ghat, Dumki, Patuakhali, 22.36 N (pilot). Roof size is nominal:", False),
        ("replace it with the surveyed roof before any use.", False),
        ("", False),
        ("TILT AND ORIENTATION", True),
        ("Fixed 15 deg tilt, azimuth 0 deg (true south). Theoretical optimum at this latitude is", False),
        ("about 22 deg; the model's check puts 15 deg within 0.5% of it, with a smaller row gap", False),
        ("and lower wind load.", False),
        ("", False),
        ("SHADOW DISTANCE (see SG-S2 to SG-S4)", True),
        (f"Module rise {f0(RISE)} mm. Worst case 21 Dec, 09:00 solar time: sun altitude {G['alt']:.1f} deg,", False),
        (f"azimuth {G['az']:.1f} deg from south. Clear gap between rows {f0(GAP)} mm, row pitch {f0(PITCH)} mm,", False),
        (f"array depth {f0(G['depth']*mm)} mm. Back row is shade-free 09:00-15:00 all year.", False),
        ("", False),
        ("MOUNTING (concept)", True),
        ("Galvanised steel: 50 x 50 x 3 SHS rafters and posts, 40 x 40 x 3 SHS rails, 200 x 200 x 8", False),
        ("base plates on chemical anchors. Front post 350 mm, rear post about 966 mm.", False),
        ("Wind uplift, anchors and roof waterproofing must be checked by a structural", False),
        ("engineer. Aluminium rails are an option. Keep 600 mm free path for maintenance.", False)]
    for s, b in lines:
        sh.text(s, (nx, ny), 2.6 if not b else 2.9, bold=b); ny -= 5.2*S
    sh.save("out/SG-S1_roof_plan")

# =====================================================================  SG-S2  section A-A
def draw_row_section(sh, X, Z, yl, zl, full=True, s_from=0.0, s_to=None):
    """Module strip, rafter, posts and rails of one row in section. s_from/s_to clip the slope length for detail views."""
    s_to = ML if s_to is None else s_to
    def P(s, off): return (yl+s*math.cos(t)-off*math.sin(t), zl+s*math.sin(t)+off*math.cos(t))
    pts = [P(s_from, 0), P(s_to, 0), P(s_to, MT), P(s_from, MT)]
    sh.poly([(X(p[0]), Z(p[1])) for p in pts], "PV"); sh.hatch([(X(p[0]), Z(p[1])) for p in pts], 5)
    nrm = (-math.sin(t), math.cos(t))
    a = P(max(150, s_from), -65); b = P(min(ML-150, s_to), -65)
    poly = [(X(a[0]+nrm[0]*25), Z(a[1]+nrm[1]*25)), (X(b[0]+nrm[0]*25), Z(b[1]+nrm[1]*25)), (X(b[0]-nrm[0]*25), Z(b[1]-nrm[1]*25)), (X(a[0]-nrm[0]*25), Z(a[1]-nrm[1]*25))]
    sh.poly(poly, "STEEL")
    for s_, pt in ((150, P(150, -65)), (ML-150, P(ML-150, -65))):
        if s_from <= s_ <= s_to:
            sh.rect(X(pt[0])-25, Z(0), 50, pt[1], "STEEL"); sh.rect(X(pt[0])-100, Z(0), 200, 8, "STEEL")
    for s_ in (450, ML-450):
        if s_from <= s_ <= s_to:
            c = P(s_, -20); sh.rect(X(c[0])-20, Z(c[1])-20, 40, 40, "STEEL")

def sheet2():
    S = 25; sh = Sheet(S, "SG-S2", "Section A-A: tilt angle and row layout", "North-south section through the array, looking east (shadow detail on SG-S3)")
    sx, sz = 40*S, 165*S
    X = lambda y: sx+y; Z = lambda z: sz+z
    sh.rect(sx, sz-125, RY, 125, "CONCRETE"); sh.hatch([(sx, sz-125), (sx+RY, sz-125), (sx+RY, sz), (sx, sz)], 8, "ANSI31", 0.8)
    sh.rect(sx, sz, 100, 150, "OUTLINE"); sh.rect(sx+RY-100, sz, 100, 150, "OUTLINE"); sh.line((sx-300, sz), (sx+RY+300, sz), "OUTLINE")
    yl1, yl2 = YOFF, YOFF+PITCH
    for yl in (yl1, yl2): draw_row_section(sh, X, Z, yl, FH)
    low1 = (X(yl1), Z(FH))
    # tilt angle drawn on the extended module line, south of the front row (vertical angles are equal)
    arm = 1300
    sh.line((low1[0]-arm, low1[1]), low1, "CENTER")
    ext = (low1[0]-arm*math.cos(t), low1[1]-arm*math.sin(t)); sh.line(ext, low1, "THIN")
    sh.angle_dim(low1, (low1[0]-arm, low1[1]), ext, 1000, text=f"{TILT:.0f}\u00b0")
    sh.text("TILT 15 deg", (low1[0]-arm, low1[1]+260), 2.8, bold=True)
    # sun ray (profile angle), simple
    top1 = (X(yl1+FOOT), Z(FH+RISE)); low2 = (X(yl2), Z(FH))
    far = 1200
    sy = top1[1]+far*math.tan(math.radians(G['prof']))
    sh.line((top1[0]-far, sy), low2, "SUN")
    sh.hatch([top1, low2, (top1[0], low2[1])], 30, None, layer="SHADOW")
    sh.text("SUN: 21 Dec, 09:00 solar time", (top1[0]-far-200, sy+250), 2.6, bold=True)
    sh.text(f"profile angle {G['prof']:.1f} deg (detail on SG-S3)", (top1[0]-far-200, sy-100), 2.4)
    # dimensions
    sh.dim((X(yl2), Z(0)), (X(yl2), Z(FH)), -350, 90, text=f"{f0(FH)}")
    sh.dim((X(yl2+FOOT), Z(0)), (X(yl2+FOOT), Z(FH+RISE)), 550, 90, text=f"{f0(FH+RISE)}")
    p_hi2 = (X(yl2+ML*math.cos(t)), Z(FH+ML*math.sin(t)))
    sh.aligned_dim((X(yl2), Z(FH)), p_hi2, 700, text=f"module length {f0(ML)} along the slope")
    ys = [0, YOFF, YOFF+FOOT, YOFF+PITCH, YOFF+PITCH+FOOT, RY]
    for a, b in zip(ys[:-1], ys[1:]): sh.dim((X(a), Z(-125)), (X(b), Z(-125)), -420, 0)
    sh.dim((X(yl1), Z(-125)), (X(yl2), Z(-125)), -650, 0, text=f"row pitch {f0(PITCH)}")
    sh.dim((X(0), Z(-125)), (X(RY), Z(-125)), -900, 0)
    sh.text("SOUTH", (sx-400, sz+2700), 3.5, bold=True); sh.text("NORTH", (sx+RY-900, sz+2700), 3.5, bold=True)
    sh.text("RCC slab 125", (sx+80, sz-200), 2.4)
    sh.text("rafter 50x50x3, rail 40x40x3, post 50x50x3, base plate 200x200x8", (sx+3400, sz+1650), 2.3)
    nx, ny = 28*S, 78*S
    for s in ["Fixed tilt 15 deg facing true south. Low (south) edge 350 mm above the slab, high edge about 967 mm.",
              f"Clear gap between rows {f0(GAP)} mm, row pitch {f0(PITCH)} mm, array depth {f0(G['depth']*mm)} mm on a roof at least 6.6 m deep.",
              "Front edge height keeps the modules clear of the 100 x 150 mm parapet and of ponded rain water.",
              "The tilt angle is drawn on the extended module line: the angle between the module and the horizontal is the same."]:
        sh.text(s, (nx, ny), 2.6); ny -= 5*S
    sh.save("out/SG-S2_section_tilt")

# =====================================================================  SG-S3  shadow-distance detail (1:10)
def sheet3():
    S = 10; sh = Sheet(S, "SG-S3", "Detail: shadow distance between the rows", "Section A-A, enlarged between the two rows; worst case 21 December, 09:00 solar time")
    sx, sz = 40*S, 110*S
    y0 = YOFF+FOOT-1300               # left edge of the detail window (world north coordinate)
    X = lambda y: sx+(y-y0)*1.0; Z = lambda z: sz+z
    yl1, yl2 = YOFF, YOFF+PITCH
    win = (YOFF+FOOT-1300, YOFF+PITCH+900)
    sh.rect(X(win[0]), sz-125, win[1]-win[0], 125, "CONCRETE"); sh.hatch([(X(win[0]), sz-125), (X(win[1]), sz-125), (X(win[1]), sz), (X(win[0]), sz)], 8, "ANSI31", 0.8)
    sh.line((X(win[0]), sz), (X(win[1]), sz), "OUTLINE")
    draw_row_section(sh, X, Z, yl1, FH, s_from=ML-1300, s_to=ML)
    draw_row_section(sh, X, Z, yl2, FH, s_from=0, s_to=950)
    top1 = (X(yl1+FOOT), Z(FH+RISE)); low2 = (X(yl2), Z(FH))
    far = 900; pr = math.radians(G['prof'])
    sh.line((top1[0]-far, top1[1]+far*math.tan(pr)), low2, "SUN")
    sh.line((top1[0]-far, low2[1]), (low2[0]+400, low2[1]), "THIN")        # horizontal at the back-row low edge
    sh.hatch([top1, low2, (top1[0], low2[1])], 30, None, layer="SHADOW")
    sh.angle_dim(low2, (low2[0]-far, low2[1]+far*math.tan(pr)), (low2[0]-far, low2[1]), 800, text=f"{G['prof']:.1f}\u00b0")
    sh.dim((top1[0], low2[1]), (low2[0], low2[1]), -250 if False else 0, 0, text="") if False else None
    sh.dim((top1[0], Z(0)), (low2[0], Z(0)), -420, 0, text=f"{f0(GAP)}  clear gap = shadow distance")
    sh.dim((top1[0], low2[1]), (top1[0], top1[1]), -500, 90, text=f"rise {f0(RISE)}")
    sh.dim((low2[0], Z(0)), (low2[0], low2[1]), 450, 90, text=f"{f0(FH)}")
    sh.text("FRONT ROW (north end)", (X(win[0])+80, Z(FH+RISE+420)), 2.6, bold=True); sh.text("BACK ROW (south end)", (low2[0]+300, Z(130)), 2.6, bold=True)
    sh.text("shaded strip at 09:00", (top1[0]+70, low2[1]+120), 2.4)
    sh.text("sun ray", (top1[0]-far-100, top1[1]+far*math.tan(pr)+120), 2.4)
    nx, ny = 215*S, 285*S
    G2 = [("HOW THE GAP IS WORKED OUT", True),
          (f"Latitude {LAT} N, declination on 21 December {DECL_WINTER} deg, hour angle 45 deg (09:00 and 15:00).", False),
          (f"Sun altitude = asin(sin lat sin dec + cos lat cos dec cos h) = {G['alt']:.2f} deg", False),
          (f"Sun azimuth from south = asin(cos dec sin h / cos alt) = {G['az']:.2f} deg", False),
          (f"Module rise = {f0(ML)} x sin 15 = {f0(RISE)} mm", False),
          ("Shadow length on the roof (in the N-S plane) = rise / tan(altitude) x cos(azimuth)", False),
          (f"  = {f0(RISE)} / tan {G['alt']:.2f} x cos {G['az']:.2f} = {f0(GAP)} mm", False),
          (f"Same result with the profile angle {G['prof']:.1f} deg seen in this section: {f0(RISE)} / tan {G['prof']:.1f} = {f0(GAP)} mm", False),
          ("", False),
          ("WHY THIS CASE", True),
          ("21 December is the lowest sun of the year. If the back row is clear then, it is", False),
          ("clear on every other day from 09:00 to 15:00. Before 09:00 and after 15:00 the", False),
          ("sun is weak and low and a little row shading costs very little energy.", False),
          ("", False),
          ("Check: the model's Solar Design sheet gives the same 845 mm.", False)]
    for s_, b_ in G2:
        sh.text(s_, (nx, ny), 2.9 if b_ else 2.6, bold=b_); ny -= 4.9*S
    sh.save("out/SG-S3_shadow_detail")

# =====================================================================  SG-S3  south elevation + sun table
def sheet4():
    S = 25; sh = Sheet(S, "SG-S4", "South elevation, sun check and tilt comparison", "View from the south; the back row is hidden behind the front row")
    sx, sz = 70*S, 215*S
    def X(x): return sx+x
    def Z(z): return sz+z
    sh.rect(sx-200, sz-125, RX+400, 125, "CONCRETE")
    sh.hatch([(sx-200, sz-125), (sx+RX+200, sz-125), (sx+RX+200, sz), (sx-200, sz)], 8, "ANSI31", 0.8)
    sh.rect(sx, sz, RX, 150, "OUTLINE")
    hgt = RISE+MT*math.cos(t)
    for k in range(N_PER_ROW):
        x0 = XOFF+k*(MW+MOD_GAP*mm)
        sh.rect(X(x0), Z(FH), MW, hgt, "PV"); sh.hatch([(X(x0), Z(FH)), (X(x0+MW), Z(FH)), (X(x0+MW), Z(FH+hgt)), (X(x0), Z(FH+hgt))], 5)
        sh.text(f"M{k+1}", (X(x0+MW/2), Z(FH+hgt/2)), 3, align=TA.MIDDLE_CENTER, layer="TEXT", bold=True)
    for xr in (XOFF+250, XOFF+ROWW/2, XOFF+ROWW-250):
        sh.rect(X(xr)-25, Z(0), 50, FH-60, "STEEL"); sh.rect(X(xr)-100, Z(0), 200, 8, "STEEL")
    for s_ in (0.45, 1.93):
        zz = FH+s_*mm*math.sin(t)-20
        sh.line((X(XOFF), Z(zz)), (X(XOFF+ROWW), Z(zz)), "HIDDEN")
    xs = [0, XOFF, XOFF+MW, XOFF+MW+MOD_GAP*mm, XOFF+ROWW, RX]
    sh.dim((X(0), Z(-125)), (X(XOFF), Z(-125)), -400, 0); sh.dim((X(XOFF), Z(-125)), (X(XOFF+ROWW), Z(-125)), -400, 0)
    sh.dim((X(XOFF+ROWW), Z(-125)), (X(RX), Z(-125)), -400, 0); sh.dim((X(0), Z(-125)), (X(RX), Z(-125)), -850, 0)
    sh.dim((X(RX), Z(0)), (X(RX), Z(FH)), 500, 90); sh.dim((X(RX), Z(FH)), (X(RX), Z(FH+hgt)), 500, 90)
    sh.dim((X(XOFF), Z(FH+hgt)), (X(XOFF+MW), Z(FH+hgt)), 350, 0)
    sh.text("Modules in portrait, 4 per row, 20 mm gaps. Front posts at 250 mm, mid, and 250 mm from each end.", (sx, sz+1800), 2.6)
    # sun table
    tx, ty = 28*S, 118*S
    sh.text("SUN CHECK FOR THE ROW GAP: 21 December (lowest sun), latitude 22.36 N", (tx, ty), 3.0, bold=True)
    hdr = ["Solar time", "Altitude", "Azimuth from S", "Profile angle", "Shadow needed", "Gap provided", "Result"]
    cx = [0, 26, 50, 82, 112, 146, 178, 205]
    ty -= 8*S
    for i, h in enumerate(hdr): sh.text(h, (tx+cx[i]*S, ty), 2.4, bold=True)
    sh.line((tx, ty-2*S), (tx+205*S, ty-2*S), "THIN")
    for lab, alt, az, prof, need in sun_table():
        ty -= 6*S
        vals = [lab+" / "+("15:00" if lab == "09:00" else "14:00" if lab == "10:00" else "13:00" if lab == "11:00" else "-"), f"{alt:.1f} deg", f"{az:.1f} deg", f"{prof:.1f} deg", f"{need:,.0f} mm", f"{GAP:,.0f} mm", "clear" if need <= GAP+1 else "SHADED"]
        for i, v in enumerate(vals): sh.text(v, (tx+cx[i]*S, ty), 2.4)
    ty -= 10*S
    sh.text("TILT COMPARISON (same module, same sun check, 2 rows)", (tx, ty), 3.0, bold=True); ty -= 8*S
    hdr = ["Tilt", "Module rise", "Row footprint", "Clear gap", "Roof depth needed"]
    cx2 = [0, 26, 60, 98, 132]
    for i, h in enumerate(hdr): sh.text(h, (tx+cx2[i]*S, ty), 2.4, bold=True)
    sh.line((tx, ty-2*S), (tx+175*S, ty-2*S), "THIN")
    for tl in (10, 15, 22):
        rise, foot, gap, depth = tilt_gap(tl); ty -= 6*S
        vals = [f"{tl} deg"+("  (chosen)" if tl == 15 else ""), f"{rise:,.0f} mm", f"{foot:,.0f} mm", f"{gap:,.0f} mm", f"{depth:,.0f} mm"]
        for i, v in enumerate(vals): sh.text(v, (tx+cx2[i]*S, ty), 2.4)
    ty -= 8*S
    sh.text("15 deg saves about 0.4 m of roof depth against 22 deg and cuts wind load; the model's yield check puts it within 0.5%.", (tx, ty), 2.4)
    sh.save("out/SG-S4_elevation_sun_check")

if __name__ == "__main__":
    import os; os.makedirs("out", exist_ok=True)
    sheet1(); sheet2(); sheet3(); sheet4(); print("station sheets ok")
