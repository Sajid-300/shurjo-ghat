# JavaScript port vs Python

`lab_core.js` is a line-for-line JavaScript port of `simulations/boat_sim.py`, `simulations/station_shadow.py`,
`simulations/pack_flow.py`, `simulations/impact_sim.py` and `model/ghat_model.py`. It drives the sliders in the portfolio page
(`docs/Shurjo_Ghat_Greenovation_Portfolio.html`, section "Try the simulations yourself").

This folder checks that the port gives the same numbers as the Python scripts.

```
python tests/js_vs_python/ref.py          # writes ref.json from the Python scripts (needs numpy only for the model)
node tests/js_vs_python/test.js           # compares lab_core.js with ref.json; prints ALL MATCH or the first mismatches
```

The test covers boat speeds and tidal days, 448 sun positions, 7 pack-flow schedules, 45 business-case inputs, 31 carbon cases, 31 water cases and the five-year roll-out at three grid factors. The biggest relative difference is about 1e-13, so the two agree to machine precision.

If you change a script in `simulations/` or `model/`, change `lab_core.js` to match and run both commands.
The page's own interface code is in `web_lab/` (`lab_ui.js` for the seven tabs, `map.js` for the live map, `lab.css`).
