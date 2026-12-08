"""Shared settings for the GIS scripts."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]        # repo root
GIS = ROOT / "gis"
RAW = GIS / "data" / "raw"
PROC = GIS / "data" / "processed"
OUT = GIS / "out"
WEB = ROOT / "web"
GHATS_CSV = GIS / "data" / "ghats.csv"

# Edit this once the GitHub repository exists (shown on the web map and in the video end card).
REPO_URL = "https://github.com/Sajid-300/shurjo-ghat"

# Per Hajirhat-sized ghat (18 boats), from the Greenovation 2026 report (base plan).
# Used ONLY for the illustrative replication scenario: "if a ghat looked like Hajirhat".
PER_GHAT = {
    "boats": 18,
    "diesel_litres_per_year": 12218,
    "co2_tonnes_per_year_net_of_grid": 28,
    "investment_tk_lakh": 42.5,
}

SOURCES = {
    "boundaries": "geoBoundaries (William & Mary geoLab), gbOpen BGD ADM1/ADM2 simplified, CC BY 4.0",
    "rivers": "Natural Earth 10m rivers and lake centerlines, public domain (coarse: only the largest rivers)",
}
