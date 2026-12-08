"""Indicative hull lines of the 9.1 m reference country boat (standard proportions, not a surveyed boat).
x = 0 at the stern transom, x = LOA at the bow; y = beam (port +), z = height above the keel baseline.
All metres."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from params import LOA, B_MAX, DEPTH

_t_hb = [0, .04, .12, .25, .42, .6, .75, .88, .96, 1.0]
_hb   = [.50, .64, .80, .94, 1.0, .86, .66, .40, .15, .02]       # half-breadth at the sheer / (B_MAX/2)
_t_zk = [0, .08, .22, .60, .78, .90, .96, 1.0]
_zk   = [.34, .12, 0.0, 0.0, 0.0, .14, .40, .70]                        # keel rocker
_t_zs = [0, .30, .50, .75, 1.0]
_zs   = [.96, .84, DEPTH, .86, 1.18]                              # sheer line
_fhb, _fzk, _fzs = PchipInterpolator(_t_hb, _hb), PchipInterpolator(_t_zk, _zk), PchipInterpolator(_t_zs, _zs)

def hb(x):  return float(_fhb(x/LOA))*B_MAX/2
def zk(x):  return float(_fzk(x/LOA))
def zs(x):  return float(_fzs(x/LOA))
W0 = 0.03   # flat keel strip half-width fraction

Q = 1.5         # section fullness below the waterline (1 = straight V, larger = hollower)
FLARE = 1.114   # gunwale half-breadth / waterline half-breadth (0.975 / 0.875 m amidships)
from params import DRAFT

def _zw(x): return max(DRAFT, zk(x)+0.08)

def y_at(x, z):
    """Outer half-breadth of the hull at station x and height z."""
    k, s, w = zk(x), zs(x), _zw(x)
    hs = hb(x); hw = hs/FLARE
    z = min(max(z, k), s)
    if z <= w:
        return hw*(W0+(1-W0)*((z-k)/(w-k))**Q)
    return hw+(hs-hw)*(z-w)/(s-w)

def z_at(x, y):
    """Lowest height at which the outer hull half-breadth reaches |y| (bisection)."""
    lo, hi = zk(x), zs(x)
    if abs(y) >= y_at(x, hi): return hi
    if abs(y) <= y_at(x, lo): return lo
    for _ in range(40):
        mid = (lo+hi)/2
        if y_at(x, mid) < abs(y): lo = mid
        else: hi = mid
    return hi

def section(x, inset=0.0, top_extra=0.0, n=18):
    """Closed section polygon in (y, z) at station x; inset shrinks it for the inner skin.
    Every section has the same number of points so the stations can be lofted."""
    k, s, w = zk(x)+inset, zs(x), _zw(x)
    zz = [k+(w-k)*i/10 for i in range(0, 11)]+[w+(s-w)*i/6 for i in range(1, 7)]
    pts = [(max(y_at(x, z)-inset, 0.003), z) for z in zz]
    right = pts
    left = [(-y, z) for y, z in reversed(pts)]
    if top_extra:
        yt = pts[-1][0]
        return right+[(yt, s+top_extra), (-yt, s+top_extra)]+left
    return right+left

def stations(n=25, lo=0.0, hi=1.0):
    t = np.concatenate([np.linspace(lo, lo+0.12*(hi-lo), 6), np.linspace(lo+0.12*(hi-lo), hi-0.12*(hi-lo), n-12)[1:-1], np.linspace(hi-0.12*(hi-lo), hi, 6)])
    return np.unique(np.round(t, 5))*LOA

# NOTE: these lines are a visual / layout hull. LOA, gunwale beam, 1.75 m waterline beam and 0.42 m draft follow the simulation,
# but the hull is fuller than the simulation's (about 1.9 m3 displaced at 420 mm against 1.51 m3 for 1,508 kg).
# Replace with surveyed lines of the real boat before any stability or resistance work.
