"""Boat energy model for the Shurjo Ghat retrofit: power, range and a tidal fishing day.

What it does
  1. Resistance and battery power versus speed for the reference country boat (1,508 kg with the retrofit).
  2. kWh per km, still-water range and range with or against a 2 km/h current on 4.6 kWh usable.
  3. A 36 km round trip in a tidal current: diesel-only day versus hybrid day.
  4. Weight and extra sinkage of the retrofit.
  5. Checks every number against the 'Boat Simulation' sheet of the Greenovation 2026 model.

HONEST NOTE ON CALIBRATION
  The original 26 Nov 2026 script was not preserved, so this file is a re-derivation. It uses the same ingredients the sheet
  names (ITTC-1957 friction line, a wave-resistance term that rises steeply with Froude number, a 15% margin) and its five
  free constants (form factor, wave coefficient and exponent, wetted area, wire-to-water efficiency) were FITTED to the sheet's
  power column. It therefore reproduces the sheet (see the check at the bottom) but it is not an independent validation of it.
  The constants are plausible (wetted area 10.7 m2 for a 8.2 m waterline, 50% wire-to-water efficiency including motor,
  controller, belt reduction and propeller) but have not been tested against measurements. The pilot logbook is the real test.

Run:  python simulations/boat_sim.py        (writes simulations/out/boat_*.csv and boat_power_range.png)
"""
import csv, math
from pathlib import Path

OUT = Path(__file__).resolve().parent / "out"
OUT.mkdir(exist_ok=True)

# ---- reference boat and battery (from the sheet) ----------------------------------------------------------------
LWL, B_WL, DRAFT = 8.2, 1.75, 0.42
MASS_RETROFIT = 1508.0            # kg displacement with the retrofit
USABLE_KWH = 4.6                  # two 51.2 V 50 Ah packs, usable
CANOPY_KWH = 0.95                 # extra energy from the 4 x 100 Wp canopy while under way
DAY_ENERGY_CAP = 5.55             # kWh usable on one trip (the sheet rounds this to about 5.5)
ROUTE_KM = 36.0                   # round trip, half against and half with the current
DIESEL_KMH = 12.0                 # diesel-only cruising speed
ELEC_KMH = 9.0                    # electric cruising speed

# ---- fitted constants (see note above) -----------------------------------------------------------------------------
K_FORM = 0.579                    # form factor (1+k)
CW_A, CW_N = 0.1727, 3.968        # wave coefficient Cw = CW_A * Fn**CW_N
WETTED = 10.70                    # m2
ETA = 0.502                       # wire-to-water efficiency
MARGIN = 1.15                     # sea-margin factor from the report
DIESEL_L_PER_KW = 0.428           # litres per hour of diesel per kW of battery power at the same speed (from the sheet)
RHO, NU, G = 1000.0, 1.14e-6, 9.81


def cf_ittc57(v):
    re = v * LWL / NU
    return 0.075 / (math.log10(re) - 2.0) ** 2


def battery_kw(kmh):
    v = kmh / 3.6
    fn = v / math.sqrt(G * LWL)
    r = 0.5 * RHO * v * v * WETTED * ((1 + K_FORM) * cf_ittc57(v) + CW_A * fn ** CW_N)
    return MARGIN * r * v / ETA / 1000.0


def speed_table(speeds=range(5, 13), usable_kwh=USABLE_KWH):
    """One row per speed (km/h). usable_kwh lets the interactive portfolio page and your own runs change the battery."""
    rows = []
    for s in speeds:
        p = battery_kw(s)
        kwh_km = p / s
        rows.append(dict(
            speed_kmh=s, battery_kw=p, kwh_per_km=kwh_km,
            range_still_km=usable_kwh / kwh_km,
            range_with_2kmh_km=usable_kwh / (p / (s + 2)),
            range_against_2kmh_km=usable_kwh / (p / (s - 2)),
            hours_per_charge=usable_kwh / p,
            diesel_l_per_h=DIESEL_L_PER_KW * p))
    return rows


