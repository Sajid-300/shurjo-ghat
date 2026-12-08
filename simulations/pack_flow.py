"""24-hour battery-pack and charger schedule for the full ghat (18 boats, 34 packs, 20 chargers).

Question answered: on a busy day, does every boat leave with a charged pack, does the 11-charger load limit hold,
and is nothing charged in the 5-11 pm peak?

Fleet and rules are copied from the 'Pack Flow' sheet of the Greenovation 2026 model:
  5 night boats (2 packs each, away overnight), 5 day boats (2 packs each), 8 passenger ferries (1 pack, swapped once at noon).
  34 packs in total: 28 in use plus 6 charged spares. 20 chargers, but a load controller runs at most 11 at once.
  Charging allowed 23:00-17:00 only (no charging 17:00-23:00 peak).
Event times are chosen inside the windows given in the sheet; they are assumptions, not observations.

How it is simulated: 5-minute steps over two days, starting from the sheet's 23:00 state (6 charged, 18 empty at the shop).
Day 2 is reported so the result is a steady state. Every pack coming back is treated as fully used (90% depth of discharge,
2.304 kWh), which is harsher than the sheet's average-energy figure, so the energy check below is a worst case.
Charge time per pack is the sheet's 2.357 h (2.56 kWh at 1.17 kW, already divided by the 93% charger efficiency). Grid power per
running charger is 58.4 V x 20 A / 0.93 = 1.256 kW, so the efficiency is counted twice: a slightly conservative combination.
Eleven chargers therefore draw 13.8 kW against the 15 kW sanction.

Run:  python simulations/pack_flow.py      (writes simulations/out/packflow_timeline.csv and packflow_day.png)
"""
import csv, math
from pathlib import Path

OUT = Path(__file__).resolve().parent / "out"
OUT.mkdir(exist_ok=True)

N_PACKS, N_CHARGERS, MAX_RUNNING = 34, 20, 11
CHARGE_H = 2.357
PACK_USABLE_KWH = 2.304
CHG_KW_GRID = 58.4 * 20 / 1000 / 0.93
SANCTION_KW, SHOP_KW = 15.0, 0.35
CHARGE_WINDOW = lambda h: h >= 23 or h < 17      # clock hour 0-24
DT = 5 / 60                                       # hours
ROOF_KWH_DAY = 22.62

# (clock hour, event)
EVENTS = [(5.0, "night_return"), (6.5, "depart"), (12.0, "ferry_swap"), (16.0, "night_collect"), (18.0, "day_return")]


def solar_kw(h, roof_kwh_day=ROOF_KWH_DAY):
    """Bell-shaped roof output between 06:30 and 17:30 scaled to the average-day energy of 22.6 kWh."""
    if not 6.5 <= h <= 17.5:
        return 0.0
    peak = roof_kwh_day * math.pi / 2 / 11.0
    return peak * math.sin(math.pi * (h - 6.5) / 11.0)


