"""3D model of the charging-station roof array: 2 rows x 4 LONGi 615 Wp modules, 15 deg tilt, true south.
Outputs (mm): station_array.step (coloured assembly), station_array.stl
Axes: X east, Y north, Z up.  Run: python station_3d.py
"""
import math, cadquery as cq
from params import *

G = station_geometry()
t = math.radians(TILT)
mm = 1000.0

def box(x0, y0, z0, dx, dy, dz):
    return cq.Workplane("XY").box(dx, dy, dz, centered=False).translate((x0, y0, z0))

def sloped_box(x0, y_low, z_low, dx, along, thick, tilt=t):
    """Plate sloping up to the north: low edge at (y_low, z_low), length 'along' the slope, thickness normal to it."""
    s = cq.Workplane("XY").box(dx, along, thick, centered=False)
    s = s.rotate((0, 0, 0), (1, 0, 0), TILT)          # tilt about the X axis, rising to +Y
    return s.translate((x0, y_low, z_low))

def beam_between(p0, p1, w=0.05, h=0.05):
    """Square hollow member between two 3D points."""
    import numpy as np
    p0, p1 = np.array(p0, float), np.array(p1, float)
    d = p1-p0; L = float(np.linalg.norm(d))
    b = cq.Workplane("XY").box(w, h, L, centered=(True, True, False))
    # rotate Z axis onto d
    z = np.array([0, 0, 1.0]); axis = np.cross(z, d/L)
    if np.linalg.norm(axis) > 1e-9:
        ang = math.degrees(math.acos(float(np.dot(z, d/L))))
        b = b.rotate((0, 0, 0), tuple(axis), ang)
    return b.translate(tuple(p0))

def P(y_low, z_low, s, off):
    """Point at distance s along the slope and off normal to the module plane."""
    return (y_low+s*math.cos(t)-off*math.sin(t), z_low+s*math.sin(t)+off*math.cos(t))

asm = cq.Assembly(name="Shurjo_Ghat_Station_Array")
def add(obj, name, color):
    scaled = cq.Workplane("XY").add(obj.val().scale(mm))      # model in metres, exported in millimetres
    asm.add(scaled, name=name, color=cq.Color(*color))

# Roof slab and parapet (nominal 6.0 x 6.6 m)
x_off = (ROOF_X-G['row_w'])/2
y_off = (ROOF_Y-G['depth'])/2
add(box(0, 0, -SLAB_T, ROOF_X, ROOF_Y, SLAB_T), "RCC_roof_slab", (0.62, 0.62, 0.60))
for nm, (a, b, c, d) in {"parapet_S": (0, 0, ROOF_X, PARAPET_T), "parapet_N": (0, ROOF_Y-PARAPET_T, ROOF_X, PARAPET_T)}.items():
    add(box(a, b, 0, c, d, PARAPET_H), nm, (0.70, 0.70, 0.68))
add(box(0, 0, 0, PARAPET_T, ROOF_Y, PARAPET_H), "parapet_W", (0.70, 0.70, 0.68))
add(box(ROOF_X-PARAPET_T, 0, 0, PARAPET_T, ROOF_Y, PARAPET_H), "parapet_E", (0.70, 0.70, 0.68))

hs = 0.040   # steel hollow section 40 x 40 x 3 for rails; 50 x 50 x 3 for rafters and posts
for r in range(N_ROWS):
    y_low = y_off + r*G['pitch']                       # horizontal position of the low edge
    z_low = FRONT_H
    # modules (portrait: 1.134 wide across, 2.382 along the slope)
    for k in range(N_PER_ROW):
        x0 = x_off + k*(MOD_W+MOD_GAP)
        frame = sloped_box(x0, y_low, z_low, MOD_W, MOD_L, MOD_T)
        add(frame, f"module_r{r+1}_{k+1}_frame", (0.78, 0.80, 0.82))
    # PV face as a thin dark plate sitting on the frame top
    for k in range(N_PER_ROW):
        x0 = x_off + k*(MOD_W+MOD_GAP)
        n = (0, -math.sin(t), math.cos(t))           # module normal (faces south and up)
        off = MOD_T
        cell = cq.Workplane("XY").box(MOD_W-0.05, MOD_L-0.05, 0.004, centered=False).rotate((0, 0, 0), (1, 0, 0), TILT)
        yy, zz = P(y_low, z_low, 0.025, off)
        cell = cell.translate((x0+0.025, yy, zz))
        add(cell, f"module_r{r+1}_{k+1}_cells", (0.08, 0.16, 0.38))
    # rafters (along the slope) under module joints, posts to the slab
    xs = [x_off+0.25, x_off+G['row_w']/2, x_off+G['row_w']-0.25]
    yb = y_low+0.0                                      # centreline of rafter under module bottom
    # underside offset: rafter top touches the module underside; rails sit between
    for i, xr in enumerate(xs):
        # points: low end at the front post top, high end at the rear post top (rafter axis 0.045 below module underside)
        lo = (xr,)+P(y_low, z_low, 0.15, -0.065)
        hi = (xr,)+P(y_low, z_low, MOD_L-0.15, -0.065)
        add(beam_between(lo, hi, 0.05, 0.05), f"rafter_r{r+1}_{i+1}", (0.35, 0.40, 0.45))
        add(beam_between((lo[0], lo[1], 0), lo, 0.05, 0.05), f"post_front_r{r+1}_{i+1}", (0.35, 0.40, 0.45))
        add(beam_between((hi[0], hi[1], 0), hi, 0.05, 0.05), f"post_rear_r{r+1}_{i+1}", (0.35, 0.40, 0.45))
        for nm, p in (("f", lo), ("r", hi)):
            add(box(p[0]-0.1, p[1]-0.1, 0, 0.2, 0.2, 0.008), f"baseplate_{nm}_r{r+1}_{i+1}", (0.3, 0.33, 0.37))
    # purlin rails (E-W) at 0.45 m and 1.93 m along the slope
    for j, s in enumerate((0.45, MOD_L-0.45)):
        y, z = P(y_low, z_low, s, -0.02)
        add(beam_between((x_off+0.0, y, z), (x_off+G['row_w'], y, z), 0.04, 0.04), f"rail_r{r+1}_{j+1}", (0.5, 0.52, 0.55))

# Shadow wedge: 21 Dec 9 am, from the top edge of the front row to the base level of the back row
y_top = y_off + G['foot']; z_top = FRONT_H + G['rise']
wedge = (cq.Workplane("YZ").polyline([(y_top, z_top), (y_top+G['gap'], FRONT_H), (y_top, FRONT_H)]).close()
         .extrude(G['row_w']).translate((x_off, 0, 0)))
add(wedge, "shadow_wedge_21Dec_0900_profile_angle", (0.95, 0.55, 0.10))

import os
os.makedirs("out", exist_ok=True)
asm.save("out/station_array.step")
comp = asm.toCompound()
cq.exporters.export(cq.Workplane("XY").add(comp), "out/station_array.stl", tolerance=1.0, angularTolerance=0.1)
print("ok", G)

if __name__ == "__main__":
    from render3d import render
    render(asm, "out/_station_iso.png", elev=28, azim=-55, skip=("wedge",))
    render(asm, "out/_station_wedge.png", elev=18, azim=-100)
