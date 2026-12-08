"""Sheet SG-E2 (rev B): illustrated charging-shop single-line diagram with numbered components and a schedule.

Grid-connected, net-metered shop with 20 LiFePO4 pack chargers and a 4.92 kWp roof array (8 x LONGi LR7-72HTH-615M,
Solis S5-GR3P5K). Design values from the Greenovation 2026 model. Component pictures are original vector drawings;
real photos can be dropped into circuit/components/ (see COMPONENTS.md). Run:  python shop_single_line.py
"""
from pictokit import *
from shopkit import *

W, H = 2500, 2250
c = Canvas(W, H)
AC, DC, PE = "#d9730d", C["pos"], "#1d7a3c"
BUSX = 1090

# ------------------------------------------------------------------ header
c.text(W / 2, 68, "Shurjo Ghat charging shop: single-line diagram", 50, bold=True, serif=True, anchor="middle", fill=NAVY)
c.text(W / 2, 110, "Grid-connected, net-metered shop: 20 LiFePO4 pack chargers fed first by a 4.92 kWp roof array, then by the grid.", 23, anchor="middle", fill=GRY, serif=True)
c.text(W / 2, 140, "Numbers in circles refer to the component schedule below. Design values from the Greenovation 2026 model; not an installation drawing.", 17, anchor="middle", fill=GRY)

# ------------------------------------------------------------------ AC distribution board (cabinet behind busbar)
c.back.append(cabinet(1040, 240, 380, 1090))
c.label(1230, 198, "AC distribution board", "3 phase + N, 400/230 V", 24)
c.tag(1052, 252, 4)

# ------------------------------------------------------------------ incomer chain (y = 940)
YI = 940
c.add(grid_pole(60, 800, 190, 250))
c.label(175, 758, "Utility grid", "LT-D3, 3-phase 400/230 V", 24)
c.tag(60, 812, 1)
c.wire([(250, YI), (330, YI)], AC, 8, name="in1")
c.add(kwh_meter(330, 850, 150, 180))
c.label(405, 808, "Net meter", "import / export", 24)
c.tag(334, 856, 2)
c.wire([(480, YI), (560, YI)], AC, 8, name="in2")
c.add(mccb(560, 860, 140, 160, "15 kW"))
c.label(630, 818, "Main breaker", "3P MCCB, 15 kW load", 24)
c.tag(564, 866, 3)
c.wire([(700, YI), (BUSX, YI)], AC, 8, name="in3")
c.text(850, 926, "3-phase incomer", 15, anchor="middle", fill=GRY, halo=True)
c.text(850, 968, "export of surplus is credited", 15, anchor="middle", fill=GRY, halo=True)

# busbar
c.wire([(BUSX, 350), (BUSX, 1180)], "#b87333", 16, name="bus")
c.dot(BUSX, YI, AC, 8)

# ------------------------------------------------------------------ solar branch (y = 350)
YS = 350
c.dot(BUSX, YS, AC, 8)
c.wire([(BUSX, YS), (1190, YS)], AC, 8, name="s1")
c.add(mcb(1190, YS - 50, 90, 100, "16 A", poles=3))
c.tag(1186, YS - 52, 5)
c.text(1235, YS + 76, "Inverter AC breaker", 15, bold=True, anchor="middle", halo=True)
c.text(1235, YS + 96, "3P 16 A MCB", 14, anchor="middle", fill=GRY, halo=True)
c.wire([(1280, YS), (1470, YS)], AC, 8, name="s2")
c.add(inverter(1470, YS - 115, 300, 230))
c.label(1620, YS - 148, "Grid-tied inverter", "5 kW, 3-phase, MPPT, no battery", 24)
c.tag(1480, YS - 108, 6)
c.wire([(1770, YS), (1870, YS)], DC, 8, name="s3")
c.text(1820, YS - 14, "4 mm²", 14, anchor="middle", fill=GRY, halo=True)
c.add(dc_isolator(1870, YS - 55, 100, 110))
c.label(1920, YS - 82, "DC isolator + SPD", None, 20)
c.text(1920, YS + 84, "type 2 DC SPD", 14, anchor="middle", fill=GRY, halo=True)
c.tag(1876, YS - 58, 7)
c.wire([(1970, YS), (2050, YS)], DC, 8, name="s4")
c.add(roof_array(2050, 222, 96, 140, 4, 2, 8))
c.label(2250, 168, "Roof array 4.92 kWp", "8 × LONGi 615 Wp, 15° tilt, true south", 24)
c.text(2250, 560, "one string: Voc 421 V (435 V cold), Vmp 355 V", 16, anchor="middle", fill=GRY)
c.tag(2040, 230, 8)
c.dot(BUSX, YS, AC, 8)

