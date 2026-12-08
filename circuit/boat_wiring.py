"""Sheet SG-E1 (rev B): illustrated boat wiring diagram with numbered components and a component schedule.

Design values come from the Greenovation 2026 model (Boat Simulation and Solar Design sheets): 4 x 100 Wp canopy string,
150 V MPPT for a 48 V LiFePO4 system, two 51.2 V 50 Ah packs (60 A fuse each), 50 A main DC breaker, key isolator with
pre-charge, BLDC controller (45 A limit, 44 V cut-off) and 2 kW motor, 100 A / 75 mV shunt to an ESP32 logger.

Component pictures are original vector illustrations. To use real product photos you have the right to use, put them in
circuit/components/ (see COMPONENTS.md for the file names). Run:  python boat_wiring.py  ->  boat_wiring.svg
"""
from pictokit import *

W, H = 2500, 2440
c = Canvas(W, H)
POS, NEG = C["pos"], C["neg"]
PR, NR = 460, 540            # + rail y, - rail y

# ------------------------------------------------------------------ header
c.text(W / 2, 68, "Shurjo Ghat retrofit: electrical wiring diagram (one boat)", 50, bold=True, serif=True, anchor="middle", fill=NAVY)
c.text(W / 2, 110, "Diesel engine stays on its own long-tail leg as backup and is not wired into this system.", 23, anchor="middle", fill=GRY, serif=True)
c.text(W / 2, 140, "51.2 V LiFePO4 system. Numbers in circles refer to the component schedule below. Design values from the Greenovation 2026 model; not an installation drawing.", 17, anchor="middle", fill=GRY)

# ------------------------------------------------------------------ zones
c.zone(60, 690, 1040, 420, "#2f9e5b", None, fill="#f4fbf6")
c.text(80, 1096, "Quick-lock battery cradle (low, on the centreline): 2 packs in parallel", 20, bold=True, serif=True, fill="#2f9e5b")
c.zone(60, 1190, 560, 320, "#2a7bd4", "At the charging shop (not on the boat)", fill="#f3f8fe")
c.zone(660, 1250, 400, 260, "#8a8f98", "Diesel backup (not wired in)", fill="#f7f7f8")

# ------------------------------------------------------------------ 1 PV canopy
for (mx, my) in ((60, 205), (270, 205), (60, 325), (270, 325)):
    c.add(pv_module(mx, my, 200, 100))
c.label(265, 150, "Canopy solar array", "4 × 100 Wp mono, 2 × 2 on the canopy, in series")
c.tag(46, 212, 1)
c.text(265, 446, "Voc ≈ 88 V · Vmp ≈ 72 V · Isc ≈ 6.5 A", 16, anchor="middle", fill=GRY)
c.wire([(470, 255), (590, 255)], POS, 7, name="pv+")
c.wire([(470, 375), (545, 375), (545, 330), (590, 330)], NEG, 7, name="pv-")

# ------------------------------------------------------------------ 2 PV isolator + fuse
c.add(breaker(590, 210, 110, 150, "PV 10 A"))
c.label(645, 190, "PV isolator", None, 21)
c.tag(600, 214, 2)
c.wire([(700, 255), (780, 255)], POS, 7, name="pv+c")
c.wire([(700, 330), (780, 330)], NEG, 7, name="pv-c")
c.text(740, 244, "4 mm²", 14, anchor="middle", fill=GRY, halo=True)

# ------------------------------------------------------------------ 3 MPPT
c.add(mppt(780, 200, 300, 190))
c.label(930, 170, "MPPT solar charger", "150 V PV in, ≥ 20 A out, 48 V LFP profile", 24)
c.tag(1100, 214, 3)
c.wire([(850, 390), (850, PR)], POS, 7, name="mppt+")
c.wire([(950, 390), (950, NR)], NEG, 7, name="mppt-")
c.text(862, 436, "4 mm²", 14, fill=GRY, halo=True)
c.text(838, 412, "BAT+", 13, bold=True, fill=POS, anchor="end")
c.text(968, 412, "BAT−", 13, bold=True)

