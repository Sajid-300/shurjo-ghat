"""Twelve-year cash view and payback sensitivity for one full ghat (18 boats), as shown on the portfolio page.

Cash flows come from the '12-Year View' sheet of the workbook, which is the source of truth. The Python replica (irr_12yr.py) treats the
replacement and leftover-value years a little differently, so its IRR is lower (about 4.8% against the workbook's 5.2%); the script prints the gap.
The sensitivity table changes one input at a time in ghat_model.ghat() and reports payback after tax.
Run: python model/financial_views.py   (writes model/out/financial_views.json)
"""
import json, sys
from pathlib import Path
import openpyxl
ROOT = Path(__file__).resolve().parents[1]; OUT = Path(__file__).resolve().parent / "out"; OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ghat_model import ghat
from irr_12yr import view

ws = openpyxl.load_workbook(ROOT / "docs/Shurjo_Ghat_Greenovation_Model.xlsx", data_only=True)["12-Year View"]
rows = {}
for r in ws.iter_rows(values_only=True):
    if r[0]: rows.setdefault(str(r[0]).strip(), []).append(r)
cf = [list(r[1:14]) for r in rows["Project cash flow (Tk)"]]           # [8-year packs, 6-year packs]
assert len(cf) == 2, "expected two project cash-flow rows"
irr8_x = [r[1] for r in rows["12-year project return (IRR)"]][0]
irr6_x = [r[1] for r in rows["12-year project return if packs last only 6 years (from rows 36-42)"]][0]
eq_x = [r[1] for r in rows["12-year equity return (IRR, 50% loan at 4% over 5 years)"]][0]

# compare with the Python replica: only the replacement years (6 to 8) and year 12 differ
for life, w in ((8, cf[0]), (6, cf[1])):
    i, c = view(life)
    worst = max(abs(a - b) for a, b in zip(c, w))
    print(f"packs last {life} y: IRR python replica {i:.4f}, workbook {(irr8_x if life == 8 else irr6_x):.4f}; largest yearly difference Tk {worst:,.0f} (page uses the workbook)")

b = ghat()
LEVERS = [
    ("Operating days, 10% fewer or more", dict(days_mult_f=.9, days_mult_p=.9), dict(days_mult_f=1.1, days_mult_p=1.1)),
    ("Battery pack price, 17% dearer or cheaper", dict(lfp=23000 * 1.17), dict(lfp=23000 * 0.83)),
    ("Fishing Daily Pass, Tk 275 or Tk 325", dict(pass_f=275), dict(pass_f=325)),
    ("Ferry Daily Pass, 15% lower", dict(pass_p=240 * .85), dict()),
    ("Ferries that join, 6 of 8", dict(pas=6), dict()),
    ("Drive kit price, 15% dearer or cheaper", dict(kit=48000 * 1.15), dict(kit=48000 * 0.85)),
    ("Electricity tariff, 20% higher or lower", dict(tariff=10.75 * 1.2), dict(tariff=10.75 * 0.8)),
]
tor = [dict(label=n, worse=ghat(**lo)["pb_tax"], better=ghat(**hi)["pb_tax"]) for n, lo, hi in LEVERS]
tor.sort(key=lambda t: -(t["worse"] - t["better"]))
for t in tor: print(f"{t['label']:<45} {t['worse']:.2f}  {t['better']:.2f}")
dsl = [ghat(diesel=d)["pb_tax"] for d in (115, 155)]
print("diesel price 115 / 155 -> payback", [round(x, 2) for x in dsl], "(the Daily Pass is fixed, so diesel price does not move our payback)")
json.dump(dict(cf8=cf[0], cf6=cf[1], irr8=irr8_x, irr6=irr6_x, equity_irr8=eq_x, base_payback=b["pb_tax"], tornado=tor), open(OUT / "financial_views.json", "w"), indent=1)
