"""Shurjo Ghat impact simulation: carbon (decarbonization) and water pollution / aquatic life.

Both parts reuse the ghat model (model/ghat_model.py), so the diesel a ghat replaces, and the grid power it uses, are the same
numbers as in the economics. Run `python impact_sim.py` to print the design case and write out/impact_*.csv.

PART 1  CARBON
  Operating saving   diesel replaced x 2.68 kg CO2/L, minus the CO2 of the grid power used to charge (0.62 kg/kWh).
  Embodied carbon    what it took to make the packs, the panels and the other hardware, counted once (packs again if the
                     horizon is longer than the battery life).
  Carbon payback     embodied tonnes / net saving per year, in months.

PART 2  WATER POLLUTION AND AQUATIC LIFE
  Oil that reaches the water from a diesel boat is not measured for inboard country boats (the National Academies' Oil in the Sea III
  says inboard discharge rates are "not well characterized"), so the release is built from three channels with ASSUMED fractions
  of the diesel burned: refuelling spills, lube oil lost to the bilge and pumped out, and fuel leaks to the bilge and pumped out.
  The model compares two exposures with the lethal level for a young freshwater fish:
    (a) the average in the whole mooring reach near the ghat, flushed by the tide;
    (b) a short pulse in the water right around a cluster of boats at the ghat, assuming ALL the oil dissolves (worst case).
  Lethal level used: 7-day LC50 of diesel for fathead minnow, 1.87 mg/L (Washington Dept of Ecology, 2018). Our caution line is that
  divided by 10 (a common safety margin; our assumption). This is an indicative desk model, not a field measurement.
"""
import csv, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'model'))
from ghat_model import ghat, BASE

EF_DIESEL = 2.68      # kg CO2 per litre of diesel
EF_GRID = 0.62        # kg CO2 per kWh of grid power (Bangladesh)
CARBON = dict(grid_ef=EF_GRID, lfp_ef=62.0, pv_ef=517.0, other=0.25, canopy_kwp=0.4, years=8)
#   lfp_ef  kg CO2e per kWh of LFP battery made (median 62, range 54-69: Nature Communications 2024)
#   pv_ef   kg CO2e per kWp of Chinese PERC module on the national grid (517: Solar Energy / NSF 2024)
#   other   motors, controllers, cables, frames and chargers as a share of packs + panels (our assumption)
#   canopy_kwp  4 x 100 Wp on each fishing boat; shop roof is `kwp` in the ghat model (5 kWp)
WATER = dict(spill=0.001, lube=0.004, bilge=0.5, leak=0.0005, density=0.84, basin_m3=30000.0, flushes=2.0,
             cluster=6, plume_m3=50.0, lc50=1.87, safety=10.0)
#   spill  share of diesel lost at refuelling         lube   lube oil used per litre of diesel burned
#   bilge  share of lost lube oil that is pumped out  leak   share of diesel leaking to the bilge and pumped out
#   density kg of oil per litre                        basin_m3 water in the mooring reach near the ghat; flushes per day (two tides)
#   cluster boats discharging at the same spot in one hour; plume_m3 water around them (10 m x 5 m x 1 m)
#   lc50 mg/L, safety divisor for the caution line


def carbon(o=None, **kw):
    c = dict(CARBON); g = {}
    for k, v in dict(o or {}, **kw).items():
        (c if k in c else g).__setitem__(k, v)
    a = dict(BASE); a.update(g)
    r = ghat(g)
    fish = a['day'] + a['night']
    diesel_L = r['diesel_L']
    gross = diesel_L * EF_DIESEL / 1000
    grid_kwh = (gross - r['co2']) * 1000 / 0.62            # kWh of net grid power behind the model's CO2
    grid_t = grid_kwh * c['grid_ef'] / 1000
    net = gross - grid_t
    pack_kwh = r['packs'] * a['pack_kwh']
    pv_kwp = fish * c['canopy_kwp'] + a['kwp']
    packs_t = pack_kwh * c['lfp_ef'] / 1000
    pv_t = pv_kwp * c['pv_ef'] / 1000
    oth_t = c['other'] * (packs_t + pv_t)
    n_pack_sets = max(1, math.ceil(c['years'] / a['life_b'] - 1e-9))
    embodied = packs_t * n_pack_sets + pv_t + oth_t
    pay_m = embodied / net * 12 if net > 0 else float('inf')
    return dict(diesel_L=diesel_L, gross_t=gross, grid_kwh=grid_kwh, grid_t=grid_t, net_t=net, pack_kwh=pack_kwh, pv_kwp=pv_kwp,
                packs_t=packs_t, pv_t=pv_t, other_t=oth_t, embodied_t=embodied, payback_months=pay_m,
                lifetime_net_t=net * c['years'] - embodied, years=c['years'], per_boat_t=net / r['n'] if r['n'] else 0.0, boats=r['n'])


