"""Sheet SG-E2: charging-shop single-line diagram (grid, net meter, 20 chargers, 4.92 kWp roof array).
Run:  python shop_single_line_schematic.py  ->  shop_single_line_schematic.svg  (plain schematic, SG-E2b)
"""
from svgkit import *

W, H = 1800, 1100
s = Svg(W, H, "Shurjo Ghat | Charging shop single-line diagram (SG-E2)",
        "Grid-connected, net-metered shop with 20 LiFePO4 pack chargers and a 4.92 kWp roof array. Design values from the Greenovation 2026 model.")

AC, DC = ORG, RED
BX = 690                      # AC board busbar x

# ------------------------------------------------ incomer chain (y = 435)
Y0 = 435
s.box(40, 380, 170, 110, ["Utility grid", "LT-D3 connection", "3-phase 400/230 V"], fill="#f4f6f8")
s.wire([(210, Y0), (270, Y0)], AC, 4)
s.box(270, 380, 150, 110, ["Net meter", "bi-directional", "(import / export)"], fill="#fff7e0")
s.wire([(420, Y0), (480, Y0)], AC, 4)
s.box(480, 395, 120, 80, ["Main breaker", "3P MCCB", "sized to 15 kW", "sanctioned load"], size=11, title_size=12, fill="#ffffff")
s.wire([(600, Y0), (BX, Y0)], AC, 4)

# busbar
s.wire([(BX, 150), (BX, 770)], AC, 10)
s.text(BX, 112, "AC distribution board", 14, bold=True, anchor="middle")
s.text(BX, 130, "3 phase + N, 400/230 V", 12, fill=GRY, anchor="middle")

# ------------------------------------------------ solar branch (y = 195)
Ys = 200
s.wire([(BX, Ys), (740, Ys)], AC, 4); s.dot(BX, Ys, AC, 6)
s.box(740, Ys - 30, 110, 60, ["Inverter AC", "3P 16 A MCB"], size=11, title_size=12, fill="#fff")
s.wire([(850, Ys), (900, Ys)], AC, 4)
s.box(900, 130, 210, 140, ["Solis S5-GR3P5K", "5 kW, 3-phase,", "on-grid, MPPT", "(no battery)"], fill="#e9f1fb")
s.wire([(1110, Ys), (1180, Ys)], DC, 4)
s.box(1180, 160, 120, 80, ["DC isolator", "+ DC SPD", "(type 2)"], size=11, title_size=12, fill="#fff")
s.wire([(1300, Ys), (1360, Ys)], DC, 4)
s.box(1360, 120, 340, 160, ["Roof array: 4.92 kWp", "8 x LONGi LR7-72HTH-615M", "one string, 2 rows x 4 portrait", "Voc 421 V (435 V cold), Vmp 355 V", "15 deg tilt, facing true south"], fill="#fff7e0")
s.text(1115, Ys - 10, "DC 4 mm²", 11, fill=GRY)

# ------------------------------------------------ charger feeders
feeds = [("L1", 7, 430), ("L2", 7, 560), ("L3", 6, 690)]
for ph, n, y in feeds:
    s.wire([(BX, y), (740, y)], AC, 4); s.dot(BX, y, AC, 6)
    s.box(740, y - 32, 150, 64, [f"Feeder {ph}", "32 A MCB", "+ RCD 30 mA"], size=11, title_size=12, fill="#fff")
    s.wire([(890, y), (930, y)], AC, 4)
    s.raw(f'<rect x="930" y="{y-52}" width="770" height="104" rx="8" fill="#f2fbf4" stroke="{GRN}" stroke-width="2" stroke-dasharray="8 5"/>')
    s.text(945, y - 34, f"{n} chargers on {ph}  (230 V single-phase in, 58.4 V / 20 A out each, 10 A MCB per charger)", 12, bold=True, fill=GRN)
    base = 20 if ph != "L3" else 20
    k0 = {"L1": 1, "L2": 8, "L3": 15}[ph]
    for i in range(n):
        x = 945 + i * 106
        s.box(x, y - 18, 92, 58, [f"C{k0+i}", "charger"], size=11, title_size=13, fill="#ffffff")
        s.wire([(x + 46, y - 18), (x + 46, y - 18)], AC, 1)
s.text(930, 778, "Boat packs are swapped here: each charger fills one 51.2 V pack through a quick-lock connector.", 12, fill=GRN, italic=True)
s.text(930, 797, "Shop procedure keeps at most 11 chargers running at once (about 15 kW), so the sanctioned load is not exceeded.", 12, fill=GRN, italic=True)

# ------------------------------------------------ earthing
s.box(40, 600, 300, 150, ["Earthing and protection", "Earth pit, main earth bar, bonding of", "board, inverter, array frame and", "charger chassis. AC and DC SPDs.", "Lightning protection per site risk."],
      fill="#eef8ee", dash="8 5", size=12, title_size=13)
s.wire([(340, 675), (BX - 22, 675)], GRN, 3, dash="6 4")
s.text(360, 665, "PE bonding", 11, fill=GRN)

# ------------------------------------------------ legend + notes
lx, ly = 40, 830
s.raw(f'<rect x="{lx}" y="{ly}" width="1660" height="190" rx="6" fill="#fff" stroke="{INK}" stroke-width="1.2"/>')
s.text(lx + 14, ly + 26, "Legend and notes", 14, bold=True)
s.wire([(lx + 14, ly + 46), (lx + 54, ly + 46)], AC, 5); s.text(lx + 62, ly + 51, "AC, 3-phase / single-phase", 12)
s.wire([(lx + 300, ly + 46), (lx + 340, ly + 46)], DC, 5); s.text(lx + 348, ly + 51, "DC (PV string)", 12)
s.wire([(lx + 500, ly + 46), (lx + 540, ly + 46)], GRN, 3, dash="6 4"); s.text(lx + 548, ly + 51, "earth / protective bonding", 12)
notes = [
    "Roof array and inverter feed the shop board after the net meter, so solar first serves the chargers; surplus is exported and credited, a shortfall is imported from the grid.",
    "20 chargers split 7 / 7 / 6 across the three phases to keep the board balanced. Charger output is 58.4 V at 20 A (full-charge voltage of a 16S LiFePO4 pack).",
    "Roof array geometry, tilt and row spacing are on CAD sheets SG-S1 to SG-S4 (15 deg tilt, 0.84 m clear gap at the 21 Dec 09:00 worst case).",
    "Feeder, MCB and RCD ratings are design values to be confirmed by a licensed electrician. Grid connection and net metering need utility approval.",
    "Concept drawing for the competition entry. Not a licensed electrical design and not for construction.",
]
for k, n in enumerate(notes):
    s.text(lx + 14, ly + 86 + k * 24, n, 13)

s.text(W - 36, H - 30, "SG-E2 | Rev 6 Dec 2026 | Shurjo Ghat, National Greenovation Challenge 2026", 12, fill=GRY, anchor="end")
s.save("shop_single_line_schematic.svg")
print("ok")
