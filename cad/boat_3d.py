"""3D model of the 9.1 m reference boat with the Shurjo Ghat retrofit. Metres in, millimetres out.
Outputs: out/boat_retrofit.step (coloured assembly), out/boat_retrofit.stl, out/boat_hull_only.stl
Axes: X from stern (0) to bow (LOA), Y to port, Z up from the keel baseline.
Run: python boat_3d.py   (needs cadquery, scipy)
"""
import math, os, cadquery as cq
from params import *
import hull

mm = 1000.0
asm = cq.Assembly(name="Shurjo_Ghat_Boat_Retrofit")
_names = {}
def add(obj, name, color):
    _names[name] = _names.get(name, 0)+1
    if _names[name] > 1: name = f"{name}_{_names[name]}"
    asm.add(cq.Workplane("XY").add(obj.val().scale(mm)), name=name, color=cq.Color(*color))
def box(x0, y0, z0, dx, dy, dz): return cq.Workplane("XY").box(dx, dy, dz, centered=False).translate((x0, y0, z0))
def cbox(cx, cy, cz, dx, dy, dz): return cq.Workplane("XY").box(dx, dy, dz).translate((cx, cy, cz))
def cyl_x(cx, cy, cz, length, r):   # cylinder along X, centred on (cy, cz), starting at cx
    return cq.Workplane("YZ").workplane(offset=cx).center(cy, cz).circle(r).extrude(length)
def tube(p0, p1, r):
    import numpy as np
    p0, p1 = np.array(p0, float), np.array(p1, float); d = p1-p0; L = float(np.linalg.norm(d))
    c = cq.Workplane("XY").circle(r).extrude(L)
    z = np.array([0, 0, 1.0]); ax = np.cross(z, d/L)
    if np.linalg.norm(ax) > 1e-9: c = c.rotate((0, 0, 0), tuple(ax), math.degrees(math.acos(float(np.dot(z, d/L)))))
    return c.translate(tuple(p0))
def post(x, y, z0, z1, w=0.04): return box(x-w/2, y-w/2, z0, w, w, z1-z0)

# ---------------------------------------------------------------- hull (outer skin minus inner skin)
def loft(sections_xs, inset=0.0, top_extra=0.0):
    wires = []
    for x in sections_xs:
        pts = [cq.Vector(x, y, z) for y, z in hull.section(x, inset, top_extra)]
        wires.append(cq.Wire.makePolygon(pts, close=True))
    return cq.Workplane("XY").add(cq.Solid.makeLoft(wires, True))

def build_hull():
    xs = hull.stations()
    outer = loft(xs)
    xi = [x for x in xs if HULL_T+0.02 <= x <= LOA*0.93]
    inner = loft(xi, inset=HULL_T, top_extra=0.4)
    return outer.cut(inner)

H = build_hull()
if __name__ == "__main__" or True:
    add(H, "hull_planking", (0.62, 0.40, 0.22))

# floorboards, thwarts, stern platform
FLOOR_Z = 0.13
PLAT_Z, PLAT_X0, PLAT_X1 = 0.52, 0.12, 1.32
def fit_w(x, z, margin=0.03): return max(hull.y_at(x, z)-margin-HULL_T, 0.05)
add(box(1.40, -0.40, FLOOR_Z, 5.8, 0.80, 0.022), "floorboards", (0.55, 0.36, 0.20))
# stern platform (poop deck) carrying the diesel engine, electric motor and helm
pts = [(PLAT_X0, fit_w(PLAT_X0, PLAT_Z)), (PLAT_X1, fit_w(PLAT_X1, PLAT_Z))]
plat = loft_plat = cq.Workplane("XY").polyline([(PLAT_X0, -pts[0][1]), (PLAT_X1, -pts[1][1]), (PLAT_X1, pts[1][1]), (PLAT_X0, pts[0][1])]).close().extrude(0.03).translate((0, 0, PLAT_Z))
add(plat, "stern_platform", (0.55, 0.36, 0.20))
for i, x in enumerate((2.9, 4.8, 6.3)):
    w = fit_w(x, 0.50)*2
    add(box(x-0.11, -w/2, 0.50, 0.22, w, 0.035), f"thwart_{i+1}", (0.55, 0.36, 0.20))

