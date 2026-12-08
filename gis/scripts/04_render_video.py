"""Render the scale-up map video (MP4) with matplotlib + imageio-ffmpeg. No GIS software or internet needed.
   python gis/scripts/04_render_video.py [--fast]
Output: gis/out/shurjo_ghat_scaleup_map.mp4   (about 30 s, 1280x720, 24 fps)"""
import sys
import numpy as np, geopandas as gpd, pandas as pd, imageio
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PatchCollection
from matplotlib.patches import Polygon as MPoly
from config import PROC, OUT, REPO_URL, PER_GHAT

FAST = "--fast" in sys.argv
W, H, FPS = (960, 540, 12) if FAST else (1280, 720, 24)
OUT.mkdir(exist_ok=True)

dis = gpd.read_file(PROC / "districts.geojson"); dis["geometry"] = dis.geometry.simplify(0.006)
div = gpd.read_file(PROC / "divisions.geojson"); div["geometry"] = div.geometry.simplify(0.01)
gh = gpd.read_file(PROC / "ghats.geojson").sort_values("wave").reset_index(drop=True)
sc = pd.read_csv(PROC / "scale_up_scenario.csv")

INK, GRY, GRN, RED, ORG, BG = "#1b1f24", "#55606b", "#1c8a4a", "#c0272d", "#d9730d", "#f6f8fa"
T_TITLE, T_PILOT, T_WAVE, T_END = 3.0, 5.0, 4.5, 4.5
starts = [T_TITLE] + [T_TITLE + T_PILOT + k * T_WAVE for k in range(len(gh) - 1)]
T_ALL = T_TITLE + T_PILOT + (len(gh) - 1) * T_WAVE + T_END
n_frames = int(T_ALL * FPS)
ease = lambda x: 1 - (1 - np.clip(x, 0, 1)) ** 3

fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=BG)
ax = fig.add_axes([0.01, 0.02, 0.60, 0.94]); ax.set_facecolor(BG)
ax.set_xlim(88.0, 92.8); ax.set_ylim(20.5, 26.7); ax.set_aspect(1 / np.cos(np.radians(23.5))); ax.axis("off")

# static background: district polygons, with the ghat districts filled later
def polys(geom):
    for p in (geom.geoms if geom.geom_type == "MultiPolygon" else [geom]):
        yield p
base = []
for _, r in dis.iterrows():
    for p in polys(r.geometry):
        base.append(MPoly(np.asarray(p.exterior.coords), closed=True))
ax.add_collection(PatchCollection(base, facecolor="white", edgecolor="#c5ced6", linewidth=0.5))
div.boundary.plot(ax=ax, color="#44515c", linewidth=1.1)
fills = {}
for _, g in gh.iterrows():
    d = dis[dis.name == g.district]
    pc = PatchCollection([MPoly(np.asarray(p.exterior.coords), closed=True) for geom in d.geometry for p in polys(geom)],
                         facecolor=GRN, alpha=0.0, edgecolor="none")
    ax.add_collection(pc); fills[g.id] = pc

dots, rings, labels = {}, {}, {}
offs = {"G0": (0.14, -0.07, "left"), "G1": (0.14, 0.12, "left"), "G2": (-0.14, 0.12, "right"), "G3": (-0.14, -0.10, "right"), "G4": (0.14, 0.05, "left")}
for _, g in gh.iterrows():
    x, y = g.geometry.x, g.geometry.y
    col = RED if g.role == "pilot" else ORG
    dots[g.id], = ax.plot([x], [y], "o", ms=0, mfc=col, mec="white", mew=1.6, zorder=5)
    rings[g.id], = ax.plot([x], [y], "o", ms=0, mfc="none", mec=col, mew=2, zorder=4, alpha=0)
    dx, dy, ha = offs[g.id]
    labels[g.id] = ax.text(x + dx, y + dy, g["name"].replace(" area", ""), fontsize=11 if not FAST else 9, fontweight="bold", color=INK, ha=ha, va="center", alpha=0, zorder=6)

# right-hand panel
tx = 0.64
title = fig.text(tx, 0.92, "Shurjo Ghat", fontsize=26 if not FAST else 20, fontweight="bold", color=GRN, va="top")
sub = fig.text(tx, 0.845, "Solar-electric retrofit and battery swapping\nfor river boats in Bangladesh", fontsize=12.5 if not FAST else 10, color=GRY, va="top")
stage = fig.text(tx, 0.70, "", fontsize=15 if not FAST else 12, fontweight="bold", color=INK, va="top")
stage2 = fig.text(tx, 0.655, "", fontsize=11.5 if not FAST else 9.5, color=GRY, va="top")
nums = []
for k, (lab, y) in enumerate((("Boats", 0.54), ("Diesel replaced, litres a year", 0.41), ("CO2 avoided, tonnes a year", 0.28))):
    big = fig.text(tx, y, "0", fontsize=34 if not FAST else 26, fontweight="bold", color=INK, va="top")
    fig.text(tx, y - 0.075, lab, fontsize=11.5 if not FAST else 9.5, color=GRY, va="top")
    nums.append(big)