# ------------------------------------------------------------------ charger feeders
feeds = [("L1", 7, 590, 1), ("L2", 7, 830, 8), ("L3", 6, 1070, 15)]
for ph, n, zy, k0 in feeds:
    yc = zy + 120
    c.wire([(BUSX, yc), (1190, yc)], AC, 8, name=f"f{ph}")
    c.dot(BUSX, yc, AC, 8)
    c.add(feeder(1190, yc - 45, 140, 90))
    c.text(1260, yc + 70, f"Feeder {ph}", 16, bold=True, anchor="middle", halo=True)
    c.text(1260, yc + 90, "32 A MCB + RCD", 13, anchor="middle", fill=GRY, halo=True)
    c.wire([(1330, yc), (1448, yc)], AC, 8, name=f"g{ph}")
    c.zone(1430, zy, 1040, 220, PE, None, fill="#f3faf5")
    c.text(1472, zy + 28, f"{n} chargers on {ph}: 230 V single-phase in, 58.4 V / 20 A out each, 10 A MCB per charger", 17, bold=True, fill=PE)
    for i in range(n):
        cx = 1450 + i * 144
        c.add(charger(cx, zy + 48, 128, 150))
        c.text(cx + 64, zy + 213, f"C{k0+i}", 15, bold=True, anchor="middle")
    c.dot(1448, yc, AC, 6)
c.tag(1196, 636, 9)
c.tag(1440, 600, 10)
# spare slot on L3 row: pack note
c.text(2378, 1070 + 120, "Each charger fills", 15, bold=True, serif=True, anchor="middle", fill=PE)
c.text(2378, 1070 + 144, "one 51.2 V pack by", 14, anchor="middle", fill=GRY)
c.text(2378, 1070 + 164, "quick-lock connector", 14, anchor="middle", fill=GRY)
c.text(1440, 1318, "Shop rule: at most 11 chargers run at once (about 13.8 kW), so the 15 kW sanctioned load is not exceeded.", 16, italic=True, fill=PE, anchor="start")

# ------------------------------------------------------------------ earthing
c.add(earth_pit(120, 1130, 200, 160))
c.label(220, 1112, "Earthing and protection", None, 22)
c.tag(110, 1140, 11)
c.wire([(320, 1215), (1040, 1215)], PE, 5, dash="10 7", name="pe")
c.dot(1040, 1215, PE, 7)
c.text(680, 1200, "protective earth bonding: board, inverter, array frame, charger chassis", 16, bold=True, fill=PE, anchor="middle", halo=True)
c.text(680, 1244, "main earth bar, earth pit, AC and DC surge protection; lightning protection per site risk", 15, anchor="middle", fill=GRY, halo=True)

# ------------------------------------------------------------------ legend
lx, ly = 60, 1370
c.back.append(f'<rect x="{lx}" y="{ly}" width="2380" height="130" rx="14" fill="#fff" stroke="{LGRY}" stroke-width="2.5"/>')
rows = [(AC, "AC power (3-phase trunk, single-phase feeders)", 8, None), ("#b87333", "Copper busbar in the board", 14, None),
        (DC, "DC (PV string, 4 mm²)", 8, None), (PE, "Protective earth bonding", 5, "10 7")]
for k, (col, txt, wd, dash) in enumerate(rows):
    colx = lx + 30 + k * 590
    d = f' stroke-dasharray="{dash}"' if dash else ""
    c.back.append(f'<line x1="{colx}" y1="{ly+38}" x2="{colx+70}" y2="{ly+38}" stroke="{col}" stroke-width="{wd}" stroke-linecap="round"{d}/>')
    c.text(colx + 86, ly + 44, txt, 16)
c.text(lx + 30, ly + 82, "Solar serves the chargers first because the array and inverter connect to the shop board after the net meter; surplus is exported and credited, a shortfall is imported.", 15, fill=GRY)
c.text(lx + 30, ly + 106, "20 chargers are split 7 / 7 / 6 across the three phases to keep the board balanced. Array geometry, tilt and row spacing: CAD sheets SG-S1 to SG-S4 (0.84 m clear gap at 21 Dec 09:00).", 15, fill=GRY)