# ---------------------------------------------------------------- stern: existing diesel and new electric long-tail legs
PIV_Z = hull.zs(0.0)+0.07      # swivel height of both long-tail legs
add(box(-0.18, -0.60, hull.zs(0.0)+0.01, 0.34, 1.20, 0.05), "stern_motor_beam", (0.50, 0.33, 0.18))
# existing diesel engine (kept as backup), starboard side (-y), on its own long-tail leg
DY = -0.28
add(box(0.50, DY-0.17, PLAT_Z+0.03, 0.55, 0.34, 0.42), "existing_diesel_engine_10-12HP", (0.45, 0.45, 0.47))
add(cyl_x(1.02, DY, PLAT_Z+0.24, 0.05, 0.15), "existing_diesel_flywheel", (0.20, 0.20, 0.20))
add(tube((0.50, DY, PLAT_Z+0.30), (-0.05, DY, PIV_Z), 0.016), "existing_diesel_drive_to_longtail", (0.55, 0.55, 0.58))
drop = math.tan(math.radians(10))
add(tube((-0.05, DY, PIV_Z), (-2.40, DY, PIV_Z-2.35*drop), 0.017), "existing_diesel_longtail_shaft", (0.55, 0.55, 0.58))
add(cyl_x(-2.45, DY, PIV_Z-2.35*drop-0.01, 0.07, 0.04), "existing_diesel_propeller_hub", (0.75, 0.6, 0.2))
# new electric drive, port side (+y): 2 kW BLDC motor on the beam, belt reduction, stainless long-tail leg
MY = 0.30
add(cyl_x(-0.22, MY, PIV_Z+0.12, 0.30, 0.075), "electric_motor_BLDC_2kW", (0.25, 0.27, 0.32))
add(cyl_x(0.08, MY, PIV_Z+0.12, 0.03, 0.05), "motor_pulley", (0.1, 0.1, 0.1))
add(box(-0.10, MY-0.12, PIV_Z-0.02, 0.36, 0.24, 0.20), "belt_guard_and_bracket", (0.55, 0.57, 0.60))
add(tube((-0.05, MY, PIV_Z), (-2.40, MY, PIV_Z-2.35*drop), 0.017), "electric_longtail_shaft_SS316", (0.75, 0.77, 0.80))
add(cyl_x(-2.45, MY, PIV_Z-2.35*drop-0.01, 0.07, 0.04), "propeller_hub", (0.85, 0.65, 0.15))
for k in range(3):
    pz = PIV_Z-2.35*drop-0.01
    blade = cq.Workplane("XY").box(0.02, 0.07, 0.13).translate((-2.43, MY, pz+0.095)).rotate((-2.43, MY, pz), (-1.43, MY, pz), k*120)
    add(blade, f"propeller_blade_{k+1}", (0.85, 0.65, 0.15))

# ---------------------------------------------------------------- helm console: controller, MPPT, isolator, DC-DC, logger, throttle
HX = 1.50
add(box(HX, -0.17, FLOOR_Z+0.022, 0.32, 0.34, 0.36), "helm_console", (0.55, 0.36, 0.20))
add(box(HX+0.04, 0.17, FLOOR_Z+0.30, 0.26, 0.04, 0.20), "controller_BLDC_48-60V_limited_45A", (0.30, 0.34, 0.40))
add(box(HX+0.04, -0.21, FLOOR_Z+0.28, 0.22, 0.04, 0.20), "MPPT_150V_LFP", (0.18, 0.55, 0.28))
add(cyl_x(HX+0.32, 0.0, FLOOR_Z+0.30, 0.04, 0.045), "key_isolator", (0.80, 0.20, 0.15))
add(tube((HX+0.16, 0.0, FLOOR_Z+0.38), (HX+0.14, 0.0, FLOOR_Z+0.62), 0.012), "throttle_lever", (0.15, 0.15, 0.15))
add(cq.Workplane("XY").sphere(0.03).translate((HX+0.14, 0.0, FLOOR_Z+0.64)), "throttle_knob", (0.75, 0.15, 0.12))

