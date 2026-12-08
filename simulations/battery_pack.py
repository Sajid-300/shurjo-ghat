"""LiFePO4 battery-pack simulation: voltage, current and charge level on the water, charging time, ageing and cost per kWh.

Question answered: do two 51.2 V 50 Ah packs run the boat for the 36 km day without leaving the BMS and controller limits,
how long do they take to charge, how long do they last at 210 cycles a year, and what does a kWh from them really cost
compared with diesel?

Pack and limits are copied from the 'Assumptions', 'Pack Flow' and 'Safety & Compliance' sheets of the Greenovation 2026 model:
  16 LFP cells in series, 50 Ah: 51.2 V, 2.56 kWh per pack, kept between 5% and 95% charge (90% depth of discharge, 2.304 kWh usable).
  Two packs in parallel on a boat = 4.608 kWh usable. BMS 50 A continuous per pack; motor controller limited to 45 A with a
  44 V low-voltage cut-off. Charger 58.4 V x 20 A at 93% efficiency = 1.086 kW into the pack: 2.357 h from empty to full.
  Battery life 8 years (calendar-limited), about 210 cycles a year against 4,000+ rated cycles, 10% resale value after 8 years.
  Pack price Tk 23,000/kWh plus a Tk 3,500 marine case; grid tariff Tk 10.75/kWh; diesel Tk 135/L.

Three things in this file are generic assumptions, not measurements, until a supplier's datasheet replaces them:
  the open-circuit voltage curve of an LFP cell (a typical curve), the pack's internal resistance (18 milliohm), and the linear
  capacity fade (80% of the original capacity after the rated 4,000 cycles).
The energy delivered on the water comes out about 3% above the 4.608 kWh nameplate because a real LFP cell averages about 3.3 V, not the 3.2 V nominal.
Charging is a constant power (the sheet's figure); the slow final taper of a real CC-CV charge is not modelled.
Boat power at each speed comes from boat_sim.py, so the two simulations always agree.

Run:  python simulations/battery_pack.py      (writes simulations/out/battery_*.csv and battery_pack.png)
"""
import csv, math
from pathlib import Path
from boat_sim import battery_kw

OUT = Path(__file__).resolve().parent / "out"
OUT.mkdir(exist_ok=True)

CELLS_S, CELL_AH, PACK_V, PACK_KWH = 16, 50.0, 51.2, 2.56
SOC_MIN, SOC_MAX = 0.05, 0.95
N_PACKS = 2
R_PACK = 0.018                 # ohm, whole pack incl. BMS and leads (assumption)
BMS_CONT_A, CTRL_LIMIT_A, LV_CUTOFF_V = 50.0, 45.0, 44.0
CHG_PACK_KW = 58.4 * 20 * 0.93 / 1000
RATED_CYCLES, EOL_CAPACITY = 4000, 0.80
CYCLES_PER_YEAR, LIFE_YEARS, RESALE = 210, 8, 0.10
PRICE_TK_KWH, CASE_TK, TARIFF, CHG_EFF = 23000, 3500, 10.75, 0.93
DIESEL_TK, DIESEL_L_PER_KW = 135.0, 0.428

# open-circuit voltage of one LFP cell against state of charge (percent): a typical curve (assumption)
OCV_CELL = [(0, 2.90), (5, 3.15), (10, 3.22), (20, 3.25), (30, 3.27), (40, 3.28), (50, 3.29), (60, 3.30),
            (70, 3.32), (80, 3.33), (90, 3.35), (95, 3.38), (100, 3.45)]


def ocv_cell(soc):
    p = max(0.0, min(100.0, soc * 100.0))
    for (a, va), (b, vb) in zip(OCV_CELL, OCV_CELL[1:]):
        if p <= b:
            return va + (vb - va) * (p - a) / (b - a)
    return OCV_CELL[-1][1]


def pack_ocv(soc):
    return CELLS_S * ocv_cell(soc)


def pack_current(p_pack_kw, soc, r=R_PACK):
    """Current from one pack that delivers p_pack_kw at its terminals: P = (OCV - I R) I."""
    e = pack_ocv(soc)
    disc = e * e - 4 * r * p_pack_kw * 1000
    if disc < 0:
        return float("inf")
    return (e - math.sqrt(disc)) / (2 * r)


