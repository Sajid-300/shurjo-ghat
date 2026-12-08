# Shurjo Ghat

A solar-electric retrofit and battery-swap shop for small river boats in Bangladesh. Boats keep their diesel engine as a backup and gain an electric motor, two lithium iron phosphate (LiFePO4) packs and a canopy solar array. Fishermen and ferry operators pay a daily pass (Tk 300 for a fishing boat, Tk 240 for a passenger boat) and swap packs at a community charging shop that runs on its own rooftop solar plus the grid. Pilot site: Hajirhat Bazar Ghat, Dumki, Patuakhali.

This repository holds the business model, the Python simulations behind it, the circuit diagrams, CAD drawings and models, and the GIS scale-up map. It accompanies the entry to the National Greenovation Challenge 2026.

> **Status: desk study, not a built system.** Nothing here has been tested on a boat or at a ghat. Costs, savings and ranges are estimates from public data and design calculations. The CAD is concept level and needs naval and structural review before anything is built. The pilot is what will test it.

## What is in here

| Folder | What it holds | Start with |
|---|---|---|
| [`docs/`](docs) | Financial model (Excel), report, concept note, portfolio page | `Shurjo_Ghat_Greenovation_Model.xlsx` |
| [`model/`](model) | Python replica of the economics, Monte Carlo risk run, break-even limits, 12-year IRR | `python model/check_against_workbook.py` |
| [`videos/`](videos) | Four captioned videos: tidal day, charging-shop day, roof shadow, scale-up map | `videos/README.md` |
| [`tests/js_vs_python/`](tests/js_vs_python), [`web_lab/`](web_lab) | The portfolio's in-browser simulations (JavaScript port, checked against the Python to 1e-13) and the live map code | `node tests/js_vs_python/test.js` |
| [`simulations/`](simulations) | Boat energy and range, roof shadow study, 24-hour pack and charger schedule, battery pack limits, carbon and oil-in-water impact | `python simulations/boat_sim.py` |
| [`circuit/`](circuit) | Illustrated boat wiring diagram with component schedule (SG-E1), plain schematic (SG-E1b) and shop single-line diagram (SG-E2) as SVG, PNG, PDF, with the Python that draws them | `circuit/boat_wiring.png` |
| [`cad/`](cad) | Station array and boat retrofit: 2D sheets (DXF, PDF) and 3D models (STEP, STL), with the scripts that generate them | `cad/out/` |
| [`gis/`](gis) | Pilot and candidate ghats, scale-up scenario, map data, map video, ArcGIS Pro map package script | `gis/README.md` |
| [`web/`](web) | Interactive scale-up map (open `index.html`; no server needed) | `web/index.html` |

## Headline numbers (full ghat, 18 boats)

| Item | Value |
|---|---|
| Investment | Tk 42.5 lakh |
| Revenue / EBITDA per year | Tk 11.9 lakh / Tk 7.2 lakh (61%) |
| Payback after tax | 6.4 years (5.9 before tax) |
| Loan cover (EBITDA / loan payment) | 1.51 |
| Diesel replaced | about 12,200 litres a year |
| Net CO2 avoided | about 28 tonnes a year, after grid electricity at 0.62 kg/kWh |
| Fisherman keeps | about Tk 150 a day after the pass |

The Monte Carlo run (10,000 draws over diesel price, share of diesel replaced, operating days, battery, kit and tariff) gives a median payback of 6.8 years with 70% of runs under 7 years. These hold only inside the ranges tested; they are not a probability of success.

## Quick start

```bash
git clone https://github.com/Sajid-300/shurjo-ghat.git
cd shurjo-ghat
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/run_all.py            # runs every check and simulation that needs no ArcGIS
```

Python 3.11 or newer. The CAD scripts need `cadquery` and `vtk`, which are large; if you only want the economics and simulations, install `numpy matplotlib openpyxl` and run the scripts in `model/` and `simulations/` directly.

## How the pieces fit together

```
Greenovation workbook (docs/*.xlsx)  <--checked by--  model/ghat_model.py  -->  Monte Carlo, limits, IRR
        |                                                      |
        +-- Boat Simulation sheet  <--checked by--  simulations/boat_sim.py
        +-- Solar Design sheet     <--same formula-- simulations/station_shadow.py  <-->  cad/params.py
        +-- Pack Flow sheet        <--checked by--  simulations/pack_flow.py
        +-- Assumptions (battery)  <--checked by--  simulations/battery_pack.py
        +-- Impact sheet, Five-Year Plan  -->  simulations/impact_sim.py (carbon; oil losses are assumptions)
        +-- per-ghat figures --> gis/ scale-up scenario --> web map, video, .mpkx
```

The workbook is the source of truth. Each script either reproduces a workbook sheet and prints how closely it matches, or shares its formulas with the drawings so the two cannot disagree.

## Known limits (read before reusing anything)

- **Boat model is a re-derivation.** `boat_sim.py` reproduces the workbook's Boat Simulation sheet within 1.5%, but its five hull constants were fitted to that sheet. It does not independently validate the sheet. Only measured speed, power and battery data from the pilot boat can.
- **Hull lines are indicative.** The 9.1 m reference boat uses standard country-boat proportions, not a surveyed hull.
- **CAD is concept level.** DXF, STEP and STL only. There are no .dwg or SolidWorks-native files; both open them (SolidWorks imports STEP, AutoCAD opens DXF). The roof is a nominal 6.0 x 6.6 m placeholder until the real roof is surveyed.
- **Ghat locations are approximate.** The pilot point is a pin the team placed at the ghat on Google Maps (not surveyed with a handheld GPS). Candidate ghats are place-level points from Wikipedia, not surveyed landings, and are not commitments.
- **The ArcGIS script is untested.** `gis/scripts/05_arcgis_make_mpkx.py` was written without access to ArcGIS Pro. `gis/README.md` gives the manual fallback.
- **Charging check is a schedule model.** `pack_flow.py` checks counts, timing and the 11-charger limit with assumed event times. It does not model battery chemistry.

## Authors

Sheikh Sajidul Islam, Lulu Um Marzana, Lamia Tabassum Naboni.

## Licences

- Code (`*.py`, scripts, the interactive map's own code): [MIT](LICENSE).
- Documents, drawings, diagrams, models and data (`docs/`, `circuit/` images, `cad/out/`, `gis/data/ghats.csv` and derived tables): [CC BY-NC 4.0](LICENSE-DOCS.md).
- Third-party data keeps its own licence: geoBoundaries (CC BY 4.0), Natural Earth (public domain), Wikipedia coordinates (CC BY-SA 4.0), Leaflet in `web/lib/leaflet` (BSD-2-Clause; its licence file is included), map tiles from OpenStreetMap, Esri and CARTO under their own terms.