# ---------------------------------------------------------------- battery cradle amidships, two 51.2 V 50 Ah LFP packs
PX = 3.95
pl, pw, ph = PACK
add(box(PX-0.04, -0.30, FLOOR_Z+0.022, pl+0.08, 0.60, 0.03), "battery_cradle_base", (0.45, 0.47, 0.50))
for j, y in enumerate((-0.25, 0.03)):
    add(box(PX, y, FLOOR_Z+0.052, pl, pw, ph), f"LFP_pack_{'AB'[j]}_51.2V_50Ah_2.56kWh", (0.95, 0.60, 0.08))
    add(box(PX+pl/2-0.07, y+pw/2-0.04, FLOOR_Z+0.052+ph, 0.14, 0.08, 0.02), f"pack_{'AB'[j]}_handle", (0.15, 0.15, 0.15))
add(box(PX-0.06, -0.30, FLOOR_Z+0.052, 0.02, 0.60, 0.12), "cradle_stop_aft", (0.45, 0.47, 0.50))
add(box(PX+pl+0.04, -0.30, FLOOR_Z+0.052, 0.02, 0.60, 0.12), "cradle_stop_fwd", (0.45, 0.47, 0.50))

# ---------------------------------------------------------------- canopy with 4 x 100 Wp modules (2 x 2) over the fishing area
CX0 = 2.60; ml, mw, mt = CAN_MOD
CX1 = CX0+2*ml+0.06
CW = 2*mw+0.06; CZ = FLOOR_Z+CAN_H; fr = 0.03
py = CW/2-0.02
for cx in (CX0+0.03, CX1-0.03):
    for cy in (-py, py):
        z0 = hull.z_at(cx, py)+HULL_T+0.01
        add(post(cx, cy, z0, CZ, 0.035), "canopy_post", (0.72, 0.74, 0.77))
add(box(CX0, -CW/2, CZ-fr, CX1-CX0, fr, fr), "canopy_frame_side", (0.72, 0.74, 0.77))
add(box(CX0, CW/2-fr, CZ-fr, CX1-CX0, fr, fr), "canopy_frame_side", (0.72, 0.74, 0.77))
for cx in (CX0, CX1-fr, (CX0+CX1)/2-fr/2):
    add(box(cx, -CW/2, CZ-fr, fr, CW, fr), "canopy_frame_cross", (0.72, 0.74, 0.77))
for i in range(2):
    for j in range(2):
        x0 = CX0+0.03+i*(ml+0.0); y0 = -CW/2+0.03+j*(mw)
        add(box(x0, y0, CZ, ml, mw, mt), f"canopy_module_{i}{j}_frame", (0.75, 0.78, 0.80))
        add(box(x0+0.012, y0+0.012, CZ+mt, ml-0.024, mw-0.024, 0.004), f"canopy_module_{i}{j}_cells", (0.08, 0.16, 0.38))
# waterline reference plane (loaded draft 0.42 m); delete in your CAD tool if not needed
add(box(-3.0, -2.2, DRAFT, LOA+4.0, 4.4, 0.004), "waterline_reference_draft_0.42m", (0.2, 0.5, 0.85, 0.35)) if False else None

os.makedirs("out", exist_ok=True)
if __name__ == "__main__":
    asm.save("out/boat_retrofit.step")
    cq.exporters.export(cq.Workplane("XY").add(asm.toCompound()), "out/boat_retrofit.stl", tolerance=2.0, angularTolerance=0.1)
    cq.exporters.export(cq.Workplane("XY").add(H.val().scale(mm)), "out/boat_hull_only.stl", tolerance=2.0, angularTolerance=0.1)
    from render3d import render
    render(asm, "out/_boat_iso.png", elev=24, azim=-60, size=(1800, 1000), tol=8, zoom=1.45)
    render(asm, "out/_boat_side.png", elev=2, azim=-90, size=(1800, 700), tol=8, zoom=1.45)
    render(asm, "out/_boat_top.png", elev=89, azim=-90, size=(1800, 700), tol=8, zoom=1.45)
    print("boat ok", hull.hb(4.0), hull.zs(4.0))
