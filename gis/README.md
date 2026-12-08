# GIS: scale-up map, video and ArcGIS Pro map package

Everything here rebuilds from the scripts in `scripts/`. Run them in order from the repo root.

| Step | Script | Output |
|---|---|---|
| 1 | `scripts/01_fetch_data.py` | `data/raw/` boundaries and rivers (already committed) |
| 2 | `scripts/02_build_layers.py` | `data/processed/` GeoPackage, shapefiles, GeoJSON, `scale_up_scenario.csv` |
| 3 | `scripts/03_build_webmap.py` | `web/index.html` interactive map |
| 4 | `scripts/04_render_video.py` | `out/shurjo_ghat_scaleup_map.mp4` |
| 5 | `scripts/05_arcgis_make_mpkx.py` | `out/shurjo_ghat_scaleup.mpkx` (**ArcGIS Pro only, untested**) |

Python 3.11+ with `geopandas`, `pandas`, `matplotlib`, `imageio`, `imageio-ffmpeg` (`pip install -r requirements.txt` at the repo root). Step 5 needs ArcGIS Pro's own Python (`arcpy`).

## What the map shows, and what it does not

- **Pilot:** Hajirhat Bazar Ghat, Dumki, Patuakhali (Payra River). The team counted 18 boats there. The point in `data/ghats.csv` (22.4485 N, 90.3079 E) is the pin the team placed on Google Maps at the ghat. It has not been checked with a handheld GPS, so treat it as accurate to roughly 50 m.
- **Candidates:** Barishal river port (Kirtankhola), Khulna (Rupsha), Mongla (Pasur), Sunamganj (Surma). They were picked from public data to show spread across Barisal, Khulna and Sylhet divisions. They are place-level points from Wikipedia, not surveyed small-boat landings, and they are not commitments. Boat counts are blank because nobody has counted them.
- **Scenario:** `data/processed/scale_up_scenario.csv` multiplies the Hajirhat figures (18 boats, 12,218 L diesel and 28 t CO2 a year net of grid power, Tk 42.5 lakh) by the number of ghats. It shows scale, not a forecast. Sunamganj (haor region, different season and boats) is the least comparable.
- **Rivers:** the Natural Earth layer only has the largest rivers (Ganges, Brahmaputra, Tista and a few more). The Kirtankhola, Rupsha, Pasur and Surma are not in it. The web map shows them through the OpenStreetMap and satellite basemaps.

## Data sources and links

| Data | Source | Licence |
|---|---|---|
| Division and district boundaries | geoBoundaries gbOpen BGD ADM1 and ADM2: https://www.geoboundaries.org/ (files via https://github.com/wmgeolab/geoBoundaries) | CC BY 4.0 |
| Coarse rivers | Natural Earth: https://www.naturalearthdata.com/downloads/10m-physical-vectors/ | Public domain |
| Ghat coordinates | Wikipedia pages listed per row in `data/ghats.csv` | CC BY-SA 4.0 |
| Basemaps (web map only) | OpenStreetMap, Esri World Imagery, CARTO | See each provider's terms |

Data worth adding when you have time (not collected here, so the links are for you to open and check):

- Detailed rivers and waterways: OpenStreetMap extract for Bangladesh, https://download.geofabrik.de/asia/bangladesh.html (layer `waterways`).
- Official landing stations and routes: BIWTA, http://www.biwta.gov.bd/ (ask for the station list with coordinates if it is not published).
- Upazila and union boundaries: Humanitarian Data Exchange, search "Bangladesh administrative boundaries" at https://data.humdata.org/.
- Solar yield per site: Global Solar Atlas, https://globalsolaratlas.info/ (click the ghat, read GHI and PVOUT).
- Exact ghat location: open Google Earth or the Esri satellite layer in the web map and drop a point on the landing place.

## Using the map package (.mpkx)

1. In ArcGIS Pro create a blank Map project, save it as `Blank.aprx`.
2. Run `scripts/05_arcgis_make_mpkx.py` as described at the top of that file.
3. Upload `out/shurjo_ghat_scaleup.mpkx` as a release asset on GitHub (it is a binary; do not commit it to the repo history if it is large).

If the script fails: add the four shapefiles from `data/processed/shp/` to a map by hand, style them, then use **Share > Package Map** and save as `.mpkx`. That gives the same file.