def discharge(power_kw, n_packs=N_PACKS, soc0=SOC_MAX, hours=None, dt=1 / 60, r=R_PACK):
    """Run the packs at a constant terminal power until the usable window is used, a limit trips, or `hours` have passed."""
    soc, t, e_out, rows = soc0, 0.0, 0.0, []
    stop = "trip finished"
    while True:
        ip = pack_current(power_kw / n_packs, soc, r)
        v = pack_ocv(soc) - ip * r if math.isfinite(ip) else 0.0
        rows.append(dict(t_h=t, soc=soc, volts=v, amps_per_pack=ip, c_rate=ip / CELL_AH, power_kw=power_kw, energy_kwh=e_out))
        if hours is not None and t >= hours - 1e-9:
            break
        if soc <= SOC_MIN + 1e-12:
            stop = "usable energy used"; break
        if not math.isfinite(ip) or v < LV_CUTOFF_V:
            stop = "low-voltage cut-off"; break
        step = dt if hours is None else min(dt, hours - t)
        soc = max(SOC_MIN, soc - ip * step / CELL_AH)
        e_out += power_kw * step
        t += step
    return rows, stop


def summary(rows, stop):
    return dict(hours=rows[-1]["t_h"], energy_kwh=rows[-1]["energy_kwh"], end_soc=rows[-1]["soc"], min_volts=min(r["volts"] for r in rows),
                max_amps_per_pack=max(r["amps_per_pack"] for r in rows), max_c_rate=max(r["c_rate"] for r in rows), stop=stop,
                within_bms=max(r["amps_per_pack"] for r in rows) <= BMS_CONT_A and min(r["volts"] for r in rows) >= LV_CUTOFF_V)


def charge(soc0=0.0, soc1=1.0, dt=1 / 60):
    """Constant-power charge into one pack from soc0 to soc1 (the sheet's 2.357 h is the whole 2.56 kWh, 0% to 100%)."""
    soc, t, rows = soc0, 0.0, []
    while True:
        rows.append(dict(t_h=t, soc=soc, volts=pack_ocv(soc), pack_kw=CHG_PACK_KW, grid_kw=CHG_PACK_KW / CHG_EFF))
        if soc >= soc1 - 1e-12:
            break
        step = min(dt, (soc1 - soc) * PACK_KWH / CHG_PACK_KW)
        soc = min(soc1, soc + CHG_PACK_KW * step / PACK_KWH); t += step
    return rows


def capacity_after(cycles):
    """Share of original capacity left after a number of full cycles (linear fade to 80% at the rated cycles)."""
    return 1.0 - (1.0 - EOL_CAPACITY) * cycles / RATED_CYCLES


def life_table(cycles_per_year=CYCLES_PER_YEAR, years=12, life_years=LIFE_YEARS):
    rows = []
    for y in range(years + 1):
        c = cycles_per_year * y
        rows.append(dict(year=y, cycles=c, capacity=capacity_after(c), in_service=y <= life_years and capacity_after(c) >= EOL_CAPACITY))
    cyc_life = RATED_CYCLES / cycles_per_year if cycles_per_year else float("inf")
    return rows, min(life_years, cyc_life), cyc_life


def cost_per_kwh(cycles_per_year=CYCLES_PER_YEAR, life_years=LIFE_YEARS, pack_price=PRICE_TK_KWH, tariff=TARIFF, diesel=DIESEL_TK):
    pack_tk = PACK_KWH * pack_price + CASE_TK
    served = min(life_years, RATED_CYCLES / cycles_per_year) * cycles_per_year * PACK_KWH * (SOC_MAX - SOC_MIN)
    wear = pack_tk * (1 - RESALE) / served
    energy = tariff / CHG_EFF
    return dict(pack_tk=pack_tk, delivered_kwh=served, wear=wear, energy=energy, total=wear + energy, diesel=diesel * DIESEL_L_PER_KW)


def boat_case(speed_kmh=9.0):
    p = battery_kw(speed_kmh)
    rows, stop = discharge(p)
    return p, rows, summary(rows, stop)


