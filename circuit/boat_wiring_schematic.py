"""Sheet SG-E1b: plain schematic version of the boat wiring diagram (the pictorial SG-E1 is boat_wiring.py) (updated to the Greenovation 2026 design values).
Run:  python boat_wiring_schematic.py   ->  boat_wiring_schematic.svg
"""
from svgkit import *

W, H = 1800, 1180
s = Svg(W, H, "Shurjo Ghat | Boat retrofit wiring schematic (SG-E1b)",
        "Solar-hybrid country boat, 51.2 V LiFePO4 system. Design values from the Greenovation 2026 model; confirm all ratings with the supplier/installer before purchase.")

Y_P, Y_N = 520, 560            # + rail, - rail
X0, X1 = 380, 1230
s.wire([(X0, Y_P), (X1, Y_P)], RED, 5)
s.wire([(X0, Y_N), (X1, Y_N)], BLK, 5)
s.text(850, Y_P - 12, "+ DC bus 51.2 V", 13, bold=True, fill=RED)
s.text(620, Y_N + 22, "- DC bus", 13, bold=True)

# ------------------------------------------------------------ PV canopy
s.box(40, 150, 220, 200, ["Canopy PV", "4 x 100 Wp in series", "Voc ~ 88 V, Vmp ~ 72 V", "Isc ~ 6.5 A", "2 x 2 on canopy,", "1.8 m above floor"], fill="#fff7e0")
s.wire([(260, 215), (330, 215)], RED, 3); s.text(268, 207, "+", 14, bold=True, fill=RED)
s.wire([(260, 285), (330, 285)], BLK, 3); s.text(268, 305, "-", 16, bold=True)
s.text(262, 248, "4 mm² PV", 11, fill=GRY)
s.box(330, 170, 110, 150, ["PV isolator", "2-pole DC,", "150 V rated", "10 A fuse"], size=12, title_size=13)
s.wire([(440, 215), (480, 215)], RED, 3)
s.wire([(440, 285), (480, 285)], BLK, 3)

# ------------------------------------------------------------ MPPT
s.box(480, 150, 200, 200, ["MPPT charge ctrl", "150 V PV input max", "48 V LFP profile", ">= 20 A output", "(400 Wp / 51 V ~ 8 A)"], fill="#e9f1fb")
s.wire([(540, 350), (540, Y_P)], RED, 3); s.dot(540, Y_P, RED)
s.wire([(580, 350), (580, Y_N)], BLK, 3); s.dot(580, Y_N, BLK)
s.text(594, 372, "output 4 mm²", 11, fill=GRY)

# ------------------------------------------------------------ battery cradle
s.raw(f'<rect x="730" y="120" width="520" height="260" rx="8" fill="#f2fbf4" stroke="{GRN}" stroke-width="2.2" stroke-dasharray="8 5"/>')
s.text(990, 143, "Quick-lock cradle: 2 packs in parallel, swapped at the shop", 14, bold=True, fill=GRN, anchor="middle")
packs = [(760, 820, 900, "Pack A"), (990, 1150, 1050, "Pack B")]   # (x, plus_x, minus_x, name)
for px, xp, xn, nm in packs:
    s.box(px, 160, 200, 150, [nm, "51.2 V 50 Ah LiFePO4", "2.56 kWh (16S)", "BMS 50 A continuous", "100 A for 10 s"], fill="#ffffff", size=12, title_size=14)
# + terminals: A at x=820 (bottom of box), B at x=1150 (side of box, routed)
s.wire([(820, 310), (820, 340)], RED, 3)
s.fuse(820, 355, horizontal=False)
s.wire([(820, 369), (820, Y_P)], RED, 3); s.dot(820, Y_P, RED)
s.text(834, 360, "60 A fuse", 11)
s.wire([(1190, 235), (1210, 235), (1210, 340)], RED, 3)   # B plus leaves right side of box
s.fuse(1210, 355, horizontal=False)
s.wire([(1210, 369), (1210, Y_P)], RED, 3)
s.text(1222, 350, "60 A", 11); s.text(1222, 364, "fuse", 11)
# negatives: A- (900) and B- (1050) join, then shunt, then to - rail
s.wire([(900, 310), (900, 398), (1050, 398), (1050, 310)], BLK, 3)
s.wire([(975, 398), (975, 425)], BLK, 3); s.dot(975, 398, BLK)
s.box(940, 425, 70, 30, ["shunt"], size=11, title_size=12, fill="#ffffff")
s.wire([(975, 455), (975, Y_N)], BLK, 3); s.dot(975, Y_N, BLK)
s.text(1020, 445, "100 A / 75 mV", 11, fill=GRY)
s.tag(905, 440, "S", BLU)

# ------------------------------------------------------------ 12 V side
s.wire([(420, Y_P), (420, 600)], RED, 3); s.dot(420, Y_P, RED)
s.fuse(420, 585, horizontal=False)
s.text(432, 580, "5 A", 11)
s.wire([(460, Y_N), (460, 650)], BLK, 3); s.dot(460, Y_N, BLK)
s.wire([(420, 600), (420, 650)], RED, 3)
s.box(380, 650, 200, 100, ["DC-DC converter", "51.2 V -> 12 V", "10 A, isolated"], fill="#eaf7ee")
s.wire([(580, 680), (1000, 680)], GRN, 3)
s.wire([(580, 720), (1000, 720)], "#35523f", 3)
s.text(1010, 685, "+12 V", 12, bold=True, fill=GRN)
s.text(1010, 725, "0 V", 12, bold=True, fill="#35523f")
loads = [(600, 140, ["ESP32 logger", "V, I (shunt), GPS", "tag, 4G uplink"]),
         (780, 120, ["GPS + 4G", "modem"]),
         (920, 150, ["Nav lights,", "bilge pump,", "USB charging"])]