note = fig.text(tx, 0.12, "Illustrative scale: each ghat is assumed to look like Hajirhat\n(18 boats). Candidate ghats are not commitments; their\nboat counts are not surveyed. Figures are from the base\nplan, CO2 net of grid power.",
                fontsize=9.5 if not FAST else 8, color=GRY, va="top")
foot = fig.text(0.01, 0.012, "Boundaries: geoBoundaries (CC BY 4.0). Pilot pin is the team's GPS point; candidates are place-level. Code and data: " + REPO_URL, fontsize=8.5 if not FAST else 7, color=GRY)
panel_txt = [title, sub, stage, stage2, note, foot] + nums + [t for t in fig.texts if t not in (title, sub, stage, stage2, note, foot) and t not in nums]
cover = fig.add_axes([0, 0, 1, 1]); cover.set_xticks([]); cover.set_yticks([])
for sp in cover.spines.values():
    sp.set_visible(False)
cover.set_facecolor(BG)
cover_bg = cover.patch; cover_bg.set_alpha(0)
ctxt = cover.text(0.5, 0.58, "From one ghat to a river network", fontsize=34 if not FAST else 26, fontweight="bold", color=GRN, ha="center")
ctxt2 = cover.text(0.5, 0.47, "A replication scenario for Shurjo Ghat", fontsize=17 if not FAST else 13, color=GRY, ha="center")

cum = sc[["cum_boats", "cum_diesel_l_yr", "cum_co2_t_yr"]].to_numpy(float)
cum = np.vstack([np.zeros(3), cum])

def frame(i):
    t = i / FPS
    # cover fades out over the first 3 s
    a = 1.0 if t < 1.8 else float(np.clip(1 - (t - 1.8) / 1.2, 0, 1))
    cover_bg.set_alpha(a); ctxt.set_alpha(a); ctxt2.set_alpha(a)
    for tt in panel_txt:
        tt.set_alpha(1 - a)
    k_cur, prog = -1, 0.0
    for k, s0 in enumerate(starts):
        if t >= s0:
            k_cur, prog = k, (t - s0)
    for k, g in gh.iterrows():
        s0 = starts[k]
        p = ease((t - s0) / 1.2) if t >= s0 else 0.0
        pm = 14 if g.role == "pilot" else 11
        dots[g.id].set_markersize(pm * p)
        fills[g.id].set_alpha(0.30 * p)
        labels[g.id].set_alpha(p)
        q = (t - s0) / 1.8
        if t >= s0 and q < 1:
            rings[g.id].set_markersize(pm + 70 * q); rings[g.id].set_alpha(0.8 * (1 - q))
        else:
            rings[g.id].set_alpha(0)
    # counters
    if k_cur >= 0:
        e = ease(prog / 1.6)
        v = cum[k_cur] + (cum[k_cur + 1] - cum[k_cur]) * e
        for n, val in zip(nums, v):
            n.set_text(f"{int(round(val)):,}")
        g = gh.iloc[k_cur]
        wave_txt = "Pilot" if g.role == "pilot" else f"Wave {int(g.wave)}"
        stage.set_text(f"{wave_txt}: {g['name']}")
        stage2.set_text(f"{g.river}, {g.district} district")
    if t >= T_ALL - T_END and k_cur >= 0:
        stage.set_text(f"{len(gh)} ghats, about {int(cum[-1][0])} boats")
        stage2.set_text("if each ghat reached the size of the pilot")
    fig.canvas.draw()
    return np.asarray(fig.canvas.buffer_rgba())[:, :, :3].copy()

path = OUT / ("shurjo_ghat_scaleup_map_fast.mp4" if FAST else "shurjo_ghat_scaleup_map.mp4")
with imageio.get_writer(path, fps=FPS, codec="libx264", quality=8, macro_block_size=1, pixelformat="yuv420p") as w:
    for i in range(n_frames):
        w.append_data(frame(i))
        if i % 60 == 0:
            print(f"frame {i}/{n_frames}", flush=True)
print("wrote", path)