def water(o=None, **kw):
    w = dict(WATER); g = {}
    for k, v in dict(o or {}, **kw).items():
        (w if k in w else g).__setitem__(k, v)
    a = dict(BASE); a.update(g)
    r = ghat(g)
    fd = (a['day'] * a['days_day'] + a['night'] * a['days_night']) * a['days_mult_f']
    pd = a['pas'] * a['p_days'] * a['days_mult_p']
    d0 = a['fd_L'] * fd + a['p_L'] * pd                     # litres of diesel burned a year today
    d1 = d0 - r['diesel_L']                                 # litres still burned with the hybrid (diesel kept as back-up)
    frac = w['spill'] + w['lube'] * w['bilge'] + w['leak']  # oil reaching water per litre burned
    before = d0 * frac * w['density']                       # kg a year
    after = d1 * frac * w['density']
    boat_days = fd + pd
    per_boat_g_before = before * 1000 / boat_days if boat_days else 0.0
    per_boat_g_after = after * 1000 / boat_days if boat_days else 0.0
    avg_before = before * 1e6 / 365 / (w['basin_m3'] * 1000) / w['flushes']   # mg/L average in the reach
    avg_after = after * 1e6 / 365 / (w['basin_m3'] * 1000) / w['flushes']
    pulse_before = per_boat_g_before * w['cluster'] * 1000 / (w['plume_m3'] * 1000)   # g -> mg, m3 -> L
    pulse_after = per_boat_g_after * w['cluster'] * 1000 / (w['plume_m3'] * 1000)
    caution = w['lc50'] / w['safety']
    return dict(diesel_before_L=d0, diesel_after_L=d1, frac=frac, before_kg=before, after_kg=after, avoided_kg=before - after,
                avoided_pct=(before - after) / before if before else 0.0, per_boat_g_before=per_boat_g_before, per_boat_g_after=per_boat_g_after,
                avg_before=avg_before, avg_after=avg_after, pulse_before=pulse_before, pulse_after=pulse_after, caution=caution, lc50=w['lc50'],
                pulse_before_pct_lc50=pulse_before / w['lc50'], pulse_after_pct_lc50=pulse_after / w['lc50'],
                pulse_before_x_caution=pulse_before / caution, pulse_after_x_caution=pulse_after / caution,
                avg_before_pct_lc50=avg_before / w['lc50'], boat_days=boat_days)


FIVE_DIESEL_L = [4097, 16310, 28530, 40750, 52970]   # Five-Year Plan sheet, litres replaced each year (one new ghat a year)


def five_year(grid_ef=EF_GRID):
    """Tonnes of CO2 avoided each year of the five-year roll-out, using the design-case ratio of net to gross CO2."""
    ratio = carbon(grid_ef=grid_ef)['net_t'] / carbon(grid_ef=grid_ef)['gross_t']
    return [dict(year=i + 1, diesel_L=l, net_t=l * EF_DIESEL / 1000 * ratio) for i, l in enumerate(FIVE_DIESEL_L)]


if __name__ == '__main__':
    c = carbon(); w = water()
    print('CARBON design case (18 boats):')
    for k, v in c.items(): print(f'  {k:16s} {v:,.3f}')
    print('WATER design case:')
    for k, v in w.items(): print(f'  {k:22s} {v:,.4f}')
    print('FIVE YEAR:', [(y['year'], round(y['net_t'], 1)) for y in five_year()])
    out = HERE / 'out'; out.mkdir(exist_ok=True)
    with open(out / 'impact_carbon_sweep.csv', 'w', newline='') as f:
        wr = csv.writer(f); wr.writerow(['grid_ef_kg_per_kwh', 'f_rep', 'net_t_per_year', 'embodied_t', 'payback_months'])
        for ge in (0.3, 0.62, 0.8):
            for fr in (0.5, 0.7, 0.85):
                x = carbon(grid_ef=ge, f_rep=fr); wr.writerow([ge, fr, round(x['net_t'], 2), round(x['embodied_t'], 2), round(x['payback_months'], 2)])
    with open(out / 'impact_water_sweep.csv', 'w', newline='') as f:
        wr = csv.writer(f); wr.writerow(['cluster_boats', 'plume_m3', 'pulse_before_mg_l', 'pulse_after_mg_l', 'avg_mg_l_before'])
        for cl in (2, 6, 10):
            for pl in (20, 50, 200):
                x = water(cluster=cl, plume_m3=pl); wr.writerow([cl, pl, round(x['pulse_before'], 4), round(x['pulse_after'], 4), round(x['avg_before'], 6)])
    print('wrote', out / 'impact_carbon_sweep.csv', out / 'impact_water_sweep.csv')
