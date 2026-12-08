"""Render the three simulation videos from scenes.html (needs: pip install playwright, a Chrome/Chromium, and ffmpeg).

    python videos/src/render.py            writes videos/SG-V1..V3 *.mp4

Every frame is drawn by scenes.html from the JavaScript port of the Python simulations (tests/js_vs_python/lab_core.js),
so the numbers on screen are the model's numbers.
"""
import subprocess, tempfile, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent; OUT = HERE.parent
JOBS = [("C", 27, "SG-V1_tidal_day.mp4"), ("A", 28, "SG-V2_charging_shop_day.mp4"), ("B", 24, "SG-V3_roof_shadow.mp4")]
FPS = 15
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 960, "height": 540}, device_scale_factor=4 / 3)
    pg.goto((HERE / "scenes.html").as_uri())
    for scene, secs, name in JOBS:
        n = int(secs * FPS)
        with tempfile.TemporaryDirectory() as tmp:
            for i in range(n):
                pg.evaluate(f"draw('{scene}',{i / (n - 1)})")
                pg.screenshot(path=f"{tmp}/f{i:04d}.png")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{tmp}/f%04d.png", "-c:v", "libx264",
                            "-preset", "slow", "-crf", "27", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(OUT / name)], check=True)
        print("wrote", name)
    b.close()