# ------------------------------------------------------------------ 4 battery packs, 5 fuses, 6 shunt
c.add(pack(100, 760, 380, 220, "Swap pack A"))
c.add(pack(680, 760, 380, 220, "Swap pack B", flip=True))
c.tag(500, 790, 4)
AP, AN, BN, BP = 141, 439, 721, 1019           # terminal x positions (packs are 380 wide; B is mirrored)
c.wire([(AP, 746), (AP, PR)], POS, 8, name="A+")
c.wire([(BP, 746), (BP, PR)], POS, 8, name="B+")
c.wire([(AN, 746), (AN, 656), (580, 656)], NEG, 8, name="A-")
c.wire([(BN, 746), (BN, 656), (580, 656)], NEG, 8, name="B-")
c.wire([(580, 656), (580, NR)], NEG, 8, name="shunt-run")
c.add(mega_fuse(AP, 640, "60 A")); c.add(mega_fuse(BP, 640, "60 A"))
c.text(AP + 36, 650, "60 A fuse per pack", 15, bold=True, halo=True)
c.tag(AP + 36, 606, 5)
c.add(shunt(580, 600))
c.text(500, 566, "Shunt (energy meter)", 19, bold=True, serif=True, anchor="end", halo=True)
c.text(500, 588, "100 A / 75 mV, 0.5 %", 16, anchor="end", fill=GRY, halo=True)
c.tag(634, 566, 6)
c.dot(580, 656, NEG); c.dot(580, NR, NEG)
c.text(520, 448, "+51.2 V bus, 16 mm² main", 17, bold=True, fill=POS, halo=True)
c.text(760, 568, "− bus", 17, bold=True, halo=True)
c.text(305, 1034, "RS485 from both BMS", 15, anchor="start", fill=C["data"], halo=True)

# ------------------------------------------------------------------ rails and propulsion chain
c.wire([(AP, PR), (1240, PR)], POS, 8, name="rail+")
c.wire([(580, NR), (1700, NR)], NEG, 8, name="rail-")
for xx in (850, BP, 1150):
    c.dot(xx, PR, POS)
for xx in (950, 1210):
    c.dot(xx, NR, NEG)

# 7 main breaker
c.add(breaker(1240, 415, 100, 90, "50 A"))
c.tag(1240, 412, 7)
c.text(1325, 582, "Main DC breaker", 20, bold=True, serif=True, anchor="middle")
c.text(1325, 604, "50 A (limit 45 A)", 14, anchor="middle", fill=GRY)
c.wire([(1340, PR), (1440, PR)], POS, 8, name="main1")
# 8 key isolator and pre-charge
c.add(key_isolator(1440, 415, 120, 90))
c.tag(1440, 412, 8)
c.wire([(1560, PR), (1700, PR)], POS, 8, name="main2")
c.wire([(1390, PR), (1390, 372), (1600, 372), (1600, PR)], POS, 5, name="precharge")
c.add(resistor(1448, 355, 104, 34))
c.dot(1390, PR, POS); c.dot(1600, PR, POS)
c.text(1500, 336, "pre-charge resistor", 15, anchor="middle", fill=GRY, halo=True)
c.text(1545, 582, "Key isolator", 20, bold=True, serif=True, anchor="middle")
c.text(1545, 604, "+ pre-charge resistor", 14, anchor="middle", fill=GRY)
c.text(1648, 450, "16 mm²", 15, fill=GRY, anchor="end", halo=True)

# 9 controller
c.add(controller(1700, 390, 280, 250))
c.label(1840, 322, "Motor controller", "48–60 V, 45 A limit, 44 V low-voltage cut-off", 24)
c.tag(1700, 388, 9)
c.text(1712, 470, "+", 18, bold=True, fill="#fff", halo=False)
UVW = (("u", 450, "U"), ("v", 500, "V"), ("w", 550, "W"))
for k, y, nm in UVW:
    c.wire([(1980, y), (2120, y)], C[k], 8, name="ph" + nm)
    c.text(2000, y - 9, nm, 15, bold=True, halo=True)
c.text(2050, 578, "10 mm²", 14, anchor="middle", fill=GRY, halo=True)
c.terminal(1700, PR, POS); c.terminal(1700, NR, NEG)

# 10 motor + drive
c.add(motor(2120, 400, 180, 200))
c.label(2230, 322, "BLDC / PMSM motor", "2 kW cont. / 3 kW peak", 24)
c.tag(2120, 398, 10)
for yy in (450, 500, 550):
    c.terminal(2120, yy, C["u"] if yy == 450 else C["v"] if yy == 500 else C["w"])
