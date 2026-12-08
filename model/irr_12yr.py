"""12-year project IRR for the full ghat, with pack replacement every 6 or 8 years, kit replacement in year 7,
electronics in year 6 and leftover value at year 12. Working capital is one month of running cost.
Run: python model/irr_12yr.py   (writes model/out/irr6.json)
"""
import sys,json,math
from pathlib import Path
OUT=Path(__file__).resolve().parent/"out"; OUT.mkdir(exist_ok=True)
from ghat_model import ghat
import numpy as np
def irr(cf):
    lo,hi=-0.9,1.0
    f=lambda r: sum(c/(1+r)**i for i,c in enumerate(cf))
    for _ in range(200):
        m=(lo+hi)/2
        if f(m)>0: lo=m
        else: hi=m
    return m
def view(blife):
    g=ghat(); a=g
    capex=g['capex']; cont=1.08
    packs=g['c_packs']*cont; kits=(g['c_kit']+g['c_can'])*cont; elec=(g['c_chg']+g['c_fit']+g['c_trk'])*cont; sol=g['c_sol']*cont
    wc=g['cost']/12; cf=[-(capex+wc)]
    tax=max(0,g['ebitda']-g['dep'])*0.275
    for y in range(1,13):
        c=g['ebitda']-tax
        if y%blife==0 and y<12: c-=packs*(1-0.1)
        if y==7: c-=kits
        if y==6: c-=elec
        if y==12:
            c+=kits*2/7+sol*8/20+packs*((blife*(11//blife)+blife-12)/blife)+wc
        cf.append(c)
    return irr(cf),cf
i8,_=view(8); i6,_=view(6)
print('irr8',i8,'irr6',i6)
json.dump({'irr6':i6,'irr8':i8},open(OUT/'irr6.json','w'))