def tidal_day(current, route=ROUTE_KM, cap=DAY_ENERGY_CAP, v_elec=ELEC_KMH, v_diesel=DIESEL_KMH):
    """Round trip of `route` km, half against and half with the current (current in km/h).
    cap = kWh available for the trip (usable battery plus canopy), v_elec / v_diesel = cruising speeds through the water."""
    leg = route / 2
    t_diesel = leg / (v_diesel - current) + leg / (v_diesel + current)
    diesel_only_l = DIESEL_L_PER_KW * battery_kw(v_diesel) * t_diesel
    p = battery_kw(v_elec)
    t_elec_full = leg / (v_elec - current) + leg / (v_elec + current)
    e_need = p * t_elec_full
    if e_need <= cap:
        return dict(current=current, diesel_only_l=diesel_only_l, hybrid_diesel_l=0.0, elec_kwh=e_need,
                    diesel_only_h=t_diesel, hybrid_h=t_elec_full, replaced=1.0)
    # battery runs out: go electric against the current first, finish the rest on diesel
    t_e = cap / p
    t1 = leg / (v_elec - current)
    if t_e <= t1:
        done = (v_elec - current) * t_e
        rest_t = (leg - done) / (v_diesel - current) + leg / (v_diesel + current)
    else:
        done = (v_elec + current) * (t_e - t1)
        rest_t = (leg - done) / (v_diesel + current)
    diesel_l = DIESEL_L_PER_KW * battery_kw(v_diesel) * rest_t
    return dict(current=current, diesel_only_l=diesel_only_l, hybrid_diesel_l=diesel_l, elec_kwh=cap,
                diesel_only_h=t_diesel, hybrid_h=t_e + rest_t, replaced=1 - diesel_l / diesel_only_l)


def weight_and_sinkage():
    items = {"Two LFP packs": 50, "Electric motor and long-tail leg": 22, "Controller, wiring, cradle": 6,
             "Canopy 4 x 100 Wp + frame": 29, "Diesel no longer carried (18 L -> 6 L)": -10}
    net = sum(items.values())
    loaded = 1410.0
    area = 0.72 * LWL * B_WL
    return dict(items=items, net_kg=net, pct=net / loaded, waterplane_m2=area, sinkage_cm=net / (1000 * area) * 100)


# ---- reference values copied from the 'Boat Simulation' sheet (Greenovation Model xlsx) --------------------------
SHEET_SPEED = {  # speed: (kW, kWh/km, range still, range with 2, range against 2, hours, diesel L/h)
    5: (0.16, 0.031, 146.8, 205.6, 88.1, 29.4, 0.07), 6: (0.27, 0.045, 102.2, 136.2, 68.1, 17.0, 0.12),
    7: (0.44, 0.062, 73.8, 94.9, 52.7, 10.5, 0.19), 8: (0.68, 0.085, 54.3, 67.9, 40.7, 6.8, 0.29),
    9: (1.03, 0.114, 40.3, 49.3, 31.4, 4.5, 0.44), 10: (1.54, 0.154, 29.9, 35.9, 23.9, 3.0, 0.66),
    11: (2.29, 0.208, 22.1, 26.1, 18.1, 2.0, 0.98), 12: (3.40, 0.283, 16.3, 19.0, 13.6, 1.4, 1.44)}
SHEET_TIDAL = {  # current: (diesel-only L, hybrid diesel L, electric kWh, diesel-only h, hybrid h, replaced)
    0: (4.33, 0, 4.12, 3.00, 4.00, 1.0), 1: (4.36, 0, 4.17, 3.02, 4.05, 1.0), 2: (4.45, 0, 4.33, 3.09, 4.21, 1.0),
    3: (4.62, 0, 4.63, 3.20, 4.50, 1.0), 4: (4.87, 0, 5.13, 3.38, 4.98, 1.0), 5: (5.24, 0.49, 5.55, 3.63, 5.72, 0.907)}


def _rel_err(mine, ref):
    """Relative error, ignoring the part that is only the sheet's rounding (half a unit in its last printed digit)."""
    dec = len(repr(float(ref)).split(".")[1].rstrip("0")) if float(ref) != int(ref) else 0
    half_ulp = 0.5 * 10 ** (-dec)
    return max(0.0, abs(mine - ref) - half_ulp) / max(abs(ref), 1e-9)


