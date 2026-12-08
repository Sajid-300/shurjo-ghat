"""Writes ref.json: reference numbers from the Python scripts, for test.js to compare against the JavaScript port."""
import sys, json, random, math
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'simulations')); sys.path.insert(0,str(ROOT/'model'))
import boat_sim as b, station_shadow as sh, pack_flow as pf, battery_pack as bp, impact_sim as im
from ghat_model import ghat, BASE
out={}
out['boat']={'kw':{str(s):b.battery_kw(s) for s in [4,4.5,5,6.5,8,9,10.5,12,13]},
 'rows':[b.speed_table([s],u)[0] for s in (5,7.5,9,11) for u in (4.6,6.2)],
 'tidal':[]}
for cur in (0,1.5,3,5,6):
  for route in (20,36,52):
    for cap in (3,5.55,8):
      for ve,vd in ((9,12),(7,11),(10,12.5)):
        if ve-cur>0 and vd-cur>0:
          t=b.tidal_day(cur,route,cap,ve,vd); t.update(args=[cur,route,cap,ve,vd]); out['boat']['tidal'].append(t)
out['shadow']=[]
for lat in (22.36,25.07,10,35):
  for n in (355,80,172,30):
    for tilt in (0,10,15,30):
      for h in (8,9,10.5,12,13,15,16):
        r=sh.row_geometry(tilt,(h-12)*15,lat,sh.declination(n)); r.update(args=[tilt,(h-12)*15,lat,n]); out['shadow'].append(r)
out['pack']=[]
for kw in ({}, dict(max_running=8), dict(max_running=20,charge_h=3.0), dict(n_day=6,n_night=4,n_ferry=10,spare=4), dict(depart=7.0,charge_from=22,charge_to=16), dict(charge_from=1,charge_to=17,max_running=11), dict(spare=2,max_running=11)):
  log,short=pf.simulate(**kw); s=pf.summarise(log,short,depart=kw.get('depart',6.5)); s.pop('d')
  s['shortfalls']=[list(x) for x in s['shortfalls']]; s['args']=kw; out['pack'].append(s)
random.seed(3); out['ghat']=[]
cases=[{}, dict(diesel=115,f_rep=0.6,days_mult_f=0.85,days_mult_p=0.9,lfp=25300,kit=52800,tariff=12.0), dict(pas=14), dict(day=0,night=0,pas=8), dict(day=10,night=2,pas=0)]
for _ in range(40):
  cases.append(dict(diesel=random.uniform(90,180),day=random.randint(0,12),night=random.randint(0,12),pas=random.randint(0,20),pass_f=random.uniform(150,450),pass_p=random.uniform(120,400),lfp=random.uniform(15000,40000),kit=random.uniform(30000,80000),days_mult_f=random.uniform(.5,1.2),days_mult_p=random.uniform(.5,1.2),f_rep=random.uniform(.4,.9),tariff=random.uniform(8,15),loan=random.uniform(0,.8),rate=random.uniform(.02,.12),tenor=random.randint(3,8)))
for c in cases:
  try:
    r=ghat(c); r={k:(None if (isinstance(v,float) and math.isinf(v)) else v) for k,v in r.items()}; out['ghat'].append(dict(args=c,res=r))
  except ZeroDivisionError: pass
out['battery']=dict(discharge=[],charge=[],life=[],cost=[])
for kw in (6.0,2.1,1.03,3.0):
  for n in (1,2,3):
    for r in (0.018,0.03):
      for soc0 in (0.95,0.6):
        rows,stop=bp.discharge(kw,n_packs=n,soc0=soc0,r=r); s=bp.summary(rows,stop); s['args']=[kw,n,soc0,r]; s['n_rows']=len(rows); out['battery']['discharge'].append(s)
rows,stop=bp.discharge(1.03,hours=2.0); s=bp.summary(rows,stop); s['args']=[1.03,2,0.95,0.018,2.0]; s['n_rows']=len(rows); out['battery']['discharge'].append(s)
for a,b_ in ((0,1),(0.05,0.95),(0.3,0.8)):
  c=bp.charge(a,b_); out['battery']['charge'].append(dict(args=[a,b_],hours=c[-1]['t_h'],n=len(c),volts=c[-1]['volts']))
for cpy in (100,210,365,700):
  rows,life,cl=bp.life_table(cpy); out['battery']['life'].append(dict(args=[cpy],cap=[x['capacity'] for x in rows],life=life,cyc_life=cl))
for kw in (dict(),dict(cycles_per_year=365,life_years=10,pack_price=30000,tariff=12.5,diesel=160),dict(cycles_per_year=700,pack_price=18000)):
  out['battery']['cost'].append(dict(args=kw,res=bp.cost_per_kwh(**kw)))

out['impact']=dict(carbon=[],water=[],five=[])
imp_cases=[{}, dict(grid_ef=0.3,f_rep=0.85), dict(years=16), dict(lfp_ef=54,pv_ef=412,other=0.4), dict(pas=14,day=2,night=7), dict(days_mult_f=0.6,days_mult_p=0.7)]
random.seed(11)
for _ in range(25):
  imp_cases.append(dict(diesel=random.uniform(90,180),day=random.randint(1,12),night=random.randint(0,12),pas=random.randint(1,20),f_rep=random.uniform(.3,.9),p_rep=random.uniform(.3,.95),
    grid_ef=random.uniform(.2,.9),lfp_ef=random.uniform(40,100),pv_ef=random.uniform(300,800),years=random.randint(3,20),days_mult_f=random.uniform(.5,1.2),days_mult_p=random.uniform(.5,1.2)))
for c in imp_cases: out['impact']['carbon'].append(dict(args=c,res={k:(None if (isinstance(v,float) and math.isinf(v)) else v) for k,v in im.carbon(c).items()}))
water_cases=[{}, dict(cluster=10,plume_m3=20), dict(spill=0.003,lube=0.008,bilge=0.8,leak=0.002), dict(basin_m3=8000,flushes=1), dict(f_rep=0.4,p_rep=0.4), dict(safety=5,lc50=3.04)]
for _ in range(25):
  water_cases.append(dict(day=random.randint(1,12),night=random.randint(0,12),pas=random.randint(1,20),f_rep=random.uniform(.3,.9),p_rep=random.uniform(.3,.95),spill=random.uniform(0,.004),lube=random.uniform(0,.01),
    bilge=random.uniform(0,1),leak=random.uniform(0,.003),basin_m3=random.uniform(3000,90000),flushes=random.uniform(1,4),cluster=random.randint(1,14),plume_m3=random.uniform(10,300)))
for c in water_cases: out['impact']['water'].append(dict(args=c,res=im.water(c)))
for ge in (0.62,0.3,0.9): out['impact']['five'].append(dict(args=ge,res=im.five_year(ge)))
json.dump(out,open(HERE/'ref.json','w'))
print({k:len(v) if hasattr(v,'__len__') else v for k,v in out.items()}, len(out['ghat']))
