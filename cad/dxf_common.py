"""Small drawing toolkit on top of ezdxf: A3 sheet at a chosen scale, dimensions, title block, PDF export."""
import math, ezdxf
from ezdxf import units
from ezdxf.enums import TextEntityAlignment as TA
from ezdxf.addons.drawing import Frontend, RenderContext, layout
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf.addons.drawing.config import Configuration, LineweightPolicy
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

W, H = 420.0, 297.0      # A3 landscape, paper mm
LAYERS = {  # name: (aci colour, lineweight 1/100 mm, linetype)
    "OUTLINE": (250, 50, "Continuous"), "THIN": (8, 18, "Continuous"), "HIDDEN": (8, 18, "DASHED"),
    "CENTER": (1, 18, "CENTER"), "DIM": (3, 18, "Continuous"), "TEXT": (250, 18, "Continuous"),
    "CONCRETE": (8, 25, "Continuous"), "STEEL": (5, 35, "Continuous"), "PV": (5, 50, "Continuous"),
    "PVCELL": (150, 18, "Continuous"), "SUN": (30, 35, "DASHED"), "SHADOW": (30, 18, "Continuous"),
    "BOAT_HULL": (250, 50, "Continuous"), "BOAT_EQUIP": (4, 35, "Continuous"), "BOAT_CABLE": (1, 25, "Continuous"),
    "BATTERY": (2, 35, "Continuous"), "ELECTRIC": (6, 35, "Continuous"), "EXISTING": (8, 25, "DASHED"),
    "FRAME": (250, 70, "Continuous"), "TITLE": (250, 35, "Continuous")}

