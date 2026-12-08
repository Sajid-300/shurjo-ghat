/* Shurjo Ghat simulations lab: controls, charts and CSV export. Uses SG from lab_core.js. */
(function () {
'use strict';
const $ = (s, r) => (r || document).querySelector(s);
const fmt = (x, d) => isFinite(x) ? Number(x).toLocaleString('en-US', { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 }) : 'n/a';
const lakh = x => fmt(x / 1e5, 1);
const clock = h => { h = ((h % 24) + 24) % 24; const m = Math.round((h % 1) * 60); return String(Math.floor(h + (m === 60 ? 1 : 0)) % 24).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0'); };
const GREEN = 'var(--green)', TEAL = 'var(--teal)', RED = '#c0272d', AMBER = '#E3A92E';

function toast(msg) {
  let t = $('.lab-toast'); if (!t) { t = document.createElement('div'); t.className = 'lab-toast'; t.setAttribute('role', 'status'); document.body.appendChild(t); }
  t.textContent = msg; t.classList.add('show'); clearTimeout(t._h); t._h = setTimeout(() => t.classList.remove('show'), 2200);
}
function download(name, rows) {
  if (!rows.length) return;
  const keys = Object.keys(rows[0]);
  const csv = [keys.join(',')].concat(rows.map(r => keys.map(k => { const v = r[k]; return typeof v === 'string' && /[",\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : (typeof v === 'number' ? +v.toPrecision(10) : v); }).join(','))).join('\n');
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([csv], { type: 'text/csv' })); a.download = name; document.body.appendChild(a); a.click();
  setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500); toast('Saved ' + name);
}
function niceTicks(a, b, n) {
  const span = b - a, raw = span / (n || 5), mag = Math.pow(10, Math.floor(Math.log10(raw))), f = raw / mag;
  const step = (f < 1.5 ? 1 : f < 3 ? 2 : f < 7 ? 5 : 10) * mag, out = [];
  for (let v = Math.ceil(a / step - 1e-9) * step; v <= b + 1e-9; v += step) out.push(+v.toPrecision(12));
  return out;
}
const niceCeil = v => { if (v <= 0) return 1; const m = Math.pow(10, Math.floor(Math.log10(v))), f = v / m; return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10) * m; };

/* ---------------------------------------------------------------- tiny SVG chart */
function chart(o) {
  const W = o.w || 680, H = o.h || 300, m = { l: 56, r: 16, t: 16, b: 46 };
  const [x0, x1] = o.x, [y0, y1] = o.y;
  const sx = v => m.l + (v - x0) / (x1 - x0) * (W - m.l - m.r), sy = v => H - m.b - (v - y0) / (y1 - y0) * (H - m.t - m.b);
  const s = [];
  (o.xticks || niceTicks(x0, x1, 6)).forEach(t => { s.push(`<line class="gridl" x1="${sx(t)}" x2="${sx(t)}" y1="${m.t}" y2="${H - m.b}"/><text x="${sx(t)}" y="${H - m.b + 16}" text-anchor="middle">${o.fx ? o.fx(t) : t}</text>`); });
  (o.yticks || niceTicks(y0, y1, 5)).forEach(t => { s.push(`<line class="gridl" x1="${m.l}" x2="${W - m.r}" y1="${sy(t)}" y2="${sy(t)}"/><text x="${m.l - 7}" y="${sy(t) + 4}" text-anchor="end">${o.fy ? o.fy(t) : t}</text>`); });
  s.push(`<line class="ax" x1="${m.l}" x2="${W - m.r}" y1="${H - m.b}" y2="${H - m.b}"/><line class="ax" x1="${m.l}" x2="${m.l}" y1="${m.t}" y2="${H - m.b}"/>`);
  if (o.band) s.push(`<rect x="${sx(o.band[0])}" y="${m.t}" width="${sx(o.band[1]) - sx(o.band[0])}" height="${H - m.t - m.b}" fill="${AMBER}" opacity=".13"/>`);
  (o.series || []).forEach(se => {
    let d = '', pen = false, first = null, last = null;
    se.pts.forEach(p => { if (p === null || p[1] === null || !isFinite(p[1])) { pen = false; return; } const yy = Math.max(y0, Math.min(y1, p[1])); d += (pen ? 'L' : 'M') + sx(p[0]).toFixed(1) + ',' + sy(yy).toFixed(1); if (!pen) first = p[0]; last = p[0]; pen = true; });
    if (se.area && d) s.push(`<path d="${d}L${sx(last)},${sy(y0)}L${sx(se.pts[0][0])},${sy(y0)}Z" fill="${se.color}" opacity=".22"/>`);
    if (d) s.push(`<path d="${d}" fill="none" stroke="${se.color}" stroke-width="2.4" ${se.dash ? 'stroke-dasharray="6 4"' : ''} stroke-linejoin="round"/>`);
  });
  (o.hlines || []).forEach(h => s.push(`<line x1="${m.l}" x2="${W - m.r}" y1="${sy(h.y)}" y2="${sy(h.y)}" stroke="${h.color || RED}" stroke-width="1.6" stroke-dasharray="5 4"/><text x="${W - m.r - 4}" y="${sy(h.y) - 5}" text-anchor="end" style="fill:${h.color || RED}">${h.label}</text>`));
  if (o.marker) s.push(`<line x1="${sx(o.marker[0])}" x2="${sx(o.marker[0])}" y1="${m.t}" y2="${H - m.b}" stroke="${AMBER}" stroke-width="1.5" stroke-dasharray="3 3"/>` + (o.marker[1] !== null && isFinite(o.marker[1]) ? `<circle cx="${sx(o.marker[0])}" cy="${sy(Math.max(y0, Math.min(y1, o.marker[1])))}" r="5.5" fill="${AMBER}" stroke="#15212B" stroke-width="1.5"/>` : ''));
  (o.series || []).forEach((se, i) => { if (se.label) { const lx = m.l + 10 + (o.legendX || 0), ly = m.t + 14 + i * 17; s.push(`<line x1="${lx}" x2="${lx + 20}" y1="${ly - 4}" y2="${ly - 4}" stroke="${se.color}" stroke-width="3" ${se.dash ? 'stroke-dasharray="5 3"' : ''}/><text x="${lx + 26}" y="${ly}" >${se.label}</text>`); } });
  if (o.xlabel) s.push(`<text x="${(m.l + W - m.r) / 2}" y="${H - 6}" text-anchor="middle" class="t">${o.xlabel}</text>`);
  if (o.ylabel) s.push(`<text transform="translate(14 ${(m.t + H - m.b) / 2}) rotate(-90)" text-anchor="middle" class="t">${o.ylabel}</text>`);
  return `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="${o.alt || 'chart'}">${s.join('')}</svg>`;
}

/* ---------------------------------------------------------------- panel framework */
const panels = {};
const hashState = {};
function ctlHTML(key, c) {
  if (c.type === 'chk') return `<div class="ctl chk"><label><input type="checkbox" id="${key}-${c.id}" ${c.val ? 'checked' : ''}> ${c.label}</label>${c.hint ? `<div class="hint">${c.hint}</div>` : ''}</div>`;
  return `<div class="ctl"><label for="${key}-${c.id}"><span>${c.label}</span><output id="${key}-${c.id}-o"></output></label><input type="range" id="${key}-${c.id}" min="${c.min}" max="${c.max}" step="${c.step}" value="${c.val}">${c.hint ? `<div class="hint">${c.hint}</div>` : ''}</div>`;
}
function buildPanel(key, def) {
  const p = { key, def, v: {} };
  panels[key] = p;
  const ctl = $('#ctl-' + key);
  let html = '';
  def.groups.forEach(g => { html += `<h4>${g.title}</h4>` + g.items.map(c => ctlHTML(key, c)).join(''); });
  html += `<h4>Quick settings</h4><div class="lab-btns" id="pre-${key}">${def.presets.map((pr, i) => `<button type="button" data-i="${i}">${pr.name}</button>`).join('')}</div>`;
  html += `<div class="lab-actions"><button type="button" data-act="reset">Reset all</button><button type="button" data-act="csv">Download CSV</button><button type="button" data-act="link">Copy link to these settings</button></div>`;
  ctl.innerHTML = html;
  const items = []; def.groups.forEach(g => g.items.forEach(c => items.push(c)));
  p.items = items;
  items.forEach(c => { p.v[c.id] = c.val; });
  function sync() {
    items.forEach(c => {
      const el = $('#' + key + '-' + c.id); if (!el) return;
      if (c.type === 'chk') el.checked = !!p.v[c.id]; else { el.value = p.v[c.id]; const o = $('#' + key + '-' + c.id + '-o'); if (o) o.textContent = (c.fmt ? c.fmt(+p.v[c.id]) : fmt(+p.v[c.id], c.dec || 0)) + (c.unit ? ' ' + c.unit : ''); }
    });
    const act = def.presets.findIndex(pr => items.every(c => { const w = pr.vals[c.id] === undefined ? c.val : pr.vals[c.id]; return Math.abs((+p.v[c.id]) - (+w)) < 1e-9; }));
    $$('#pre-' + key + ' button').forEach((b, i) => b.classList.toggle('on', i === act));
  }
  p.sync = sync;
  p.update = function () { sync(); def.render(p.v, $('#out-' + key), p); saveHash(); };
  ctl.addEventListener('input', e => {
    const id = e.target.id.slice(key.length + 1); const c = items.find(x => x.id === id); if (!c) return;
    p.v[id] = c.type === 'chk' ? e.target.checked : +e.target.value; p.update();
  });
  ctl.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.i !== undefined) { const pr = def.presets[+b.dataset.i]; items.forEach(c => { p.v[c.id] = pr.vals[c.id] !== undefined ? pr.vals[c.id] : c.val; }); p.update(); }
    else if (b.dataset.act === 'reset') { items.forEach(c => { p.v[c.id] = c.val; }); p.update(); toast('Back to the design case'); }
    else if (b.dataset.act === 'csv') { download(def.csvName, def.csv(p.v)); }
    else if (b.dataset.act === 'link') { const u = location.href.split('#')[0] + '#' + hashFor(key); (navigator.clipboard ? navigator.clipboard.writeText(u) : Promise.reject()).then(() => toast('Link copied'), () => { prompt('Copy this link', u); }); }
  });
  p.update();
}
function $$(s, r) { return Array.from((r || document).querySelectorAll(s)); }
function hashFor(key) {
  const p = panels[key], parts = [];
  p.items.forEach(c => { if (p.v[c.id] !== c.val) parts.push(c.id + '=' + (c.type === 'chk' ? (p.v[c.id] ? 1 : 0) : p.v[c.id])); });
  return 'lab/' + key + (parts.length ? '?' + parts.join('&') : '');
}
function saveHash() { try { const k = currentTab(); if (k) history.replaceState(null, '', '#' + hashFor(k)); } catch (e) { /* file:// in some browsers */ } }
function currentTab() { const t = $('.lab-tabs [aria-selected=true]'); return t ? t.dataset.tab : null; }
function showTab(k) {
  $$('.lab-tabs button').forEach(b => b.setAttribute('aria-selected', b.dataset.tab === k ? 'true' : 'false'));
  $$('.lab-panel').forEach(pn => { pn.hidden = pn.id !== 'panel-' + k; });
  if (panels[k]) panels[k].update();
}
function applyHash(h) {
  const m = /^#lab\/(\w+)(?:\?(.*))?$/.exec(typeof h === 'string' ? h : (location.hash || '')); if (!m || !panels[m[1]]) return false;
  const p = panels[m[1]];
  (m[2] || '').split('&').forEach(kv => { const [id, val] = kv.split('='); const c = p.items.find(x => x.id === id); if (c && val !== undefined) p.v[id] = c.type === 'chk' ? val === '1' : +val; });
  showTab(m[1]); if (!applyHash.done) { applyHash.done = 1; const r = $('#lab'); if (r) setTimeout(() => r.scrollIntoView(), 50); } return true;
}

/* ---------------------------------------------------------------- 1. Boat energy */
const BOAT = {
  csvName: 'shurjo_ghat_boat_speed_table.csv',
  groups: [
    { title: 'On the water', items: [
      { id: 'speed', label: 'Speed through the water', min: 4, max: 12, step: 0.5, val: 9, unit: 'km/h', dec: 1 },
      { id: 'current', label: 'River current', min: 0, max: 5, step: 0.5, val: 2, unit: 'km/h', dec: 1, hint: 'Used for the range with and against the current and for the round trip' },
      { id: 'route', label: 'Daily round trip', min: 10, max: 60, step: 2, val: 36, unit: 'km' }] },
    { title: 'Boat and battery', items: [
      { id: 'usable', label: 'Usable battery energy', min: 2, max: 9, step: 0.1, val: 4.6, unit: 'kWh', dec: 1, hint: 'Two 51.2 V 50 Ah packs give 4.6 kWh usable' },
      { id: 'canopy', type: 'chk', label: 'Count the canopy solar (+0.95 kWh on the trip)', val: true },
      { id: 'velec', label: 'Electric cruising speed', min: 5, max: 11, step: 0.5, val: 9, unit: 'km/h', dec: 1 },
      { id: 'vdiesel', label: 'Diesel cruising speed', min: 8, max: 14, step: 0.5, val: 12, unit: 'km/h', dec: 1 }] }],
  presets: [
    { name: 'Design case', vals: {} },
    { name: 'Still river', vals: { current: 0 } },
    { name: 'Payra tide (3 km/h)', vals: { current: 3 } },
    { name: 'Spring tide (5 km/h)', vals: { current: 5 } },
    { name: 'Long route (50 km)', vals: { route: 50 } },
    { name: 'Third pack (6.9 kWh)', vals: { usable: 6.9 } }],
  calc(v) {
    const U = v.usable, cap = U + (v.canopy ? SG.BOAT.CANOPY_KWH : 0), s = v.speed, c = v.current, p = SG.batteryKw(s);
    const row = { speed: s, p, kwhKm: p / s, still: U / (p / s), with: U / (p / (s + c)), against: s - c > 0.05 ? U / (p / (s - c)) : null, hours: U / p, dieselLph: SG.BOAT.DIESEL_L_PER_KW * p };
    const ok = v.velec > c + 0.05 && v.vdiesel > c + 0.05;
    const tide = ok ? SG.tidalDay(c, { route: v.route, cap, v_elec: v.velec, v_diesel: v.vdiesel }) : null;
    return { U, cap, row, tide, ok };
  },
  render(v, out) {
    const r = BOAT.calc(v), w = r.row, t = r.tide;
    let h = `<div class="res"><div><b>${fmt(w.p, 2)} kW</b><span>battery power at ${fmt(v.speed, 1)} km/h</span></div><div><b>${fmt(w.kwhKm, 3)}</b><span>kWh per km</span></div>
      <div><b>${fmt(w.still, 0)} km</b><span>range in still water on ${fmt(r.U, 1)} kWh</span></div>
      <div><b>${fmt(w.with, 0)} km</b><span>range with a ${fmt(v.current, 1)} km/h current</span></div>
      <div class="${w.against === null ? 'bad' : w.against < v.route / 2 ? 'warn' : ''}"><b>${w.against === null ? 'no headway' : fmt(w.against, 0) + ' km'}</b><span>range against the current</span></div>
      <div><b>${fmt(w.hours, 1)} h</b><span>running time per charge</span></div></div>`;
    h += `<h4 style="margin:6px 0 8px;font:700 15px 'Space Grotesk';color:var(--green)">Round trip of ${v.route} km, ${fmt(v.current, 1)} km/h current, half against and half with</h4>`;
    if (!t) h += `<p class="pill warn">The current is as fast as the cruising speed: choose a faster cruising speed or a gentler current.</p>`;
    else {
      const full = t.hybrid_diesel_l === 0;
      h += `<span class="pill ${full ? 'ok' : 'warn'}">${full ? 'Battery covers the whole trip' : 'Battery runs out: the last part is on diesel'}</span>
      <div class="res"><div><b>${fmt(t.diesel_only_l, 2)} L</b><span>diesel-only trip at ${fmt(v.vdiesel, 1)} km/h</span></div>
      <div><b>${fmt(t.hybrid_diesel_l, 2)} L</b><span>diesel on the hybrid trip</span></div>
      <div><b>${fmt(t.elec_kwh, 2)} kWh</b><span>electricity used (${fmt(r.cap, 2)} kWh available)</span></div>
      <div><b>${fmt(t.hybrid_h, 1)} h</b><span>hybrid trip time (diesel-only ${fmt(t.diesel_only_h, 1)} h)</span></div>
      <div class="${full ? '' : 'warn'}"><b>${fmt(t.replaced * 100, 0)}%</b><span>of the trip's diesel replaced<div class="bar"><i style="width:${Math.max(0, t.replaced * 100)}%"></i></div></span></div></div>`;
    }
    const sp = [], r1 = [], r2 = [], r3 = [];
    for (let s = 4; s <= 12.001; s += 0.25) { const pw = SG.batteryKw(s); sp.push([s, pw]); }
    for (let s = 5; s <= 12.001; s += 0.25) { const pw = SG.batteryKw(s); r1.push([s, r.U / (pw / s)]); r2.push([s, r.U / (pw / (s + v.current))]); r3.push([s, s - v.current > 0.05 ? r.U / (pw / (s - v.current)) : null]); }
    const ymax = niceCeil(Math.max(r2[0][1], r1[0][1]) * 1.02);
    h += chart({ x: [4, 12], y: [0, niceCeil(SG.batteryKw(12) * 1.05)], series: [{ pts: sp, color: GREEN }], marker: [v.speed, w.p], xlabel: 'Speed through the water (km/h)', ylabel: 'Battery power (kW)', alt: 'Battery power against speed', fy: x => fmt(x, 1) });
    h += chart({ x: [5, 12], y: [0, ymax], series: [{ pts: r1, color: GREEN, label: 'still water' }, { pts: r2, color: TEAL, dash: true, label: `with ${fmt(v.current, 1)} km/h current` }, { pts: r3, color: RED, dash: true, label: `against ${fmt(v.current, 1)} km/h current` }],
      hlines: [{ y: v.route, label: `${v.route} km daily round trip`, color: '#7a5200' }], marker: [v.speed, w.still], xlabel: 'Speed through the water (km/h)', ylabel: `Range on ${fmt(r.U, 1)} kWh (km)`, alt: 'Range against speed', legendX: 330, h: 320 });
    out.innerHTML = h;
  },
  csv(v) { const U = v.usable, c = v.current, rows = []; for (let s = 5; s <= 12; s += 0.5) { const p = SG.batteryKw(s); rows.push({ speed_kmh: s, battery_kw: p, kwh_per_km: p / s, range_still_km: U / (p / s), range_with_current_km: U / (p / (s + c)), range_against_current_km: s - c > 0.05 ? U / (p / (s - c)) : '', hours_per_charge: U / p, usable_kwh: U, current_kmh: c }); } return rows; }
};

/* ---------------------------------------------------------------- 2. Roof rows (shadow) */
const PLACES = { Hajirhat: 22.36, Barishal: 22.70, Khulna: 22.82, Sunamganj: 25.07 };
const dateOf = n => { const d = new Date(2026, 0, n); return d.getDate() + ' ' + d.toLocaleString('en-GB', { month: 'short' }); };
const SHADOW = {
  csvName: 'shurjo_ghat_row_shadow_by_hour.csv',
  groups: [
    { title: 'Site and day', items: [
      { id: 'lat', label: 'Latitude', min: 0, max: 35, step: 0.01, val: 22.36, unit: '°N', dec: 2, hint: 'Design value for the Hajirhat pilot (approximate)' },
      { id: 'day', label: 'Day of the year', min: 1, max: 365, step: 1, val: 355, fmt: x => dateOf(x), hint: '21 December has the lowest noon sun, so it sets the spacing' },
      { id: 'hour', label: 'Solar time', min: 7, max: 17, step: 0.25, val: 9, fmt: x => clock(x), hint: 'True solar time, not the clock on the wall' }] },
    { title: 'Array', items: [
      { id: 'tilt', label: 'Tilt towards south', min: 0, max: 40, step: 1, val: 15, unit: '°' },
      { id: 'modl', label: 'Module length (long side)', min: 1.6, max: 2.6, step: 0.001, val: 2.382, unit: 'm', dec: 3, hint: 'LONGi LR7-72HTH-615M is 2.382 × 1.134 m' },
      { id: 'rows', label: 'Rows', min: 2, max: 5, step: 1, val: 2 }] }],
  presets: [
    { name: 'Design case (21 Dec, 09:00)', vals: {} },
    { name: 'Equinox (21 Mar)', vals: { day: 80 } },
    { name: 'Midsummer (21 Jun)', vals: { day: 172 } },
    { name: '10° tilt', vals: { tilt: 10 } },
    { name: '22° tilt', vals: { tilt: 22 } },
    { name: 'Sunamganj latitude', vals: { lat: 25.07 } }],
  geo(v, hour, tilt) { return SG.rowGeometry(tilt === undefined ? v.tilt : tilt, (hour - 12) * 15, { lat: v.lat, decl: SG.declination(v.day), mod_l: v.modl, n_rows: v.rows }); },
  worst(v) { let w = 0, wh = 9; for (let h = 9; h <= 15.001; h += 0.25) { const g = SHADOW.geo(v, h); if (g.gap_mm > w) { w = g.gap_mm; wh = h; } } return [w, wh]; },
  render(v, out) {
    const g = SHADOW.geo(v, v.hour), [wg, wh] = SHADOW.worst(v), foot = g.footprint_mm;
    const up = g.alt > 0;
    let h = `<div class="res"><div class="${up ? '' : 'bad'}"><b>${fmt(g.alt, 1)}°</b><span>sun height at ${clock(v.hour)} on ${dateOf(v.day)}</span></div>
      <div><b>${fmt(g.az, 1)}°</b><span>sun bearing from south (${g.az < 0 ? 'east' : 'west'} of south)</span></div>
      <div><b>${up && g.gap_mm > 0 ? fmt(g.profile, 1) + '°' : 'n/a'}</b><span>sun angle seen from the side of the rows</span></div>
      <div><b>${fmt(g.rise_mm, 0)} mm</b><span>height of the raised edge</span></div>
      <div><b>${fmt(g.gap_mm, 0)} mm</b><span>shadow length = clear gap needed now</span></div>
      <div><b>${fmt(g.pitch_mm, 0)} mm</b><span>row pitch (front edge to front edge)</span></div></div>`;
    h += `<span class="pill ok">No shading from 09:00 to 15:00 needs a clear gap of ${fmt(wg, 0)} mm (worst at ${clock(wh)})</span><span class="pill warn">${v.rows} rows need ${fmt(SHADOW.geo(v, wh).depth_mm / 1000, 2)} m of roof depth</span>`;
    // side view
    const W = 680, Hh = 270, gy = 214, x0 = 64;
    let s = '';
    const depth = Math.max(g.depth_mm, 800), sc = Math.min((W - x0 - 40) / Math.max(depth, 1500), 140 / Math.max(g.rise_mm, 150));
    s += `<line x1="20" x2="${W - 20}" y1="${gy}" y2="${gy}" stroke="var(--soft)" stroke-width="2"/>`;
    for (let k = 0; k < v.rows; k++) { const lx = x0 + k * g.pitch_mm * sc, hx = lx + foot * sc, hy = gy - g.rise_mm * sc; s += `<line x1="${lx}" y1="${gy}" x2="${hx}" y2="${hy}" stroke="#2f58a8" stroke-width="9" stroke-linecap="round"/><line x1="${hx}" y1="${hy}" x2="${hx}" y2="${gy}" stroke="var(--soft)" stroke-width="2"/>`; }
    if (up && g.gap_mm > 0 && g.rise_mm > 0) {
      const tx = x0 + foot * sc, ty = gy - g.rise_mm * sc, gx = tx + g.gap_mm * sc, dxp = gx - tx, dyp = gy - ty, len = Math.hypot(dxp, dyp);
      const L = Math.min(120, (ty - 20) / (dyp / len)), sxn = tx - dxp / len * L, syn = ty - dyp / len * L;
      s += `<rect x="${tx}" y="${gy - 3}" width="${gx - tx}" height="7" fill="#15212B" opacity=".55"/><line x1="${tx}" y1="${ty}" x2="${gx}" y2="${gy}" stroke="${AMBER}" stroke-width="2.2" stroke-dasharray="6 4"/><line x1="${sxn}" y1="${syn}" x2="${tx}" y2="${ty}" stroke="${AMBER}" stroke-width="2.2"/>
        <circle cx="${sxn}" cy="${syn}" r="13" fill="${AMBER}" stroke="#7a5200" stroke-width="2"/><line x1="${tx}" y1="${gy + 22}" x2="${gx}" y2="${gy + 22}" stroke="var(--ink)" stroke-width="1.5" marker-start="url(#a1)" marker-end="url(#a1)"/><text x="${(tx + gx) / 2}" y="${gy + 40}" text-anchor="middle" class="t">clear gap ${fmt(g.gap_mm, 0)} mm</text>`;
    } else s += `<text x="${W / 2}" y="60" text-anchor="middle" class="t">${up ? 'At this hour the sun is not in the north-south plane: the front row casts no shadow on the back row.' : 'The sun is below the horizon at this hour.'}</text>`;
    s += `<text x="26" y="${gy + 40}">south</text><text x="${W - 60}" y="${gy + 40}">north</text><text x="${x0 + 10}" y="${gy - 14}" class="t">${v.tilt}° tilt</text>`;
    h += `<svg class="chart" viewBox="0 0 ${W} ${Hh}" role="img" aria-label="Side view of the module rows, the sun ray and the shadow"><defs><marker id="a1" viewBox="0 0 6 6" refX="3" refY="3" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0L6,3L0,6z" fill="var(--ink)"/></marker></defs>${s}</svg>`;
    // gap through the day
    const pts = []; for (let hh = 7; hh <= 17.001; hh += 0.25) { const q = SHADOW.geo(v, hh); pts.push([hh, q.gap_mm > 0 ? q.gap_mm : null]); }
    const gmax = niceCeil(Math.min(4000, Math.max(wg * 1.6, 600)));
    h += chart({ x: [7, 17], y: [0, gmax], series: [{ pts, color: GREEN, label: 'gap needed' }], band: [9, 15], marker: [v.hour, g.gap_mm > 0 ? g.gap_mm : null], xticks: [7, 9, 11, 13, 15, 17], fx: x => clock(x), xlabel: 'Solar time (shaded band = 09:00 to 15:00 design window)', ylabel: 'Clear gap needed (mm)', alt: 'Gap needed through the day', h: 280, fy: x => fmt(x) });
    h += `<p class="lab-note">Plain geometry: a south-facing tilted row casts a shadow of length (raised edge) ÷ tan(sun angle seen from the side). It ignores soft light and partial-shading losses. Same equations as <code class="inl">simulations/station_shadow.py</code>.</p>`;
    out.innerHTML = h;
  },
  csv(v) { const rows = []; for (let h = 7; h <= 17.001; h += 0.5) { const g = SHADOW.geo(v, h); rows.push({ solar_time: clock(h), sun_height_deg: g.alt, bearing_from_south_deg: g.az, side_angle_deg: g.profile, gap_mm: g.gap_mm, pitch_mm: g.pitch_mm, tilt_deg: v.tilt, latitude_deg: v.lat, day_of_year: v.day }); } return rows; }
};

/* ---------------------------------------------------------------- 3. Packs and chargers */
const PACKS = {
  csvName: 'shurjo_ghat_pack_flow_timeline.csv',
  groups: [
    { title: 'Fleet', items: [
      { id: 'nday', label: 'Day fishing boats (2 packs each)', min: 0, max: 10, step: 1, val: 5 },
      { id: 'nnight', label: 'Night fishing boats (2 packs each)', min: 0, max: 10, step: 1, val: 5 },
      { id: 'nferry', label: 'Passenger ferries (1 pack, swapped at noon)', min: 0, max: 14, step: 1, val: 8 },
      { id: 'spare', label: 'Charged spare packs', min: 0, max: 12, step: 1, val: 6 }] },
    { title: 'Shop and rules', items: [
      { id: 'maxrun', label: 'Chargers allowed to run at once', min: 1, max: 20, step: 1, val: 11, hint: '20 chargers are installed' },
      { id: 'chargeh', label: 'Time to fill one pack', min: 1.5, max: 4, step: 0.001, val: 2.357, unit: 'h', dec: 2, hint: '2.56 kWh at 1.17 kW (Pack Flow sheet)' },
      { id: 'sanction', label: 'Sanctioned load', min: 8, max: 25, step: 1, val: 15, unit: 'kW' },
      { id: 'depart', label: 'Morning departure', min: 5.5, max: 8.5, step: 0.25, val: 6.5, fmt: x => clock(x) },
      { id: 'cfrom', label: 'Charging may start from', min: 18, max: 24, step: 1, val: 23, fmt: x => clock(x), hint: 'Nothing starts in the evening peak' },
      { id: 'cto', label: 'and must stop by', min: 12, max: 20, step: 1, val: 17, fmt: x => clock(x) }] }],
  presets: [
    { name: 'Sheet case', vals: {} },
    { name: 'Only 8 chargers at once', vals: { maxrun: 8 } },
    { name: 'No spare packs', vals: { spare: 0 } },
    { name: 'More ferries (12)', vals: { nferry: 12, spare: 8 } },
    { name: 'Slow chargers (3 h)', vals: { chargeh: 3 } },
    { name: 'Early start 05:30', vals: { depart: 5.5 } }],
  opts(v) { return { n_day: v.nday, n_night: v.nnight, n_ferry: v.nferry, spare: v.spare, max_running: v.maxrun, charge_h: v.chargeh, depart: v.depart, charge_from: v.cfrom, charge_to: v.cto }; },
  run(v) { const o = PACKS.opts(v), res = SG.simulatePacks(o), s = SG.summarisePacks(res, { depart: v.depart }), need = res.need; return { s, need, total: 2 * v.nday + v.nferry + 2 * v.nnight + v.spare }; },
  render(v, out) {
    const { s, need, total } = PACKS.run(v);
    const checks = [
      ['Every boat leaves with a charged pack', s.charged_before_departure !== null && s.charged_before_departure >= need, `${s.charged_before_departure} charged at ${clock(v.depart)}, ${need} needed`],
      ['Chargers running at once within the limit', s.peak_chargers <= v.maxrun, `${s.peak_chargers} of ${v.maxrun}`],
      ['Shop load within the sanction', s.peak_shop_kw <= v.sanction, `${fmt(s.peak_shop_kw, 1)} kW of ${v.sanction} kW`],
      ['No charging in the 17:00 to 23:00 peak', s.peak_hour_charging_h === 0, `${fmt(s.peak_hour_charging_h, 1)} h`],
      ['No missed packs all day', s.shortfalls.length === 0, s.shortfalls.length ? s.shortfalls.map(x => `${x[2]} short at ${clock(x[1])} (${x[3]})`).join('; ') : 'none'],
      ['Night packs finish before the night boats return at 05:00', s.overnight_charging_ends !== null && s.overnight_charging_ends < 5, s.overnight_charging_ends === null ? 'no overnight charging' : 'ends at ' + clock(s.overnight_charging_ends)]];
    const allOk = checks.every(c => c[1]);
    let h = `<span class="pill ${allOk ? 'ok' : 'no'}">${allOk ? 'All checks pass' : checks.filter(c => !c[1]).length + ' check(s) fail'}</span><span class="pill warn">${total} packs in the system: ${2 * v.nday + v.nferry + 2 * v.nnight} in use + ${v.spare} spare</span>`;
    h += `<div class="scroll"><table class="sc"><tbody>${checks.map(c => `<tr><td>${c[1] ? '✓' : '✗'}</td><td>${c[0]}</td><td style="color:${c[1] ? 'var(--green)' : '#c0272d'}">${c[2]}</td></tr>`).join('')}</tbody></table></div>`;
    h += `<div class="res" style="margin-top:12px"><div><b>${fmt(s.peak_charger_kw, 1)} kW</b><span>highest charger draw</span></div><div><b>${fmt(s.grid_kwh, 0)} kWh</b><span>from the grid in a day (worst case: every pack empty to full)</span></div><div><b>${fmt(s.solar_kwh, 0)} kWh</b><span>from roof solar used by the chargers</span></div></div>`;
    const d = s.d, X = r => (r.clock - 23 + 24) % 24;
    const mk = f => d.map(r => [X(r), f(r)]);
    const lab = v2 => clock((v2 + 23) % 24);
    h += chart({ x: [0, 24], y: [0, niceCeil(total * 1.05)], xticks: [0, 3, 6, 9, 12, 15, 18, 21, 24], fx: lab, series: [{ pts: mk(r => r.charged), color: GREEN, label: 'charged packs at the shop' }, { pts: mk(r => r.empty), color: RED, label: 'empty packs waiting' }, { pts: mk(r => r.charging), color: TEAL, dash: true, label: 'packs charging now' }], xlabel: 'Clock time (23:00 to 23:00)', ylabel: 'Packs', alt: 'Packs through the day', band: [(17 - 23 + 24) % 24, 24], legendX: 150 });
    h += chart({ x: [0, 24], y: [0, Math.max(18, niceCeil(Math.max(v.sanction, s.peak_shop_kw) * 1.15))], xticks: [0, 3, 6, 9, 12, 15, 18, 21, 24], fx: lab, series: [{ pts: mk(r => r.charger_draw_kw), color: TEAL, area: true, label: 'charger draw (kW)' }], hlines: [{ y: v.sanction, label: v.sanction + ' kW sanction' }], xlabel: 'Clock time (shaded band = 17:00 to 23:00 peak, no charging)', ylabel: 'kW', alt: 'Charger load through the day', h: 260 });
    h += `<p class="lab-note">A schedule model with assumed event times (night boats return 05:00, day boats leave at the chosen time, ferries swap at 12:00, night boats collect at 16:00, day boats return 18:00). It counts packs and chargers, not battery chemistry. Same logic as <code class="inl">simulations/pack_flow.py</code>.</p>`;
    out.innerHTML = h;
  },
  csv(v) { return PACKS.run(v).s.d.map(r => Object.assign({ clock_time: clock(r.clock) }, r)); }
};


/* ---------------------------------------------------------------- 5. Battery pack */
const BATT = {
  csvName: 'shurjo_ghat_battery_discharge.csv',
  groups: [
    { title: 'The day on the water', items: [
      { id: 'speed', label: 'Speed through the water', min: 4, max: 12, step: 0.5, val: 9, unit: 'km/h', dec: 1, hint: 'Motor power comes from the boat model at this speed' },
      { id: 'route', label: 'Daily trip', min: 10, max: 60, step: 2, val: 36, unit: 'km' },
      { id: 'npacks', label: 'Packs on the boat (in parallel)', min: 1, max: 3, step: 1, val: 2 },
      { id: 'soc0', label: 'Charge when leaving the ghat', min: 60, max: 95, step: 5, val: 95, unit: '%' }] },
    { title: 'The pack (assumptions you can change)', items: [
      { id: 'rmo', label: 'Internal resistance of one pack', min: 10, max: 60, step: 1, val: 18, unit: 'mΩ', hint: 'Assumed 18 mΩ for a new pack, a supplier datasheet replaces it. It rises as a pack ages.' }] },
    { title: 'Ageing and cost', items: [
      { id: 'cpy', label: 'Full charge cycles per year', min: 50, max: 420, step: 10, val: 210 },
      { id: 'life', label: 'Calendar life of the pack', min: 4, max: 12, step: 1, val: 8, unit: 'years' },
      { id: 'price', label: 'Pack price', min: 15000, max: 35000, step: 500, val: 23000, unit: 'Tk/kWh' },
      { id: 'tariff', label: 'Grid tariff', min: 8, max: 14, step: 0.25, val: 10.75, unit: 'Tk/kWh', dec: 2 },
      { id: 'diesel', label: 'Diesel price', min: 90, max: 180, step: 5, val: 135, unit: 'Tk/L' }] }],
  presets: [
    { name: 'Design case', vals: {} },
    { name: 'Fast: 12 km/h', vals: { speed: 12 } },
    { name: 'Fast with one pack', vals: { speed: 12, npacks: 1 } },
    { name: 'Worn pack (45 mΩ)', vals: { rmo: 45 } },
    { name: 'Two trips a day (420 cycles)', vals: { cpy: 420 } },
    { name: 'Dear packs (Tk 30,000/kWh)', vals: { price: 30000 } },
    { name: 'Diesel at Tk 100', vals: { diesel: 100 } }],
  run(v) {
    const B = SG.battery, p = SG.batteryKw(v.speed), r = v.rmo / 1000;
    const res = B.discharge(p, { n_packs: v.npacks, soc0: v.soc0 / 100, r }), s = B.summary(res);
    const need = v.route / v.speed, bus = s.max_amps_per_pack * v.npacks;
    return { p, res, s, need, bus, chg: B.charge(), life: B.lifeTable(v.cpy, 12, v.life), cost: B.costPerKwh({ cpy: v.cpy, life: v.life, price: v.price, tariff: v.tariff, diesel: v.diesel }) };
  },
  render(v, out) {
    const B = SG.battery, BP = B.BP, o = BATT.run(v), s = o.s, c = o.cost, rows = o.res.rows;
    const usable = v.npacks * BP.PACK_KWH * (v.soc0 / 100 - BP.SOC_MIN);
    const checks = [
      ['The packs last the whole trip', s.hours >= o.need - 1e-9, `${fmt(s.hours, 1)} h available, ${fmt(o.need, 1)} h needed for ${v.route} km`],
      ['Current per pack within the BMS limit', s.max_amps_per_pack <= BP.BMS_CONT_A, `${fmt(s.max_amps_per_pack, 1)} A of ${BP.BMS_CONT_A} A`],
      ['Boat current within the motor controller limit', o.bus <= BP.CTRL_LIMIT_A, `${fmt(o.bus, 1)} A of ${BP.CTRL_LIMIT_A} A`],
      ['Voltage stays above the low-voltage cut-off', s.min_volts >= BP.LV_CUTOFF_V, `${fmt(s.min_volts, 1)} V, cut-off ${BP.LV_CUTOFF_V} V`],
      ['Cycles in the pack life below the rated 4,000', v.cpy * v.life <= BP.RATED_CYCLES, `${fmt(v.cpy * v.life, 0)} of ${fmt(BP.RATED_CYCLES, 0)}`]];
    const ok = checks.every(x => x[1]);
    let h = `<span class="pill ${ok ? 'ok' : 'no'}">${ok ? 'All checks pass' : checks.filter(x => !x[1]).length + ' check(s) fail'}</span><span class="pill warn">Ends because: ${s.stop}</span>`;
    h += `<div class="scroll"><table class="sc"><tbody>${checks.map(x => `<tr><td>${x[1] ? '✓' : '✗'}</td><td>${x[0]}</td><td style="color:${x[1] ? 'var(--green)' : '#c0272d'}">${x[2]}</td></tr>`).join('')}</tbody></table></div>`;
    h += `<div class="res" style="margin-top:12px"><div><b>${fmt(o.p, 2)} kW</b><span>motor power at ${fmt(v.speed, 1)} km/h</span></div><div><b>${fmt(s.max_amps_per_pack, 1)} A</b><span>highest current per pack (${fmt(s.max_c_rate, 2)} C)</span></div>
      <div><b>${fmt(s.min_volts, 1)} V</b><span>lowest pack voltage</span></div><div><b>${fmt(s.hours, 1)} h</b><span>running time on ${fmt(usable, 1)} kWh usable</span></div>
      <div><b>${fmt(o.chg[o.chg.length - 1].t_h, 2)} h</b><span>to fill one empty pack (1.09 kW charger)</span></div><div><b>${fmt(B.capacityAfter(v.cpy * v.life) * 100, 0)}%</b><span>capacity left at the end of its ${v.life} years</span></div></div>`;
    const mk = f => rows.map(r => [r.t_h, f(r)]), xmax = Math.max(1, Math.ceil(Math.max(s.hours, o.need) * 1.05));
    h += chart({ x: [0, xmax], y: [0, 100], series: [{ pts: mk(r => r.soc * 100), color: GREEN, area: true }], hlines: [{ y: BP.SOC_MIN * 100, label: '5% floor kept in reserve', color: RED }], marker: [Math.min(o.need, s.hours), null], xlabel: `Hours at ${fmt(v.speed, 1)} km/h (dashed line: ${fmt(o.need, 1)} h needed for ${v.route} km)`, ylabel: 'Charge (%)', alt: 'Charge level against time', h: 260 });
    const vmin = Math.floor(Math.min(s.min_volts, BP.LV_CUTOFF_V) - 1);
    h += chart({ x: [0, xmax], y: [vmin, 58], series: [{ pts: mk(r => r.volts), color: TEAL }], hlines: [{ y: BP.LV_CUTOFF_V, label: '44 V low-voltage cut-off' }], xlabel: 'Hours', ylabel: 'Pack voltage (V)', alt: 'Pack voltage against time', h: 250 });
    h += chart({ x: [0, xmax], y: [0, niceCeil(Math.max(60, s.max_amps_per_pack * 1.2))], series: [{ pts: mk(r => isFinite(r.amps_per_pack) ? r.amps_per_pack : null), color: AMBER }], hlines: [{ y: BP.BMS_CONT_A, label: '50 A BMS limit (per pack)' }, { y: BP.CTRL_LIMIT_A / v.npacks, label: `45 A controller limit (${fmt(BP.CTRL_LIMIT_A / v.npacks, 1)} A per pack)`, color: '#7a5200' }], xlabel: 'Hours', ylabel: 'Current per pack (A)', alt: 'Pack current against time', h: 250 });
    const cr = o.chg;
    h += chart({ x: [0, Math.ceil(cr[cr.length - 1].t_h * 2) / 2], y: [0, 100], series: [{ pts: cr.map(r => [r.t_h, r.soc * 100]), color: AMBER }], xlabel: 'Hours on the charger (58.4 V x 20 A at 93%)', ylabel: 'Charge (%)', alt: 'Charging one pack', h: 240 });
    h += chart({ x: [0, 12], y: [60, 100], series: [{ pts: o.life.rows.map(r => [r.year, r.capacity * 100]), color: GREEN }], hlines: [{ y: BP.EOL_CAPACITY * 100, label: '80% = end of rated life', color: '#7a5200' }], marker: [v.life, B.capacityAfter(v.cpy * v.life) * 100], xlabel: `Years at ${v.cpy} cycles a year (marker: end of the ${v.life}-year pack life)`, ylabel: 'Capacity left (%)', alt: 'Capacity against years', h: 240 });
    const mx = Math.max(c.total, c.diesel);
    h += `<h4 style="margin:10px 0 8px;font:700 15px 'Space Grotesk';color:var(--green)">What one kWh at the motor costs</h4><div class="hbars">
      <div class="hb"><span>Grid power for charging</span><div class="bar"><i style="width:${c.energy / mx * 100}%"></i></div><b>Tk ${fmt(c.energy, 1)}</b></div>
      <div class="hb"><span>Pack wear (price less ${BP.RESALE * 100}% resale, over ${fmt(c.delivered_kwh, 0)} kWh)</span><div class="bar"><i style="width:${c.wear / mx * 100}%;background:var(--amber)"></i></div><b>Tk ${fmt(c.wear, 1)}</b></div>
      <div class="hb"><span><strong>Electric total</strong></span><div class="bar"><i style="width:${c.total / mx * 100}%"></i></div><b>Tk ${fmt(c.total, 1)}</b></div>
      <div class="hb"><span>Diesel at Tk ${v.diesel}/L (0.428 L per kWh at the shaft)</span><div class="bar"><i style="width:${c.diesel / mx * 100}%;background:#c0272d"></i></div><b>Tk ${fmt(c.diesel, 1)}</b></div></div>`;
    h += `<p class="lab-note">Three inputs here are generic assumptions until a supplier datasheet replaces them: the LiFePO4 voltage curve, the 18 mΩ pack resistance, and a straight-line capacity fade to 80% at 4,000 cycles. The model uses constant motor power and constant-power charging, so it leaves out the slow end of a real charge. Boat power comes from the same function as the Boat energy tab. Same logic as <code class="inl">simulations/battery_pack.py</code>.</p>`;
    out.innerHTML = h;
  },
  csv(v) { const o = BATT.run(v); return o.res.rows.map(r => ({ hours: r.t_h, charge_pct: r.soc * 100, pack_volts: r.volts, amps_per_pack: r.amps_per_pack, c_rate: r.c_rate, motor_kw: r.power_kw, energy_kwh: r.energy_kwh, speed_kmh: v.speed, packs: v.npacks, resistance_mohm: v.rmo })); }
};

/* ---------------------------------------------------------------- 4. Business case */
const ECON_PRESETS = {
  stress: { diesel: 115, frep: 70 * 0 + 60, days: 87.5, lfp: 25300, kit: 52800, tariff: 12 }
};
const ECON = {
  csvName: 'shurjo_ghat_business_case.csv',
  groups: [
    { title: 'Fleet at the ghat', items: [
      { id: 'day', label: 'Day fishing boats', min: 0, max: 15, step: 1, val: 5 },
      { id: 'night', label: 'Night fishing boats', min: 0, max: 15, step: 1, val: 5 },
      { id: 'pas', label: 'Passenger ferries', min: 0, max: 20, step: 1, val: 8 }] },
    { title: 'Prices', items: [
      { id: 'diesel', label: 'Diesel price', min: 90, max: 180, step: 1, val: 135, unit: 'Tk/L' },
      { id: 'passf', label: 'Daily Pass, fishing boat', min: 150, max: 450, step: 5, val: 300, unit: 'Tk/day' },
      { id: 'passp', label: 'Daily Pass, passenger boat', min: 100, max: 400, step: 5, val: 240, unit: 'Tk/day' },
      { id: 'lfp', label: 'LiFePO4 pack price', min: 15000, max: 40000, step: 500, val: 23000, unit: 'Tk/kWh' },
      { id: 'kit', label: 'Retrofit kit per boat', min: 30000, max: 90000, step: 1000, val: 48000, unit: 'Tk' },
      { id: 'tariff', label: 'Grid tariff', min: 8, max: 15, step: 0.25, val: 10.75, unit: 'Tk/kWh', dec: 2 }] },
    { title: 'Operations and finance', items: [
      { id: 'days', label: 'Operating days (share of the plan)', min: 50, max: 120, step: 1, val: 100, unit: '%' },
      { id: 'frep', label: 'Share of fishing diesel replaced', min: 40, max: 90, step: 1, val: 70, unit: '%' },
      { id: 'loan', label: 'Share financed by a loan', min: 0, max: 80, step: 5, val: 50, unit: '%' },
      { id: 'rate', label: 'Loan interest', min: 2, max: 12, step: 0.5, val: 4, unit: '%', dec: 1 },
      { id: 'tenor', label: 'Loan years', min: 3, max: 8, step: 1, val: 5 }] }],
  presets: [
    { name: 'Design case', vals: {} },
    { name: 'Stress case', vals: { diesel: 115, frep: 60, days: 87, lfp: 25300, kit: 52800, tariff: 12 } },
    { name: '22 boats (14 ferries)', vals: { pas: 14 } },
    { name: 'Bad year (days -25%)', vals: { days: 75 } },
    { name: 'Cheap diesel (Tk 100)', vals: { diesel: 100 } },
    { name: 'Small ghat (6 boats)', vals: { day: 2, night: 2, pas: 2 } }],
  opts(v) { return { day: v.day, night: v.night, pas: v.pas, diesel: v.diesel, pass_f: v.passf, pass_p: v.passp, lfp: v.lfp, kit: v.kit, tariff: v.tariff, days_mult_f: v.days / 100, days_mult_p: v.days / 100, f_rep: v.frep / 100, loan: v.loan / 100, rate: v.rate / 100, tenor: v.tenor }; },
  render(v, out) {
    const o = ECON.opts(v), r = SG.ghat(o), pbOk = isFinite(r.pb_tax);
    const pbCls = !pbOk || r.pb_tax >= 8 ? 'bad' : r.pb_tax >= 6 ? 'warn' : '';
    let h = `<div class="res"><div><b>${r.n}</b><span>boats at the ghat</span></div><div><b>Tk ${lakh(r.capex)} lakh</b><span>total investment</span></div><div><b>Tk ${lakh(r.rev)} lakh</b><span>revenue a year</span></div>
      <div class="${r.ebitda <= 0 ? 'bad' : ''}"><b>Tk ${lakh(r.ebitda)} lakh</b><span>EBITDA (${fmt(r.margin * 100, 0)}% margin)</span></div>
      <div class="${pbCls}"><b>${pbOk ? fmt(r.pb_tax, 1) + ' yr' : 'never'}</b><span>payback after tax</span></div>
      <div class="${r.cover < 1 ? 'bad' : r.cover < 1.2 ? 'warn' : ''}"><b>${fmt(r.cover, 2)}×</b><span>loan cover (EBITDA ÷ loan payment); 1.2× is the gate</span></div>
      <div class="${r.keep_f < 0 ? 'bad' : ''}"><b>Tk ${fmt(r.keep_f, 0)}</b><span>kept per fishing day after the Pass</span></div>
      <div class="${r.keep_p < 0 ? 'bad' : ''}"><b>Tk ${fmt(r.keep_p, 0)}</b><span>kept per ferry day after the Pass</span></div>
      <div><b>${fmt(r.diesel_L, 0)} L</b><span>diesel replaced a year</span></div><div><b>${fmt(r.co2, 1)} t</b><span>CO₂ avoided a year, net of grid power</span></div></div>`;
    // capex stack
    const parts = [['LFP packs', r.c_packs], ['Retrofit kits', r.c_kit], ['Canopies', r.c_can], ['Shop solar and civil', r.c_sol], ['Chargers', r.c_chg], ['Shop fit-out', r.c_fit], ['Trackers, monitoring', r.c_trk]];
    const tot = parts.reduce((a, b) => a + b[1], 0), cols = ['#0E5A35', '#1F6F78', '#E3A92E', '#c0762d', '#4e8f6c', '#7d8c96', '#a85a6a'];
    h += `<h4 style="margin:4px 0 6px;font:700 15px 'Space Grotesk';color:var(--green)">Where the investment goes (before the 8% contingency)</h4><svg class="chart" viewBox="0 0 680 92" role="img" aria-label="Investment split">`;
    let x = 16; parts.forEach((p, i) => { const w = p[1] / tot * 648; h += `<rect x="${x}" y="14" width="${Math.max(0, w)}" height="26" fill="${cols[i]}"/>`; x += w; });
    x = 16; const lw = 648 / 4; parts.forEach((p, i) => { const cx = 16 + (i % 4) * lw, cy = 58 + Math.floor(i / 4) * 18; h += `<rect x="${cx}" y="${cy - 9}" width="11" height="11" fill="${cols[i]}"/><text x="${cx + 16}" y="${cy}">${p[0]} ${fmt(p[1] / tot * 100, 0)}%</text>`; });
    h += `</svg>`;
    // sensitivity
    const base = r.pb_tax, mods = [['Operating days', 'days_mult', 0], ['Diesel price', 'diesel', 0], ['LFP pack price', 'lfp', 0], ['Retrofit kit price', 'kit', 0], ['Share of diesel replaced', 'f_rep', 0], ['Daily Pass (fishing)', 'pass_f', 0]];
    const mapOpt = (nm, f) => { const q = Object.assign({}, o); if (nm === 'days_mult') { q.days_mult_f = o.days_mult_f * f; q.days_mult_p = o.days_mult_p * f; } else q[nm] = o[nm] * f; return SG.ghat(q).pb_tax; };
    const tor = mods.map(m => [m[0], mapOpt(m[1], 0.8), mapOpt(m[1], 1.2)]);
    const cap = 15; tor.forEach(t => { t[1] = Math.min(cap, t[1]); t[2] = Math.min(cap, t[2]); });
    const lo = Math.min(base, ...tor.map(t => Math.min(t[1], t[2]))), hi = Math.max(base, ...tor.map(t => Math.max(t[1], t[2])));
    const a0 = Math.floor(lo - 0.5), a1 = Math.ceil(hi + 0.5), SX = z => 150 + (z - a0) / (a1 - a0) * 500;
    h += `<h4 style="margin:12px 0 6px;font:700 15px 'Space Grotesk';color:var(--green)">What moves the payback most: each input 20% lower and 20% higher</h4><svg class="chart" viewBox="0 0 680 ${40 + tor.length * 30}" role="img" aria-label="Sensitivity of payback">`;
    niceTicks(a0, a1, 6).forEach(t => { h += `<line class="gridl" x1="${SX(t)}" x2="${SX(t)}" y1="10" y2="${14 + tor.length * 30}"/><text x="${SX(t)}" y="${34 + tor.length * 30}" text-anchor="middle">${t} yr</text>`; });
    tor.sort((a, b) => Math.abs(b[2] - b[1]) - Math.abs(a[2] - a[1])).forEach((t, i) => { const y = 16 + i * 30, xa = SX(Math.min(t[1], t[2])), xb = SX(Math.max(t[1], t[2])); h += `<text x="142" y="${y + 15}" text-anchor="end" class="t">${t[0]}</text><rect x="${xa}" y="${y + 3}" width="${Math.max(2, xb - xa)}" height="18" fill="${GREEN}" opacity=".8" rx="3"/>`; });
    h += `<line x1="${SX(base)}" x2="${SX(base)}" y1="8" y2="${14 + tor.length * 30}" stroke="${AMBER}" stroke-width="2.4"/></svg>`;
    h += `<div class="lab-actions" style="border:0;padding:0;margin:14px 0 6px"><button type="button" id="mc-run">Run 10,000 random years</button><span class="lab-note" style="margin:0;align-self:center">Draws diesel price, share replaced, operating days, pack and kit prices and tariff from the ranges in <code class="inl">model/monte_carlo.py</code>.</span></div><div id="mc-out" aria-live="polite"></div>`;
    h += `<p class="lab-note">One roof array (8,257 kWh a year) serves the whole ghat in every case, as in the Python model; payback is investment ÷ (EBITDA − tax). This is a desk model with assumed inputs: the pilot replaces the assumptions with measurements.</p>`;
    out.innerHTML = h;
    $('#mc-run').onclick = () => runMC(v);
  },
  csv(v) { const r = SG.ghat(ECON.opts(v)), rows = []; Object.keys(v).forEach(k => rows.push({ item: 'input.' + k, value: v[k] })); Object.keys(r).forEach(k => rows.push({ item: 'result.' + k, value: isFinite(r[k]) ? r[k] : 'infinite' })); return rows; }
};
function runMC(v) {
  const box = $('#mc-out'); box.innerHTML = '<p class="lab-note">Running…</p>';
  setTimeout(() => {
    const t0 = performance.now(), base = ECON.opts(v);
    ['diesel', 'f_rep', 'days_mult_f', 'days_mult_p', 'lfp', 'kit', 'tariff', 'p_rep'].forEach(k => delete base[k]);
    const { pb } = SG.monteCarlo(base, 10000, 7), good = pb.filter(isFinite).sort((a, b) => a - b), q = p => good[Math.min(good.length - 1, Math.floor(p * good.length))];
    const below = x => pb.filter(p => p < x).length / pb.length;
    const bins = []; for (let b = 5; b < 10; b += 0.25) bins.push(pb.filter(p => p >= b && p < b + 0.25).length);
    const mx = Math.max(...bins, 1), W = 680, Hh = 200;
    let s = ''; bins.forEach((c, i) => { const x = 50 + i * (W - 70) / bins.length, bw = (W - 70) / bins.length - 2, bh = c / mx * 130; s += `<rect x="${x}" y="${160 - bh}" width="${bw}" height="${bh}" fill="${5 + i * 0.25 < 7 ? GREEN : 5 + i * 0.25 < 8 ? AMBER : RED}" opacity=".85"/>`; });
    [5, 6, 7, 8, 9, 10].forEach(t => { s += `<text x="${50 + (t - 5) / 5 * (W - 70)}" y="182" text-anchor="middle">${t} yr</text>`; });
    box.innerHTML = `<div class="res"><div><b>${fmt(q(0.5), 1)} yr</b><span>median payback (middle of 10,000 years)</span></div><div><b>${fmt(q(0.1), 1)} to ${fmt(q(0.9), 1)} yr</b><span>payback range, best 10% to worst 10%</span></div><div><b>${fmt(below(7) * 100, 0)}%</b><span>of years pay back in under 7 years</span></div><div><b>${fmt(below(8) * 100, 0)}%</b><span>under 8 years (the loan limit)</span></div></div>
      <svg class="chart" viewBox="0 0 ${W} ${Hh}" role="img" aria-label="Histogram of payback times">${s}<text x="${W / 2}" y="${Hh - 4}" text-anchor="middle" class="t">Payback after tax (years): green under 7, amber 7 to 8, red over 8</text></svg>
      <p class="lab-note">Our Python run for the design case (seed 7, <code class="inl">python model/monte_carlo.py</code>) gives a median of 6.8 yr, 70% under 7 years and 99.8% under 8. This browser run uses its own random numbers, so small differences are normal. Took ${Math.round(performance.now() - t0)} ms.</p>`;
  }, 30);
}


/* ---------------------------------------------------------------- 6. Carbon (simulations/impact_sim.py) */
const CARB = {
  csvName: 'shurjo_ghat_carbon.csv',
  groups: [
    { title: 'The ghat', items: [
      { id: 'day', label: 'Day-fishing boats', min: 0, max: 12, step: 1, val: 5 },
      { id: 'night', label: 'Night-fishing boats', min: 0, max: 12, step: 1, val: 5 },
      { id: 'pas', label: 'Ferries', min: 0, max: 20, step: 1, val: 8 },
      { id: 'frep', label: 'Diesel replaced on a fishing boat', min: 30, max: 90, step: 5, val: 70, unit: '%' },
      { id: 'prep', label: 'Diesel replaced on a ferry', min: 30, max: 95, step: 5, val: 80, unit: '%' }] },
    { title: 'Carbon factors', items: [
      { id: 'gridef', label: 'Grid power, CO2 per kWh', min: 0.2, max: 0.9, step: 0.02, val: 0.62, unit: 'kg', dec: 2, hint: 'Lower as Bangladesh adds solar to the grid; the shop roof already supplies part of the charging' },
      { id: 'lfp', label: 'Making one kWh of LFP battery', min: 40, max: 100, step: 2, val: 62, unit: 'kg CO2', hint: 'Median 62, range 54 to 69 in one 2024 study; coal-heavy factories sit higher' },
      { id: 'pv', label: 'Making one kWp of solar panel', min: 300, max: 800, step: 10, val: 517, unit: 'kg CO2' },
      { id: 'years', label: 'Years counted', min: 4, max: 16, step: 1, val: 8, hint: 'A second set of packs is counted after 8 years' }] }],
  presets: [
    { name: 'Design case', vals: {} },
    { name: 'Cleaner grid (0.3)', vals: { gridef: 0.3 } },
    { name: 'Dirtier grid (0.8)', vals: { gridef: 0.8 } },
    { name: 'Half the boats join', vals: { day: 3, night: 2, pas: 4 } },
    { name: 'Only 40% diesel replaced', vals: { frep: 40, prep: 40 } },
    { name: 'Batteries made on a coal grid', vals: { lfp: 100 } },
    { name: '16 years, packs replaced once', vals: { years: 16 } }],
  opts(v) { return { day: v.day, night: v.night, pas: v.pas, f_rep: v.frep / 100, p_rep: v.prep / 100, grid_ef: v.gridef, lfp_ef: v.lfp, pv_ef: v.pv, years: v.years }; },
  render(v, out) {
    const c = SG.carbon(CARB.opts(v)), five = SG.fiveYear(v.gridef);
    const pb = isFinite(c.payback_months) ? fmt(c.payback_months, 1) : 'never';
    let h = `<div class="res"><div><b>${fmt(c.net_t, 1)} t</b><span>CO2 avoided a year, after the grid power we use</span></div><div><b>${fmt(c.diesel_L, 0)} L</b><span>diesel not burned a year</span></div>
      <div><b>${fmt(c.embodied_t, 1)} t</b><span>CO2 to make the packs, panels and hardware</span></div><div><b>${pb} months</b><span>to pay that back in CO2</span></div>
      <div><b>${fmt(c.lifetime_net_t, 0)} t</b><span>net saving over ${v.years} years</span></div><div><b>${fmt(c.per_boat_t, 2)} t</b><span>per boat a year (${c.boats} boats)</span></div></div>`;
    const mx = Math.max(c.gross_t, c.embodied_t) * 1.05 || 1;
    h += `<h4 style="margin:12px 0 8px;font:700 15px 'Space Grotesk';color:var(--green)">One year, in tonnes of CO2</h4><div class="hbars">
      <div class="hb"><span>Diesel not burned</span><div class="bar"><i style="width:${c.gross_t / mx * 100}%;background:#12A66A"></i></div><b>+${fmt(c.gross_t, 1)}</b></div>
      <div class="hb"><span>Grid power for charging</span><div class="bar"><i style="width:${c.grid_t / mx * 100}%;background:#FFA800"></i></div><b>−${fmt(c.grid_t, 1)}</b></div>
      <div class="hb"><span><strong>Net saving a year</strong></span><div class="bar"><i style="width:${c.net_t / mx * 100}%;background:#0791A5"></i></div><b>${fmt(c.net_t, 1)}</b></div>
      <div class="hb"><span>Made once: ${fmt(c.pack_kwh, 0)} kWh of packs</span><div class="bar"><i style="width:${c.packs_t / mx * 100}%;background:#5B3FD9"></i></div><b>${fmt(c.packs_t, 1)}</b></div>
      <div class="hb"><span>Made once: ${fmt(c.pv_kwp, 1)} kWp of panels</span><div class="bar"><i style="width:${c.pv_t / mx * 100}%;background:#F0468C"></i></div><b>${fmt(c.pv_t, 1)}</b></div>
      <div class="hb"><span>Motors, controllers, cables, frames (allowance)</span><div class="bar"><i style="width:${c.other_t / mx * 100}%;background:#7a8a93"></i></div><b>${fmt(c.other_t, 1)}</b></div></div>`;
    const b0 = SG.BASE.life_b, e0 = c.packs_t + c.pv_t + c.other_t, pts = [];
    for (let t = 0; t <= v.years + 1e-9; t += 0.25) pts.push([t, -e0 + c.net_t * t - c.packs_t * Math.max(0, Math.floor((t - 1e-9) / b0))]);
    const ys = pts.map(p => p[1]), y1 = niceCeil(Math.max(10, Math.max(...ys) * 1.05)), y0 = -niceCeil(Math.max(5, e0 * 1.2));
    h += chart({ x: [0, v.years], y: [y0, y1], series: [{ pts, color: GREEN, area: true }], hlines: [{ y: 0, label: 'break-even', color: AMBER }], marker: [isFinite(c.payback_months) ? c.payback_months / 12 : 0, 0], xlabel: 'Years (starts below zero: the carbon spent building it)', ylabel: 'Net CO2 (tonnes)', alt: 'Cumulative net carbon saving', h: 260 });
    h += `<h4 style="margin:10px 0 8px;font:700 15px 'Space Grotesk';color:var(--green)">Five-year roll-out, one new ghat a year (CO2 avoided that year)</h4><div class="hbars">${five.map(y => `<div class="hb"><span>Year ${y.year}</span><div class="bar"><i style="width:${y.net_t / five[4].net_t * 100}%;background:#0791A5"></i></div><b>${fmt(y.net_t, 0)} t</b></div>`).join('')}</div>`;
    h += `<p class="lab-note">Operating saving uses 2.68 kg CO2 per litre of diesel and the grid factor above, as in the Python model. Making the packs and panels is counted once (packs again after their 8-year life). Motors, controllers and frames are an allowance of 25% of packs plus panels, our assumption. Boat hulls and the diesel engines stay in use and are not counted. Roll-out litres come from the Five-Year Plan sheet.</p>`;
    out.innerHTML = h;
  },
  csv(v) { const c = SG.carbon(CARB.opts(v)), rows = []; Object.keys(v).forEach(k => rows.push({ item: 'input.' + k, value: v[k] })); Object.keys(c).forEach(k => rows.push({ item: 'result.' + k, value: isFinite(c[k]) ? c[k] : 'infinite' })); return rows; }
};

/* ---------------------------------------------------------------- 7. Water pollution and aquatic life (simulations/impact_sim.py) */
const WAT = {
  csvName: 'shurjo_ghat_water_pollution.csv',
  groups: [
    { title: 'The ghat', items: [
      { id: 'frep', label: 'Diesel replaced on a fishing boat', min: 30, max: 90, step: 5, val: 70, unit: '%' },
      { id: 'prep', label: 'Diesel replaced on a ferry', min: 30, max: 95, step: 5, val: 80, unit: '%' },
      { id: 'basin', label: 'Water in the mooring reach near the ghat', min: 5000, max: 90000, step: 5000, val: 30000, unit: 'm³', hint: 'About 200 m x 50 m x 3 m. Replace with a surveyed figure.' },
      { id: 'flush', label: 'Tidal flushes a day', min: 1, max: 4, step: 1, val: 2 }] },
    { title: 'The rush-hour cluster', items: [
      { id: 'cluster', label: 'Boats at the ghat at the same time', min: 1, max: 14, step: 1, val: 6 },
      { id: 'plume', label: 'Water around them that the oil mixes into', min: 10, max: 300, step: 10, val: 50, unit: 'm³', hint: 'About 10 m x 5 m x 1 m. Worst case: all the oil dissolves.' }] },
    { title: 'Oil reaching the water (assumptions)', items: [
      { id: 'spill', label: 'Lost at refuelling, share of diesel', min: 0, max: 0.4, step: 0.05, val: 0.1, unit: '%', dec: 2 },
      { id: 'lube', label: 'Lube oil used, share of diesel', min: 0, max: 1, step: 0.05, val: 0.4, unit: '%', dec: 2 },
      { id: 'bilge', label: 'Of that lube oil, pumped out with the bilge', min: 0, max: 100, step: 10, val: 50, unit: '%' },
      { id: 'leak', label: 'Fuel leaking to the bilge and pumped out', min: 0, max: 0.3, step: 0.05, val: 0.05, unit: '%', dec: 2, hint: 'Inboard discharge rates are not well measured; these three are our assumptions' }] }],
  presets: [
    { name: 'Design case', vals: {} },
    { name: 'Careless boats (double losses)', vals: { spill: 0.2, lube: 0.8, bilge: 100, leak: 0.1 } },
    { name: 'Tidy boats (pads, no pump-out)', vals: { bilge: 10, spill: 0.05, leak: 0.02 } },
    { name: 'Rush hour: 12 boats, small plume', vals: { cluster: 12, plume: 20 } },
    { name: 'Wide open water (200 m³)', vals: { plume: 200 } },
    { name: 'Only 40% diesel replaced', vals: { frep: 40, prep: 40 } },
    { name: 'Neap tide: one flush', vals: { flush: 1 } }],
  opts(v) { return { f_rep: v.frep / 100, p_rep: v.prep / 100, basin_m3: v.basin, flushes: v.flush, cluster: v.cluster, plume_m3: v.plume, spill: v.spill / 100, lube: v.lube / 100, bilge: v.bilge / 100, leak: v.leak / 100 }; },
  render(v, out) {
    const o = WAT.opts(v), w = SG.water(o), cl = x => Math.round(x * 100);
    const verdict = w.pulse_after < w.caution ? ['ok', 'Below our caution line even in the cluster'] : w.pulse_after < w.lc50 ? ['warn', 'Above the caution line in a cluster, below the lethal level'] : ['no', 'Reaches the lethal level in a cluster'];
    let h = `<span class="pill ${verdict[0]}">${verdict[1]}</span>`;
    h += `<div class="res" style="margin-top:10px"><div><b>${fmt(w.avoided_kg, 0)} kg</b><span>oil kept out of the water a year (${cl(w.avoided_pct)}% less)</span></div><div><b>${fmt(w.before_kg, 0)} → ${fmt(w.after_kg, 0)} kg</b><span>reaching the water a year, diesel boats → hybrid</span></div>
      <div><b>${fmt(w.per_boat_g_before, 1)} → ${fmt(w.per_boat_g_after, 1)} g</b><span>per boat per working day</span></div><div><b>${fmt(w.avg_before * 1000, 1)} µg/L</b><span>average in the whole reach today (${fmt(w.avg_before_pct_lc50 * 100, 2)}% of lethal)</span></div></div>`;
    const bars = [['Pulse around the boats, diesel only', w.pulse_before, '#FF5C4D'], ['Pulse around the boats, hybrid', w.pulse_after, '#FFA800'], ['Our caution line (lethal level ÷ 10)', w.caution, '#5B3FD9'], ['Lethal level, fathead minnow, 7 days', w.lc50, '#15212B']];
    const mx = Math.max(w.lc50, w.pulse_before) * 1.05;
    h += `<h4 style="margin:12px 0 8px;font:700 15px 'Space Grotesk';color:var(--green)">Oil in the water around a cluster of boats, mg per litre</h4><div class="hbars">${bars.map(b => `<div class="hb"><span>${b[0]}</span><div class="bar"><i style="width:${Math.min(100, b[1] / mx * 100)}%;background:${b[2]}"></i></div><b>${fmt(b[1], 2)}</b></div>`).join('')}</div>`;
    const pb = [], pa = []; for (let n = 1; n <= 14; n++) { const x = SG.water(Object.assign({}, o, { cluster: n })); pb.push([n, x.pulse_before]); pa.push([n, x.pulse_after]); }
    const ymax = Math.ceil(Math.max(w.lc50 * 1.15, pb[13][1] * 1.05) * 2) / 2;
    h += chart({ x: [1, 14], y: [0, ymax], series: [{ pts: pb, color: '#FF5C4D', label: 'Diesel only' }, { pts: pa, color: '#0791A5', label: 'Hybrid', area: true }], hlines: [{ y: w.lc50, label: 'lethal level 1.87 mg/L' }, { y: w.caution, label: 'caution line', color: '#5B3FD9' }], marker: [v.cluster, w.pulse_after], xlabel: 'Boats discharging at the same spot in one hour', ylabel: 'mg of oil per litre', alt: 'Oil concentration around a cluster of boats', h: 270 });
    h += `<div class="res" style="margin-top:10px"><div><b>${fmt(w.diesel_before_L, 0)} → ${fmt(w.diesel_after_L, 0)} L</b><span>diesel burned a year at the ghat (the engine stays as back-up)</span></div><div><b>${fmt(w.frac * 100, 2)}%</b><span>of the diesel burned ends up as oil in the water (assumed)</span></div></div>`;
    h += `<p class="lab-note">How to read this: spread across the whole reach the oil is tiny, because the tide dilutes it. The risk is the pulse around a cluster of boats pumping bilges or refuelling, so the model puts all of one hour's oil into a small plume and assumes it all dissolves, which overstates it. The lethal level is the 7-day LC50 of diesel for fathead minnow (a standard lab fish, not hilsa), 1.87 mg/L; a separate study sets a no-effect level for weathered diesel-range oil at 3.04 mg/L. The caution line is our own safety margin. Because the diesel engine stays as back-up, the hybrid cuts oil by about three quarters and does not remove it: bilge pads and a shop collection point for used oil still matter. Hilsa-specific thresholds were not found.</p>`;
    out.innerHTML = h;
  },
  csv(v) { const w = SG.water(WAT.opts(v)), rows = []; Object.keys(v).forEach(k => rows.push({ item: 'input.' + k, value: v[k] })); Object.keys(w).forEach(k => rows.push({ item: 'result.' + k, value: w[k] })); return rows; }
};

/* ---------------------------------------------------------------- start */
function init() {
  if (!$('#lab-root') || !window.SG) return;
  const initHash = location.hash;
  buildPanel('boat', BOAT); buildPanel('shadow', SHADOW); buildPanel('packs', PACKS); buildPanel('battery', BATT); buildPanel('econ', ECON); buildPanel('carbon', CARB); buildPanel('water', WAT);
  $$('.lab-tabs button').forEach(b => b.addEventListener('click', () => { showTab(b.dataset.tab); saveHash(); }));
  $$('.lab-tabs').forEach(tl => tl.addEventListener('keydown', e => { if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return; const bs = $$('button', tl), i = bs.findIndex(b => b.getAttribute('aria-selected') === 'true'), n = bs[(i + (e.key === 'ArrowRight' ? 1 : bs.length - 1)) % bs.length]; n.focus(); n.click(); }));
  $$('[data-copy]').forEach(b => b.addEventListener('click', () => { const pre = $('#' + b.dataset.copy); (navigator.clipboard ? navigator.clipboard.writeText(pre.textContent) : Promise.reject()).then(() => toast('Python code copied'), () => toast('Select the code and copy it')); }));
  if (!applyHash(initHash)) showTab('boat');
  window.addEventListener('hashchange', () => applyHash());
}
window.SGLAB = { chart, fmt, lakh, toast, download, panels };
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
