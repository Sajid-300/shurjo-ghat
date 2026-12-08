/* Shurjo Ghat animated charts: donuts, bars and Gantt charts. Numbers come from SG (lab_core.js) or from the workbook sheets named in each caption. */
(function () {
'use strict';
const $ = (s, r) => (r || document).querySelector(s), $$ = (s, r) => Array.from((r || document).querySelectorAll(s));
const SGm = window.SG, reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
const PAL = ['#12A66A', '#0791A5', '#FFA800', '#5B3FD9', '#7FE0C0', '#FF5C4D', '#1E88FF', '#F0468C', '#8BD13F'];
const fmt = (x, d) => Number(x).toLocaleString('en-US', { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 });
const lakh = x => fmt(x / 1e5, 1);
/* Workbook sheet '12-Year View', row 'Project cash flow (Tk)', years 0 to 12 (model/financial_views.py writes the same numbers) */
const FIN12 = {"cf8": [-4293131, 660890, 660890, 660890, 660890, 660890, 361890, -538110, -1247938, 660890, 660890, 660890, 2215019], "cf6": [-4293131, 660890, 660890, 660890, 660890, 660890, -1546938, -538110, 660890, 660890, 660890, 660890, 1154559], "irr8": 0.0524, "irr6": 0.0229, "eq8": 0.0562};
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');

function donut(el, o) {
  const tot = o.slices.reduce((a, s) => a + s.value, 0); let start = 0;
  const circ = o.slices.map((s, i) => {
    const len = s.value / tot * 100, c = s.color || PAL[i % PAL.length];
    const h = `<circle class="sl" cx="100" cy="100" r="70" pathLength="100" stroke="${c}" stroke-dashoffset="${-start}" style="--len:${Math.max(0, len - 0.35)};--d:${(i * 0.14).toFixed(2)}s"><title>${esc(s.label)}: ${o.fmt(s.value)} (${fmt(len, 1)}%)</title></circle>`;
    start += len; return h;
  }).join('');
  const leg = o.slices.map((s, i) => `<li style="--d:${(0.5 + i * 0.1).toFixed(2)}s"><i style="background:${s.color || PAL[i % PAL.length]}"></i><span>${esc(s.label)}</span><b>${o.fmt(s.value)}</b><em>${fmt(s.value / tot * 100, 0)}%</em></li>`).join('');
  el.innerHTML = `<div class="dn"><svg viewBox="0 0 200 200" role="img" aria-label="${esc(o.alt)}"><circle cx="100" cy="100" r="70" fill="none" stroke="var(--line)" stroke-width="28" opacity=".5"/><g transform="rotate(-90 100 100)" fill="none" stroke-width="28">${circ}</g>
    <text x="100" y="97" text-anchor="middle" class="c1">${esc(o.center)}</text><text x="100" y="115" text-anchor="middle" class="c2">${esc(o.sub)}</text></svg><ul class="lg">${leg}</ul></div>`;
}
function hbars(el, o) {
  const mx = o.max || Math.max.apply(null, o.rows.map(r => r.value)) * 1.05;
  el.innerHTML = `<div class="hbx">${o.rows.map((r, i) => `<div class="hr"><span class="hl">${esc(r.label)}</span><div class="ht"><div class="hf" style="--w:${(r.value / mx * 100).toFixed(2)}%;--d:${(i * 0.12).toFixed(2)}s;background:${r.color || PAL[0]}"></div>${o.ref ? `<u style="left:${o.ref.value / mx * 100}%"><s>${esc(o.ref.label)}</s></u>` : ''}</div><b class="hv" style="--d:${(0.5 + i * 0.12).toFixed(2)}s">${o.fmt(r.value)}</b></div>`).join('')}</div>`;
}
function vbars(el, o) {
  const mn = Math.min(0, Math.min.apply(null, o.vals)), mxv = Math.max.apply(null, o.vals), span = (mxv - mn) || 1, base = (-mn) / span * 100;
  el.innerHTML = `<div class="vbx"><div class="vt">${esc(o.title)}</div><div class="vp" style="--base:${base}%"><i class="zero" style="bottom:${base}%"></i>${o.vals.map((v, i) => {
    const h = Math.abs(v) / span * 100, neg = v < 0;
    return `<div class="vc"><span class="vv" style="${neg ? 'bottom:calc(' + base + '% + 2px)' : 'bottom:calc(' + (base + h) + '% + 2px)'};--d:${(0.6 + i * 0.12).toFixed(2)}s">${o.fmt(v)}</span><div class="vb ${neg ? 'neg' : ''}" style="${neg ? 'top:' + (100 - base) + '%' : 'bottom:' + base + '%'};height:${h}%;--d:${(i * 0.12).toFixed(2)}s;background:${neg ? '#FF5C4D' : o.color}"></div></div>`;
  }).join('')}</div><div class="vx">${o.cats.map(c => `<span>${esc(c)}</span>`).join('')}</div></div>`;
}
function gantt(el, o) {
  const span = o.max - o.min, pc = v => ((v - o.min) / span * 100).toFixed(2);
  const ticks = []; for (let t = o.min; t <= o.max + 1e-9; t += o.step) ticks.push(t);
  el.innerHTML = `<div class="gt"><div class="ga"><span class="gl"></span><div class="gax">${ticks.map(t => `<span style="left:${pc(t)}%">${o.tick(t)}</span>`).join('')}</div></div>` +
    o.rows.map((r, ri) => `<div class="grow"><span class="gl">${r.label}</span><div class="gtr">${ticks.map(t => `<i class="gg" style="left:${pc(t)}%"></i>`).join('')}${r.bars.map((b, bi) => `<div class="gb" title="${esc(b.title || b.text || '')}" style="left:${pc(b.from)}%;width:${(pc(b.to) - pc(b.from)).toFixed(2)}%;background:${b.color};--d:${(ri * 0.15 + bi * 0.1).toFixed(2)}s"><span>${esc(b.text || '')}</span></div>`).join('')}</div>${r.note ? `<em class="gn">${r.note}</em>` : ''}</div>`).join('') + `</div>`;
}

function cash12(el, life) {
  life = life || 8;
  const cf = (life === 8 ? FIN12.cf8 : FIN12.cf6).map(x => x / 1e5), cum = []; cf.reduce((a, x, i) => (cum[i] = a + x, a + x), 0);
  const W = 640, H = 300, L = 40, R = 10, T = 18, Bm = 52, lo = -50, hi = 30, pw = W - L - R, ph = H - T - Bm, slot = pw / 13, bw = slot * 0.62;
  const Y = v => T + (hi - v) / (hi - lo) * ph, X = i => L + slot * (i + 0.5), y0 = Y(0);
  const note = life === 8 ? { 6: 'chargers and electronics', 7: 'drive kits and canopies', 8: 'battery packs' } : { 6: 'battery packs and electronics', 7: 'drive kits and canopies' };
  const grid = [-40, -20, 0, 20].map(v => `<line x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" class="${v === 0 ? 'cz' : 'cg'}"/><text x="${L - 6}" y="${Y(v) + 4}" text-anchor="end" class="ct">${v}</text>`).join('');
  const bars = cf.map((v, i) => {
    const neg = v < 0, h = Math.abs(v) / (hi - lo) * ph, top = neg ? y0 : y0 - h, ty = neg ? y0 + h + 12 : y0 - h - 4;
    return `<rect class="cfb" x="${(X(i) - bw / 2).toFixed(1)}" y="${top.toFixed(1)}" width="${bw.toFixed(1)}" height="${Math.max(h, 0.5).toFixed(1)}" rx="3" fill="${neg ? '#FF5C4D' : '#12A66A'}" style="transform-origin:0 ${y0.toFixed(1)}px;--d:${(i * 0.05).toFixed(2)}s"><title>Year ${i}: ${neg ? '−' : ''}Tk ${fmt(Math.abs(v), 1)} lakh</title></rect><text x="${X(i).toFixed(1)}" y="${ty.toFixed(1)}" text-anchor="middle" class="cv" style="--d:${(0.4 + i * 0.05).toFixed(2)}s">${(neg ? '−' : '') + fmt(Math.abs(v), 1)}</text>`;
  }).join('');
  const pts = cum.map((v, i) => `${X(i).toFixed(1)},${Y(v).toFixed(1)}`).join(' ');
  const dots = cum.map((v, i) => `<circle class="cd" cx="${X(i).toFixed(1)}" cy="${Y(v).toFixed(1)}" r="3.4" style="--d:${(0.9 + i * 0.04).toFixed(2)}s"><title>Running total after year ${i}: ${v < 0 ? '−' : '+'}Tk ${fmt(Math.abs(v), 1)} lakh</title></circle>`).join('');
  const xs = cf.map((v, i) => `<text x="${X(i).toFixed(1)}" y="${H - Bm + 16}" text-anchor="middle" class="ct">${i}</text>`).join('');
  const marks = Object.keys(note).map(i => `<text x="${X(+i).toFixed(1)}" y="${H - Bm + 32}" text-anchor="middle" class="cn">${i === '6' || i === '7' || i === '8' ? '▲' : ''}</text>`).join('');
  const last = cum[12];
  el.innerHTML = `<div class="cft"><div class="cfp" role="group" aria-label="Battery life case">${[[8, 'Packs last 8 years (plan)'], [6, 'Packs last only 6 years']].map(c => `<button type="button" class="${c[0] === life ? 'on' : ''}" data-l="${c[0]}">${c[1]}</button>`).join('')}</div>` +
    `<div class="cfi"><b>${fmt((life === 8 ? FIN12.irr8 : FIN12.irr6) * 100, 1)}%</b> 12-year project return${life === 8 ? '' : ' (workbook case)'}${life === 8 ? `, <b>${fmt(FIN12.eq8 * 100, 1)}%</b> for equity after the loan` : ''}</div></div>` +
    `<div class="cfw"><svg class="cf" viewBox="0 0 ${W} ${H}" role="img" aria-label="Project cash flow of one full ghat in each of 12 years, with the running total, in Tk lakh">${grid}${bars}<polyline class="cl" pathLength="1" points="${pts}"/>${dots}${xs}${marks}` +
    `<text x="${(L + pw / 2).toFixed(0)}" y="${H - 6}" text-anchor="middle" class="ct">Year (Tk lakh; ▲ marks a replacement year)</text></svg></div>` +
    `<ul class="cfl"><li><i style="background:#12A66A"></i>Cash in the year</li><li><i style="background:#FF5C4D"></i>Spending year (build, replacements)</li><li><i class="ln"></i>Running total, ${last < 0 ? 'still −' : '+'}${fmt(Math.abs(last), 1)} lakh at year 12</li></ul>` +
    `<p class="cfn">Replacements paid in cash: ${Object.keys(note).map(i => `year ${i}, ${note[i]}`).join('; ')}.</p>`;
  $$('.cfp button', el).forEach(b => b.addEventListener('click', () => { cash12(el, +b.dataset.l); el.classList.remove('go'); void el.offsetWidth; el.classList.add('go'); }));
}
function tornado(el) {
  const g = SGm.ghat, base = g().pb_tax, f = o => g(o).pb_tax, b0 = SGm.BASE;
  const L = [
    ['Operating days, 10% fewer or more', { days_mult_f: .9, days_mult_p: .9 }, { days_mult_f: 1.1, days_mult_p: 1.1 }],
    ['Battery pack price, 17% dearer or cheaper', { lfp: b0.lfp * 1.17 }, { lfp: b0.lfp * .83 }],
    ['Fishing Daily Pass, Tk 275 or Tk 325', { pass_f: 275 }, { pass_f: 325 }],
    ['Ferry Daily Pass, 15% lower', { pass_p: b0.pass_p * .85 }, null],
    ['Ferries that join: 6 of 8', { pas: 6 }, null],
    ['Drive kit price, 15% dearer or cheaper', { kit: b0.kit * 1.15 }, { kit: b0.kit * .85 }],
    ['Electricity tariff, 20% higher or lower', { tariff: b0.tariff * 1.2 }, { tariff: b0.tariff * .8 }]
  ].map(r => ({ label: r[0], worse: f(r[1]), better: r[2] ? f(r[2]) : base })).sort((a, b) => (b.worse - b.better) - (a.worse - a.better));
  const mn = Math.floor((Math.min.apply(null, L.map(r => r.better)) - 0.1) * 2) / 2, mx = Math.ceil((Math.max.apply(null, L.map(r => r.worse)) + 0.1) * 2) / 2, P = v => ((v - mn) / (mx - mn) * 100);
  const ticks = []; for (let t = mn; t <= mx + 1e-9; t += 0.5) ticks.push(t);
  el.innerHTML = `<div class="tn"><div class="tnh"><span></span><div class="tna">${ticks.map(t => `<span style="left:${P(t).toFixed(2)}%">${fmt(t, 1)}</span>`).join('')}</div></div>` + L.map((r, i) => `<div class="tnr"><span class="tnl">${esc(r.label)}</span><div class="tnt">${ticks.map(t => `<i class="tg" style="left:${P(t).toFixed(2)}%"></i>`).join('')}` +
    `${r.better < base - 0.005 ? `<div class="tb good" style="left:${P(r.better).toFixed(2)}%;width:${(P(base) - P(r.better)).toFixed(2)}%;--d:${(i * 0.1).toFixed(2)}s"><span>${fmt(r.better, 1)}</span></div>` : ''}` +
    `<div class="tb bad" style="left:${P(base).toFixed(2)}%;width:${(P(r.worse) - P(base)).toFixed(2)}%;--d:${(i * 0.1).toFixed(2)}s"><span>${fmt(r.worse, 1)}</span></div><i class="tbase" style="left:${P(base).toFixed(2)}%"></i></div></div>`).join('') +
    `<p class="tnn">Years to pay back after tax, one change at a time. The line is the base plan (${fmt(base, 1)} years).</p></div>`;
}

const B = {
  invest(el) {
    const g = SGm.ghat(), b = SGm.BASE, sub = g.capex / (1 + b.cont);
    donut(el, { alt: 'Investment for one full ghat, by item', center: 'Tk ' + lakh(g.capex) + ' lakh', sub: 'full ghat, 18 boats', fmt: v => 'Tk ' + lakh(v) + ' L', slices: [
      { label: 'Battery packs (34, with marine cases)', value: g.c_packs }, { label: 'Electric drive kits (18 boats)', value: g.c_kit }, { label: 'Boat canopy solar (10 fishing boats)', value: g.c_can },
      { label: 'Shop roof solar, 5 kWp', value: g.c_sol }, { label: 'Chargers (20)', value: g.c_chg }, { label: 'Shop fit-out', value: g.c_fit }, { label: 'Tracking and monitoring', value: g.c_trk }, { label: 'Launch costs', value: b.launch }, { label: 'Contingency 8%', value: g.capex - sub }] });
  },
  revenue(el) {
    const b = SGm.BASE, fd = (b.day * b.days_day + b.night * b.days_night), pd = b.pas * b.p_days;
    donut(el, { alt: 'Yearly revenue of a full ghat, by boat type', center: 'Tk ' + lakh(b.pass_f * fd + b.pass_p * pd) + ' lakh', sub: 'a year', fmt: v => 'Tk ' + lakh(v) + ' L', slices: [
      { label: `10 fishing boats, Tk ${b.pass_f} a day on ${fmt(fd / 10, 0)} days a year each, on average`, value: b.pass_f * fd }, { label: `8 ferries, up to Tk ${b.pass_p} a day on ${b.p_days} days`, value: b.pass_p * pd, color: PAL[1] }] });
  },
  keepF(el) {
    const b = SGm.BASE, saved = b.fd_L * b.f_rep * b.diesel + b.f_upk, keep = saved - b.pass_f;
    donut(el, { alt: 'Where the saving of a fishing boat goes', center: 'Tk ' + fmt(saved, 0), sub: 'saved a day', fmt: v => 'Tk ' + fmt(v, 0), slices: [{ label: 'Boatman keeps', value: keep, color: PAL[0] }, { label: 'Daily Pass to Shurjo Ghat', value: b.pass_f, color: PAL[2] }] });
  },
  keepP(el) {
    const b = SGm.BASE, saved = b.p_L * b.p_rep * b.diesel + b.p_upk, keep = saved - b.pass_p;
    donut(el, { alt: 'Where the saving of a ferry goes', center: 'Tk ' + fmt(saved, 0), sub: 'saved a day', fmt: v => 'Tk ' + fmt(v, 0), slices: [{ label: 'Ferryman keeps', value: keep, color: PAL[0] }, { label: 'Daily Pass to Shurjo Ghat (cap)', value: b.pass_p, color: PAL[2] }] });
  },
  kwh(el) {
    const rows = []; [100, 115, 135].forEach(d => { const c = SGm.battery.costPerKwh({ diesel: d }); rows.push({ label: `Diesel at Tk ${d} a litre`, value: c.diesel, color: '#FF5C4D' }); });
    const e = SGm.battery.costPerKwh();
    rows.push({ label: 'Battery pack, grid power plus wear', value: e.total, color: PAL[0] });
    hbars(el, { rows, fmt: v => 'Tk ' + fmt(v, 1), max: 65 });
  },
  cash12(el) { cash12(el, 8); },
  tornado(el) { tornado(el); },
  payback(el) {
    hbars(el, { rows: [['Base plan', 6.4, PAL[0]], ['Loan at 8% instead of 4%', 6.4, PAL[0]], ['Only 6 of 8 ferries join', 6.7, PAL[1]], ['Packs 17% dearer', 6.9, PAL[1]], ['Ferries burn only 2 L a day', 7.7, PAL[2]], ['Seven things go wrong at once', 7.9, PAL[2]], ['No ferries at all', 8.5, '#FF5C4D']].map(r => ({ label: r[0], value: r[1], color: r[2] })),
      fmt: v => fmt(v, 1) + ' yr', max: 10, ref: { value: 8, label: '8-year battery life' } });
  },
  five(el) {
    const yrs = ['Year 1', 'Year 2', 'Year 3', 'Year 4', 'Year 5'];
    el.innerHTML = '<div class="v3"><div></div><div></div><div></div></div>';
    const k = $$('.v3 > div', el);
    vbars(k[0], { title: 'Boats at year end', cats: yrs, vals: [12, 30, 48, 66, 84], fmt: v => v, color: PAL[1] });
    vbars(k[1], { title: 'EBITDA after overhead (Tk lakh)', cats: yrs, vals: [-68530, 353300, 875100, 1497000, 2119000], fmt: v => (v < 0 ? '−' : '') + lakh(Math.abs(v)), color: PAL[0] });
    vbars(k[2], { title: 'Diesel replaced (thousand L)', cats: yrs, vals: [4097, 16310, 28530, 40750, 52970], fmt: v => fmt(v / 1000, 1), color: PAL[2] });
  },
  ganttStage(el) {
    gantt(el, { min: 0, max: 30, step: 3, tick: t => t, rows: [
      { label: '<b>0. Funding</b>Grant in hand, nothing bought before', bars: [{ from: 0, to: 1.2, color: '#7a8a93', text: '', title: 'Stage 0: nothing bought until the grant arrives' }], note: 'Tk 0 at risk' },
      { label: '<b>1. Pilot</b>1 fishing boat, 1 ferry', bars: [{ from: 1.2, to: 5.2, color: '#FFA800', text: '4 mo' }], note: 'Tk 5.4 lakh at risk' },
      { label: '<b>2. First ghat</b>12 boats, 5 kWp roof', bars: [{ from: 5.2, to: 11.2, color: '#0791A5', text: '6 mo' }], note: 'Tk 25.9 lakh' },
      { label: '<b>3. Full ghat</b>18 boats', bars: [{ from: 11.2, to: 23.2, color: '#5B3FD9', text: '12 mo' }], note: 'Tk 12.6 lakh' },
      { label: '<b>4. Next ghat</b>one a year, after a passed gate', bars: [{ from: 23.2, to: 30, color: '#15212B', text: 'repeat →' }], note: 'Tk 29.9 lakh each' }] });
  },
  ganttFive(el) {
    const rows = [1, 2, 3, 4, 5].map(k => { const bars = [{ from: k - 0.5, to: k, color: '#0791A5', text: '12', title: 'Opens mid-year with 12 boats' }];
      if (k + 1 <= 5) { bars.push({ from: k, to: k + 1, color: '#FFA800', text: '→ 18', title: 'Grows to 18 boats the next year' }); if (k + 1 < 5) bars.push({ from: k + 1, to: 5, color: '#5B3FD9', text: '18', title: 'Full ghat, 18 boats' }); }
      return { label: `<b>Ghat ${k}</b>${k === 1 ? 'Hajirhat (pilot site)' : 'opens mid-year ' + k}`, bars }; });
    gantt(el, { min: 0, max: 5, step: 1, tick: t => t === 0 ? 'grant' : 'Y' + t, rows });
  },
  carbonYear(el) {
    const c = SGm.carbon();
    hbars(el, { rows: [{ label: 'Diesel not burned', value: c.gross_t, color: '#12A66A' }, { label: 'Grid power used for charging', value: c.grid_t, color: '#FFA800' }, { label: 'Net saving every year', value: c.net_t, color: '#0791A5' },
      { label: `Made once: ${fmt(c.pack_kwh, 0)} kWh of LFP packs`, value: c.packs_t, color: '#5B3FD9' }, { label: `Made once: ${fmt(c.pv_kwp, 0)} kWp of panels`, value: c.pv_t, color: '#F0468C' }, { label: 'Made once: motors, cables, frames (allowance)', value: c.other_t, color: '#7a8a93' }],
      fmt: v => fmt(v, 1) + ' t', max: 36 });
  },
  carbonCum(el) {
    const c = SGm.carbon(), b0 = SGm.BASE.life_b, e0 = c.packs_t + c.pv_t + c.other_t, vals = [-e0], cats = ['Build'];
    for (let y = 1; y <= c.years; y++) { vals.push(-e0 + c.net_t * y - c.packs_t * Math.max(0, Math.floor((y - 1e-9) / b0))); cats.push('Y' + y); }
    vbars(el, { title: 'Cumulative net CO2 (tonnes)', cats, vals, fmt: v => (v < 0 ? '−' : '') + fmt(Math.abs(v), 0), color: PAL[0] });
  },
  carbonFive(el) {
    const f = SGm.fiveYear();
    vbars(el, { title: 'Tonnes of CO2 avoided that year', cats: f.map(y => 'Year ' + y.year), vals: f.map(y => y.net_t), fmt: v => fmt(v, 0), color: PAL[3] });
  },
  carbonCheck(el) {
    const b = SGm.BASE, c = SGm.carbon(), ratio = c.net_t / c.gross_t, fd = (b.day * b.days_day + b.night * b.days_night) / (b.day + b.night);
    hbars(el, { rows: [{ label: 'UNDP solar passenger boat, 6.67 L a day (as reported)', value: 5.89, color: '#FFA800' },
      { label: 'Shurjo Ghat ferry: 3 L a day, 80% replaced', value: b.p_L * b.p_rep * b.p_days * 2.68 / 1000 * ratio, color: '#0791A5' },
      { label: 'Shurjo Ghat fishing boat: 4.5 L a day, 70% replaced', value: b.fd_L * b.f_rep * fd * 2.68 / 1000 * ratio, color: '#12A66A' }], fmt: v => fmt(v, 2) + ' t', max: 6.5 });
  },
  oilYear(el) {
    const w = SGm.water();
    hbars(el, { rows: [{ label: 'Diesel boats today', value: w.before_kg, color: '#FF5C4D' }, { label: 'Hybrid boats, diesel kept as back-up', value: w.after_kg, color: '#FFA800' }, { label: 'Kept out of the water', value: w.avoided_kg, color: '#12A66A' }], fmt: v => fmt(v, 0) + ' kg', max: 52 });
  },
  oilSrc(el) {
    const W = SGm.IMPACT.WATER, w = SGm.water(), k = w.diesel_before_L * W.density;
    donut(el, { alt: 'Oil reaching the water today, by channel', center: fmt(w.before_kg, 0) + ' kg', sub: 'a year, diesel boats', fmt: v => fmt(v, 0) + ' kg', slices: [
      { label: 'Lube oil pumped out with the bilge', value: k * W.lube * W.bilge, color: '#FF5C4D' }, { label: 'Lost at refuelling', value: k * W.spill, color: '#FFA800' }, { label: 'Fuel leaking to the bilge', value: k * W.leak, color: '#5B3FD9' }] });
  },
  oilPulse(el) {
    const w = SGm.water();
    hbars(el, { rows: [{ label: 'Diesel boats, 6 boats at the ghat', value: w.pulse_before, color: '#FF5C4D' }, { label: 'Hybrid boats, 6 boats at the ghat', value: w.pulse_after, color: '#FFA800' }, { label: 'Our caution line (lethal level ÷ 10)', value: w.caution, color: '#5B3FD9' },
      { label: 'Lethal level, fathead minnow, 7 days', value: w.lc50, color: '#15212B' }, { label: 'Average across the whole reach, diesel boats', value: w.avg_before, color: '#12A66A' }], fmt: v => v < 0.01 ? fmt(v * 1000, 1) + ' µg/L' : fmt(v, 2) + ' mg/L', max: 2 });
  }
};

function play(card) { const v = $('.viz', card) || card; v.classList.remove('go'); void v.offsetWidth; v.classList.add('go'); }
function start() {
  $$('.viz[data-viz]').forEach(el => { try { B[el.dataset.viz](el); } catch (e) { console.error('viz', el.dataset.viz, e); el.textContent = 'Chart not available.'; } });
  $$('.vizcard .replay').forEach(b => b.addEventListener('click', () => play(b.closest('.vizcard'))));
  if (reduce || !('IntersectionObserver' in window)) { $$('.viz').forEach(v => v.classList.add('go')); return; }
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('go'); io.unobserve(e.target); } }), { threshold: 0.3 });
  $$('.viz').forEach(v => io.observe(v));
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