class Sheet:
    def __init__(self, scale, number, title, subtitle=""):
        self.S = float(scale); self.number = number; self.title = title; self.subtitle = subtitle
        self.doc = ezdxf.new("R2018", setup=True); self.doc.units = units.MM
        for n, (c, lw, lt) in LAYERS.items():
            self.doc.layers.add(n, color=c, lineweight=lw, linetype=lt)
        self.doc.header["$LTSCALE"] = self.S*0.6
        self.msp = self.doc.modelspace()
        ds = self.doc.dimstyles.duplicate_entry("EZDXF", "SG")
        ds.dxf.dimscale = self.S; ds.dxf.dimtxt = 2.5; ds.dxf.dimasz = 2.2; ds.dxf.dimexe = 1.2; ds.dxf.dimexo = 1.0
        ds.dxf.dimgap = 0.8; ds.dxf.dimtad = 1; ds.dxf.dimdec = 0; ds.dxf.dimzin = 8; ds.dxf.dimlfac = 1.0; ds.dxf.dimclrd = 3; ds.dxf.dimclre = 3; ds.dxf.dimclrt = 250
        ds.dxf.dimblk = ""   # closed filled arrows
        self.frame()
    # ----- geometry helpers (world mm)
    def line(self, p, q, layer="OUTLINE"): return self.msp.add_line(p, q, dxfattribs={"layer": layer})
    def poly(self, pts, layer="OUTLINE", close=True): return self.msp.add_lwpolyline(pts, close=close, dxfattribs={"layer": layer})
    def rect(self, x, y, w, h, layer="OUTLINE"): return self.poly([(x, y), (x+w, y), (x+w, y+h), (x, y+h)], layer)
    def circle(self, c, r, layer="OUTLINE"): return self.msp.add_circle(c, r, dxfattribs={"layer": layer})
    def text(self, s, p, h=2.5, layer="TEXT", align=TA.LEFT, rot=0, bold=False):
        t = self.msp.add_text(s, height=h*self.S, rotation=rot, dxfattribs={"layer": layer, "style": "OpenSans-SemiBold" if bold else "OpenSans"})
        t.set_placement(p, align=align); return t
    def hatch(self, pts, color=8, pattern=None, scale=1.0, angle=45, layer="CONCRETE"):
        h = self.msp.add_hatch(color=color, dxfattribs={"layer": layer})
        if pattern: h.set_pattern_fill(pattern, scale=scale*self.S, angle=angle)
        else: h.set_solid_fill(color=color)
        h.paths.add_polyline_path(pts, is_closed=True); return h
    def dim(self, p1, p2, offset, angle=0, text=None, layer="DIM"):
        """Linear dimension between p1 and p2; offset moves the dimension line (perpendicular), angle 0 = horizontal, 90 = vertical."""
        if angle == 0: base = (0, (p1[1]+p2[1])/2+offset if False else None)
        if angle == 0:
            by = max(p1[1], p2[1])+offset if offset >= 0 else min(p1[1], p2[1])+offset
            d = self.msp.add_linear_dim(base=(p1[0], by), p1=p1, p2=p2, angle=0, dimstyle="SG", text=text or "<>", dxfattribs={"layer": layer})
        else:
            bx = max(p1[0], p2[0])+offset if offset >= 0 else min(p1[0], p2[0])+offset
            d = self.msp.add_linear_dim(base=(bx, p1[1]), p1=p1, p2=p2, angle=90, dimstyle="SG", text=text or "<>", dxfattribs={"layer": layer})
        d.render(); return d
    def aligned_dim(self, p1, p2, distance, text=None, layer="DIM"):
        d = self.msp.add_aligned_dim(p1=p1, p2=p2, distance=distance, dimstyle="SG", text=text or "<>", dxfattribs={"layer": layer}); d.render(); return d
    def angle_dim(self, center, p1, p2, radius, text=None, layer="DIM"):
        d = self.msp.add_angular_dim_3p(base=(center[0]+radius, center[1]+radius*0.5), center=center, p1=p1, p2=p2, dimstyle="SG", text=text or "<>", dxfattribs={"layer": layer})
        d.render(); return d
    def north_arrow(self, p, r=12):
        r *= self.S/ self.S
        R = r*self.S/2
        self.circle(p, R, "THIN"); self.poly([(p[0], p[1]+R), (p[0]-R*0.35, p[1]-R*0.6), (p[0], p[1]-R*0.25), (p[0]+R*0.35, p[1]-R*0.6)], "THIN")
        self.text("N", (p[0], p[1]+R*1.15), 3.5, align=TA.BOTTOM_CENTER, bold=True)
    # ----- frame + title block
    def frame(self):
        S = self.S; self.rect(0, 0, W*S, H*S, "THIN"); self.rect(10*S, 5*S, (W-15)*S, (H-10)*S, "FRAME")
        x0, y0 = (W-5-185)*S, 5*S
        self.rect(x0, y0, 185*S, 36*S, "TITLE")
        self.line((x0, y0+18*S), (x0+185*S, y0+18*S), "TITLE"); self.line((x0+120*S, y0), (x0+120*S, y0+18*S), "TITLE")
        self.line((x0+150*S, y0), (x0+150*S, y0+18*S), "TITLE")
        self.text("SHURJO GHAT  |  National Greenovation Challenge 2026", (x0+3*S, y0+31*S), 3.0, bold=True)
        self.text(self.title, (x0+3*S, y0+24*S), 4.2, bold=True)
        self.text(self.subtitle, (x0+3*S, y0+19.5*S), 2.4)
        self.text("Concept-level drawing. Not for construction.", (x0+3*S, y0+13*S), 2.2)
        self.text("Dimensions in mm unless stated", (x0+3*S, y0+8*S), 2.2)
        self.text("Design: Team Shurjo Ghat", (x0+3*S, y0+3*S), 2.2)
        self.text("SCALE", (x0+123*S, y0+13*S), 2.0); self.text(f"1:{int(self.S) if self.S==int(self.S) else self.S}", (x0+123*S, y0+5*S), 4.0, bold=True)
        self.text("SHEET", (x0+153*S, y0+13*S), 2.0); self.text(self.number, (x0+153*S, y0+5*S), 4.0, bold=True)
    def save(self, base):
        self.doc.saveas(base+".dxf")
        ctx = RenderContext(self.doc); fig = plt.figure(figsize=(W/25.4, H/25.4)); ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, W*self.S); ax.set_ylim(0, H*self.S); ax.set_aspect("equal"); ax.axis("off")
        cfg = Configuration(lineweight_policy=LineweightPolicy.ABSOLUTE, lineweight_scaling=1.0, background_policy=ezdxf.addons.drawing.config.BackgroundPolicy.WHITE,
                            color_policy=ezdxf.addons.drawing.config.ColorPolicy.COLOR, min_lineweight=0.12)
        Frontend(ctx, MatplotlibBackend(ax), config=cfg).draw_layout(self.msp, finalize=True)
        fig.savefig(base+".pdf"); fig.savefig(base+".png", dpi=160); plt.close(fig)