drive_svg, (bx, by, ex, ey) = drive(2392, 500)
c.add(drive_svg)
c.text(2290, 684, "belt reduction", 17, anchor="end", fill=GRY, italic=True, halo=True)
c.text(2470, 1062, "stainless long-tail shaft + propeller", 17, anchor="end", fill=GRY, italic=True, halo=True)
c.wire([(2150, 600), (2150, 706), (1950, 706), (1950, 640)], C["hall"], 4, name="hall")
c.text(2040, 728, "Hall sensor cable (5 core)", 15, anchor="middle", fill=GRY, halo=True)

# ------------------------------------------------------------------ 11 DC-DC and 12 V
c.wire([(1150, PR), (1150, 650)], POS, 5, name="dc+")
c.wire([(1210, NR), (1210, 650)], NEG, 5, name="dc-")
c.add(mega_fuse(1150, 592, "5 A"))
c.add(dcdc(1120, 650, 260, 110))
c.tag(1120, 648, 11)
c.text(1400, 690, "DC-DC converter", 20, bold=True, serif=True)
c.text(1400, 712, "51.2 V → 12 V, 10 A", 15, fill=GRY)
c.text(1400, 732, "5 A fuse on the input", 15, fill=GRY)
c.wire([(1290, 760), (1290, 880)], C["aux"], 5, name="12+")
c.wire([(1350, 760), (1350, 880)], "#555b63", 5, name="12-")
c.text(1280, 830, "+12 V", 14, bold=True, fill=C["aux"], anchor="end", halo=True)
c.text(1362, 830, "0 V", 14, bold=True, fill="#555b63", halo=True)

# ------------------------------------------------------------------ 12 logger, 13 GPS, 14 modem
c.add(esp32(1130, 880, 260, 320))
c.tag(1118, 876, 12)
c.text(1260, 1230, "Data logger", 22, bold=True, serif=True, anchor="middle", halo=True)
c.text(1260, 1252, "kWh, speed, health", 14, anchor="middle", fill=GRY, halo=True)
c.wire([(552, 600), (520, 600), (520, 1025), (1130, 1025)], C["sig"], 3.5, name="sense1")
c.wire([(608, 600), (640, 600), (640, 1045), (1130, 1045)], C["sig"], 3.5, name="sense2")
c.text(1000, 1018, "shunt sense", 15, bold=True, fill=C["sig"], anchor="middle", halo=True)
c.wire([(290, 990), (290, 1062), (870, 1062), (870, 1110), (1130, 1110)], C["data"], 4, name="rs485")
c.wire([(870, 990), (870, 1062)], C["data"], 4, name="rs485b")
c.dot(870, 1062, C["data"], 6)
c.add(gps(1090, 1300, 230, 150)); c.tag(1078, 1296, 13)
c.add(modem(1350, 1300, 320, 150)); c.tag(1338, 1296, 14)
c.wire([(1190, 1200), (1190, 1300)], C["cyan"], 4, name="gps")
c.wire([(1360, 1200), (1360, 1300)], C["cyan"], 4, name="modem")
c.text(1205, 1280, "UART", 13, bold=True, fill=C["cyan"], halo=True)
c.text(1375, 1280, "UART", 13, bold=True, fill=C["cyan"], halo=True)
c.text(1205, 1478, "NEO-6M GPS", 19, bold=True, serif=True, anchor="middle")
c.text(1510, 1478, "4G modem (SIM)", 19, bold=True, serif=True, anchor="middle")

# ------------------------------------------------------------------ 15 helm: throttle + F/R
c.add(throttle(1640, 820))
c.add(fr_switch(1860, 870))
c.tag(1630, 822, 15)
c.text(1700, 1016, "Throttle lever", 19, bold=True, serif=True, anchor="middle")
c.text(1885, 1016, "Forward / reverse", 19, bold=True, serif=True, anchor="middle")
c.wire([(1660, 930), (1660, 700), (1740, 700), (1740, 640)], C["sig"], 3.5, name="throttle")
c.wire([(1860, 826), (1860, 640)], C["sig"], 3.5, name="fr")
c.wire([(1800, 640), (1800, 760), (1480, 760), (1480, 990), (1390, 990)], C["data"], 4, name="uart")
c.text(1640, 752, "controller UART", 15, bold=True, fill=C["data"], anchor="end", halo=True)

