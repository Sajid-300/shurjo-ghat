/* Shurjo Ghat simulation core: JavaScript ports of simulations/boat_sim.py, simulations/station_shadow.py,
   simulations/pack_flow.py and model/ghat_model.py. Tested against the Python scripts (see README in the repository). */
(function (root) {
'use strict';
const SG = {};

/* ------------------------------------------------------------------ boat_sim.py */
const B = { LWL: 8.2, USABLE_KWH: 4.6, CANOPY_KWH: 0.95, ROUTE_KM: 36, DIESEL_KMH: 12, ELEC_KMH: 9,
  K_FORM: 0.579, CW_A: 0.1727, CW_N: 3.968, WETTED: 10.70, ETA: 0.502, MARGIN: 1.15, DIESEL_L_PER_KW: 0.428,
  RHO: 1000, NU: 1.14e-6, G: 9.81 };
SG.BOAT = B;
B.DAY_ENERGY_CAP = 5.55;
function cfIttc57(v) { const re = v * B.LWL / B.NU; return 0.075 / Math.pow(Math.log10(re) - 2, 2); }
function batteryKw(kmh) {
  const v = kmh / 3.6, fn = v / Math.sqrt(B.G * B.LWL);
  const r = 0.5 * B.RHO * v * v * B.WETTED * ((1 + B.K_FORM) * cfIttc57(v) + B.CW_A * Math.pow(fn, B.CW_N));
  return B.MARGIN * r * v / B.ETA / 1000;
}
function speedRow(s, usable) {
  usable = usable === undefined ? B.USABLE_KWH : usable;
  const p = batteryKw(s), kwhKm = p / s;
  return { speed_kmh: s, battery_kw: p, kwh_per_km: kwhKm, range_still_km: usable / kwhKm,
    range_with_2kmh_km: usable / (p / (s + 2)), range_against_2kmh_km: usable / (p / (s - 2)),
    hours_per_charge: usable / p, diesel_l_per_h: B.DIESEL_L_PER_KW * p };
}
function tidalDay(current, o) {
  o = o || {};
  const route = o.route === undefined ? B.ROUTE_KM : o.route, cap = o.cap === undefined ? B.DAY_ENERGY_CAP : o.cap,
    vE = o.v_elec === undefined ? B.ELEC_KMH : o.v_elec, vD = o.v_diesel === undefined ? B.DIESEL_KMH : o.v_diesel;
  const leg = route / 2;
  const tDiesel = leg / (vD - current) + leg / (vD + current);
  const dieselOnlyL = B.DIESEL_L_PER_KW * batteryKw(vD) * tDiesel;
  const p = batteryKw(vE);
  const tElecFull = leg / (vE - current) + leg / (vE + current);
  const eNeed = p * tElecFull;
  if (eNeed <= cap) return { current, diesel_only_l: dieselOnlyL, hybrid_diesel_l: 0, elec_kwh: eNeed, diesel_only_h: tDiesel, hybrid_h: tElecFull, replaced: 1 };
  const tE = cap / p, t1 = leg / (vE - current);
  let restT;
  if (tE <= t1) { const done = (vE - current) * tE; restT = (leg - done) / (vD - current) + leg / (vD + current); }
  else { const done = (vE + current) * (tE - t1); restT = (leg - done) / (vD + current); }
  const dieselL = B.DIESEL_L_PER_KW * batteryKw(vD) * restT;
  return { current, diesel_only_l: dieselOnlyL, hybrid_diesel_l: dieselL, elec_kwh: cap, diesel_only_h: tDiesel, hybrid_h: tE + restT, replaced: 1 - dieselL / dieselOnlyL };
}
SG.batteryKw = batteryKw; SG.speedRow = speedRow; SG.tidalDay = tidalDay;

/* ------------------------------------------------------------------ station_shadow.py */
const S = { LAT: 22.36, DECL: -23.44, MOD_L: 2.382, MOD_W: 1.134, N_ROWS: 2 };
SG.SHADOW = S;
const rad = d => d * Math.PI / 180, deg = r => r * 180 / Math.PI;
function declination(n) { return -23.44 * Math.cos(2 * Math.PI * (n + 10) / 365); }
function sun(haDeg, lat, decl) {
  const la = rad(lat), de = rad(decl), ha = rad(haDeg);
  const alt = Math.asin(Math.sin(la) * Math.sin(de) + Math.cos(la) * Math.cos(de) * Math.cos(ha));
  const az = Math.atan2(Math.sin(ha), Math.cos(ha) * Math.sin(la) - Math.tan(de) * Math.cos(la));
  return [deg(alt), deg(az)];
}
function rowGeometry(tiltDeg, haDeg, o) {
  o = o || {};
  const lat = o.lat === undefined ? S.LAT : o.lat, decl = o.decl === undefined ? S.DECL : o.decl,
    modL = o.mod_l === undefined ? S.MOD_L : o.mod_l, nRows = o.n_rows === undefined ? S.N_ROWS : o.n_rows;
  const t = rad(tiltDeg), rise = modL * Math.sin(t), foot = modL * Math.cos(t);
  const [alt, az] = sun(haDeg, lat, decl);
  const cz = Math.cos(rad(az));
  let prof, gap;
  if (alt <= 0 || cz <= 1e-9) { prof = 0; gap = 0; }
  else { const pr = Math.atan(Math.tan(rad(alt)) / cz); prof = deg(pr); gap = rise / Math.tan(pr); }
  return { tilt: tiltDeg, solar_hour: 12 + haDeg / 15, alt, az, profile: prof, rise_mm: rise * 1000, footprint_mm: foot * 1000,
    gap_mm: gap * 1000, pitch_mm: (foot + gap) * 1000, depth_mm: (nRows * foot + (nRows - 1) * gap) * 1000 };
}
SG.declination = declination; SG.sun = sun; SG.rowGeometry = rowGeometry;

/* ------------------------------------------------------------------ pack_flow.py */
const P = { N_PACKS: 34, N_CHARGERS: 20, MAX_RUNNING: 11, CHARGE_H: 2.357, PACK_USABLE_KWH: 2.304,
  CHG_KW_GRID: 58.4 * 20 / 1000 / 0.93, SANCTION_KW: 15, SHOP_KW: 0.35, DT: 5 / 60, ROOF_KWH_DAY: 22.62 };
SG.PACK = P;
const r3 = x => Math.round(x * 1000) / 1000, r2 = x => Math.round(x * 100) / 100;
function solarKw(h, roof) {
  roof = roof === undefined ? P.ROOF_KWH_DAY : roof;
  if (!(h >= 6.5 && h <= 17.5)) return 0;
  const peak = roof * Math.PI / 2 / 11;
  return peak * Math.sin(Math.PI * (h - 6.5) / 11);
}
function simulatePacks(o) {
  o = o || {};
  const days = o.days === undefined ? 2 : o.days, nDay = o.n_day === undefined ? 5 : o.n_day, nNight = o.n_night === undefined ? 5 : o.n_night,
    nFerry = o.n_ferry === undefined ? 8 : o.n_ferry, spare = o.spare === undefined ? 6 : o.spare,
    maxRun = o.max_running === undefined ? P.MAX_RUNNING : o.max_running, chargeH = o.charge_h === undefined ? P.CHARGE_H : o.charge_h,
    depart = o.depart === undefined ? 6.5 : o.depart, cFrom = o.charge_from === undefined ? 23 : o.charge_from,
    cTo = o.charge_to === undefined ? 17 : o.charge_to, roof = o.roof_kwh_day === undefined ? P.ROOF_KWH_DAY : o.roof_kwh_day;
  const DT = P.DT, need = 2 * nDay + nFerry;
  const windowOk = cFrom > cTo ? (h => h >= cFrom || h < cTo) : (h => h >= cFrom && h < cTo);
  const events = [[5.0, 'night_return'], [depart, 'depart'], [12.0, 'ferry_swap'], [16.0, 'night_collect'], [18.0, 'day_return']];
  let charged = spare, empty = need, charging = [];
  const log = [], shortfalls = [];
  const steps = Math.floor(days * 24 / DT + 1e-9), t0 = 23;
  const perDay = Math.round(24 / DT);
  for (let i = 0; i < steps; i++) {
    const t = t0 + i * DT, clock = ((t % 24) + 24) % 24, day = Math.floor(t / 24);
    const sod = ((Math.round(t / DT) % perDay) + perDay) % perDay;
    for (const [et, name] of events) {
      if (sod === Math.round(et / DT)) {
        if (name === 'night_return') empty += nNight;
        else if (name === 'depart') { const take = Math.min(need, charged); charged -= take; if (take < need) shortfalls.push([day, clock, need - take, 'departure']); }
        else if (name === 'ferry_swap') { empty += nFerry; const take = Math.min(nFerry, charged); charged -= take; if (take < nFerry) shortfalls.push([day, clock, nFerry - take, 'ferry swap']); }
        else if (name === 'night_collect') { const take = Math.min(nNight, charged); charged -= take; if (take < nNight) shortfalls.push([day, clock, nNight - take, 'night boats']); }
        else if (name === 'day_return') empty += need;
      }
    }
    charging = charging.map(r => r - DT);
    const done = charging.filter(r => r <= 1e-9).length;
    charged += done; charging = charging.filter(r => r > 1e-9);
    if (windowOk(clock)) {
      const free = maxRun - charging.length, start = Math.max(0, Math.min(free, empty));
      empty -= start; for (let k = 0; k < start; k++) charging.push(chargeH);
    }
    const running = charging.length, gridTot = running * P.CHG_KW_GRID, sol = Math.min(solarKw(clock, roof), gridTot);
    log.push({ day, clock: r3(clock), charged, charging: running, empty, charger_draw_kw: r2(gridTot), solar_used_kw: r2(sol),
      grid_import_kw: r2(gridTot - sol), shop_total_kw: r2(gridTot + P.SHOP_KW) });
  }
  return { log, shortfalls, need };
}
function summarisePacks(res, o) {
  o = o || {};
  const depart = o.depart === undefined ? 6.5 : o.depart, peak = o.peak || [17, 23], DT = P.DT;
  const d = res.log.filter(r => r.day === 1 && r.clock >= 23).concat(res.log.filter(r => r.day === 2 && r.clock < 23));
  const mx = f => d.reduce((a, r) => Math.max(a, f(r)), -Infinity);
  const peakRun = mx(r => r.charging), peakKw = mx(r => r.charger_draw_kw), peakShop = mx(r => r.shop_total_kw);
  const peakHours = d.filter(r => r.clock >= peak[0] && r.clock < peak[1] && r.charging > 0).length * DT;
  const gridKwh = d.reduce((a, r) => a + r.grid_import_kw * DT, 0), solKwh = d.reduce((a, r) => a + r.solar_used_kw * DT, 0);
  const night = d.filter(r => r.clock < 5 && r.charging > 0).map(r => r.clock);
  const doneT = night.length ? Math.max.apply(null, night) : null;
  const pre = d.filter(r => r.clock >= depart - 0.6 && r.clock < depart - 0.1).map(r => r.charged);
  return { peak_chargers: peakRun, peak_charger_kw: peakKw, peak_shop_kw: peakShop, peak_hour_charging_h: peakHours, grid_kwh: gridKwh, solar_kwh: solKwh,
    overnight_charging_ends: doneT, charged_before_departure: pre.length ? Math.min.apply(null, pre) : null,
    shortfalls: res.shortfalls.filter(s => s[0] >= 1), d };
}
SG.simulatePacks = simulatePacks; SG.summarisePacks = summarisePacks; SG.solarKw = solarKw;

/* ------------------------------------------------------------------ model/ghat_model.py */
const BASE = { diesel: 135, fd_L: 4.5, f_rep: 0.7, f_upk: 25, days_day: 210, days_night: 200, pass_f: 300, pass_p: 240, other: 0, p_L: 3, p_rep: 0.8,
  p_upk: 20, p_days: 300, p_kwh: 3.0, p_packs: 1.5, can_pas: 0, tariff: 10.75, demand: 90, load: 15, lfp: 23000, pack_kwh: 2.56, case: 3500, kit: 48000,
  canopy: 33500, pv_out: 8257, st_cost: 280000, charger: 7500, solar_w: 45, fitout: 80000, tracker: 3000, mon: 15000, launch: 40000, cont: 0.08, comm: 10,
  rent: 3000, tech: 8000, data: 100, mnt_k: 0.025, mnt_s: 0.01, ins: 0.015, fees: 0.02, life_b: 8, life_k: 7, life_s: 20, life_e: 6, loan: 0.5, rate: 0.04,
  tenor: 5, tax: 0.275, night_packs: 2, day: 5, night: 5, pas: 8, kwp: 5, grid_f: 5038, solar_f: 2703, solar_p: null, lessee: 10, days_mult_f: 1.0, days_mult_p: 1.0 };
SG.BASE = BASE;
function ghat(o) {
  const a = Object.assign({}, BASE, o || {});
  const fish = a.day + a.night, n = fish + a.pas;
  const packs = 2 * a.day + a.night_packs * a.night + Math.ceil(a.p_packs * a.pas - 1e-9) + 2;
  const fd = (a.day * a.days_day + a.night * a.days_night) * a.days_mult_f;
  const pd = a.pas * a.p_days * a.days_mult_p;
  const escale = fd ? fd / 2050 * (a.f_rep / 0.7) : 0;
  const gridF = a.grid_f * escale;
  const pchg = a.pas * a.p_kwh / 0.93 * a.p_days * a.days_mult_p;
  const sp = a.solar_p !== null && a.solar_p !== undefined ? a.solar_p : Math.min(0.5 * pchg, a.pv_out - a.solar_f);
  const exported = Math.max(0, a.pv_out - a.solar_f - sp);
  const gridP = Math.max(0, pchg - sp);
  const cPacks = packs * (a.pack_kwh * a.lfp + a.case), cKit = n * a.kit, cCan = (fish + (a.can_pas ? a.pas : 0)) * a.canopy;
  const cSol = a.st_cost, cChg = (n + 2) * a.charger, cFit = a.fitout, cTrk = n * a.tracker + a.mon;
  const sub = cPacks + cKit + cCan + cSol + cChg + cFit + cTrk + a.launch;
  const capex = sub * (1 + a.cont);
  const rev = a.pass_f * fd + a.pass_p * pd + a.other;
  const cost = (gridF + gridP) * a.tariff + 12 * a.demand * a.load + (fd + pd) * 2 * a.comm + pd * a.lessee + 12 * a.rent + 12 * a.tech + 12 * n * a.data
    + a.mnt_k * (cKit + cCan) + a.mnt_s * (cSol + cChg + cFit) + a.ins * (cPacks + cKit + cCan) + a.fees * (a.pass_f * fd + a.pass_p * pd) - exported * a.tariff;
  const ebitda = rev - cost;
  const dep = cPacks / a.life_b + (cKit + cCan) / a.life_k + cSol / a.life_s + (cChg + cFit + cTrk) / a.life_e;
  const taxpaid = Math.max(0, ebitda - dep) * a.tax;
  const pb = ebitda - taxpaid > 0 ? capex / (ebitda - taxpaid) : Infinity;
  const loanamt = a.loan * capex, pmt = loanamt * a.rate / (1 - Math.pow(1 + a.rate, -a.tenor));
  const interest = loanamt * a.rate, npbt = ebitda - dep - interest, tax1 = Math.max(0, npbt) * a.tax;
  const keepF = a.fd_L * a.f_rep * a.diesel + a.f_upk - a.pass_f, keepP = a.p_L * a.p_rep * a.diesel + a.p_upk - a.pass_p;
  const dieselL = a.fd_L * a.f_rep * fd + a.p_L * a.p_rep * pd;
  const co2 = dieselL * 2.68 / 1000 - (gridF + gridP - exported) * 0.62 / 1000;
  return { capex, rev, cost, ebitda, margin: ebitda / rev, dep, pb_tax: pb, pb_pre: ebitda ? capex / ebitda : 0, cover: ebitda / pmt,
    cash_after_loan_tax: ebitda - pmt - tax1, keep_f: keepF, keep_p: keepP, diesel_L: dieselL, co2, packs, pmt,
    c_packs: cPacks, c_kit: cKit, c_can: cCan, c_sol: cSol, c_chg: cChg, c_fit: cFit, c_trk: cTrk, n };
}
SG.ghat = ghat;

/* Monte Carlo as in model/monte_carlo.py (own seeded generator, so draws differ from Python's but the ranges are the same) */
function mulberry32(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
SG.MC_RANGES = { diesel: [115, 135, 160], f_rep: [.5, .7, .85], p_rep: [.6, .8, .9], df: [.75, 1, 1.1], dp: [.85, 1, 1.05], lfp: [20000, 23000, 27000], kit: [42000, 48000, 58000], tariff: [9.6, 10.75, 12.5] };
function monteCarlo(base, N, seed, ranges) {
  ranges = ranges || SG.MC_RANGES; const rnd = mulberry32(seed || 7);
  const tri = (lo, m, hi) => { const u = rnd(), c = (m - lo) / (hi - lo); return u < c ? lo + Math.sqrt(u * (hi - lo) * (m - lo)) : hi - Math.sqrt((1 - u) * (hi - lo) * (hi - m)); };
  const pb = [], kf = [];
  for (let i = 0; i < N; i++) {
    const o = Object.assign({}, base, { diesel: tri.apply(null, ranges.diesel), f_rep: tri.apply(null, ranges.f_rep), p_rep: tri.apply(null, ranges.p_rep),
      days_mult_f: tri.apply(null, ranges.df), days_mult_p: tri.apply(null, ranges.dp), lfp: tri.apply(null, ranges.lfp), kit: tri.apply(null, ranges.kit), tariff: tri.apply(null, ranges.tariff) });
    const r = ghat(o); pb.push(r.pb_tax); kf.push(r.keep_f);
  }
  return { pb, kf };
}
SG.monteCarlo = monteCarlo;


/* Battery pack as in simulations/battery_pack.py (16S 50 Ah LiFePO4 packs, generic OCV curve and linear fade: assumptions) */
const BP = { CELLS_S: 16, CELL_AH: 50, PACK_KWH: 2.56, SOC_MIN: 0.05, SOC_MAX: 0.95, N_PACKS: 2, R_PACK: 0.018, BMS_CONT_A: 50, CTRL_LIMIT_A: 45, LV_CUTOFF_V: 44,
  CHG_PACK_KW: 58.4 * 20 * 0.93 / 1000, RATED_CYCLES: 4000, EOL_CAPACITY: 0.80, CYCLES_PER_YEAR: 210, LIFE_YEARS: 8, RESALE: 0.10,
  PRICE_TK_KWH: 23000, CASE_TK: 3500, TARIFF: 10.75, CHG_EFF: 0.93, DIESEL_TK: 135, DIESEL_L_PER_KW: 0.428,
  OCV: [[0, 2.90], [5, 3.15], [10, 3.22], [20, 3.25], [30, 3.27], [40, 3.28], [50, 3.29], [60, 3.30], [70, 3.32], [80, 3.33], [90, 3.35], [95, 3.38], [100, 3.45]] };
function ocvCell(soc) {
  const p = Math.max(0, Math.min(100, soc * 100)), t = BP.OCV;
  for (let i = 0; i < t.length - 1; i++) { const a = t[i], b = t[i + 1]; if (p <= b[0]) return a[1] + (b[1] - a[1]) * (p - a[0]) / (b[0] - a[0]); }
  return t[t.length - 1][1];
}
function packOcv(soc) { return BP.CELLS_S * ocvCell(soc); }
function packCurrent(pKw, soc, r) {
  if (r === undefined) r = BP.R_PACK;
  const e = packOcv(soc), disc = e * e - 4 * r * pKw * 1000;
  return disc < 0 ? Infinity : (e - Math.sqrt(disc)) / (2 * r);
}
function discharge(powerKw, o) {
  o = o || {}; const n = o.n_packs === undefined ? BP.N_PACKS : o.n_packs, r = o.r === undefined ? BP.R_PACK : o.r, dt = o.dt || 1 / 60;
  const hours = o.hours === undefined ? null : o.hours;
  let soc = o.soc0 === undefined ? BP.SOC_MAX : o.soc0, t = 0, eOut = 0, stop = 'trip finished'; const rows = [];
  for (;;) {
    const ip = packCurrent(powerKw / n, soc, r), v = isFinite(ip) ? packOcv(soc) - ip * r : 0;
    rows.push({ t_h: t, soc, volts: v, amps_per_pack: ip, c_rate: ip / BP.CELL_AH, power_kw: powerKw, energy_kwh: eOut });
    if (hours !== null && t >= hours - 1e-9) break;
    if (soc <= BP.SOC_MIN + 1e-12) { stop = 'usable energy used'; break; }
    if (!isFinite(ip) || v < BP.LV_CUTOFF_V) { stop = 'low-voltage cut-off'; break; }
    const step = hours === null ? dt : Math.min(dt, hours - t);
    soc = Math.max(BP.SOC_MIN, soc - ip * step / BP.CELL_AH); eOut += powerKw * step; t += step;
  }
  return { rows, stop };
}
function summaryBp(res) {
  const rows = res.rows, last = rows[rows.length - 1];
  const minV = Math.min.apply(null, rows.map(r => r.volts)), maxA = Math.max.apply(null, rows.map(r => r.amps_per_pack)), maxC = Math.max.apply(null, rows.map(r => r.c_rate));
  return { hours: last.t_h, energy_kwh: last.energy_kwh, end_soc: last.soc, min_volts: minV, max_amps_per_pack: maxA, max_c_rate: maxC, stop: res.stop,
    within_bms: maxA <= BP.BMS_CONT_A && minV >= BP.LV_CUTOFF_V };
}
function chargeBp(soc0, soc1, dt) {
  soc0 = soc0 === undefined ? 0 : soc0; soc1 = soc1 === undefined ? 1 : soc1; dt = dt || 1 / 60;
  let soc = soc0, t = 0; const rows = [];
  for (;;) {
    rows.push({ t_h: t, soc, volts: packOcv(soc), pack_kw: BP.CHG_PACK_KW, grid_kw: BP.CHG_PACK_KW / BP.CHG_EFF });
    if (soc >= soc1 - 1e-12) break;
    const step = Math.min(dt, (soc1 - soc) * BP.PACK_KWH / BP.CHG_PACK_KW);
    soc = Math.min(soc1, soc + BP.CHG_PACK_KW * step / BP.PACK_KWH); t += step;
  }
  return rows;
}
function capacityAfter(cycles) { return 1 - (1 - BP.EOL_CAPACITY) * cycles / BP.RATED_CYCLES; }
function lifeTable(cpy, years, lifeYears) {
  cpy = cpy === undefined ? BP.CYCLES_PER_YEAR : cpy; years = years === undefined ? 12 : years; lifeYears = lifeYears === undefined ? BP.LIFE_YEARS : lifeYears;
  const rows = [];
  for (let y = 0; y <= years; y++) { const c = cpy * y, cap = capacityAfter(c); rows.push({ year: y, cycles: c, capacity: cap, in_service: y <= lifeYears && cap >= BP.EOL_CAPACITY }); }
  const cycLife = cpy ? BP.RATED_CYCLES / cpy : Infinity;
  return { rows, life: Math.min(lifeYears, cycLife), cycLife };
}
function costPerKwh(o) {
  o = o || {}; const g = (k, d) => o[k] === undefined ? d : o[k];
  const cpy = g('cpy', BP.CYCLES_PER_YEAR), life = g('life', BP.LIFE_YEARS), price = g('price', BP.PRICE_TK_KWH), tariff = g('tariff', BP.TARIFF), diesel = g('diesel', BP.DIESEL_TK);
  const packTk = BP.PACK_KWH * price + BP.CASE_TK;
  const served = Math.min(life, BP.RATED_CYCLES / cpy) * cpy * BP.PACK_KWH * (BP.SOC_MAX - BP.SOC_MIN);
  const wear = packTk * (1 - BP.RESALE) / served, energy = tariff / BP.CHG_EFF;
  return { pack_tk: packTk, delivered_kwh: served, wear, energy, total: wear + energy, diesel: diesel * BP.DIESEL_L_PER_KW };
}
SG.battery = { BP, ocvCell, packOcv, packCurrent, discharge, summary: summaryBp, charge: chargeBp, capacityAfter, lifeTable, costPerKwh };

/* ------------------------------------------------------------------ simulations/impact_sim.py */
const EF_DIESEL = 2.68, EF_GRID = 0.62;
const CARBON = { grid_ef: EF_GRID, lfp_ef: 62.0, pv_ef: 517.0, other: 0.25, canopy_kwp: 0.4, years: 8 };
const WATER = { spill: 0.001, lube: 0.004, bilge: 0.5, leak: 0.0005, density: 0.84, basin_m3: 30000.0, flushes: 2.0, cluster: 6, plume_m3: 50.0, lc50: 1.87, safety: 10.0 };
function splitOpts(defs, o) { const c = Object.assign({}, defs), g = {}; Object.keys(o || {}).forEach(k => { if (k in defs) c[k] = o[k]; else g[k] = o[k]; }); return [c, g]; }
function carbon(o) {
  const [c, g] = splitOpts(CARBON, o), a = Object.assign({}, BASE, g), r = ghat(g), fish = a.day + a.night;
  const dieselL = r.diesel_L, gross = dieselL * EF_DIESEL / 1000, gridKwh = (gross - r.co2) * 1000 / 0.62, gridT = gridKwh * c.grid_ef / 1000, net = gross - gridT;
  const packKwh = r.packs * a.pack_kwh, pvKwp = fish * c.canopy_kwp + a.kwp, packsT = packKwh * c.lfp_ef / 1000, pvT = pvKwp * c.pv_ef / 1000, othT = c.other * (packsT + pvT);
  const sets = Math.max(1, Math.ceil(c.years / a.life_b - 1e-9)), embodied = packsT * sets + pvT + othT;
  return { diesel_L: dieselL, gross_t: gross, grid_kwh: gridKwh, grid_t: gridT, net_t: net, pack_kwh: packKwh, pv_kwp: pvKwp, packs_t: packsT, pv_t: pvT, other_t: othT,
    embodied_t: embodied, payback_months: net > 0 ? embodied / net * 12 : Infinity, lifetime_net_t: net * c.years - embodied, years: c.years, per_boat_t: r.n ? net / r.n : 0, boats: r.n };
}
function water(o) {
  const [w, g] = splitOpts(WATER, o), a = Object.assign({}, BASE, g), r = ghat(g);
  const fd = (a.day * a.days_day + a.night * a.days_night) * a.days_mult_f, pd = a.pas * a.p_days * a.days_mult_p;
  const d0 = a.fd_L * fd + a.p_L * pd, d1 = d0 - r.diesel_L, frac = w.spill + w.lube * w.bilge + w.leak;
  const before = d0 * frac * w.density, after = d1 * frac * w.density, boatDays = fd + pd;
  const pbB = boatDays ? before * 1000 / boatDays : 0, pbA = boatDays ? after * 1000 / boatDays : 0;
  const avgB = before * 1e6 / 365 / (w.basin_m3 * 1000) / w.flushes, avgA = after * 1e6 / 365 / (w.basin_m3 * 1000) / w.flushes;
  const pulB = pbB * w.cluster * 1000 / (w.plume_m3 * 1000), pulA = pbA * w.cluster * 1000 / (w.plume_m3 * 1000), caution = w.lc50 / w.safety;
  return { diesel_before_L: d0, diesel_after_L: d1, frac, before_kg: before, after_kg: after, avoided_kg: before - after, avoided_pct: before ? (before - after) / before : 0,
    per_boat_g_before: pbB, per_boat_g_after: pbA, avg_before: avgB, avg_after: avgA, pulse_before: pulB, pulse_after: pulA, caution, lc50: w.lc50,
    pulse_before_pct_lc50: pulB / w.lc50, pulse_after_pct_lc50: pulA / w.lc50, pulse_before_x_caution: pulB / caution, pulse_after_x_caution: pulA / caution,
    avg_before_pct_lc50: avgB / w.lc50, boat_days: boatDays };
}
const FIVE_DIESEL_L = [4097, 16310, 28530, 40750, 52970];
function fiveYear(gridEf) { const c = carbon({ grid_ef: gridEf === undefined ? EF_GRID : gridEf }), ratio = c.net_t / c.gross_t; return FIVE_DIESEL_L.map((l, i) => ({ year: i + 1, diesel_L: l, net_t: l * EF_DIESEL / 1000 * ratio })); }
SG.IMPACT = { EF_DIESEL, EF_GRID, CARBON, WATER, FIVE_DIESEL_L }; SG.carbon = carbon; SG.water = water; SG.fiveYear = fiveYear;

if (typeof module !== 'undefined' && module.exports) module.exports = SG; else root.SG = SG;
})(typeof window !== 'undefined' ? window : globalThis);
