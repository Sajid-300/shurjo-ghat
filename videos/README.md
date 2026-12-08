# Videos

| File | Length | What it shows | Made from |
|---|---|---|---|
| `SG-V1_tidal_day.mp4` | 27 s | A 36 km round trip on a normal tide (2 km/h) and a spring tide (5 km/h); the pack runs out and the diesel engine finishes the trip | `simulations/boat_sim.py` |
| `SG-V2_charging_shop_day.mp4` | 28 s | Where every pack is from 23:00 to 23:00 and the charger load against the 15 kW sanction | `simulations/pack_flow.py` |
| `SG-V3_roof_shadow.mp4` | 24 s | The sun across 21 December and the shadow of the front row | `simulations/station_shadow.py` |
| `SG-V4_scale_up_map.mp4` | 30 s | Pilot and four candidate river-port areas, if each ghat looked like the pilot | `gis/scripts/04_render_video.py` |

All four have on-screen captions and no sound. They are embedded in `docs/Shurjo_Ghat_Greenovation_Portfolio.html` (section "Watch it work").
V1 to V3 are drawn from the JavaScript port of the simulations, so the numbers are the model's numbers. To redraw them, run `python videos/src/render.py`
(needs `playwright`, Chrome or Chromium, and `ffmpeg`).

The portfolio page also plays the team's pitch video and four interview clips, compressed for the web. The full-quality originals are in the shared Drive folder and are not copied into this repository.