def check():
    """Return a list of (name, value, expected, ok). Expected values come from the model's sheets and from boat_sim.py."""
    out = []
    usable = N_PACKS * PACK_KWH * (SOC_MAX - SOC_MIN)
    out.append(("usable energy of two packs (kWh)", usable, 4.608, abs(usable - 4.608) < 1e-9))
    ch = charge()[-1]["t_h"]
    out.append(("charge time from empty to full (h)", ch, 2.357, abs(ch - 2.357) / 2.357 < 0.01))
    p, rows, s = boat_case(9.0)
    h_sheet = usable / p
    out.append(("hours at 9 km/h (h) vs usable/power", s["hours"], h_sheet, abs(s["hours"] - h_sheet) / h_sheet < 0.03))
    bus = s["max_amps_per_pack"] * N_PACKS
    out.append(("boat current at 9 km/h (A, both packs) under the 45 A controller limit", bus, CTRL_LIMIT_A, bus < CTRL_LIMIT_A))
    out.append(("lowest voltage at 9 km/h (V) above the 44 V cut-off", s["min_volts"], LV_CUTOFF_V, s["min_volts"] > LV_CUTOFF_V))
    cyc = CYCLES_PER_YEAR * LIFE_YEARS
    out.append(("cycles in 8 years against 4,000 rated", cyc, RATED_CYCLES, cyc < RATED_CYCLES))
    return out


def write_outputs():
    p, rows, s = boat_case(9.0)
    for name, data in (("battery_discharge_9kmh.csv", rows), ("battery_charge.csv", charge()), ("battery_life.csv", life_table()[0])):
        with open(OUT / name, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0])); w.writeheader(); w.writerows(data)
    try:
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(1, 3, figsize=(13, 3.9))
        ax[0].plot([r["t_h"] for r in rows], [r["soc"] * 100 for r in rows], color="#1c8a4a"); ax[0].set_ylabel("Charge (%)"); ax[0].set_xlabel("Hours at 9 km/h")
        a2 = ax[0].twinx(); a2.plot([r["t_h"] for r in rows], [r["volts"] for r in rows], color="#1f6f78"); a2.set_ylabel("Pack voltage (V)")
        ax[0].set_title("On the water"); ax[0].grid(alpha=.3)
        c = charge(); ax[1].plot([r["t_h"] for r in c], [r["soc"] * 100 for r in c], color="#c0762d"); ax[1].set_xlabel("Hours on the charger"); ax[1].set_ylabel("Charge (%)")
        ax[1].set_title("Charging one pack"); ax[1].grid(alpha=.3)
        lt, _, _ = life_table(); ax[2].plot([r["year"] for r in lt], [r["capacity"] * 100 for r in lt], "o-", color="#1c8a4a")
        ax[2].axhline(80, ls=":", color="#888"); ax[2].axvline(LIFE_YEARS, ls=":", color="#c0272d"); ax[2].set_xlabel("Years at 210 cycles a year"); ax[2].set_ylabel("Capacity left (%)")
        ax[2].set_title("Ageing (assumed linear fade)"); ax[2].grid(alpha=.3)
        fig.suptitle("Shurjo Ghat battery pack: model estimates with generic LFP assumptions, not measurements", fontsize=10, color="#555")
        fig.tight_layout(); fig.savefig(OUT / "battery_pack.png", dpi=150); plt.close(fig)
    except ImportError:
        print("matplotlib not installed: skipped the plot")


def main():
    write_outputs()
    p, rows, s = boat_case(9.0)
    print(f"Boat at 9 km/h needs {p:.2f} kW from the packs: {s['max_amps_per_pack']:.1f} A per pack ({s['max_c_rate']:.2f} C), "
          f"{s['min_volts']:.1f} V at the lowest, {s['hours']:.2f} h and {s['energy_kwh']:.2f} kWh until {s['stop']}.")
    life, yrs, cyc_life = life_table()
    print(f"Capacity after 8 years at 210 cycles a year: {capacity_after(1680)*100:.1f}% (rated life would be {cyc_life:.0f} years by cycles, so the 8-year calendar life governs).")
    c = cost_per_kwh()
    print(f"Cost of a kWh from the pack: Tk {c['energy']:.1f} power + Tk {c['wear']:.1f} wear = Tk {c['total']:.1f}, against Tk {c['diesel']:.1f} for diesel.")
    ok = True
    for name, val, exp, good in check():
        print(f"  [{'ok' if good else 'FAIL'}] {name}: {val:.4g} (reference {exp:.4g})")
        ok &= good
    assert ok, "battery-pack check failed"


if __name__ == "__main__":
    main()