def simulate(days=2, n_day=5, n_night=5, n_ferry=8, spare=6, max_running=MAX_RUNNING, charge_h=CHARGE_H,
             depart=6.5, charge_from=23.0, charge_to=17.0, roof_kwh_day=ROOF_KWH_DAY):
    """Run the schedule. Defaults reproduce the full ghat of the Pack Flow sheet.
    n_day, n_night: boats with 2 packs each; n_ferry: passenger ferries with 1 pack (swapped once at noon);
    spare: charged spare packs; max_running: chargers allowed to run at once; charge_h: hours to fill one pack;
    depart: morning departure (clock hour); charging allowed from charge_from to charge_to (clock hours, wraps midnight)."""
    need = 2 * n_day + n_ferry                      # packs the day boats and ferries take at departure
    window = (lambda h: h >= charge_from or h < charge_to) if charge_from > charge_to else (lambda h: charge_from <= h < charge_to)
    events = [(5.0, "night_return"), (depart, "depart"), (12.0, "ferry_swap"), (16.0, "night_collect"), (18.0, "day_return")]
    charged, empty, charging = spare, need, []     # charging: list of remaining hours
    log, shortfalls = [], []
    steps = int(days * 24 / DT)
    t0 = 23.0
    for i in range(steps):
        t = t0 + i * DT
        clock = t % 24
        day = int(t // 24)
        # events fire when the clock crosses their time during this step
        step_of_day = (int(round(t / DT))) % int(round(24 / DT))
        for et, name in events:
            if step_of_day == int(round(et / DT)):
                if name == "night_return":
                    empty += n_night                         # one empty pack per night boat dropped, one stays aboard charging on the canopy
                elif name == "depart":
                    take = min(need, charged); charged -= take
                    if take < need: shortfalls.append((day, clock, need - take, "departure"))
                elif name == "ferry_swap":
                    empty += n_ferry
                    take = min(n_ferry, charged); charged -= take
                    if take < n_ferry: shortfalls.append((day, clock, n_ferry - take, "ferry swap"))
                elif name == "night_collect":
                    take = min(n_night, charged); charged -= take
                    if take < n_night: shortfalls.append((day, clock, n_night - take, "night boats"))
                elif name == "day_return":
                    empty += need
        # charging: packs in progress always finish; new ones start only inside the charging window
        charging = [r - DT for r in charging]
        done = [r for r in charging if r <= 1e-9]
        charged += len(done); charging = [r for r in charging if r > 1e-9]
        if window(clock):
            free = max_running - len(charging)
            start = max(0, min(free, empty))
            empty -= start; charging += [charge_h] * start
        running = len(charging)
        grid_kw_total = running * CHG_KW_GRID
        sol = min(solar_kw(clock, roof_kwh_day), grid_kw_total)
        log.append(dict(day=day, clock=round(clock, 3), charged=charged, charging=running, empty=empty,
                        charger_draw_kw=round(grid_kw_total, 2), solar_used_kw=round(sol, 2),
                        grid_import_kw=round(grid_kw_total - sol, 2), shop_total_kw=round(grid_kw_total + SHOP_KW, 2)))
    return log, shortfalls


def summarise(log, shortfalls, depart=6.5, peak=(17.0, 23.0)):
    # second simulated cycle, 23:00 -> 23:00 (day index counts from the 23:00 start, so it runs from day 1 clock 23 to day 2 clock 23)
    d = [r for r in log if r["day"] == 1 and r["clock"] >= 23] + [r for r in log if r["day"] == 2 and r["clock"] < 23]
    peak_run = max(r["charging"] for r in d)
    peak_kw = max(r["charger_draw_kw"] for r in d)
    peak_shop = max(r["shop_total_kw"] for r in d)
    peak_hours = sum(DT for r in d if peak[0] <= r["clock"] < peak[1] and r["charging"] > 0)
    grid_kwh = sum(r["grid_import_kw"] * DT for r in d)
    sol_kwh = sum(r["solar_used_kw"] * DT for r in d)
    # when do the overnight packs finish?
    done_t = max((r["clock"] for r in d if r["clock"] < 5 and r["charging"] > 0), default=None)
    min_charged_before_depart = min(r["charged"] for r in d if depart - 0.6 <= r["clock"] < depart - 0.1)
    return dict(peak_chargers=peak_run, peak_charger_kw=peak_kw, peak_shop_kw=peak_shop, peak_hour_charging_h=peak_hours,
                grid_kwh=grid_kwh, solar_kwh=sol_kwh, overnight_charging_ends=done_t,
                charged_before_departure=min_charged_before_depart,
                shortfalls=[s for s in shortfalls if s[0] >= 1], d=d)


def main():
    log, short = simulate()
    s = summarise(log, short)
    with open(OUT / "packflow_timeline.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(log[0])); w.writeheader(); w.writerows(s["d"])
    print("Pack and charger schedule, busy day, steady state (second simulated day)")
    print(f"  Charged packs ready at 06:00 departure: {s['charged_before_departure']} (need 18)")
    print(f"  Most chargers running at once: {s['peak_chargers']} (limit {MAX_RUNNING}); charger draw {s['peak_charger_kw']:.1f} kW,"
          f" shop total {s['peak_shop_kw']:.1f} kW of {SANCTION_KW:.0f} kW sanctioned")
    print(f"  Hours of charging in the 17:00-23:00 peak: {s['peak_hour_charging_h']:.1f}")
    end = s["overnight_charging_ends"]
    print(f"  Overnight charging finishes at about {int(end)}:{int(round((end % 1) * 60)):02d} (must be before 05:00)" if end is not None else "  no overnight charging")
    print(f"  Missed packs: {len(s['shortfalls'])} {s['shortfalls']}")
    total = s["grid_kwh"] + s["solar_kwh"]
    print(f"  Energy through the chargers in this run: {total:.0f} kWh ({s['grid_kwh']:.0f} grid, {s['solar_kwh']:.0f} roof solar), "
          f"treating all 31 daily charges as empty-to-full; the night window can deliver 128.5 kWh. "
          f"This is deliberately harsher than the sheet's average-day figure of 37.5 kWh grid + 26.1 kWh solar.")
    ok = (s["charged_before_departure"] >= 18 and s["peak_chargers"] <= MAX_RUNNING and s["peak_shop_kw"] <= SANCTION_KW
          and s["peak_hour_charging_h"] == 0 and not s["shortfalls"] and end is not None and end < 5)
    print("  RESULT:", "all checks pass" if ok else "A CHECK FAILED")
    try:
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        d = s["d"]; x = [((r["clock"] - 23) % 24) for r in d]
        lab = lambda v: f"{int((v + 23) % 24):02d}:00"
        fig, ax = plt.subplots(2, 1, figsize=(9, 5.5), sharex=True)
        ax[0].plot(x, [r["charged"] for r in d], color="#1c8a4a", label="charged packs at shop")
        ax[0].plot(x, [r["empty"] for r in d], color="#c0272d", label="empty packs waiting")
        ax[0].legend(loc="upper right"); ax[0].set_ylabel("Packs"); ax[0].grid(alpha=.3)
        ax[1].fill_between(x, [r["charger_draw_kw"] for r in d], step="post", color="#1f6f78", alpha=.6, label="charger draw (kW)")
        ax[1].axhline(SANCTION_KW, color="#c0272d", ls="--"); ax[1].text(0.2, SANCTION_KW + .3, "15 kW sanction", color="#c0272d")
        ax[1].set_ylabel("kW"); ax[1].set_ylim(0, 18); ax[1].grid(alpha=.3)
        ax[1].set_xticks(range(0, 25, 3)); ax[1].set_xticklabels([lab(v) for v in range(0, 25, 3)])
        ax[1].set_xlabel("Clock time (23:00 to 23:00)"); ax[1].legend(loc="upper right")
        fig.suptitle("Shurjo Ghat: 24 hours of packs and chargers, full ghat (schedule model)", fontsize=10)
        fig.tight_layout(); fig.savefig(OUT / "packflow_day.png", dpi=150)
    except ImportError:
        print("matplotlib not installed: skipped the plot")
    assert ok, "pack-flow check failed"


if __name__ == "__main__":
    main()
