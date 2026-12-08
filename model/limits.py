"""Break-even limits: how far can key inputs move before the full ghat stops working?

Solves by bisection for the operating-day factor, LFP price and kit price at which payback or loan cover fails, and the smallest
number of boats (same 5:5:8 mix) that reaches positive EBITDA, loan cover 1.0 and payback under 6 years.
Run: python model/limits.py   (writes model/out/lim.json)
"""
import sys,json
from pathlib import Path
OUT=Path(__file__).resolve().parent/"out"; OUT.mkdir(exist_ok=True)
from ghat_model import ghat
NB={}
def solve(f,lo,hi,target,inc=True):
    for _ in range(80):
        m=(lo+hi)/2; v=f(m)
        if (v<target)==inc: lo=m
        else: hi=m
    return (lo+hi)/2
L={}
# days factor (both) where cover=1 ; where payback after tax=8
L['days_cover1']=solve(lambda m: ghat(NB,days_mult_f=m,days_mult_p=m)['cover'],0.2,1.5,1.0)
L['days_pb8']=solve(lambda m: -ghat(NB,days_mult_f=m,days_mult_p=m)['pb_tax'],0.2,1.5,-8.0)
L['days_ebitda0']=solve(lambda m: ghat(NB,days_mult_f=m,days_mult_p=m)['ebitda'],0.05,1.5,0.0)
L['lfp_pb7']=solve(lambda x: ghat(NB,lfp=x)['pb_tax'],10000,60000,7.0)
L['lfp_pb8']=solve(lambda x: ghat(NB,lfp=x)['pb_tax'],10000,80000,8.0)
L['kit_pb7']=solve(lambda x: ghat(NB,kit=x)['pb_tax'],20000,200000,7.0)
L['kit_pb8']=solve(lambda x: ghat(NB,kit=x)['pb_tax'],20000,300000,8.0)
# min boats (same mix 5:5:14 scaled) for EBITDA>=loan payment (70% loan) and EBITDA>=0
def boats(n):
    s=n/18; return ghat(NB,day=5*s,night=5*s,pas=8*s,grid_f=5038*s,solar_f=2703*s)
for n in range(3,41):
    r=boats(n)
    if r['ebitda']>0 and 'n_ebitda' not in L: L['n_ebitda']=n
    if r['cover']>=1 and 'n_cover' not in L: L['n_cover']=n
    if r['pb_tax']<6 and r['pb_tax']>0 and 'n_pb6' not in L: L['n_pb6']=n
L['base']=ghat(NB)
L['stress']=ghat(NB,diesel=115,f_rep=0.6,days_mult_f=0.85,days_mult_p=0.9,lfp=25300,kit=52800,tariff=12.0)
L['b24']=ghat(NB,pas=14)
L['p300']=ghat(NB,pass_f=300,pass_p=240)
print(json.dumps({k:(v if not isinstance(v,dict) else {kk:round(vv,2) for kk,vv in v.items()}) for k,v in L.items()},indent=1))
json.dump({k:v for k,v in L.items() if not isinstance(v,dict)},open(OUT/'lim.json','w'))
