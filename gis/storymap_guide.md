# ArcGIS StoryMap: build guide and content

You build the StoryMap in ArcGIS Online (storymaps.arcgis.com, "ArcGIS StoryMaps"). It is not connected to ArcGIS Pro; the map package (`.mpkx`) is a separate download linked from the story.

Allow about two hours the first time. You need an ArcGIS Online account (a free public account is enough to publish a story).

## 0. Before you start

1. Finish the GitHub repository and replace `REPO_URL` in `gis/scripts/config.py`, then re-run steps 2 to 4 so the map and video show the real link.
2. Replace the pilot point in `gis/data/ghats.csv` with the real GPS point of Hajirhat Bazar Ghat (Google Earth: right-click the landing place, copy the coordinates). Re-run steps 2 to 5.
3. Make the files you will upload: `gis/out/shurjo_ghat_scaleup_map.mp4` (video), `gis/out/shurjo_ghat_scaleup.mpkx` (map package; see `README.md` here) and, if you want it, a still of the map from the video.
4. Publish the interactive map: either GitHub Pages (Settings > Pages > Deploy from a branch > `main` and folder `/ (root)`; Pages only offers root or `/docs`, so the map will be at `https://Sajid-300.github.io/shurjo-ghat/web/`) or, if you prefer to keep it private, skip it and use the web map built in ArcGIS Online (step 3 below).
5. Put the `.mpkx` file on GitHub as a **Release asset** (Releases > Draft a new release > attach file). Use that download link in the story.

## 1. Create the story

1. Sign in at storymaps.arcgis.com, choose **New story > Start from scratch**.
2. Title: **Shurjo Ghat: clean boats for river ghats**. Subtitle: *From one ghat in Patuakhali to a model for Bangladesh's waterways.*
3. Cover: use `cad/out/_boat_iso.png` or a photo you own. Add a credit line.

## 2. Suggested structure and text

Keep each block short. Text below is a starting point; check every number against the report before you publish.

**Block 1: The problem (text + one image)**
> Small wooden boats carry fish, people and goods along Bangladesh's rivers, and almost all run on diesel. When the price rises, the boatman's day shrinks. At Hajirhat Bazar Ghat in Patuakhali, the team counted 18 boats working from one landing. Each burns diesel, and none can switch to anything cleaner because there is no charging point and no money upfront.

**Block 2: The idea (text + `circuit/boat_wiring.png` or `cad/out/_boat_side.png`)**
> Shurjo Ghat adds an electric motor, two batteries and a solar canopy to the boats, and keeps the diesel engine as a backup. A shared charging shop at the ghat swaps empty batteries for full ones. The boatman pays a daily pass instead of buying equipment: Tk 300 for a fishing boat, Tk 240 for a ferry. On the base plan a fisherman keeps about Tk 150 a day after paying it.

**Block 3: The numbers for one ghat (a small table)**
| | One ghat (18 boats) |
|---|---|
| Investment | Tk 42.5 lakh |
| Diesel replaced | about 12,200 litres a year |
| Net CO2 avoided | about 28 tonnes a year |
| Payback after tax | 6.4 years |

Add one sentence: *These are model estimates from the desk study, not measured results.*

**Block 4: Scale-up map (Express Map or embed)**
Choose one:
- **Embed the web map:** Embed block > paste the GitHub Pages link to `/web/` (or the link to `index.html`). Set display to *Large*. Add a caption: *Pilot ghat and four candidate ghats. Candidates are place-level points picked from public data to show spread, not surveyed landings.*
- **Or build it in ArcGIS Online:** open a new Map Viewer, upload the zipped folder `gis/data/processed/shp/` (or `shurjo_ghat.gpkg`), style the points by `role`, save the web map, then in the story add **Map > Express Map** and choose that web map. Add map actions on the next block (below).

**Block 5: Scale-up table (Table block or text)**
Copy from `gis/data/processed/scale_up_scenario.csv`: 1 to 5 ghats gives 18 to 90 boats, 12,218 to 61,090 litres of diesel and 28 to 140 tonnes of CO2 a year, at Tk 42.5 to 212.5 lakh. Say plainly: *This multiplies the Hajirhat figures by the number of ghats. It shows scale, not a forecast. Sunamganj (haor region) is the least comparable.*

**Block 6: Video (Video block)**
Upload `shurjo_ghat_scaleup_map.mp4` (or paste the YouTube link if you upload it there; the story's video limit is smaller than the file allowance on some plans: check the size).

**Block 7: Open data and code (Button blocks)**
- Button 1: **View the GitHub repository** > your repository link.
- Button 2: **Download the ArcGIS Pro map package (.mpkx)** > the Release asset link.
- Button 3: **Open the interactive map** > GitHub Pages link.

**Block 8: Honest limits (text)**
> This is a desk study. Nothing has been built or tested on a boat yet. Ghat locations are approximate, boat counts exist only for the pilot, and candidate sites are not commitments. The pilot will test the energy figures first.

**Block 9: Team and credits (text)**
Team names, the Greenovation 2026 entry, data sources (geoBoundaries, Natural Earth, OpenStreetMap) with their licences from `gis/README.md`.

## 3. Map actions (optional, for ArcGIS Online maps only)

In the Express Map block you can add **map actions** to later narrative blocks: select the block, choose **Add map action**, then move the map to a candidate ghat. This makes the map fly from the pilot to Barishal, Khulna, Mongla and Sunamganj as the reader scrolls. An embedded Leaflet page cannot do this.

## 4. Publish

1. Click **Preview** and read it on a phone-width window.
2. **Publish > Public**. Copy the link and add it to the README of the repository, the portfolio and the competition entry.
3. If you are not ready to expose everything, publish with **Link only** sharing or keep the story in draft.

## Things I could not do for you

- I cannot sign in to ArcGIS Online, so I did not build or test the story.
- The `.mpkx` script was written without ArcGIS Pro and is untested. If it fails, add the four shapefiles from `gis/data/processed/shp/` to a Pro map and use **Share > Package Map**.
- Check the current StoryMaps limits for video size and embeds on your account type before uploading.
