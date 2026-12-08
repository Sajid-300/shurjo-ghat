"""Run the checks and simulations in the right order and report which passed.

    python scripts/run_all.py            model + simulations (needs numpy, matplotlib, openpyxl, scipy)
    python scripts/run_all.py --all      also circuit diagrams, CAD and GIS steps 2-4 (needs the full requirements.txt)

Each step runs in its own folder so relative output paths work. A failed step is reported and the run continues.
Not included: GIS step 1 (downloads data, raw files are already in the repo) and step 5 (needs ArcGIS Pro).
"""
import subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORE = [
    ("model", "check_against_workbook.py"), ("model", "monte_carlo.py"), ("model", "limits.py"), ("model", "irr_12yr.py"), ("model", "financial_views.py"),
    ("simulations", "boat_sim.py"), ("simulations", "station_shadow.py"), ("simulations", "pack_flow.py"), ("simulations", "battery_pack.py"), ("simulations", "impact_sim.py"),
]
EXTRA = [
    ("circuit", "boat_wiring.py"), ("circuit", "boat_wiring_schematic.py"), ("circuit", "shop_single_line.py"), ("circuit", "shop_single_line_schematic.py"),
    ("cad", "station_3d.py"), ("cad", "station_2d.py"), ("cad", "boat_3d.py"), ("cad", "boat_2d.py"),
    ("gis", "scripts/02_build_layers.py"), ("gis", "scripts/03_build_webmap.py"), ("gis", "scripts/04_render_video.py"),
]

def run(folder, script):
    t = time.time()
    r = subprocess.run([sys.executable, script], cwd=ROOT / folder, capture_output=True, text=True)
    ok = r.returncode == 0
    print(f"[{'ok' if ok else 'FAIL'}] {folder}/{script}  ({time.time() - t:.0f}s)")
    if not ok:
        print("   " + "\n   ".join((r.stderr or r.stdout).strip().splitlines()[-6:]))
    return ok

if __name__ == "__main__":
    steps = CORE + (EXTRA if "--all" in sys.argv else [])
    results = [run(f, s) for f, s in steps]
    print(f"\n{sum(results)} of {len(results)} steps passed")
    sys.exit(0 if all(results) else 1)