# ------------------------------------------------------------------ 16 shop, 17 diesel
c.add(charger(110, 1260, 190, 160))
c.add(source_box(350, 1260, 220, 160))
c.wire([(300, 1340), (350, 1340)], POS, 6, name="shop")
c.text(340, 1450, "Packs swapped and charged here", 16, anchor="middle", fill=GRY, italic=True)
c.text(340, 1476, "(20 chargers at the shop, at most 11 run at once)", 14, anchor="middle", fill=GRY)
c.tag(596, 1215, 16)
c.add(diesel(700, 1300, 300, 130))
c.tag(1040, 1265, 17)
c.text(860, 1456, "10–12 HP long-tail, own stern leg and fuel.", 14, anchor="middle", fill=GRY)
c.text(860, 1475, "No electrical link to the 51.2 V system.", 14, anchor="middle", fill=GRY)

# ------------------------------------------------------------------ legend
lx, ly = 1700, 1110
c.back.append(f'<rect x="{lx}" y="{ly}" width="760" height="340" rx="14" fill="#fff" stroke="{LGRY}" stroke-width="2.5"/>')
rows = [(POS, "+51.2 V DC power"), (NEG, "Battery negative / 0 V"), (C["u"], "Motor phase U"),
        (C["v"], "Motor phase V"), (C["w"], "Motor phase W"), (C["aux"], "+12 V auxiliary (1.5 mm²)"),
        (C["sig"], "Control and sense signals"), (C["data"], "Data links (UART, RS485)"), (C["cyan"], "GPS / 4G UART"),
        (C["hall"], "Motor Hall sensors")]