for lx, lw, rows in loads:
    # drops: + from y=680 to box top 790 (crosses 12 V common line at 720)
    xp, xn = lx + 20, lx + 45
    s.wire([(xp, 680), (xp, 790)], GRN, 3); s.dot(xp, 680, GRN)
    s.wire([(xn, 720), (xn, 790)], "#35523f", 3); s.dot(xn, 720, "#35523f")
    s.box(lx, 790, lw, 80, rows, size=12, title_size=13)
s.tag(660, 773, "S", BLU)
s.wire([(660, 786), (660, 790)], BLU, 2, dash="4 3")
s.text(690, 778, "shunt sense", 11, fill=BLU)

# ------------------------------------------------------------ propulsion chain
s.wire([(1035, Y_P), (1035, 612)], RED, 4); s.dot(1035, Y_P, RED)
s.box(1010, 590, 90, 44, ["Main DC", "breaker 50 A"], size=11, title_size=12, fill="#fff")
s.wire([(1100, 612), (1160, 612)], RED, 4)
s.wire([(1125, Y_N), (1125, 720)], BLK, 4); s.dot(1125, Y_N, BLK)
s.wire([(1125, 720), (1160, 720)], BLK, 4)
s.text(1044, 660, "16 mm²", 11, fill=GRY)
s.box(1160, 570, 150, 190, ["Key isolator", "+ pre-charge", "resistor", "(limits inrush", "to controller)"], fill="#fdf0e6", size=12, title_size=13)
s.wire([(1310, 612), (1350, 612)], RED, 4)
s.wire([(1310, 720), (1350, 720)], BLK, 4)
s.box(1350, 540, 170, 240, ["BLDC controller", "48-60 V class", "45 A limit", "44 V low-volt cut-off", "regen off"], fill="#e9f1fb", size=12, title_size=13)
s.box(1580, 570, 170, 190, ["BLDC motor", "2 kW, belt", "reduction", "to long-tail", "SS316 leg"], fill="#f4f6f8", size=12, title_size=13)
for yy, nm in ((620, "U"), (660, "V"), (700, "W")):
    s.wire([(1520, yy), (1580, yy)], "#7a4b00", 4)
    s.text(1534, yy - 5, nm, 11, bold=True)
s.text(1523, 782, "phase 10 mm²", 11, fill=GRY)
s.wire([(1520, 745), (1580, 745)], BLU, 2, dash="5 3")
s.text(1522, 737, "Hall", 11, fill=BLU)

# helm console
s.box(1350, 850, 170, 100, ["Helm console", "throttle, F/R switch,", "key, E-stop"], size=12, title_size=13, fill="#fff")
s.wire([(1435, 850), (1435, 780)], BLU, 2, dash="5 3")
s.text(1445, 820, "signal", 11, fill=BLU)
# prop
s.box(1580, 850, 170, 100, ["3-blade prop", "SS316 leg, port side", "of stern beam"], size=12, title_size=13, fill="#fff")
s.wire([(1665, 760), (1665, 850)], GRY, 4, dash="2 6")
s.text(1675, 810, "shaft", 11, fill=GRY)

# ------------------------------------------------------------ diesel (separate)
s.box(40, 940, 330, 110, ["Diesel 10-12 HP long-tail", "retained as backup", "Mechanical only: own stern leg,", "own start and fuel system.", "No link to the 51.2 V system."],
      fill="#f3f3f3", dash="8 5", size=12, title_size=13)

# ------------------------------------------------------------ legend + notes
lx, ly = 440, 930
s.raw(f'<rect x="{lx}" y="{ly}" width="880" height="150" rx="6" fill="#fff" stroke="{INK}" stroke-width="1.2"/>')
s.text(lx + 14, ly + 24, "Legend and notes", 14, bold=True)
s.wire([(lx + 14, ly + 44), (lx + 54, ly + 44)], RED, 4); s.text(lx + 62, ly + 49, "+ 51.2 V", 12)
s.wire([(lx + 150, ly + 44), (lx + 190, ly + 44)], BLK, 4); s.text(lx + 198, ly + 49, "- / 0 V", 12)
s.wire([(lx + 270, ly + 44), (lx + 310, ly + 44)], GRN, 4); s.text(lx + 318, ly + 49, "12 V", 12)
s.wire([(lx + 380, ly + 44), (lx + 420, ly + 44)], BLU, 2, dash="5 3"); s.text(lx + 428, ly + 49, "signal / sense", 12)
s.wire([(lx + 540, ly + 44), (lx + 580, ly + 44)], "#7a4b00", 4); s.text(lx + 588, ly + 49, "3-phase motor", 12)
s.dot(lx + 760, ly + 44); s.text(lx + 772, ly + 49, "junction", 12)
notes = ["Crossing wires with no dot are not connected. Tags S / S join the shunt to the logger.",
         "Cable sizes (design): 16 mm² main DC, 4 mm² solar and MPPT output, 10 mm² motor phase leads.",
         "Fuse and breaker values are design values: 60 A per pack, 50 A main (just above the 45 A controller limit).",
         "No third pack. Each pack's own BMS protects cells; the controller cut-off at 44 V stops deep discharge before the BMS acts.",
         "Concept drawing for the competition entry. Not an installation drawing; a marine electrician must size and certify the final build."]
for k, n in enumerate(notes):
    s.text(lx + 14, ly + 74 + k * 17, n, 12)

# title block
s.text(W - 36, H - 30, "SG-E1b | Rev 6 Dec 2026 | Shurjo Ghat, National Greenovation Challenge 2026", 12, fill=GRY, anchor="end")
s.save("boat_wiring_schematic.svg")
print("ok")
