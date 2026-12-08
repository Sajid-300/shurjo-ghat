"""2D drawings (DXF + PDF) of the boat retrofit: general arrangement (SG-B1) and sections (SG-B2)."""
import math, numpy as np
from ezdxf.enums import TextEntityAlignment as TA
from dxf_common import Sheet
from params import *
import hull

mm = 1000.0
FLOOR_Z = 0.13; PLAT_Z = 0.52; PIV_Z = hull.zs(0.0)+0.07; DROP = math.tan(math.radians(10))
DY, MY = -0.28, 0.30
PX = 3.95; CX0 = 2.60; CAN_ML, CAN_MW, _ = CAN_MOD
CX1 = CX0+2*CAN_ML+0.06; CW = 2*CAN_MW+0.06; CZ = FLOOR_Z+CAN_H
PIV_TIP = (-2.40, PIV_Z-2.35*DROP)
PLAT_X0 = 0.12

def sec_poly(x, inset=0.0):
    return [(y, z) for y, z in hull.section(x, inset)]

# =====================================================================  SG-B1  general arrangement
def sheetB1():
    S = 40; sh = Sheet(S, "SG-B1", "Boat retrofit: general arrangement", "9.1 m reference country boat, electric long-tail added, diesel retained as backup")
    ox, oz = 70*S, 190*S
    X = lambda x: ox+x*mm; Z = lambda z: oz+z*mm
    # ---- side elevation (looking at the starboard side, bow to the right)
    xs = np.linspace(0, LOA, 70)
    sheer = [(X(x), Z(hull.zs(x))) for x in xs]; keel = [(X(x), Z(hull.zk(x))) for x in xs[::-1]]
    sh.poly(sheer+keel, "BOAT_HULL")
    sh.line((X(-0.6), Z(DRAFT)), (X(LOA+0.5), Z(DRAFT)), "CENTER"); sh.text("loaded waterline, draft 420", (X(LOA+0.15), Z(DRAFT)+60), 2.2)
    sh.line((X(1.40), Z(FLOOR_Z)), (X(7.2), Z(FLOOR_Z)), "THIN")
    sh.rect(X(PLAT_X0 if False else 0.12), Z(PLAT_Z), 1.2*mm, 30, "THIN")
    for x in (2.9, 4.8, 6.3): sh.rect(X(x-0.11), Z(0.50), 220, 35, "THIN")
    # existing diesel (kept) and its long-tail
    sh.rect(X(0.50), Z(PLAT_Z+0.03), 550, 420, "EXISTING"); sh.circle((X(1.045), Z(PLAT_Z+0.24)), 150, "EXISTING")
    sh.line((X(0.50), Z(PLAT_Z+0.30)), (X(-0.05), Z(PIV_Z)), "EXISTING"); sh.line((X(-0.05), Z(PIV_Z)), (X(PIV_TIP[0]), Z(PIV_TIP[1])), "EXISTING")
    # stern beam
    sh.rect(X(-0.18), Z(hull.zs(0.0)+0.01), 340, 50, "BOAT_EQUIP")
    # new electric drive
    sh.rect(X(-0.22), Z(PIV_Z+0.12-0.075), 300, 150, "ELECTRIC"); sh.rect(X(-0.10), Z(PIV_Z-0.02), 360, 200, "ELECTRIC")
    sh.line((X(-0.05), Z(PIV_Z+0.10)), (X(PIV_TIP[0]), Z(PIV_TIP[1]+0.0)), "ELECTRIC")
    sh.line((X(PIV_TIP[0]-0.05), Z(PIV_TIP[1]-0.13)), (X(PIV_TIP[0]-0.05), Z(PIV_TIP[1]+0.13)), "ELECTRIC"); sh.circle((X(PIV_TIP[0]), Z(PIV_TIP[1])), 40, "ELECTRIC")
    # helm console, throttle
    sh.rect(X(1.50), Z(FLOOR_Z+0.022), 320, 360, "BOAT_EQUIP"); sh.line((X(1.66), Z(FLOOR_Z+0.38)), (X(1.64), Z(FLOOR_Z+0.62)), "BOAT_EQUIP")
    # battery cradle and packs
    sh.rect(X(PX-0.04), Z(FLOOR_Z+0.022), (PACK[0]+0.08)*mm, 30, "BATTERY"); sh.rect(X(PX), Z(FLOOR_Z+0.052), PACK[0]*mm, PACK[2]*mm, "BATTERY")
    # canopy
    for px in (CX0+0.03, CX1-0.03):
        z0 = hull.z_at(px, CW/2-0.02)+HULL_T+0.01
        sh.line((X(px), Z(z0)), (X(px), Z(CZ)), "BOAT_EQUIP")
    sh.rect(X(CX0), Z(CZ-0.03), (CX1-CX0)*mm, 30, "BOAT_EQUIP"); sh.rect(X(CX0+0.03), Z(CZ), 2*CAN_ML*mm, 30, "PV")
    # dimensions
    sh.dim((X(0), Z(0)), (X(LOA), Z(0)), -750, 0, text=f"LOA {LOA*mm:,.0f}")
    sh.dim((X(PIV_TIP[0]), Z(0)), (X(LOA), Z(0)), -1300, 0, text=f"overall with propeller legs {(LOA-PIV_TIP[0])*mm:,.0f}")
    sh.dim((X(4.2), Z(0)), (X(4.2), Z(hull.zs(4.2))), 0 if False else 1500, 90, text=f"depth {DEPTH*mm:,.0f}") if False else None
    sh.dim((X(LOA+0.7), Z(0)), (X(LOA+0.7), Z(CZ+0.03)), 0, 90, text=f"{(CZ+0.03)*mm:,.0f} to canopy top") if False else None
    sh.dim((X(CX1), Z(FLOOR_Z)), (X(CX1), Z(CZ)), 400, 90, text=f"{CAN_H*mm:,.0f} clear above floor")
    sh.dim((X(CX0), Z(CZ+0.03)), (X(CX1), Z(CZ+0.03)), 350, 0, text=f"canopy {(CX1-CX0)*mm:,.0f}")
    sh.dim((X(PX), Z(0.5)), (X(PX+PACK[0]), Z(0.5)), 650, 0, text=f"{PACK[0]*mm:,.0f}") if False else None
    sh.dim((X(0), Z(DRAFT)), (X(0), Z(0)), -700, 90, text=f"draft {DRAFT*mm:,.0f}")
    sh.dim((X(-0.05), Z(PIV_Z)), (X(PIV_TIP[0]), Z(PIV_Z)), 900, 0, text=f"leg {(2.40-0.05)*mm:,.0f}")
    # numbered balloons
    def balloon(n, p, q):
        sh.line(p, q, "THIN"); sh.circle(q, 55, "THIN"); sh.text(str(n), q, 2.6, align=TA.MIDDLE_CENTER, bold=True)
    balloon(1, (X(8.2), Z(0.55)), (X(8.2), Z(1.30)))
    balloon(2, (X(0.75), Z(0.95)), (X(0.75), Z(1.50)))
    balloon(3, (X(-0.10), Z(PIV_Z+0.2)), (X(-0.10), Z(1.60)))
    balloon(4, (X(-1.40), Z(PIV_Z-1.4*DROP-0.0)), (X(-1.40), Z(1.30)))
    balloon(5, (X(PX+0.2), Z(FLOOR_Z+0.2)), (X(PX+0.2), Z(1.0)))
    balloon(6, (X(1.66), Z(FLOOR_Z+0.38)), (X(1.66), Z(1.25)))
    balloon(7, (X(CX0+1.0), Z(CZ+0.03)), (X(CX0+1.0), Z(CZ+0.55)))
    sh.text("STERN", (X(-2.3), Z(2.35)), 3.0, bold=True); sh.text("BOW", (X(LOA-0.5), Z(2.35)), 3.0, bold=True)
    # ---- plan view
    oy2 = 118*S
    Y = lambda y: oy2+y*mm
    xs2 = np.linspace(0, LOA, 70)
    outline = [(X(x), Y(hull.hb(x))) for x in xs2]+[(X(x), Y(-hull.hb(x))) for x in xs2[::-1]]
    sh.poly(outline, "BOAT_HULL")
    sh.line((X(-2.6), Y(0)), (X(LOA+0.4), Y(0)), "CENTER")
    sh.rect(X(0.12), Y(-0.55), 1.2*mm, 1.1*mm, "THIN") if False else None
    sh.rect(X(-0.18), Y(-0.60), 340, 1200, "BOAT_EQUIP")
    sh.rect(X(0.50), Y(DY-0.17), 550, 340, "EXISTING"); sh.line((X(0.50), Y(DY)), (X(PIV_TIP[0]), Y(DY)), "EXISTING")
    sh.rect(X(-0.22), Y(MY-0.075), 300, 150, "ELECTRIC"); sh.rect(X(-0.10), Y(MY-0.12), 360, 240, "ELECTRIC"); sh.line((X(-0.05), Y(MY)), (X(PIV_TIP[0]), Y(MY)), "ELECTRIC")
    sh.rect(X(1.50), Y(-0.17), 320, 340, "BOAT_EQUIP"); sh.rect(X(PX-0.04), Y(-0.30), (PACK[0]+0.08)*mm, 600, "BATTERY")
    for y in (-0.25, 0.03): sh.rect(X(PX), Y(y), PACK[0]*mm, PACK[1]*mm, "BATTERY")
    for x in (2.9, 4.8, 6.3):
        w = (hull.y_at(x, 0.50)-HULL_T-0.03)*2; sh.rect(X(x-0.11), Y(-w/2), 220, w*mm, "THIN")
    sh.rect(X(CX0), Y(-CW/2), (CX1-CX0)*mm, CW*mm, "BOAT_EQUIP")
    for i in range(2):
        for j in range(2): sh.rect(X(CX0+0.03+i*CAN_ML), Y(-CW/2+0.03+j*CAN_MW), CAN_ML*mm, CAN_MW*mm, "PV")
    # cable routes
    sh.poly([(X(CX0), Y(-CW/2+0.2)), (X(CX0-0.5), Y(-0.55)), (X(1.8), Y(-0.55)), (X(1.7), Y(-0.17))], "BOAT_CABLE", close=False)   # PV 4 mm2
    sh.poly([(X(PX-0.04), Y(0.0)), (X(2.4), Y(0.0)), (X(2.4), Y(0.05)), (X(1.82), Y(0.05))], "BOAT_CABLE", close=False)           # battery DC
    sh.poly([(X(1.50), Y(0.15)), (X(1.20), Y(0.15)), (X(1.20), Y(MY)), (X(0.08), Y(MY))], "ELECTRIC", close=False)                # motor phase
    sh.text("PV 4 mm2", (X(2.9), Y(-0.50)), 2.0); sh.text("DC 16 mm2", (X(2.5), Y(0.12)), 2.0); sh.text("phase U V W 10 mm2", (X(0.35), Y(MY+0.2)), 2.0)
    sh.dim((X(4.0), Y(-B_MAX/2)), (X(4.0), Y(B_MAX/2)), 5600, 90, text=f"beam at gunwale {B_MAX*mm:,.0f}")
    sh.dim((X(0), Y(-B_MAX/2)), (X(LOA), Y(-B_MAX/2)), -250, 0, text=f"{LOA*mm:,.0f}")
    sh.text("PLAN", (X(-2.3), Y(1.2)), 3.0, bold=True)
    # ---- parts list
    tx, ty = 20*S, 80*S
    sh.text("PARTS (new = retrofit; existing = kept)", (tx, ty), 2.8, bold=True); ty -= 6*S
    items = ["1  Existing wooden hull and thwarts: 9.1 m LOA, 8.2 m LWL, 1.75 m waterline beam (reference boat)",
             "2  Existing 10-12 HP diesel long-tail engine, kept as backup on its own leg (not wired into the electrics)",
             "3  NEW 2 kW BLDC motor (3 kW peak) with belt reduction, on the stern motor beam, port side",
             "4  NEW stainless SS316 long-tail leg and 3-blade propeller, IP65 motor, zinc anode, double-lip seals",
             "5  NEW battery cradle: 2 x 51.2 V 50 Ah LiFePO4 packs, 2.56 kWh and about 25 kg each, quick-lock, centreline",
             "6  NEW helm console: BLDC controller (45 A limit, 44 V cut-off), 150 V MPPT, key isolator, DC-DC, logger",
             "7  NEW canopy: 4 x 100 Wp modules (2 x 2, 400 Wp) on an aluminium frame, 1.8 m clear above the floor"]
    for s_ in items: sh.text(s_, (tx, ty), 2.3); ty -= 4.4*S
    sh.text("Net added weight about 97 kg (6.9% of the loaded boat), 0.9 cm extra sinkage.", (tx, ty-1*S), 2.3)
    sh.text("Hull lines are indicative and fuller than the simulation hull (about 1.9 m3 at 420 mm draft, against 1.5 m3): survey the real boat.", (tx, ty-5.4*S), 2.3)
    sh.save("out/SG-B1_general_arrangement")

