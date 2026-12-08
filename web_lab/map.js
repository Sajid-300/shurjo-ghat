/* Shurjo Ghat live map: Leaflet, with base-map buttons, layer switches, a roll-out slider with Play,
   boats-per-ghat, "add my own ghat", Fit all and CSV download. Falls back to the static picture if Leaflet cannot load. */
(function () {
'use strict';
const $ = (s, r) => (r || document).querySelector(s);
const fmt = (x, d) => Number(x).toLocaleString('en-US', { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 });
const DATA = window.SG_MAP_DATA || {};
// Pilot: 18 boats -> 12,218 L diesel, 28 t CO2, Tk 42.5 lakh (scale_up_scenario.csv). Per boat:
const PER_BOAT = { diesel: 12218 / 18, co2: 28 / 18, lakh: 42.5 / 18 };
const GREEN = '#0E5A35', AMBER = '#E3A92E', TEAL = '#1F6F78', GREY = '#7d8c96';

function fallback() {
  const f = $('#mapfail'), m = $('#livemap'), c = $('#mapcontrols');
  if (m) m.style.display = 'none'; if (c) c.style.display = 'none'; if (f) f.style.display = 'block';
  const s = $('#mapstatic'); if (s) s.style.display = 'block';
}
function init() {
  const el = $('#livemap'); if (!el) return;
  if (!window.L) { fallback(); return; }
  const L = window.L;
  const map = L.map(el, { zoomControl: true, scrollWheelZoom: false, minZoom: 5, maxZoom: 16, attributionControl: true }).setView([23.7, 90.4], 7);
  map.attributionControl.setPrefix('<a href="https://leafletjs.com">Leaflet</a>');
  // click-to-wheel-zoom, so the page can still scroll past the map
  el.addEventListener('click', () => map.scrollWheelZoom.enable()); el.addEventListener('mouseleave', () => map.scrollWheelZoom.disable());

  const bases = {
    streets: L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}', { maxZoom: 17, attribution: 'Tiles © Esri, HERE, Garmin, OpenStreetMap contributors' }),
    sat: L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', { maxZoom: 17, attribution: 'Tiles © Esri, Maxar, Earthstar Geographics' }),
    light: L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}', { maxZoom: 16, attribution: 'Tiles © Esri, HERE, Garmin' })
  };
  let baseKey = 'streets', failed = 0;
  Object.keys(bases).forEach(k => bases[k].on('tileerror', () => { if (++failed === 6) $('#mapnote').textContent = 'Map tiles are not loading (no internet, or tiles blocked). The country, rivers and ghats still show.'; }));
  bases.streets.addTo(map);

  const layers = {
    div: L.geoJSON(DATA.divisions, { style: { color: GREEN, weight: 1.2, fillColor: GREEN, fillOpacity: 0.07 }, interactive: false }),
    riv: L.geoJSON(DATA.rivers, { style: { color: '#2b7bb9', weight: 1.6, opacity: 0.8 }, interactive: false }),
    route: L.layerGroup()
  };
  layers.div.addTo(map); layers.riv.addTo(map); layers.route.addTo(map);
  const markers = L.layerGroup().addTo(map);

  // ghats
  let ghats = DATA.ghats.features.map(f => ({ id: f.properties.id, name: f.properties.name, river: f.properties.river, district: f.properties.district, lat: f.properties.lat, lon: f.properties.lon, role: f.properties.role, wave: f.properties.wave, basis: f.properties.coord_basis, precision: f.properties.precision, note: f.properties.note, counted: f.properties.boats_counted, on: true, mine: false }));
  const state = { wave: ghats.length - 1, boats: 18, play: null, adding: false };

  function sorted() { return ghats.filter(g => g.on).sort((a, b) => a.wave - b.wave); }
  function active() { return sorted().filter((g, i) => i <= state.wave); }
  function popup(g) {
    return `<b>${g.name}</b><br>${g.role === 'pilot' ? 'Pilot ghat' : g.mine ? 'Your own ghat' : 'Candidate area'}${g.river ? ' · ' + g.river : ''}${g.district ? ', ' + g.district : ''}<br>
      ${g.counted ? 'Boats counted by the team: <b>' + g.counted + '</b><br>' : 'Boats: not counted (the slider assumes ' + state.boats + ')<br>'}
      <span style="color:#5b6b78">Position: ${g.lat.toFixed(3)}, ${g.lon.toFixed(3)}${g.precision ? ' · ' + g.precision : ''}</span>${g.note ? '<br><span style="color:#5b6b78">' + g.note + '</span>' : ''}`;
  }
  function draw() {
    markers.clearLayers(); layers.route.clearLayers();
    const order = sorted(), act = active(), actSet = new Set(act.map(g => g.id));
    order.forEach((g, i) => {
      const on = actSet.has(g.id), pilot = g.role === 'pilot';
      const icon = L.divIcon({ className: '', iconSize: [30, 30], iconAnchor: [15, 15], html: `<div style="width:30px;height:30px;border-radius:50%;background:${on ? (pilot ? AMBER : GREEN) : '#b7c2ca'};border:3px solid #fff;box-shadow:0 1px 6px rgba(0,0,0,.45);color:${pilot && on ? '#15212B' : '#fff'};font:700 13px Inter,sans-serif;display:flex;align-items:center;justify-content:center">${pilot ? '★' : i}</div>` });
      const m = L.marker([g.lat, g.lon], { icon, draggable: g.mine, keyboard: true, title: g.name, zIndexOffset: pilot ? 500 : 0 }).addTo(markers);
      const dir = { G0: ['bottom', [0, 16]], G2: ['left', [-14, 0]], G3: ['left', [-14, 0]] }[g.id] || ['right', [14, 0]];
      m.bindTooltip(g.name.replace(/ area$/, ''), { permanent: true, direction: dir[0], offset: dir[1], className: 'maplab' });
      m.bindPopup(() => popup(g));
      if (g.mine) m.on('dragend', e => { const p = e.target.getLatLng(); g.lat = p.lat; g.lon = p.lng; g.precision = 'moved by you'; refresh(); });
    });
    for (let i = 1; i < act.length; i++) L.polyline([[act[i - 1].lat, act[i - 1].lon], [act[i].lat, act[i].lon]], { color: AMBER, weight: 3, dashArray: '8 8', opacity: 0.95 }).addTo(layers.route);
  }
  function totals() {
    const act = active(); let boats = 0;
    act.forEach(g => { boats += g.counted || state.boats; });
    return { n: act.length, boats, diesel: boats * PER_BOAT.diesel, co2: boats * PER_BOAT.co2, lakh: boats * PER_BOAT.lakh };
  }
  function table() {
    const order = sorted(), act = new Set(active().map(g => g.id));
    const rows = ghats.slice().sort((a, b) => a.wave - b.wave).map(g => {
      const inCount = act.has(g.id), b = g.counted || state.boats;
      return `<tr class="rowclick ${g.on ? '' : 'off'}" data-id="${g.id}"><td><input type="checkbox" ${g.on ? 'checked' : ''} aria-label="Include ${g.name}"></td><td>${g.name}${g.mine ? ' <button type="button" data-del="' + g.id + '" aria-label="Remove ' + g.name + '">remove</button>' : ''}</td><td>${g.river || ''}</td><td>${g.role === 'pilot' ? 'Pilot' : g.mine ? 'Yours' : 'Candidate'}</td><td class="r">${inCount ? b : '–'}</td><td class="r">${inCount ? fmt(b * PER_BOAT.diesel) : '–'}</td></tr>`;
    }).join('');
    $('#maptable').innerHTML = `<table class="sc"><thead><tr><th></th><th>Ghat (click a row to fly there)</th><th>River</th><th>Role</th><th class="r">Boats</th><th class="r">Diesel L/yr</th></tr></thead><tbody>${rows}</tbody></table>`;
  }
  function stats() {
    const t = totals();
    $('#mapstats').innerHTML = `<div class="res"><div><b>${t.n}</b><span>ghat${t.n === 1 ? '' : 's'} on the map</span></div><div><b>${fmt(t.boats)}</b><span>boats</span></div><div><b>${fmt(t.diesel)} L</b><span>diesel replaced a year</span></div><div><b>${fmt(t.co2)} t</b><span>CO₂ avoided a year, net of grid power</span></div><div><b>Tk ${fmt(t.lakh, 0)} lakh</b><span>investment at the pilot's cost per boat</span></div></div>`;
    $('#mapwave-o').textContent = t.n + ' of ' + sorted().length;
    $('#mapboats-o').textContent = state.boats;
  }
  function refresh() {
    const n = sorted().length; const w = $('#mapwave'); w.max = Math.max(0, n - 1); if (state.wave > n - 1) state.wave = Math.max(0, n - 1); w.value = state.wave;
    draw(); table(); stats();
  }
  function fit() {
    const pts = sorted().map(g => [g.lat, g.lon]); if (!pts.length) return;
    map.fitBounds(L.latLngBounds(pts).pad(0.35), { maxZoom: 9 });
  }

  // controls
  $$('#mapcontrols [data-base]').forEach(b => b.addEventListener('click', () => {
    map.removeLayer(bases[baseKey]); baseKey = b.dataset.base; bases[baseKey].addTo(map); bases[baseKey].bringToBack();
    $$('#mapcontrols [data-base]').forEach(x => x.classList.toggle('on', x === b));
  }));
  $$('#mapcontrols [data-layer]').forEach(c => c.addEventListener('change', () => { const l = layers[c.dataset.layer]; c.checked ? l.addTo(map) : map.removeLayer(l); if (c.dataset.layer !== 'route') { markers.bringToFront && 0; } }));
  $('#mapwave').addEventListener('input', e => { state.wave = +e.target.value; stopPlay(); draw(); table(); stats(); });
  $('#mapboats').addEventListener('input', e => { state.boats = +e.target.value; table(); stats(); });
  function stopPlay() { if (state.play) { clearInterval(state.play); state.play = null; $('#mapplay').textContent = '▶ Play roll-out'; $('#mapplay').classList.remove('on'); } }
  $('#mapplay').addEventListener('click', () => {
    if (state.play) { stopPlay(); return; }
    state.wave = 0; refresh(); fit();
    $('#mapplay').textContent = '❚❚ Stop'; $('#mapplay').classList.add('on');
    state.play = setInterval(() => { if (state.wave >= sorted().length - 1) { stopPlay(); return; } state.wave++; refresh(); const g = active().slice(-1)[0]; if (g) map.panTo([g.lat, g.lon], { animate: true }); }, 1400);
  });
  $('#mapfit').addEventListener('click', fit);
  $('#mapreset').addEventListener('click', () => {
    stopPlay(); ghats = ghats.filter(g => !g.mine); ghats.forEach(g => { g.on = true; }); state.boats = 18; state.wave = ghats.length - 1; $('#mapboats').value = 18; refresh(); fit();
    window.SGLAB && SGLAB.toast('Map back to the five ghats');
  });
  $('#mapadd').addEventListener('click', () => {
    state.adding = !state.adding; $('#mapadd').classList.toggle('on', state.adding);
    $('#mapadd').textContent = state.adding ? 'Click the map to place it…' : '＋ Add my own ghat'; el.style.cursor = state.adding ? 'crosshair' : '';
  });
  map.on('click', e => {
    if (!state.adding) return;
    state.adding = false; $('#mapadd').classList.remove('on'); $('#mapadd').textContent = '＋ Add my own ghat'; el.style.cursor = '';
    const k = ghats.filter(g => g.mine).length + 1, w = Math.max(...ghats.map(g => g.wave)) + 1;
    ghats.push({ id: 'U' + k, name: 'My ghat ' + k, river: '', district: '', lat: e.latlng.lat, lon: e.latlng.lng, role: 'mine', wave: w, mine: true, on: true, precision: 'placed by you', note: 'Drag the pin to adjust it.', counted: null });
    state.wave = sorted().length - 1; refresh(); window.SGLAB && SGLAB.toast('Added. Drag the pin to move it.');
  });
  $('#maptable').addEventListener('click', e => {
    const del = e.target.closest('[data-del]');
    if (del) { ghats = ghats.filter(g => g.id !== del.dataset.del); refresh(); return; }
    const tr = e.target.closest('tr[data-id]'); if (!tr) return; const g = ghats.find(x => x.id === tr.dataset.id); if (!g) return;
    if (e.target.matches('input[type=checkbox]')) { g.on = e.target.checked; state.wave = sorted().length - 1; refresh(); }
    else { map.flyTo([g.lat, g.lon], 10, { duration: 0.8 }); }
  });
  $('#mapcsv').addEventListener('click', () => {
    const rows = []; let cum = 0, boats = 0; sorted().forEach((g, i) => { const b = g.counted || state.boats; cum++; boats += b; rows.push({ step: i, ghat: g.name, role: g.role, latitude: g.lat, longitude: g.lon, boats: b, diesel_l_per_year: Math.round(b * PER_BOAT.diesel), co2_t_per_year: +(b * PER_BOAT.co2).toFixed(1), invest_tk_lakh: +(b * PER_BOAT.lakh).toFixed(1), cum_ghats: cum, cum_boats: boats, cum_diesel_l_per_year: Math.round(boats * PER_BOAT.diesel) }); });
    window.SGLAB ? SGLAB.download('shurjo_ghat_scale_up_map.csv', rows) : 0;
  });
  function $$(s) { return Array.from(document.querySelectorAll(s)); }
  refresh(); fit();
  window.SG_MAP = map;
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
