"""Draws docs/model-diagram.png: the star schema, in the same blueprint style as the report."""
import os, sys, cairo
sys.path.insert(0, os.path.dirname(__file__))
sys.argv = sys.argv[:1] + ["/tmp/icons/node_modules/lucide-static/icons"]
import render_backgrounds as R
from design import C
W, H, S = 1200, 640, 2
surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W * S, H * S); c = cairo.Context(surf); c.scale(S, S)
c.set_source_rgba(*R.rgb(C["bg"])); c.paint()
for x in range(0, W, 16): R.line(c, x + .5, 0, x + .5, H, C["grid"], .16 if x % 80 else .32, .5)
for y in range(0, H, 16): R.line(c, 0, y + .5, W, y + .5, C["grid"], .16 if y % 80 else .32, .5)
T = {  # name: (x, y, w, colour, rows)
 "Sales": (450, 200, 300, C["amber"], ["Date", "RegionKey", "Class", "City · CityEn · District", "Props", "Price", "Area", "PricePerM2"]),
 "Date": (80, 90, 240, C["cyan"], ["Date (key)", "Year · Year Label", "Quarter · QuarterKey", "Is Full Year"]),
 "Regions": (880, 90, 260, C["cyan"], ["RegionKey (key)", "Region · RegionAr", "Capital · Latitude · Longitude", "IncomeSaudi · IncomeAll"]),
 "Class": (880, 420, 260, C["cyan"], ["Class (key)", "ClassOrder"]),
 "CleaningLog": (80, 400, 240, C["muted"], ["Step · StepName", "RowsBefore · RowsRemoved", "RowsAfter · Reason"]),
 "QuarterCoverage": (80, 530, 240, C["muted"], ["Quarter · QuarterKey", "RowsPublished · RowsUsed", "Status"]),
 "_Measures": (450, 520, 300, C["mint"], ["39 measures in 6 folders"]),
}
pos = {}
for n, (x, y, w, col, rows) in T.items():
    h = 30 + 18 * len(rows) + 8
    R.box(c, x, y, w, h, col, .9, 1.2, fill=C["bg2"], fa=.9); R.corners(c, x, y, w, h, col)
    R.mono_sb(c, n.upper(), x + 12, y + 20, 11, col, spacing=.4)
    R.line(c, x + 10, y + 28, x + w - 10, y + 28, col, .6, .7)
    for i, r in enumerate(rows): R.mono(c, r, x + 12, y + 46 + 18 * i, 9.5, C["soft"])
    pos[n] = (x, y, w, h)
def link(a, b, label):
    ax, ay, aw, ah = pos[a]; bx, by, bw, bh = pos[b]
    p0 = (ax if bx < ax else ax + aw, ay + ah / 2); p1 = (bx + bw if bx < ax else bx, by + bh / 2)
    R.line(c, *p0, *p1, C["frame"], .9, 1.2, dash=[5, 3])
    R.mono(c, "*", p0[0] + (-10 if bx < ax else 6), p0[1] - 5, 11, C["amber"]); R.mono(c, "1", p1[0] + (6 if bx < ax else -12), p1[1] - 5, 10, C["cyan"])
    R.mono(c, label, (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 - 7, 8.5, C["muted"], anchor="center")
link("Sales", "Date", "Date"); link("Sales", "Regions", "RegionKey"); link("Sales", "Class", "Class")
R.mono_sb(c, "SAUDI REAL ESTATE MARKET · DATA MODEL", 80, 50, 14, C["text"], spacing=.4)
R.mono(c, "Star schema: one fact table (1.35M deals) and three dimensions. Grey tables stand alone and feed the data-quality page.", 80, 70, 9, C["muted"])
surf.write_to_png(os.path.join(os.path.dirname(__file__), "..", "docs", "model-diagram.png"))
print("ok")
