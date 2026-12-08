"""Build the interactive web map (plain Leaflet, vendored in web/lib) -> web/index.html
   python gis/scripts/03_build_webmap.py
Leaflet is local. Only the basemap tiles need internet in the viewer's browser."""
import json
import geopandas as gpd, pandas as pd
from config import PROC, WEB, REPO_URL, PER_GHAT, SOURCES

WEB.mkdir(exist_ok=True)
def gj(name, tol=0.004):
    g = gpd.read_file(PROC / f"{name}.geojson")
    if tol:
        g["geometry"] = g.geometry.simplify(tol)
    return json.loads(g.to_json(drop_id=True))

ghats = gj("ghats", 0)
dis, div, riv = gj("districts"), gj("divisions", 0.01), gj("rivers_context", 0.002)
sc = pd.read_csv(PROC / "scale_up_scenario.csv")
hit = sorted({f["properties"]["district"] for f in ghats["features"]})
rows = "".join(f"<tr><td>{int(r.wave)}</td><td class='l'>{r['name']}</td><td>{int(r.cum_boats)}</td>"
               f"<td>{int(r.cum_diesel_l_yr):,}</td><td>{int(r.cum_co2_t_yr)}</td></tr>" for _, r in sc.iterrows())

HTML = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Shurjo Ghat scale-up map</title>
<link rel="stylesheet" href="lib/leaflet/leaflet.css">
<style>
 html,body{height:100%;margin:0;font:13px/1.4 'Segoe UI',Arial,sans-serif;color:#1b1f24}
 #map{height:100%;background:#eef3f6}
 #panel{position:absolute;top:12px;right:12px;z-index:1000;width:350px;max-height:92vh;overflow:auto;background:#fff;border:1px solid #cbd2d9;
   border-radius:8px;box-shadow:0 2px 10px rgba(0,0,0,.18);padding:12px 14px}
 #panel h1{font-size:16px;margin:0 0 2px;color:#1c8a4a}
 #panel .m{color:#55606b;font-size:12px}
 table{width:100%;border-collapse:collapse;margin-top:6px;font-size:12px;text-align:right}
 th{border-bottom:1px solid #cbd2d9;padding:0 4px} td{padding:1px 4px} td.l,th.l{text-align:left}
 .lab{font:700 12px 'Segoe UI',Arial,sans-serif;color:#1b1f24;text-shadow:0 0 3px #fff,0 0 3px #fff,0 0 3px #fff;white-space:nowrap}
 .leaflet-popup-content{font-size:13px}
</style></head><body>
<div id="map"></div>
<div id="panel">
 <h1>Shurjo Ghat: scale-up map</h1>
 <div class="m">Solar-electric retrofit and battery swapping for river boats. Pilot: Hajirhat Bazar Ghat, Dumki, Patuakhali.</div>
 <div style="margin:8px 0 2px;font-weight:600">Replication scenario (illustrative)</div>
 <div class="m">If each ghat matched Hajirhat (@BOATS@ boats, @DIESEL@ L diesel and @CO2@ t CO2 a year, net of grid power).
  Candidate boat counts are unknown, so this shows scale, not a forecast.</div>
 <table><tr><th>Wave</th><th class="l">Ghat added</th><th>Boats</th><th>Diesel L/yr</th><th>t CO2/yr</th></tr>@ROWS@</table>
 <div style="margin-top:8px"><span style="color:#c0272d">&#9679;</span> pilot &nbsp; <span style="color:#d9730d">&#9679;</span> candidate (not a commitment)
  &nbsp; <span style="color:#1c8a4a">&#9632;</span> district with a ghat</div>
 <div class="m" style="margin-top:8px">Candidate points are place-level coordinates from Wikipedia; the exact small-boat landing places still have to be
  found on satellite imagery. Boundaries: @BOUND@. Use the layer button (top left) for satellite imagery.</div>
 <div style="margin-top:8px"><a href="@REPO@" target="_blank" rel="noopener">Code, data, CAD and model on GitHub</a></div>
</div>
<script src="lib/leaflet/leaflet.js"></script>
<script>
const GH=@GHATS@, DIS=@DIS@, DIV=@DIV@, RIV=@RIV@, HIT=@HIT@;
const OFF={G0:[14,2,'r'],G1:[12,-20,'r'],G2:[-12,-14,'l'],G3:[-12,0,'l'],G4:[12,-8,'r']};
const map=L.map('map',{zoomControl:true}).fitBounds([[20.8,88.0],[26.2,92.5]]);
const osm=L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'&copy; OpenStreetMap contributors'}).addTo(map);
const sat=L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',{maxZoom:18,attribution:'Tiles &copy; Esri, Maxar, Earthstar Geographics'});
const light=L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png',{subdomains:'abcd',maxZoom:19,attribution:'&copy; OpenStreetMap contributors &copy; CARTO'});
const dist=L.geoJSON(DIS,{style:f=>HIT.includes(f.properties.name)?{color:'#8a97a3',weight:.6,fillColor:'#1c8a4a',fillOpacity:.22}:{color:'#8a97a3',weight:.6,fillOpacity:0},
  onEachFeature:(f,l)=>l.bindTooltip(f.properties.name+' district',{sticky:true})}).addTo(map);