for k, (col, txt) in enumerate(rows):
    colx, rowy = lx + 30 + (k // 5) * 380, ly + 40 + (k % 5) * 38
    c.back.append(f'<line x1="{colx}" y1="{rowy}" x2="{colx+70}" y2="{rowy}" stroke="{col}" stroke-width="8" stroke-linecap="round"/>')
    c.text(colx + 86, rowy + 6, txt, 16)
c.text(lx + 30, ly + 262, "Arcs are wire hops: crossing wires with an arc are not connected.", 15, fill=GRY)
c.text(lx + 30, ly + 286, "Dots are junctions. Fuse and breaker values are design values for this system.", 15, fill=GRY)
c.text(lx + 30, ly + 310, "Controller cut-off at 44 V stops deep discharge before the BMS acts.", 15, fill=GRY)

# ------------------------------------------------------------------ component schedule
ty = 1570
c.text(60, ty - 10, "Component schedule", 30, bold=True, serif=True, fill=NAVY)
cols = [(44, "No."), (96, "Component"), (410, "Design rating in this system"), (1290, "Reference part (example of the class, not a purchase advice)"), (1930, "Where the data comes from")]
c.back.append(f'<rect x="40" y="{ty}" width="{W-80}" height="40" rx="6" fill="{NAVY}"/>')
for x, t in cols:
    c.text(x, ty + 27, t, 17, bold=True, fill="#fff")
SCHED = [
    ("Canopy PV array", "4 × 100 Wp mono 36-cell panels in series; Voc ≈ 88 V (below 100 V when cold), Vmp ≈ 72 V, Isc ≈ 6.5 A", "Generic 100 W mono panel, about 1020 × 670 mm", "Supplier datasheet (to be tendered)"),
    ("PV isolator + fuse", "2-pole DC isolator rated ≥ 150 V DC with a 10 A string fuse", "Generic DC-rated isolator and fuse holder", "Supplier datasheet"),
    ("MPPT solar charger", "150 V PV input maximum, ≥ 20 A to a 48 V LiFePO4 battery, charge voltage adjustable for LFP", "Victron SmartSolar MPPT 150/35 (150 V, 35 A, 12/24/48 V)", "victronenergy.com, MPPT 150/35 manual, specifications"),
    ("Battery packs A, B", "51.2 V 50 Ah LiFePO4 (16S), 2.56 kWh each; BMS 50 A continuous, 100 A for 10 s; IP65; quick-lock", "Generic 16S 48 V 50 Ah LFP pack with RS485 smart BMS", "Boat Simulation sheet, Greenovation 2026 model"),
    ("Pack fuses (2)", "60 A DC fuse per pack, rated ≥ 80 V DC (32 V automotive fuses are not suitable)", "Generic bolt-down DC fuse", "Supplier datasheet"),
    ("Shunt", "100 A / 75 mV, 0.5 % class, in the battery negative; sense leads to the logger through an amplifier", "Generic 75 mV panel shunt", "Supplier datasheet"),
    ("Main DC breaker", "50 A, DC-rated for ≥ 60 V, just above the 45 A controller limit", "Generic marine DC breaker", "Supplier datasheet"),
    ("Key isolator + pre-charge", "Rotary key isolator, DC-rated; pre-charge resistor in parallel to limit inrush to the controller", "Generic key switch and wire-wound resistor", "Supplier datasheet"),
    ("BLDC motor controller", "48–60 V class, 45 A limit, 44 V low-voltage cut-off, regeneration off, Hall and throttle inputs", "Generic BLDC controller for 48–60 V", "Supplier datasheet"),
    ("BLDC/PMSM motor + drive", "2 kW continuous, 3 kW peak, 5-core Hall cable, belt reduction to a stainless long-tail leg and propeller", "Generic 48 V 2 kW BLDC motor", "Supplier datasheet"),
    ("DC-DC converter", "51.2 V to 12 V, 10 A, isolated, input rated ≥ 60 V, 5 A fuse on the input", "Generic 48 V to 12 V isolated converter", "Supplier datasheet"),
    ("Data logger", "ESP32 reads the shunt (kWh), GPS (speed) and BMS data (RS485 via transceiver); 12 V in through a 5 V buck", "Espressif ESP32-DevKitC (ESP32-WROOM-32 module)", "docs.espressif.com, ESP32-DevKitC user guide"),
    ("GPS module", "NMEA over UART for trip speed and position", "u-blox NEO-6M (NEO-6 series; NEO-M9N for new designs)", "u-blox.com, NEO-6 series product page"),
    ("4G modem", "LTE uplink for the logs, SIM card; check supported bands against the chosen operator", "SIMCom SIM7600E-H (LTE Cat 4) module", "SIMCom SIM7600-H datasheet (LCSC C5338795)"),
    ("Throttle + forward/reverse", "Hall-effect lever throttle (0–5 V) and a forward/reverse switch", "Generic helm unit for BLDC controllers", "Supplier datasheet"),
    ("Shop charger", "58.4 V, 20 A LiFePO4 charger; 20 at the shop, at most 11 running at once", "Generic 16S LFP charger", "Pack Flow sheet, Greenovation 2026 model"),
    ("Diesel engine (backup)", "10–12 HP long-tail on its own stern leg with its own fuel and start; no electrical connection", "Existing engine", "Not part of the retrofit wiring"),
]
rh = 36
for k, (a, b, r, s) in enumerate(SCHED):
    y = ty + 40 + k * rh
    if k % 2 == 0:
        c.back.append(f'<rect x="40" y="{y}" width="{W-80}" height="{rh}" fill="#f3f6fb"/>')
    c.front.append(f'<circle cx="62" cy="{y+rh/2}" r="13" fill="{NAVY}"/><text x="62" y="{y+rh/2+5}" font-size="14" font-weight="700" fill="#fff" text-anchor="middle">{k+1}</text>')
    c.text(96, y + 24, a, 15, bold=True)
    c.text(410, y + 24, b, 14)
    c.text(1290, y + 24, r, 14)
    c.text(1930, y + 24, s, 14, fill=GRY)
yb = ty + 40 + len(SCHED) * rh + 34
c.text(60, yb, "About the pictures and the parts", 20, bold=True, serif=True, fill=NAVY)
notes = [
    "Component pictures are original drawings of each part's usual form factor, not vendor photographs. Real product photos can be dropped into circuit/components/ and the script will use them (see COMPONENTS.md).",
    "Reference parts are examples of the class so the ratings can be checked against a real datasheet; they are not recommendations or purchase advice. Where the table says generic, the part is to be tendered to the stated rating.",
    "Concept drawing for the National Greenovation Challenge 2026 entry. A marine electrician must size, protect and certify the final build before installation.",
]
for k, n in enumerate(notes):
    c.text(60, yb + 30 + k * 24, n, 15, fill=GRY)
c.text(W - 50, H - 30, "SG-E1 rev B  |  6 Dec 2026  |  Shurjo Ghat, National Greenovation Challenge 2026", 14, fill=GRY, anchor="end")

c.save("boat_wiring.svg")
print("ok")
