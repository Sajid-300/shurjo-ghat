# Simulations

| Script | Question it answers | Checked against |
|---|---|---|
| `boat_sim.py` | How much battery power, range and diesel does the retrofitted 9.1 m boat need at each speed, and how does a 36 km tidal day go? | `Boat Simulation` sheet: within 1.5% (speed table), 1.8% (tidal day) |
| `station_shadow.py` | How far apart must the two module rows be so the front row does not shade the back row on 21 December between 09:00 and 15:00? | `cad/params.py` and drawings SG-S2 to SG-S4: gap 845 mm, pitch 3,145 mm at 15 degrees tilt |
| `pack_flow.py` | Does every boat leave with a charged pack, with at most 11 chargers running and no charging from 17:00 to 23:00? | `Pack Flow` sheet schedule |
| `battery_pack.py` | Do two 51.2 V 50 Ah LiFePO4 packs run the 36 km day inside the BMS (50 A) and controller (45 A) limits and the 44 V cut-off? How long to charge, how fast do they age, and what does a kWh cost against diesel? | `Assumptions`, `Pack Flow` and `Safety & Compliance` sheets; boat power from `boat_sim.py` |
| `impact_sim.py` | How much CO2 does one ghat avoid in a year and over 8 years, net of grid charging and the CO2 of making the packs and panels? How much engine oil reaches the water with and without the hybrid, and how does a cluster of boats compare with a lethal level for fish? | Carbon: model diesel and grid figures, official 0.62 kg/kWh grid factor, Five-Year Plan sheet. Oil: **assumed** loss shares (no measured data); lethal level from a published lab test on fathead minnow, not hilsa |

Outputs (CSV and PNG) go to `simulations/out/`. Each script prints a summary and stops with an error if its own check fails.

## What these are and are not

- `boat_sim.py` is a **re-derivation**. The original calculation was not saved, so the five hull constants (form factor, wave coefficient and exponent, wetted area, wire-to-water efficiency) were fitted to the workbook's own numbers. Matching the sheet shows the sheet is internally consistent, not that it is right. Measure the pilot boat to test it.
- `station_shadow.py` is plain geometry (solar position, tilted rows) and does not model diffuse light or partial shading losses.
- `pack_flow.py` is a schedule model with assumed event times (night boats return 05:00, departures 06:30, ferry swap 12:00, night-boat collection 16:00, evening returns 18:00). It counts packs and chargers; it does not model battery chemistry. It counts the 93% charger efficiency twice (in the 2.357 h charge time taken from the sheet and again in grid power), which makes it slightly conservative.

All three scripts take their inputs as function arguments (speed, current, latitude, tilt, fleet size, spare packs, charger limit and so on), so you can change a case from your own code. The portfolio page runs the same equations with sliders; `tests/js_vs_python/` shows that the browser version gives the same numbers.

- `battery_pack.py` uses three generic assumptions until a supplier datasheet replaces them: the LiFePO4 voltage curve, an 18 milliohm pack resistance and a straight-line capacity fade to 80% at 4,000 cycles. Charging is constant power, so the slow end of a real charge is not modelled.
