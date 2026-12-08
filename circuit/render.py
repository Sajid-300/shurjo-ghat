"""Render an SVG to PNG and PDF with headless Chromium (playwright).  Run inside circuit/:  python render.py boat_wiring
First time only:  pip install playwright && playwright install chromium"""
import sys, os
from playwright.sync_api import sync_playwright
name = sys.argv[1]
svg = open(f"{name}.svg", encoding="utf-8").read()
import re
w, h = map(int, re.search(r'width="(\d+)" height="(\d+)"', svg).groups())
with sync_playwright() as p:
    chrome = "/usr/bin/google-chrome"      # used if present, otherwise playwright's own Chromium
    b = p.chromium.launch(**({"executable_path": chrome} if os.path.exists(chrome) else {}), args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1.5)
    pg.set_content(f"<html><body style='margin:0'>{svg}</body></html>")
    pg.screenshot(path=f"{name}.png", full_page=False)
    pg.pdf(path=f"{name}.pdf", width=f"{w}px", height=f"{h}px", print_background=True, page_ranges="1")
    b.close()
print("rendered", name)
