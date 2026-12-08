# Component pictures and sources (SG-E1 rev B and SG-E2 rev B)

## About the pictures
The component pictures in `boat_wiring.png` are **original vector drawings** made in `pictokit.py`. They show each part's usual form factor and are not vendor photographs. The build environment could not download vendor images, and most product photos are copyrighted, so none are copied.

To use a real photo you have the right to use (your own, or one with a licence that allows it), save it in `circuit/components/` under the slot name below (`.svg`, `.png` or `.jpg`) and re-run `python boat_wiring.py`. Credit it in this file.

## Slot names
grid_pole, kwh_meter, mccb, mcb, feeder, inverter, dc_isolator, roof_array, earth_pit (shop sheet), pv_module, mppt, battery_pack, fuse, shunt, breaker, key_isolator, resistor, controller, motor, dcdc, esp32, gps, modem, throttle, fr_switch, charger, shop_source, diesel

## Reference parts and where the figures were checked
| No. | Part | Reference part (example of the class) | Source |
|---|---|---|---|
| 3 | MPPT solar charger | Victron SmartSolar MPPT 150/35: 150 V max PV Voc, 35 A, 12/24/48 V, adjustable absorption voltage | https://www.victronenergy.com/media/pg/Manual_SmartSolar_MPPT_150-35__150-45/en/technical-specifications.html |
| 12 | Data logger | Espressif ESP32-DevKitC (ESP32-WROOM-32) | https://docs.espressif.com/projects/arduino-esp32/en/latest/boards/ESP32-DevKitC-1.html |
| 13 | GPS module | u-blox NEO-6M (NEO-6 series, an older generation) | https://www.u-blox.com/en/product/neo-6-series |
| 14 | 4G modem | SIMCom SIM7600E-H, LTE Cat 4, bands B1/B3/B5/B7/B8/B20/B38/B40/B41 | https://wmsc.lcsc.com/wmsc/upload/file/pdf/v2/lcsc/2310091155_SIMCom-Wireless-Solutions-SIM7600E-H_C5338795.pdf |

## Charging shop (SG-E2) reference parts
| No. | Part | Reference part | Source |
|---|---|---|---|
| 6 | Grid-tied inverter | Solis S5-GR3P5K: 5 kW, 3-phase, 2 MPPT, max input 1100 V, MPPT range 160-1000 V, IP66 | https://solisinverters.com/uploads/file/Solis_datasheet_S5-GR3P(5-20)K_IND_V2,4_202411.pdf and the S5-GR3P(3-20)K datasheet |
| 8 | Roof array module | LONGi LR7-72HTH-615M: 615 Wp, Voc 52.57 V, Vmp 44.33 V, 2382 x 1134 x 30 mm, 28.5 kg (8 in series: Voc 421 V, Vmp 355 V) | LONGi LR7-72HTH 605~615M datasheet |

The other shop parts (utility pole and meter, MCCB, board, MCBs, RCDs, isolator and SPD, chargers, earthing) are listed as generic or utility-supplied.

The other parts (PV panels, isolators, fuses, shunt, breaker, key isolator, controller, motor, DC-DC, throttle, chargers) are listed as generic: they are to be tendered to the ratings in the diagram's schedule. Pack, charger and station figures come from the Greenovation 2026 model sheets.

## Design values used (from the model)
Canopy 4 x 100 Wp in series (Voc about 88 V, Vmp about 72 V, Isc about 6.5 A); 150 V MPPT, at least 20 A, for a 48 V LFP system; two 51.2 V 50 Ah LiFePO4 packs, BMS 50 A continuous and 100 A for 10 s, 60 A fuse each; shunt 100 A / 75 mV; 50 A main DC breaker; key isolator with pre-charge; controller 45 A limit and 44 V cut-off; 2 kW BLDC motor with belt reduction; DC-DC 51.2 to 12 V, 10 A; cables 16 mm2 main, 4 mm2 solar, 10 mm2 phase.

The earlier example diagram the team supplied showed older ratings; the values above supersede them.
