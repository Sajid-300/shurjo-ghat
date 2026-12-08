"""Monte Carlo risk simulation: 10,000 draws of eight uncertain inputs (triangular ranges), full ghat, seed 7.

Run: python model/monte_carlo.py   (prints percentiles; writes model/out/mc_new.json, pb.npy, kf.npy)
OLD holds the earlier cost ranges, NEW the ranges used in the final Greenovation 2026 files (LFP 20,000-27,000 Tk/kWh, kit 42,000-58,000 Tk).
Ranges are desk assumptions, not measurements.
"""
import sys,random,json,statistics as S
from pathlib import Path
OUT=Path(__file__).resolve().parent/"out"; OUT.mkdir(exist_ok=True)
from ghat_model import ghat
def tri(lo,m,hi): return random.triangular(lo,hi,m)
def run(ranges,N=10000,seed=7,base=None):
    random.seed(seed); out=[]
    for _ in range(N):
        o=dict(base or {})
        o.update(diesel=tri(*ranges['diesel']),f_rep=tri(*ranges['f_rep']),p_rep=tri(*ranges['p_rep']),
          days_mult_f=tri(*ranges['df']),days_mult_p=tri(*ranges['dp']),lfp=tri(*ranges['lfp']),kit=tri(*ranges['kit']),tariff=tri(*ranges['tariff']))
        r=ghat(o); out.append((r['pb_tax'],r['ebitda'],r['capex'],r['keep_f'],r['keep_p'],o))
    return out
OLD=dict(diesel=(115,135,160),f_rep=(.5,.7,.85),p_rep=(.6,.8,.9),df=(.75,1,1.1),dp=(.85,1,1.05),lfp=(13000,16000,19000),kit=(38000,45000,55000),tariff=(9.6,10.75,12.5))
NEW=dict(OLD,lfp=(20000,23000,27000),kit=(42000,48000,58000))
def summ(out):
    import numpy as np
    pb=np.array([x[0] for x in out]); kf=np.array([x[3] for x in out]); kp=np.array([x[4] for x in out]); eb=np.array([x[1] for x in out]); cx=np.array([x[2] for x in out])
    q=lambda a,p: float(np.percentile(a,p))
    d=dict(pb=(q(pb,90),q(pb,50),q(pb,10)),eb=(q(eb,10),q(eb,50),q(eb,90)),cx=(q(cx,90),q(cx,50),q(cx,10)),kf=(q(kf,10),q(kf,50),q(kf,90)),kp=(q(kp,10),q(kp,50),q(kp,90)),
      p6=float((pb<6).mean()),p7=float((pb<7).mean()),p8=float((pb<8).mean()),p5=float((pb<5).mean()),kf100=float((kf>100).mean()),kf0=float((kf>0).mean()),kp50=float((kp>50).mean()))
    import numpy as np
    keys=['df','lfp','kit','tariff']
    dfv=np.array([x[5]['days_mult_f'] for x in out]); lf=np.array([x[5]['lfp'] for x in out]); kt=np.array([x[5]['kit'] for x in out]); tr=np.array([x[5]['tariff'] for x in out])
    rep=np.array([x[5]['f_rep'] for x in out]); ds=np.array([x[5]['diesel'] for x in out])
    c=lambda a,b: float(np.corrcoef(a,b)[0,1])
    d['corr']=dict(days=c(pb,dfv),lfp=c(pb,lf),kit=c(pb,kt),tariff=c(pb,tr),keep_rep=c(kf,rep),keep_diesel=c(kf,ds))
    hb=np.histogram(pb,bins=np.arange(5,10.01,0.25))[0].tolist(); hk=np.histogram(kf,bins=np.arange(-100,450.1,25))[0].tolist()
    d['hist_pb']=hb; d['hist_kf']=hk
    return d,pb,kf
if __name__=='__main__':
    d,pb,kf=summ(run(NEW,base={})); print('NEW',json.dumps({k:v for k,v in d.items() if 'hist' not in k},indent=0))
    json.dump(d,open(OUT/'mc_new.json','w'))
    import numpy as np; np.save(OUT/'pb.npy',pb); np.save(OUT/'kf.npy',kf)
