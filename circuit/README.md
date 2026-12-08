# Circuit diagrams

| Sheet | File | Shows |
|---|---|---|
| SG-E1 (rev B) | `boat_wiring.svg / .png / .pdf` | Illustrated boat wiring with a numbered 17-line component schedule:  canopy solar to MPPT, two 51.2 V 50 Ah LiFePO4 packs with fuses and BMS, shunt to the ESP32 logger, 50 A main breaker, key isolator and pre-charge, BLDC controller and 2 kW motor, 12 V DC-DC, and the diesel engine on its own mechanical leg |
| SG-E1b | `boat_wiring_schematic.svg / .png / .pdf` | The earlier plain schematic of the same boat wiring, kept for printing in black and white |
| SG-E2 (rev B) | `shop_single_line.svg / .png / .pdf` | Illustrated charging shop single-line with a numbered 11-line component schedule: utility pole, net meter, MCCB, board, Solis inverter, roof array, feeders and 20 chargers;  8 x 615 Wp roof array, 5 kW three-phase grid-tie inverter, net metering, 20 chargers split 7/7/6 across phases with a shop rule limiting 11 chargers running at once (checked in `simulations/pack_flow.py`; the workbook calls for a load controller) |
| SG-E2b | `shop_single_line_schematic.svg / .png / .pdf` | The earlier plain schematic of the shop, kept for black-and-white printing |

Design values only. A licensed electrical engineer must review sizing, protection and earthing before anything is built.

Component pictures are original vector drawings (`pictokit.py`), not vendor photos. See [`COMPONENTS.md`](COMPONENTS.md) for reference parts, source links and how to drop in real photos.

Regenerate: `cd circuit && python boat_wiring.py && python boat_wiring_schematic.py && python shop_single_line.py && python shop_single_line_schematic.py && python render.py boat_wiring && python render.py boat_wiring_schematic && python render.py shop_single_line && python render.py shop_single_line_schematic` (the last two need `pip install playwright` and `playwright install chromium`).