def check():
    worst = 0.0
    for r in speed_table():
        ref = SHEET_SPEED[r["speed_kmh"]]
        mine = (r["battery_kw"], r["kwh_per_km"], r["range_still_km"], r["range_with_2kmh_km"], r["range_against_2kmh_km"],
                r["hours_per_charge"], r["diesel_l_per_h"])
        for a, b in zip(mine, ref):
            worst = max(worst, _rel_err(a, b))
    worst_t = 0.0
    for c, ref in SHEET_TIDAL.items():
        t = tidal_day(c)
        mine = (t["diesel_only_l"], t["hybrid_diesel_l"], t["elec_kwh"], t["diesel_only_h"], t["hybrid_h"], t["replaced"])
        for a, b in zip(mine, ref):
            worst_t = max(worst_t, abs(a - b) / max(abs(b), 1.0))
    return worst, worst_t


def write_outputs():
    rows = speed_table()
    with open(OUT / "boat_speed_table.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    tid = [tidal_day(c) for c in range(0, 6)]
    with open(OUT / "boat_tidal_day.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(tid[0])); w.writeheader(); w.writerows(tid)
    try:
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
        s = [r["speed_kmh"] for r in rows]
        ax[0].plot(s, [r["battery_kw"] for r in rows], "o-", color="#1c8a4a")
        ax[0].axvline(9, ls=":", color="#888"); ax[0].set_xlabel("Speed through water (km/h)"); ax[0].set_ylabel("Battery power (kW)")
        ax[0].set_title("Power rises steeply above 9 km/h"); ax[0].grid(alpha=.3)
        ax[1].plot(s, [r["range_still_km"] for r in rows], "o-", label="still water", color="#1c8a4a")
        ax[1].plot(s, [r["range_with_2kmh_km"] for r in rows], "o--", label="with 2 km/h current", color="#1f6f78")
        ax[1].plot(s, [r["range_against_2kmh_km"] for r in rows], "o--", label="against 2 km/h current", color="#c0272d")
        ax[1].axhline(36, ls=":", color="#888"); ax[1].text(5.1, 38, "36 km daily route", color="#555")
        ax[1].set_xlabel("Speed through water (km/h)"); ax[1].set_ylabel("Range on 4.6 kWh (km)"); ax[1].legend(); ax[1].grid(alpha=.3)
        ax[1].set_title("Range on one charge")
        fig.suptitle("Shurjo Ghat reference boat: model estimates, not measurements", y=1.0, fontsize=10, color="#555")
        fig.tight_layout(); fig.savefig(OUT / "boat_power_range.png", dpi=150); plt.close(fig)
    except ImportError:
        print("matplotlib not installed: skipped the plot")


if __name__ == "__main__":
    write_outputs()
    print("speed  kW    kWh/km  range still / with / against   h    diesel L/h")
    for r in speed_table():
        print(f"{r['speed_kmh']:>4}  {r['battery_kw']:.2f}  {r['kwh_per_km']:.3f}  {r['range_still_km']:6.1f} {r['range_with_2kmh_km']:6.1f} {r['range_against_2kmh_km']:6.1f}  {r['hours_per_charge']:5.1f}  {r['diesel_l_per_h']:.2f}")
    print("\ncurrent  diesel-only L  hybrid diesel L  electric kWh  hybrid h  diesel replaced")
    for c in range(0, 6):
        t = tidal_day(c)
        print(f"{c:>5}  {t['diesel_only_l']:12.2f}  {t['hybrid_diesel_l']:14.2f}  {t['elec_kwh']:12.2f}  {t['hybrid_h']:8.2f}  {t['replaced']*100:9.1f}%")
    w = weight_and_sinkage()
    print(f"\nRetrofit adds {w['net_kg']} kg ({w['pct']*100:.1f}% of the loaded boat), sinkage {w['sinkage_cm']:.2f} cm")
    a, b = check()
    print(f"\nCheck against the Boat Simulation sheet: worst speed-table error {a*100:.1f}%, worst tidal-day error {b*100:.1f}%")
    assert a < 0.03 and b < 0.03, "model drifted away from the sheet"
