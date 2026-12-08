const SG=require('./lab_core.js'), ref=require('./ref.json');
let worst={},bad=0;
function cmp(tag,a,b,tol=1e-9){ if(a===null||b===null||a===undefined){ if(!(a==null&&b==null)){console.log('MISMATCH null',tag,a,b);bad++} return;}
  const e=Math.abs(a-b)/Math.max(1,Math.abs(b)); worst[tag]=Math.max(worst[tag]||0,e); if(e>tol){bad++; if(bad<15)console.log('MISMATCH',tag,a,b)} }
for(const [s,v] of Object.entries(ref.boat.kw)) cmp('boat.kw',SG.batteryKw(+s),v);
for(const r of ref.boat.rows){ const j=SG.speedRow(r.speed_kmh,r.range_still_km*r.kwh_per_km); for(const k of Object.keys(r)) cmp('boat.row.'+k,j[k],r[k]); }
for(const t of ref.boat.tidal){ const [c,rt,cap,ve,vd]=t.args; const j=SG.tidalDay(c,{route:rt,cap,v_elec:ve,v_diesel:vd}); for(const k of ['diesel_only_l','hybrid_diesel_l','elec_kwh','diesel_only_h','hybrid_h','replaced']) cmp('boat.tidal.'+k,j[k],t[k]); }
for(const r of ref.shadow){ const [tilt,ha,lat,n]=r.args; const j=SG.rowGeometry(tilt,ha,{lat,decl:SG.declination(n)}); for(const k of ['alt','az','profile','rise_mm','gap_mm','pitch_mm','depth_mm']) cmp('shadow.'+k,j[k],r[k],1e-7); }
for(const p of ref.pack){ const a=p.args; const res=SG.simulatePacks(a); const s=SG.summarisePacks(res,{depart:a.depart===undefined?6.5:a.depart});
  for(const k of ['peak_chargers','peak_charger_kw','peak_shop_kw','peak_hour_charging_h','grid_kwh','solar_kwh','overnight_charging_ends','charged_before_departure']) cmp('pack.'+k,s[k],p[k],1e-6);
  if(s.shortfalls.length!==p.shortfalls.length){bad++;console.log('MISMATCH shortfalls',a,s.shortfalls.length,p.shortfalls.length)} }
for(const g of ref.ghat){ const j=SG.ghat(g.args); for(const k of Object.keys(g.res)){ const b=g.res[k]; const a=j[k]===Infinity?null:j[k]; cmp('ghat.'+k,a,b,1e-9);} }
for(const d of ref.battery.discharge){ const [kw,n,soc0,r,h]=d.args; const res=SG.battery.discharge(kw,{n_packs:n,soc0,r,hours:h}); const s=SG.battery.summary(res);
  for(const k of ['hours','energy_kwh','end_soc','min_volts','max_amps_per_pack','max_c_rate']) cmp('battery.'+k,s[k],d[k],1e-9);
  if(s.stop!==d.stop||s.within_bms!==d.within_bms||res.rows.length!==d.n_rows){bad++;console.log('MISMATCH battery stop/rows',d.args,s.stop,d.stop,res.rows.length,d.n_rows)} }
for(const c of ref.battery.charge){ const rows=SG.battery.charge(c.args[0],c.args[1]); cmp('battery.charge.hours',rows[rows.length-1].t_h,c.hours,1e-9); cmp('battery.charge.n',rows.length,c.n,0); cmp('battery.charge.volts',rows[rows.length-1].volts,c.volts,1e-9); }
for(const l of ref.battery.life){ const j=SG.battery.lifeTable(l.args[0]); j.rows.forEach((r,i)=>cmp('battery.life.cap',r.capacity,l.cap[i],1e-12)); cmp('battery.life.life',j.life,l.life,1e-12); cmp('battery.life.cyc',j.cycLife,l.cyc_life,1e-12); }
for(const c of ref.battery.cost){ const a=c.args; const j=SG.battery.costPerKwh({cpy:a.cycles_per_year,life:a.life_years,price:a.pack_price,tariff:a.tariff,diesel:a.diesel}); for(const k of Object.keys(c.res)) cmp('battery.cost.'+k,j[k],c.res[k],1e-9); }
for(const c of ref.impact.carbon){ const j=SG.carbon(c.args); for(const k of Object.keys(c.res)){ const a=j[k]===Infinity?null:j[k]; cmp('impact.carbon.'+k,a,c.res[k],1e-9);} }
for(const c of ref.impact.water){ const j=SG.water(c.args); for(const k of Object.keys(c.res)) cmp('impact.water.'+k,j[k],c.res[k],1e-9); }
for(const c of ref.impact.five){ const j=SG.fiveYear(c.args); c.res.forEach((y,i)=>{ cmp('impact.five.net',j[i].net_t,y.net_t,1e-9); cmp('impact.five.l',j[i].diesel_L,y.diesel_L,0); }); }
console.log('worst relative errors',JSON.stringify(worst,(k,v)=>typeof v==='number'?+v.toExponential(2):v)); console.log(bad?'FAIL '+bad:'ALL MATCH');
process.exit(bad?1:0)
