"""Row-to-row shadow study for the Shurjo Ghat charging-station roof array.

Question answered: how far apart must the two module rows be so the front row does not shade the back row
between 09:00 and 15:00 solar time on the worst day (21 December, lowest sun)?

Geometry: modules 2382 x 1134 mm, tilted towards true south. A front row of height 'rise' casts a shadow of length
rise / tan(profile angle) along the north-south axis, where profile angle is the sun's elevation measured in the
north-south section: atan(tan(alt) / cos(az)).  The clear gap needed between rows equals that shadow length.

Run:  python simulations/station_shadow.py     (writes simulations/out/shadow_*.csv and shadow_gap_vs_hour.png)

Inputs are design values from the Greenovation 2026 model (Solar Design sheet): latitude of Hajirhat Bazar Ghat,
LONGi LR7-72HTH-615M module dimensions, 15 degree fixed tilt. The same formula drives cad/params.py, so the drawings
and this table cannot disagree.
"""
import csv, math
from pathlib import Path

OUT = Path(__file__).resolve().parent / "out"
OUT.mkdir(exist_ok=True)

LAT = 22.36            # deg N (pilot site, approximate)
DECL = -23.44          # deg, 21 December
MOD_L, MOD_W = 2.382, 1.134   # m
N_ROWS = 2


def declination(day_of_year):
    """Solar declination (deg) from the day of the year; 355 (21 December) gives -23.44."""
    return -23.44 * math.cos(2 * math.pi * (day_of_year + 10) / 365)


def sun(hour_angle_deg, lat=LAT, decl=DECL):
    """Sun altitude and azimuth (deg, azimuth measured from true south, west positive)."""
    la, de, ha = map(math.radians, (lat, decl, hour_angle_deg))
    alt = math.asin(math.sin(la) * math.sin(de) + math.cos(la) * math.cos(de) * math.cos(ha))
    az = math.atan2(math.sin(ha), math.cos(ha) * math.sin(la) - math.tan(de) * math.cos(la))
    return math.degrees(alt), math.degrees(az)


def row_geometry(tilt_deg, hour_angle_deg, lat=LAT, decl=DECL, mod_l=MOD_L, n_rows=N_ROWS):
    """Row spacing for a south-facing tilted array. If the sun is below the horizon or north of the east-west line
    (summer mornings and evenings in the tropics) the front row cannot shade the back row in this section: gap = 0."""
    t = math.radians(tilt_deg)
    rise, foot = mod_l * math.sin(t), mod_l * math.cos(t)
    alt, az = sun(hour_angle_deg, lat, decl)
    cz = math.cos(math.radians(az))
    if alt <= 0 or cz <= 1e-9:
        prof, gap = 0.0, 0.0
    else:
        prof_r = math.atan(math.tan(math.radians(alt)) / cz)
        prof, gap = math.degrees(prof_r), rise / math.tan(prof_r)
    return dict(tilt=tilt_deg, solar_hour=12 + hour_angle_deg / 15, alt=alt, az=az, profile=prof,
                rise_mm=rise * 1000, footprint_mm=foot * 1000, gap_mm=gap * 1000, pitch_mm=(foot + gap) * 1000,
                depth_mm=(n_rows * foot + (n_rows - 1) * gap) * 1000)


def hourly(tilt=15.0):
    return [row_geometry(tilt, (h - 12) * 15) for h in (9, 10, 11, 12, 13, 14, 15)]


def tilt_comparison():
    return [row_geometry(t, -45.0) for t in (10, 15, 22)]   # design hour 09:00 (symmetrical at 15:00)


def write():
    for name, rows in (("shadow_hourly_21dec.csv", hourly()), ("shadow_tilt_comparison.csv", tilt_comparison())):
        with open(OUT / name, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader()
            w.writerows({k: round(v, 3) for k, v in r.items()} for r in rows)
    try:
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(6.5, 4))
        for t, c in ((10, "#888"), (15, "#1c8a4a"), (22, "#c0272d")):
            rows = hourly(t)
            ax.plot([r["solar_hour"] for r in rows], [r["gap_mm"] for r in rows], "o-", color=c, label=f"{t} deg tilt")
        ax.set_xlabel("Solar time on 21 December (h)"); ax.set_ylabel("Shadow length = clear gap needed (mm)")
        ax.set_title("Row spacing needed to avoid shading (lat 22.36 N)"); ax.grid(alpha=.3); ax.legend()
        fig.tight_layout(); fig.savefig(OUT / "shadow_gap_vs_hour.png", dpi=150); plt.close(fig)
    except ImportError:
        print("matplotlib not installed: skipped the plot")


if __name__ == "__main__":
    write()
    print("21 December, 15 deg tilt, true south")
    print("solar time  sun alt  azimuth  profile  shadow/gap (mm)  pitch (mm)")
    for r in hourly():
        print(f"{r['solar_hour']:>8.0f}h  {r['alt']:6.2f}  {r['az']:7.2f}  {r['profile']:7.2f}  {r['gap_mm']:12.0f}  {r['pitch_mm']:10.0f}")
    print("\nTilt comparison at the 09:00 design hour")
    print("tilt  rise (mm)  gap (mm)  array depth (mm)")
    for r in tilt_comparison():
        print(f"{r['tilt']:>3.0f}  {r['rise_mm']:9.0f}  {r['gap_mm']:8.0f}  {r['depth_mm']:15.0f}")
    d = row_geometry(15, -45)
    assert abs(d["alt"] - 26.66) < 0.02 and abs(d["gap_mm"] - 844.7) < 1.0 and abs(d["pitch_mm"] - 3145.5) < 1.0
    print("\nDesign values match the drawings: alt 26.66, gap 844.7 mm, pitch 3145.5 mm")
