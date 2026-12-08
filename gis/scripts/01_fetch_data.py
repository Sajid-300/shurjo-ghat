"""Download the public boundary and river layers used by the map.
   python gis/scripts/01_fetch_data.py
Needs internet. Files go to gis/data/raw (already committed, so this is only for a fresh rebuild)."""
import urllib.request
from config import RAW

FILES = {
    # geoBoundaries stores big files with Git LFS, so use the media.githubusercontent.com address.
    "geoBoundaries-BGD-ADM1.geojson":
        "https://media.githubusercontent.com/media/wmgeolab/geoBoundaries/main/releaseData/gbOpen/BGD/ADM1/geoBoundaries-BGD-ADM1_simplified.geojson",
    "geoBoundaries-BGD-ADM2.geojson":
        "https://media.githubusercontent.com/media/wmgeolab/geoBoundaries/main/releaseData/gbOpen/BGD/ADM2/geoBoundaries-BGD-ADM2_simplified.geojson",
    "ne_10m_rivers_lake_centerlines.geojson":
        "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_rivers_lake_centerlines.geojson",
}

RAW.mkdir(parents=True, exist_ok=True)
for name, url in FILES.items():
    dest = RAW / name
    if dest.exists() and dest.stat().st_size > 1000:
        print("have", name)
        continue
    print("downloading", name)
    urllib.request.urlretrieve(url, dest)
print("done")