# =====================================================================  SG-B2  sections
def sheetB2():
    S = 20; sh = Sheet(S, "SG-B2", "Boat retrofit: midship section and stern view", "Section at the battery cradle and canopy (x = 4.2 m, looking aft); stern view of the two long-tail legs")
    # ---- section A-A at x = 4.2
    cx, cz = 80*S, 150*S
    X = lambda y: cx+y*mm; Z = lambda z: cz+z*mm
    xs = 4.2
    outer = sec_poly(xs); inner = sec_poly(xs, HULL_T)
    sh.poly([(X(y), Z(z)) for y, z in outer], "BOAT_HULL")
    inner_open = [(y, z) for y, z in sec_poly(xs, HULL_T)]
    sh.poly([(X(y), Z(z)) for y, z in inner_open[:15]+inner_open[-15:]], "THIN", close=False)
    sh.line((X(-1.2), Z(DRAFT)), (X(1.2), Z(DRAFT)), "CENTER"); sh.text("loaded waterline", (X(1.55), Z(DRAFT)+30), 2.2)
    sh.rect(X(-0.38), Z(FLOOR_Z), 760, 22, "THIN")
    w = (hull.y_at(xs, 0.50)-HULL_T-0.03); sh.rect(X(-w), Z(0.50), w*2*mm, 35, "THIN")
    sh.rect(X(-0.30), Z(FLOOR_Z+0.022), 600, 30, "BATTERY")
    for y in (-0.25, 0.03): sh.rect(X(y), Z(FLOOR_Z+0.052), PACK[1]*mm, PACK[2]*mm, "BATTERY")
    py = CW/2-0.02
    for y in (-py, py):
        z0 = hull.z_at(xs, py)+HULL_T+0.01
        sh.line((X(y), Z(z0)), (X(y), Z(CZ)), "BOAT_EQUIP")
    sh.rect(X(-CW/2), Z(CZ-0.03), CW*mm, 30, "BOAT_EQUIP")
    for j in range(2): sh.rect(X(-CW/2+0.03+j*CAN_MW), Z(CZ), CAN_MW*mm, 30, "PV")
    sh.dim((X(-B_MAX/2), Z(0)), (X(B_MAX/2), Z(0)), -450, 0, text=f"{B_MAX*mm:,.0f}") if False else None
    sh.dim((X(-hull.hb(xs)), Z(hull.zs(xs))), (X(hull.hb(xs)), Z(hull.zs(xs))), 1750, 0, text=f"beam at gunwale {hull.hb(xs)*2*mm:,.0f}")
    sh.dim((X(py+0.0), Z(FLOOR_Z)), (X(py), Z(CZ)), 380, 90, text=f"{CAN_H*mm:,.0f}")
    sh.dim((X(hull.hb(xs)), Z(0)), (X(hull.hb(xs)), Z(hull.zs(xs))), 200, 90, text=f"depth {hull.zs(xs)*mm:,.0f}")
    sh.dim((X(-CW/2), Z(CZ+0.03)), (X(CW/2), Z(CZ+0.03)), 280, 0, text=f"{CW*mm:,.0f}")
    sh.dim((X(-0.25), Z(FLOOR_Z+0.052+PACK[2])), (X(0.03+PACK[1]), Z(FLOOR_Z+0.052+PACK[2])), 450, 0, text=f"packs {(0.03+PACK[1]+0.25)*mm:,.0f} wide") if False else None
    sh.text("SECTION A-A (x = 4.2 m)", (X(-1.0), Z(2.55)), 3.2, bold=True)
    sh.text("2 x LFP pack on quick-lock cradle", (X(-0.30), Z(-0.12)), 2.3); sh.text("canopy 4 x 100 Wp", (X(-0.6), Z(CZ+0.18)), 2.3)
    # ---- stern view
    sx, sz = 280*S/ S*0+ 300*S, 150*S
    X2 = lambda y: sx+y*mm; Z2 = lambda z: sz+z*mm
    outer = sec_poly(0.0)
    sh.poly([(X2(y), Z2(z)) for y, z in outer], "BOAT_HULL")
    sh.rect(X2(-0.60), Z2(hull.zs(0.0)+0.01), 1200, 50, "BOAT_EQUIP")
    # diesel (existing, dashed) and its leg
    sh.rect(X2(DY-0.17), Z2(PLAT_Z+0.03), 340, 420, "EXISTING"); sh.circle((X2(DY), Z2(PIV_Z)), 25, "EXISTING"); sh.circle((X2(DY), Z2(PIV_TIP[1])), 60, "EXISTING")
    sh.line((X2(DY), Z2(PIV_Z)), (X2(DY), Z2(PIV_TIP[1])), "EXISTING")
    # electric motor and leg
    sh.circle((X2(MY), Z2(PIV_Z+0.12)), 75, "ELECTRIC"); sh.rect(X2(MY-0.12), Z2(PIV_Z-0.02), 240, 200, "ELECTRIC"); sh.line((X2(MY), Z2(PIV_Z)), (X2(MY), Z2(PIV_TIP[1])), "ELECTRIC")
    for a in (90, 210, 330):
        pt = (X2(MY)+130*math.cos(math.radians(a)), Z2(PIV_TIP[1])+130*math.sin(math.radians(a))); sh.line((X2(MY), Z2(PIV_TIP[1])), pt, "ELECTRIC")
    sh.dim((X2(DY), Z2(PIV_Z+0.35)), (X2(MY), Z2(PIV_Z+0.35)), 250, 0, text=f"{(MY-DY)*mm:,.0f} between legs")
    sh.dim((X2(-hull.hb(0.0)), Z2(hull.zs(0.0))), (X2(hull.hb(0.0)), Z2(hull.zs(0.0))), 1500, 0, text=f"transom {hull.hb(0.0)*2*mm:,.0f}")
    sh.dim((X2(1.0), Z2(PIV_TIP[1])), (X2(1.0), Z2(PIV_Z)), 0, 90, text=f"{(PIV_Z-PIV_TIP[1])*mm:,.0f} drop") if False else None
    sh.text("STERN VIEW (looking forward)", (X2(-0.9), Z2(2.55)), 3.2, bold=True)
    sh.text("existing diesel leg (kept)", (X2(DY)-120, Z2(PIV_TIP[1])-260), 2.3, align=TA.MIDDLE_RIGHT); sh.text("new electric leg", (X2(MY)+260, Z2(PIV_TIP[1])-120), 2.3)
    # ---- notes and weights
    nx, ny = 20*S, 85*S
    sh.text("WEIGHT AND BUOYANCY (Boat Simulation sheet)", (nx, ny), 2.8, bold=True); ny -= 6*S
    for s_ in ["Two LFP packs 50 kg; electric motor and long-tail leg 22 kg; controller, wiring and cradle 6 kg; canopy 29 kg;",
               "diesel no longer carried (18 L to 6 L) minus 10 kg. Net added weight about 97 kg, 6.9% of the 1,410 kg loaded boat;",
               "waterplane 10.3 m2 gives about 0.9 cm extra sinkage. Reference boat: 950 kg lightship, 1,508 kg with the retrofit.",
               "Packs sit low on the centreline (about 0.18 to 0.37 m above the keel line) to keep the centre of gravity down.",
               "The canopy raises windage and the centre of gravity: check stability by inclining test before the pilot."]:
        sh.text(s_, (nx, ny), 2.3); ny -= 4.4*S
    sh.save("out/SG-B2_sections")

if __name__ == "__main__":
    import os; os.makedirs("out", exist_ok=True)
    sheetB1(); sheetB2(); print("boat sheets ok")
