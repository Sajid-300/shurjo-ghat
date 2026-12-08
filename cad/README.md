# CAD: charging-station array and boat retrofit

Concept-level drawings and models, generated from Python so every dimension traces back to `params.py`.

| Sheet | Content | Files in `out/` |
|---|---|---|
| SG-S1 | Roof plan 1:50, 8 modules, 4.92 kWp | `SG-S1_roof_plan.dxf / .pdf / .png` |
| SG-S2 | Section A-A 1:25: tilt angle and row layout | `SG-S2_section_tilt.*` |
| SG-S3 | Shadow distance between the rows, enlarged 1:10, worst case 09:00 on 21 December | `SG-S3_shadow_detail.*` |
| SG-S4 | South elevation 1:25, sun check and tilt comparison (10, 15, 22 degrees) | `SG-S4_elevation_sun_check.*` |
| SG-B1 | Boat retrofit general arrangement 1:40 (electric long-tail added, diesel kept) | `SG-B1_general_arrangement.*` |
| SG-B2 | Midship section at the battery cradle and canopy, stern view of the two long-tail legs, 1:20 | `SG-B2_sections.*` |
| 3D | Station array and boat retrofit assemblies | `station_array.step / .stl`, `boat_retrofit.step / .stl`, `boat_hull_only.stl` |

## Key numbers (station array)

8 x LONGi LR7-72HTH-615M (2382 x 1134 x 30 mm), 2 rows x 4, tilt 15 degrees, facing true south, latitude 22.36 N. Worst case 21 December 09:00: sun altitude 26.66 degrees, azimuth 46.54 degrees from south, profile angle 36.13 degrees. Row rise 616.5 mm, footprint 2,300.8 mm, clear gap 844.7 mm, row pitch 3,145.5 mm.

## Opening the files

- **AutoCAD:** open the `.dxf` files (A3 landscape, millimetres, layered).
- **SolidWorks:** File > Open the `.step` files (coloured assembly). The `.stl` files are for viewing or 3D printing, not editing.
- There are no native `.dwg` or `.sldprt` files: they cannot be produced without those programs. Save as DWG or SolidWorks from the imports if you need them.

## What to check before building

- The roof is a nominal 6.0 x 6.6 m slab. Replace `ROOF_X`, `ROOF_Y` and the parapet values in `params.py` with the surveyed roof and re-run.
- Hull lines are indicative (standard country-boat proportions, not a surveyed hull). A naval architect must check stability, motor and battery mounting, and the canopy.
- Structural design of the array supports (wind, fixings, roof loading) is not included.

## Regenerate

```bash
cd cad
python station_3d.py && python station_2d.py && python boat_3d.py && python boat_2d.py
```
Needs `cadquery`, `ezdxf`, `vtk`, `scipy`, `matplotlib`. Run inside `cad/` because output paths are relative.
