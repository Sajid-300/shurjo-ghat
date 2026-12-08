"""Build the ArcGIS Pro map package (.mpkx) for the Shurjo Ghat scale-up map.

NOT TESTED by the author: arcpy only runs where ArcGIS Pro is installed, and this file was written without access to it.
Read the notes in gis/README.md ("If the script fails") before using it.

How to run (pick one):
 A) Inside ArcGIS Pro, Python window (Analysis > Python > Python window), with a blank project open:
        exec(open(r"C:\\path\\to\\shurjo-ghat\\gis\\scripts\\05_arcgis_make_mpkx.py").read())
 B) From a command prompt, using Pro's own Python, with a blank project saved as an .aprx:
        "C:\\Program Files\\ArcGIS\\Pro\\bin\\Python\\Scripts\\propy.bat" 05_arcgis_make_mpkx.py "C:\\path\\to\\Blank.aprx"
Run 02_build_layers.py first so gis/data/processed/shp/*.shp exist.
Output: gis/out/shurjo_ghat_scaleup.mpkx
"""
import os, sys
import arcpy

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
GIS = os.path.abspath(os.path.join(HERE, ".."))
SHP = os.path.join(GIS, "data", "processed", "shp")
OUT = os.path.join(GIS, "out")
os.makedirs(OUT, exist_ok=True)
MPKX = os.path.join(OUT, "shurjo_ghat_scaleup.mpkx")
MAP_NAME = "Shurjo Ghat scale-up"

# 1. open the project -------------------------------------------------------------------------
if len(sys.argv) > 1 and sys.argv[1].lower().endswith(".aprx"):
    aprx = arcpy.mp.ArcGISProject(sys.argv[1])
else:
    aprx = arcpy.mp.ArcGISProject("CURRENT")          # works in the Python window only

maps = aprx.listMaps(MAP_NAME)
m = maps[0] if maps else (aprx.listMaps()[0] if aprx.listMaps() else aprx.createMap(MAP_NAME))
m.name = MAP_NAME
try:
    m.addBasemap("Topographic")                       # needs sign-in/internet; ignored if unavailable
except Exception as e:
    print("Basemap skipped:", e)

# 2. add the layers (bottom to top) ------------------------------------------------------------
def add(name, shp):
    lyr = m.addDataFromPath(os.path.join(SHP, shp))
    lyr.name = name
    return lyr

lyr_dis = add("Districts", "districts.shp")
lyr_div = add("Divisions", "divisions.shp")
lyr_riv = add("Major rivers (coarse)", "rivers_context.shp")
lyr_gh = add("Ghats (pilot and candidates)", "ghats.shp")

# 3. simple symbology (kept in try/except: property names differ a little between Pro versions) ---
def simple(lyr, rgb, outline=None, size=None, width=None):
    try:
        sym = lyr.symbology
        r = sym.renderer
        r.symbol.color = {"RGB": rgb + [100]}
        if outline:
            r.symbol.outlineColor = {"RGB": outline + [100]}
        if size:
            r.symbol.size = size
        if width:
            r.symbol.outlineWidth = width
        lyr.symbology = sym
    except Exception as e:
        print("Symbology skipped for", lyr.name, "-", e)

simple(lyr_dis, [255, 255, 255], [160, 170, 180], width=0.4)
simple(lyr_div, [255, 255, 255], [68, 81, 92], width=1.2)
simple(lyr_riv, [31, 95, 191], width=1.5)
try:
    lyr_div.symbology.renderer.symbol.color = {"RGB": [255, 255, 255, 0]}      # hollow divisions
except Exception:
    pass
try:
    sym = lyr_gh.symbology
    sym.updateRenderer("UniqueValueRenderer")
    sym.renderer.fields = ["role"]
    for item in sym.renderer.groups[0].items:
        item.symbol.size = 11
        item.symbol.color = {"RGB": ([192, 39, 45, 100] if item.values[0][0] == "pilot" else [217, 115, 13, 100])}
    lyr_gh.symbology = sym
except Exception as e:
    print("Ghat symbology skipped -", e)
try:
    lyr_gh.showLabels = True
    lyr_gh.listLabelClasses()[0].expression = "$feature.name"
except Exception as e:
    print("Labels skipped -", e)

# 4. zoom to Bangladesh and package ------------------------------------------------------------
try:
    ext = arcpy.Extent(88.0, 20.6, 92.7, 26.6)
    ext.spatialReference = arcpy.SpatialReference(4326)
    for v in aprx.activeView and [aprx.activeView] or []:
        v.camera.setExtent(ext)
except Exception as e:
    print("Zoom skipped -", e)
try:
    aprx.save()
except Exception as e:
    print("Project not saved (fine for packaging) -", e)

SUMMARY = ("Scale-up map for Shurjo Ghat: pilot ghat at Hajirhat Bazar (Dumki, Patuakhali) and four candidate river-port areas "
           "(Barishal, Khulna, Mongla, Sunamganj). Candidate points are place-level and are not commitments.")
TAGS = "Bangladesh, ghat, river transport, solar, electric boats, Shurjo Ghat"
if os.path.exists(MPKX):
    os.remove(MPKX)
try:
    arcpy.management.PackageMap(m, MPKX, summary=SUMMARY, tags=TAGS)
except Exception as e1:
    print("PackageMap with summary/tags failed:", e1, "\nRetrying with the two required arguments only.")
    arcpy.management.PackageMap(m, MPKX)
print(arcpy.GetMessages())
print("Map package written:", MPKX)
