"""Shared design parameters for the Shurjo Ghat CAD set.
All lengths in metres in the 3D scripts (converted to mm at export) and in mm in the 2D sheets.
Values come from the Greenovation model (Solar Design and Boat Simulation sheets).
"""
import math

# ---------------- Charging-station roof array (on-grid, net-metered) ----------------
LAT = 22.36                 # deg N, Hajirhat Bazar Ghat, Dumki, Patuakhali (pilot)
DECL_WINTER = -23.44        # deg, sun declination on 21 December
HOUR_ANGLE = 45.0           # deg, 9 am / 3 pm solar time
TILT = 15.0                 # deg, fixed, facing true south
MOD_W, MOD_L, MOD_T = 1.134, 2.382, 0.030      # LONGi LR7-72HTH-615M, 615 Wp, mm values /1000
N_PER_ROW, N_ROWS = 4, 2    # 8 modules, one series string (Voc 421 V, Vmp 355 V)
MOD_GAP = 0.020             # clear gap between modules along a row
FRONT_H = 0.350             # height of the low (south) module edge above the roof slab
ROOF_X, ROOF_Y, SLAB_T, PARAPET_H, PARAPET_T = 6.0, 6.6, 0.125, 0.15, 0.10  # nominal roof, replace with surveyed roof

def sun_alt_az(lat=LAT, decl=DECL_WINTER, h=HOUR_ANGLE):
    la, de, ha = map(math.radians, (lat, decl, h))
    alt = math.asin(math.sin(la)*math.sin(de)+math.cos(la)*math.cos(de)*math.cos(ha))
    az = math.asin(math.cos(de)*math.sin(ha)/math.cos(alt))     # from south
    return math.degrees(alt), math.degrees(az)

def station_geometry():
    t = math.radians(TILT)
    rise = MOD_L*math.sin(t)
    foot = MOD_L*math.cos(t)
    alt, az = sun_alt_az()
    gap = rise/math.tan(math.radians(alt))*math.cos(math.radians(az))
    prof = math.degrees(math.atan(math.tan(math.radians(alt))/math.cos(math.radians(az))))  # sun angle seen in the N-S section
    row_w = N_PER_ROW*MOD_W+(N_PER_ROW-1)*MOD_GAP
    return dict(rise=rise, foot=foot, gap=gap, pitch=foot+gap, alt=alt, az=az, prof=prof,
                row_w=row_w, depth=N_ROWS*foot+(N_ROWS-1)*gap)

# ---------------- Reference boat (Boat Simulation sheet) ----------------
LOA, LWL, B_WL, DRAFT = 9.1, 8.2, 1.75, 0.42
B_MAX, DEPTH = 1.95, 0.80       # beam at gunwale and depth amidships: standard country-boat proportions, indicative
HULL_T = 0.025                  # plank thickness
PACK = (0.42, 0.22, 0.19)       # 51.2 V 50 Ah LiFePO4 pack, 2.56 kWh, about 25 kg (L, W, H), nominal
CAN_MOD = (1.02, 0.67, 0.030)   # 100 Wp 36-cell module, four in a 2 x 2 array = 400 Wp
CAN_H = 1.80                    # canopy underside above the floorboards

if __name__ == "__main__":
    g = station_geometry()
    print({k: round(v, 4) for k, v in g.items()})