const divs=L.geoJSON(DIV,{style:{color:'#44515c',weight:1.6,fill:false},interactive:false}).addTo(map);
const rivs=L.geoJSON(RIV,{style:{color:'#1f5fbf',weight:2},interactive:false});
const gh=L.layerGroup().addTo(map);
GH.features.forEach(f=>{const p=f.properties,ll=[f.geometry.coordinates[1],f.geometry.coordinates[0]],pil=p.role==='pilot';
  const boats=pil?'18 boats counted by the team':'boats not counted yet';
  const html='<b>'+p.name+'</b><br>'+p.river+', '+p.district+' district, '+p.division+' division<br><b>'+(pil?'Pilot site':'Candidate (not a commitment)')+
   '</b> - wave '+p.wave+'<br>'+boats+'<hr style="margin:4px 0"><small>Point basis: '+p.coord_basis+'. Precision: '+p.precision+'.<br>'+p.note+
   '<br><a href="'+p.source+'" target="_blank" rel="noopener">Coordinate source</a></small>';
  L.circleMarker(ll,{radius:pil?9:7,color:'#fff',weight:2,fillColor:pil?'#c0272d':'#d9730d',fillOpacity:1}).bindPopup(html,{maxWidth:320}).bindTooltip(p.name).addTo(gh);
  const o=OFF[p.id]||[14,-8,'r'];
  L.marker(ll,{interactive:false,icon:L.divIcon({className:'',html:'<div class="lab" style="position:absolute;left:'+o[0]+'px;top:'+o[1]+'px;'+(o[2]==='l'?'transform:translateX(-100%)':'')+'">'+p.name+'</div>'})}).addTo(gh);});
L.control.layers({'OpenStreetMap':osm,'Light (CARTO)':light,'Satellite (Esri)':sat},
  {'Ghats':gh,'Districts':dist,'Divisions':divs,'Major rivers (coarse)':rivs},{collapsed:true,position:'topleft'}).addTo(map);
L.control.scale().addTo(map);
</script></body></html>"""

out = (HTML.replace("@ROWS@", rows).replace("@BOATS@", str(PER_GHAT["boats"]))
       .replace("@DIESEL@", f"{PER_GHAT['diesel_litres_per_year']:,}").replace("@CO2@", str(PER_GHAT["co2_tonnes_per_year_net_of_grid"]))
       .replace("@BOUND@", SOURCES["boundaries"]).replace("@REPO@", REPO_URL)
       .replace("@GHATS@", json.dumps(ghats)).replace("@DIS@", json.dumps(dis)).replace("@DIV@", json.dumps(div))
       .replace("@RIV@", json.dumps(riv)).replace("@HIT@", json.dumps(hit)))
(WEB / "index.html").write_text(out, encoding="utf-8")
print("wrote", WEB / "index.html", f"{len(out)/1e6:.2f} MB")