# ------------------------------------------------------------------ component schedule
ty = 1580
c.text(60, ty - 10, "Component schedule", 30, bold=True, serif=True, fill=NAVY)
cols = [(44, "No."), (96, "Component"), (400, "Design rating in this system"), (1450, "Reference part (example of the class)"), (1960, "Where the data comes from")]
c.back.append(f'<rect x="40" y="{ty}" width="{W-80}" height="40" rx="6" fill="{NAVY}"/>')
for x, t in cols:
    c.text(x, ty + 27, t, 17, bold=True, fill="#fff")
SCHED = [
    ("Utility grid", "LT-D3 connection, 3-phase 400/230 V; the connection and net metering need utility approval", "Utility service connection", "Utility (approval pending)"),
    ("Net meter", "Bi-directional kWh meter recording import and export for credit", "Utility-supplied net meter", "Utility"),
    ("Main breaker", "3P MCCB sized to the 15 kW sanctioned load, ahead of the board", "Generic 3P MCCB", "Supplier datasheet"),
    ("AC distribution board", "3 phase + N, 400/230 V; copper busbar, feeders, AC SPD, earthed enclosure", "Generic distribution board", "Supplier datasheet"),
    ("Inverter AC breaker", "3P 16 A MCB between the board and the inverter", "Generic 3P MCB", "Supplier datasheet"),
    ("Grid-tied inverter", "5 kW, 3-phase, on-grid, 2 MPPT, no battery; max input 1100 V, MPPT 160–1000 V, IP66", "Solis S5-GR3P5K", "solisinverters.com, S5-GR3P(3-20)K datasheet"),
    ("DC isolator + SPD", "Isolator and type 2 DC surge protector rated for the 435 V cold string voltage; 4 mm² PV cable", "Generic PV DC isolator and SPD", "Supplier datasheet"),
    ("Roof array", "8 × 615 Wp in one string, 2 rows × 4 portrait; Voc 421 V (435 V cold), Vmp 355 V; 15° tilt, true south", "LONGi LR7-72HTH-615M (2382 × 1134 mm)", "LONGi LR7-72HTH 605~615M datasheet; CAD SG-S1 to S4"),
    ("Charger feeders (3)", "32 A MCB plus 30 mA RCD per feeder, one per phase (L1, L2, L3)", "Generic MCB and RCD", "Supplier datasheet"),
    ("LFP chargers (20)", "230 V single-phase in, 58.4 V / 20 A out, 10 A MCB each; one pack per charger by quick-lock; 7/7/6 across phases; at most 11 run at once", "Generic 16S LiFePO4 charger", "Pack Flow sheet, Greenovation 2026 model"),
    ("Earthing and protection", "Earth pit, main earth bar, bonding of board, inverter, array frame and charger chassis; AC and DC SPDs", "Generic earthing kit", "Site survey (to do)"),
]
rh = 40
for k, (a, b, r, s) in enumerate(SCHED):
    y = ty + 40 + k * rh
    if k % 2 == 0:
        c.back.append(f'<rect x="40" y="{y}" width="{W-80}" height="{rh}" fill="#f3f6fb"/>')
    c.front.append(f'<circle cx="62" cy="{y+rh/2}" r="13" fill="{NAVY}"/><text x="62" y="{y+rh/2+5}" font-size="14" font-weight="700" fill="#fff" text-anchor="middle">{k+1}</text>')
    c.text(96, y + 26, a, 15, bold=True)
    c.text(400, y + 26, b, 14)
    c.text(1450, y + 26, r, 14)
    c.text(1960, y + 26, s, 14, fill=GRY)
yb = ty + 40 + len(SCHED) * rh + 34
c.text(60, yb, "About the pictures and the parts", 20, bold=True, serif=True, fill=NAVY)
notes = [
    "Component pictures are original drawings of each part's usual form factor, not vendor photographs. Real product photos can be dropped into circuit/components/ and the script will use them (see COMPONENTS.md).",
    "Reference parts are examples of the class so the ratings can be checked against a real datasheet; they are not recommendations. Where the table says generic, the part is to be tendered to the stated rating.",
    "Feeder, MCB and RCD ratings are design values; a licensed electrician must confirm them. Concept drawing for the National Greenovation Challenge 2026 entry, not for construction.",
]
for k, n in enumerate(notes):
    c.text(60, yb + 30 + k * 24, n, 15, fill=GRY)
c.text(W - 50, H - 30, "SG-E2 rev B  |  6 Dec 2026  |  Shurjo Ghat, National Greenovation Challenge 2026", 14, fill=GRY, anchor="end")

c.save("shop_single_line.svg")
print("ok")
