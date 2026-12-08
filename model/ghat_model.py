"""Shurjo Ghat unit-economics model: a Python replica of the 'Ghat Economics' logic in the Greenovation 2026 workbook.

The workbook (docs/Shurjo_Ghat_Greenovation_Model.xlsx) is the source of truth for the competition. This file reproduces its
full-ghat result (18 boats) so the Monte Carlo, limits and 12-year IRR scripts can run thousands of cases. Run
`python model/check_against_workbook.py` to see the two agree.

Units: Taka (Tk) per year unless a name says otherwise. Diesel in Tk/litre, energy in kWh.

Key inputs in BASE (all defaults are the Greenovation 2026 design case):
  diesel          diesel price, Tk/L                      fd_L / p_L       diesel a fishing / passenger boat burns per day, L
  f_rep / p_rep   share of that diesel replaced by power  pass_f / pass_p  Daily Pass charged to a fishing / passenger boat, Tk/day
  day, night, pas number of day-fishing, night-fishing and passenger boats
  lfp             LFP pack price, Tk per kWh              kit / canopy     retrofit kit and canopy price per boat, Tk
  st_cost         station solar + shop civil cost, Tk     tariff           grid tariff, Tk/kWh
  loan / rate / tenor   share of capex financed, interest rate, years
  days_mult_f / days_mult_p   multiplier on operating days (use <1 for a bad year)

ghat() returns a dict: capex, rev, cost, ebitda, margin, dep, pb_tax (payback after tax, yr), pb_pre, cover (EBITDA / loan payment),
keep_f / keep_p (Tk per day the boatman keeps), diesel_L (litres replaced per year), co2 (t per year net of grid electricity), packs.
"""
import math
BASE=dict(diesel=135, fd_L=4.5, f_rep=0.7, f_upk=25, days_day=210, days_night=200,
 pass_f=300, pass_p=240, other=0, p_L=3, p_rep=0.8, p_upk=20, p_days=300, p_kwh=3.0, p_packs=1.5, can_pas=0,
 tariff=10.75, demand=90, load=15, lfp=23000, pack_kwh=2.56, case=3500, kit=48000, canopy=33500, pv_out=8257, st_cost=280000, charger=7500,
 solar_w=45, fitout=80000, tracker=3000, mon=15000, launch=40000, cont=0.08, comm=10, rent=3000, tech=8000,
 data=100, mnt_k=0.025, mnt_s=0.01, ins=0.015, fees=0.02, life_b=8, life_k=7, life_s=20, life_e=6,
 loan=0.5, rate=0.04, tenor=5, tax=0.275, night_packs=2,
 day=5, night=5, pas=8, kwp=5, grid_f=5038, solar_f=2703, solar_p=None, lessee=10, days_mult_f=1.0, days_mult_p=1.0)
def ghat(o=None, **kw):
    a=dict(BASE); 
    if o: a.update(o)
    a.update(kw)
    fish=a['day']+a['night']; n=fish+a['pas']
    packs=2*a['day']+a['night_packs']*a['night']+math.ceil(a['p_packs']*a['pas']-1e-9)+2
    fd=(a['day']*a['days_day']+a['night']*a['days_night'])*a['days_mult_f']
    pd=a['pas']*a['p_days']*a['days_mult_p']
    # energy scales with fishing boat-days and replaced share
    escale=fd/2050*(a['f_rep']/0.7) if fd else 0
    grid_f=a['grid_f']*escale; 
    pchg=a['pas']*a['p_kwh']/0.93*a['p_days']*a['days_mult_p']
    sp=a['solar_p'] if a['solar_p'] is not None else min(0.5*pchg,a['pv_out']-a['solar_f'])
    exported=max(0,a['pv_out']-a['solar_f']-sp)
    grid_p=max(0,pchg-sp)
    c_packs=packs*(a['pack_kwh']*a['lfp']+a['case']); c_kit=n*a['kit']; c_can=(fish+(a['pas'] if a.get('can_pas',1) else 0))*a['canopy']
    c_sol=a['st_cost']; c_chg=(n+2)*a['charger']; c_fit=a['fitout']; c_trk=n*a['tracker']+a['mon']
    sub=c_packs+c_kit+c_can+c_sol+c_chg+c_fit+c_trk+a['launch']
    capex=sub*(1+a['cont'])
    rev=a['pass_f']*fd+a['pass_p']*pd+a['other']
    cost=(grid_f+grid_p)*a['tariff']+12*a['demand']*a['load'] + (fd+pd)*2*a['comm']+pd*a['lessee']+12*a['rent']+12*a['tech']+12*n*a['data'] \
        + a['mnt_k']*(c_kit+c_can)+a['mnt_s']*(c_sol+c_chg+c_fit)+a['ins']*(c_packs+c_kit+c_can)+a['fees']*(a['pass_f']*fd+a['pass_p']*pd)-exported*a['tariff']
    ebitda=rev-cost
    dep=c_packs/a['life_b']+(c_kit+c_can)/a['life_k']+c_sol/a['life_s']+(c_chg+c_fit+c_trk)/a['life_e']
    taxpaid=max(0,ebitda-dep)*a['tax']
    pb=capex/(ebitda-taxpaid) if ebitda-taxpaid>0 else float('inf')
    loanamt=a['loan']*capex; pmt=loanamt*a['rate']/(1-(1+a['rate'])**-a['tenor'])
    interest=loanamt*a['rate']; npbt=ebitda-dep-interest; tax1=max(0,npbt)*a['tax']
    keep_f=a['fd_L']*a['f_rep']*a['diesel']+a['f_upk']-a['pass_f']
    keep_p=a['p_L']*a['p_rep']*a['diesel']+a['p_upk']-a['pass_p']
    diesel_L=a['fd_L']*a['f_rep']*fd+a['p_L']*a['p_rep']*pd
    co2=diesel_L*2.68/1000-(grid_f+grid_p-exported)*0.62/1000
    return dict(capex=capex,rev=rev,cost=cost,ebitda=ebitda,margin=ebitda/rev,dep=dep,pb_tax=pb,pb_pre=(capex/ebitda if ebitda else 0),
        cover=ebitda/pmt,cash_after_loan_tax=ebitda-pmt-tax1,keep_f=keep_f,keep_p=keep_p,diesel_L=diesel_L,co2=co2,packs=packs,pmt=pmt,
        c_packs=c_packs,c_kit=c_kit,c_can=c_can,c_sol=c_sol,c_chg=c_chg,c_fit=c_fit,c_trk=c_trk,n=n)
if __name__=='__main__':
    r=ghat(); print({k:round(v,2) for k,v in r.items()})
