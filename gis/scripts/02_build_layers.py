"""Build the GIS layers: GeoPackage, shapefiles (for ArcGIS Pro) and GeoJSON (for the web map).
   python gis/scripts/02_build_layers.py"""
import pandas as pd, geopandas as gpd
from shapely.geometry import Point
from config import RAW, PROC, GHATS_CSV, PER_GHAT

PROC.mkdir(parents=True, exist_ok=True)
(PROC / "shp").mkdir(exist_ok=True)

div = gpd.read_file(RAW / "geoBoundaries-BGD-ADM1.geojson")[["shapeName", "geometry"]].rename(columns={"shapeName": "name"})
dis = gpd.read_file(RAW / "geoBoundaries-BGD-ADM2.geojson")[["shapeName", "geometry"]].rename(columns={"shapeName": "name"})
riv = gpd.read_file(RAW / "ne_10m_rivers_lake_centerlines.geojson").cx[87.0:93.5, 20.0:27.5]
riv = riv[["name", "featurecla", "geometry"]]

g = pd.read_csv(GHATS_CSV)
ghats = gpd.GeoDataFrame(g, geometry=[Point(xy) for xy in zip(g.lon, g.lat)], crs="EPSG:4326")

# check each point really falls in the district we claim (a cheap data-quality test)
chk = gpd.sjoin(ghats, dis.rename(columns={"name": "district_poly"}), how="left", predicate="within")
for _, r in chk.iterrows():
    ok = str(r["district_poly"]).lower().startswith(str(r["district"]).lower()[:5])
    print(f"{r['id']} {r['name']:<28} -> polygon district: {r['district_poly']!s:<12} {'OK' if ok else 'CHECK'}")

# scenario table: 'if each ghat looked like Hajirhat' (illustrative, not a forecast)
waves = ghats[["id", "name", "wave", "role"]].sort_values("wave").copy()
waves["cum_ghats"] = range(1, len(waves) + 1)
waves["cum_boats"] = waves.cum_ghats * PER_GHAT["boats"]
waves["cum_diesel_l_yr"] = waves.cum_ghats * PER_GHAT["diesel_litres_per_year"]
waves["cum_co2_t_yr"] = waves.cum_ghats * PER_GHAT["co2_tonnes_per_year_net_of_grid"]
waves["cum_invest_tk_lakh"] = waves.cum_ghats * PER_GHAT["investment_tk_lakh"]
waves.to_csv(PROC / "scale_up_scenario.csv", index=False)

gpkg = PROC / "shurjo_ghat.gpkg"
if gpkg.exists():
    gpkg.unlink()
for nm, d in (("ghats", ghats), ("districts", dis), ("divisions", div), ("rivers_context", riv)):
    d.to_file(gpkg, layer=nm, driver="GPKG")
    d.to_file(PROC / f"{nm}.geojson", driver="GeoJSON")

# shapefile field names are limited to 10 characters
s = ghats.rename(columns={"coord_basis": "basis", "precision": "prec", "boats_counted": "boats", "district": "district"})
s = s[["id", "name", "river", "district", "division", "role", "wave", "basis", "prec", "boats", "geometry"]]
s.to_file(PROC / "shp" / "ghats.shp")
dis.to_file(PROC / "shp" / "districts.shp")
div.to_file(PROC / "shp" / "divisions.shp")
riv.to_file(PROC / "shp" / "rivers_context.shp")
print("layers written to", PROC)
print(waves.to_string(index=False))
