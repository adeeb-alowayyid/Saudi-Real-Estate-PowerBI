"""
Renders the "Blueprint" page artwork (2560x1440, shown at 1280x720) and the Affordability map image.
Each page looks like a sheet of technical drawings: grid paper, a framed border with zone marks, a ruler,
numbered figures, a notes box and a title block. Fonts: IBM Plex Mono / IBM Plex Sans Arabic / Inter (OFL).
Icons: Lucide (ISC). Region boundaries: Natural Earth (public domain).
Usage: python scripts/render_backgrounds.py <lucide-icons-folder>
"""
import io, json, math, os, sys
import cairo, cairosvg
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from design import *

S = 2
HERE = os.path.dirname(os.path.abspath(__file__))
ICONS = sys.argv[1] if len(sys.argv) > 1 else "node_modules/lucide-static/icons"
OUT = os.path.join(HERE, "..", "SaudiRealEstate.Report", "StaticResources", "RegisteredResources")
AR_FONT = {"m": "IBMPlexSansArabic-Medium.ttf", "sb": "IBMPlexSansArabic-SemiBold.ttf", "b": "IBMPlexSansArabic-Bold.ttf"}
CHECK = []

def rgb(h, a=1.0):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)

def font(c, fam, size, bold=False):
    c.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)

def text(c, s, x, y, size, color, fam="Inter", bold=False, anchor="left", alpha=1.0, spacing=0.0):
    font(c, fam, size, bold)
    w = sum(c.text_extents(ch).x_advance + spacing for ch in s) if spacing else c.text_extents(s).x_advance
    cx = x - (w / 2 if anchor == "center" else w if anchor == "right" else 0)
    c.set_source_rgba(*rgb(color, alpha))
    if spacing:
        for ch in s:
            c.move_to(cx, y); c.show_text(ch); cx += c.text_extents(ch).x_advance + spacing
    else:
        c.move_to(cx, y); c.show_text(s)
    return w

mono = lambda c, s, x, y, size, color, **k: text(c, s, x, y, size, color, fam="IBM Plex Mono", **k)
mono_sb = lambda c, s, x, y, size, color, **k: text(c, s, x, y, size, color, fam="IBM Plex Mono SemiBold", **k)

_f = {}
def ar(c, s, x, y, size, color, weight="m", anchor="right", alpha=1.0):
    key = (weight, size)
    if key not in _f:
        _f[key] = ImageFont.truetype(os.path.join(HERE, "assets", "fonts", AR_FONT[weight]), int(round(size * S)), layout_engine=ImageFont.Layout.RAQM)
    f = _f[key]
    l, t, r, b = f.getbbox(s, direction="rtl", language="ar", anchor="ls")
    wd = (r - l) / S
    img = Image.new("RGBA", (r - l + 4, b - t + 4), (0, 0, 0, 0))
    rr, gg, bb, _ = (int(v * 255) for v in rgb(color))
    ImageDraw.Draw(img).text((-l + 2, -t + 2), s, font=f, fill=(rr, gg, bb, int(255 * alpha)), direction="rtl", language="ar", anchor="ls")
    buf = io.BytesIO(); img.save(buf, "PNG"); buf.seek(0)
    surf = cairo.ImageSurface.create_from_png(buf)
    xl = x - wd if anchor == "right" else x - wd / 2 if anchor == "center" else x
    c.save(); c.scale(1 / S, 1 / S); c.set_source_surface(surf, (xl - 2 / S) * S, (y + t / S - 2 / S) * S); c.paint(); c.restore()
    return wd

_i = {}
def icon(c, name, x, y, size, color, stroke=2.0):
    key = (name, size, color)
    if key not in _i:
        svg = open(os.path.join(ICONS, name + ".svg")).read().replace("currentColor", color).replace('stroke-width="2"', f'stroke-width="{stroke}"')
        _i[key] = cairo.ImageSurface.create_from_png(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), output_width=int(size * S), output_height=int(size * S))))
    c.save(); c.scale(1 / S, 1 / S); c.set_source_surface(_i[key], x * S, y * S); c.paint(); c.restore()

def gap(label, a_end, b_start, pad=8):
    if a_end + pad > b_start: CHECK.append((label, round(a_end + pad - b_start, 1)))

def line(c, x0, y0, x1, y1, color, a=1.0, w=1.0, dash=None):
    c.save(); c.set_source_rgba(*rgb(color, a)); c.set_line_width(w)
    if dash: c.set_dash(dash)
    c.move_to(x0, y0); c.line_to(x1, y1); c.stroke(); c.restore()

def box(c, x, y, w, h, color, a=1.0, lw=1.0, fill=None, fa=1.0):
    c.rectangle(x, y, w, h)
    if fill: c.set_source_rgba(*rgb(fill, fa)); c.fill_preserve()
    c.set_source_rgba(*rgb(color, a)); c.set_line_width(lw); c.stroke()

def corners(c, x, y, w, h, color, L=9, lw=1.8):
    c.save(); c.set_source_rgba(*rgb(color)); c.set_line_width(lw)
    for cx, cy, dx, dy in ((x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)):
        c.move_to(cx + dx * L, cy); c.line_to(cx, cy); c.line_to(cx, cy + dy * L)
    c.stroke(); c.restore()

# ---------- sheet furniture ----------
def paper(c):
    c.set_source_rgba(*rgb(C["bg"])); c.paint()
    g = cairo.RadialGradient(W * 0.55, H * 0.45, 50, W * 0.55, H * 0.45, W * 0.8)
    g.add_color_stop_rgba(0, *rgb("#12345C", 0.9)); g.add_color_stop_rgba(1, *rgb(C["bg"], 0))
    c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
    for x in range(0, W, 16): line(c, x + .5, 0, x + .5, H, C["grid"], .16 if x % 80 else .32, .5 if x % 80 else .8)
    for y in range(0, H, 16): line(c, 0, y + .5, W, y + .5, C["grid"], .16 if y % 80 else .32, .5 if y % 80 else .8)

def frame(c):
    box(c, 5, 5, W - 10, H - 10, C["frame"], .85, 1.3)
    box(c, 13, 13, W - 26, H - 26, C["frame"], .55, .7)
    for i in range(8):  # zone marks 1-8 across, A-D down
        x = 13 + (W - 26) * (i + .5) / 8
        for y in (11.5, H - 6.5):
            mono(c, str(i + 1), x, y, 6.5, C["muted"], anchor="center")
        if i: line(c, 13 + (W - 26) * i / 8, 5, 13 + (W - 26) * i / 8, 13, C["frame"], .55, .6); line(c, 13 + (W - 26) * i / 8, H - 13, 13 + (W - 26) * i / 8, H - 5, C["frame"], .55, .6)
    for j, L in enumerate("ABCD"):
        y = 13 + (H - 26) * (j + .5) / 4 + 2.5
        mono(c, L, 9, y, 6.5, C["muted"], anchor="center"); mono(c, L, W - 9, y, 6.5, C["muted"], anchor="center")

def logo(c, x, y, s=30):
    """Isometric wireframe of a building, as on an architect's sheet."""
    c.save(); c.translate(x, y); c.set_line_width(1.3); c.set_line_join(cairo.LINE_JOIN_ROUND)
    P = lambda a, b, z: (s * .5 + (a - b) * s * .26, s * .62 + (a + b) * s * .15 - z * s * .52)
    def poly(pts, col, a):
        c.move_to(*P(*pts[0]))
        for p in pts[1:]: c.line_to(*P(*p))
        c.close_path(); c.set_source_rgba(*rgb(col, a))
    poly([(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], C["cyan"], .25); c.fill()
    poly([(0, 0, 0), (0, 1, 0), (0, 1, 1), (0, 0, 1)], C["cyan"], .12); c.fill()
    for pts in ([(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], [(0, 0, 0), (0, 1, 0), (0, 1, 1), (0, 0, 1)],
                [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]):
        poly(pts, C["frame"], 1); c.stroke()
    for z in (.33, .66):
        c.move_to(*P(0, 0, z)); c.line_to(*P(1, 0, z)); c.move_to(*P(0, 0, z)); c.line_to(*P(0, 1, z))
    c.set_source_rgba(*rgb(C["frame"], .6)); c.set_line_width(.7); c.stroke()
    c.move_to(*P(.5, 0, 1)); c.line_to(*P(.5, 0, 1.35)); c.set_source_rgba(*rgb(C["amber"])); c.set_line_width(1.4); c.stroke()
    c.restore()

def north(c, cx, cy, r=13):
    c.new_path(); c.arc(cx, cy, r, 0, 2 * math.pi); c.set_source_rgba(*rgb(C["frame"], .7)); c.set_line_width(.8); c.stroke()
    c.move_to(cx, cy - r + 2); c.line_to(cx + 4.5, cy + 5); c.line_to(cx, cy + 2); c.close_path(); c.set_source_rgba(*rgb(C["amber"])); c.fill()
    c.move_to(cx, cy - r + 2); c.line_to(cx - 4.5, cy + 5); c.line_to(cx, cy + 2); c.close_path(); c.set_source_rgba(*rgb(C["frame"], .8)); c.set_line_width(.8); c.stroke()
    mono_sb(c, "N", cx, cy - r - 3, 7.5, C["text"], anchor="center")

def ruler(c, y):
    line(c, X0, y, X1, y, C["frame"], .7, .8)
    for i, x in enumerate(range(X0, X1 + 1, 8)):
        line(c, x, y, x, y + (5 if i % 10 == 0 else 2.5), C["frame"], .6, .6)

def figure(c, bx, spec):
    x, y, w, h = bx
    box(c, x, y, w, h, C["line"], .75, .9, fill=C["bg2"], fa=.62)
    corners(c, x, y, w, h, C["frame"])
    c.rectangle(x + 10, y + 10, 50, 16); c.set_source_rgba(*rgb(C["amber"])); c.fill()
    mono_sb(c, "FIG." + spec["fig"], x + 35, y + 21.5, 8.5, C["bg"], anchor="center")
    icon(c, spec["icon"], x + 68, y + 10.5, 14, C["soft"], 2)
    ew = text(c, spec["title"], x + 88, y + 22.5, 12, C["text"], bold=True)
    aw = ar(c, spec["ar"], x + w - 12, y + 23, 11, C["soft"], alpha=.85)
    gap("fig " + spec["fig"], x + 88 + ew, x + w - 12 - aw, 12)
    line(c, x + 10, y + FIG_HEAD, x + w - 10, y + FIG_HEAD, C["line"], .7, .7, dash=[3, 3])

def kpi(c, bx, spec):
    x, y, w, h = bx
    m, en, arl, ic, tone = spec
    box(c, x, y, w, h, C["line"], .75, .9, fill=C["bg2"], fa=.55)
    corners(c, x, y, w, h, TONES[tone], L=7, lw=1.6)
    icon(c, ic, x + 10, y + 9, 11, TONES[tone], 2.2)
    lw = mono_sb(c, en, x + 26, y + 18, 7.6, C["muted"], spacing=.3)
    gap("kpi " + en, x + 26 + lw, x + w - 6, 0)
    line(c, x + 10, y + h - 20, x + w - 10, y + h - 20, C["line"], .45, .6, dash=[2, 3])
    ar(c, arl, x + w - 10, y + h - 7, 10, TONES[tone], alpha=.95)

def render_map(bx):
    lon0, lon1, lat0, lat1, iw, ih = map_extent(bx)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, iw * S, ih * S); c = cairo.Context(surf); c.scale(S, S)
    P = lambda lo, la: ((lo - lon0) / (lon1 - lon0) * iw, (lat1 - la) / (lat1 - lat0) * ih)
    feats = json.load(open(os.path.join(HERE, "assets", "sau_adm1.geojson")))["features"]
    def rings(f):
        g = f["geometry"]
        for poly in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]): yield poly[0]
    def path(r):
        for i, (lo, la) in enumerate(r): (c.move_to if i == 0 else c.line_to)(*P(lo, la))
        c.close_path()
    for f in feats:
        for r in rings(f): path(r)
    c.save(); c.clip_preserve()
    c.set_source_rgba(*rgb("#14406E", .55)); c.fill()
    for k in range(-ih, iw + ih, 7):  # hatch
        c.move_to(k, 0); c.line_to(k + ih, ih)
    c.set_source_rgba(*rgb(C["frame"], .10)); c.set_line_width(.6); c.stroke(); c.restore()
    for f in feats:
        for r in rings(f): path(r)
        c.set_source_rgba(*rgb(C["cyan"], .45)); c.set_line_width(.7); c.set_dash([2.5, 2]); c.stroke()
    c.set_dash([])
    for f in feats:
        for r in rings(f): path(r)
    c.set_source_rgba(*rgb(C["frame"], .9)); c.set_line_width(1.3); c.stroke()
    # graticule labels
    for lo in range(36, 56, 4):
        x, _ = P(lo, 0); line(c, x, ih - 6, x, ih, C["frame"], .6, .6); mono(c, f"{lo}°E", x, ih - 9, 6.5, C["muted"], anchor="center")
    for la in range(16, 33, 4):
        _, y = P(0, la); line(c, 0, y, 6, y, C["frame"], .6, .6); mono(c, f"{la}°N", 9, y + 2.3, 6.5, C["muted"])
    north(c, iw - 26, 30)
    os.makedirs(OUT, exist_ok=True); surf.write_to_png(os.path.join(OUT, "map_regions.png"))

def render_page(pi, pg):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W * S, H * S); c = cairo.Context(surf); c.scale(S, S)
    paper(c); frame(c)
    # header
    logo(c, X0, 16, 30)
    tw = mono_sb(c, "SAUDI REAL ESTATE MARKET", X0 + 40, 33, 14, C["text"], spacing=.4)
    ar(c, "سوق العقار السعودي", X0 + 40 + tw + 12, 33, 12.5, C["amber"], "sb", anchor="left")
    mono(c, "2020 – 2026 · MINISTRY OF JUSTICE OPEN DATA · 1.35M DEALS", X0 + 40, 46, 7.5, C["muted"], spacing=.3)
    for i, ((x, y, w, h), (n, en, _a)) in enumerate(zip(nav_boxes(), NAV)):
        act = i == pi
        box(c, x, y, w, h, C["amber"] if act else C["line"], 1 if act else .8, .9, fill=C["amber"] if act else C["bg2"], fa=1 if act else .6)
        mono_sb(c, n, x + 9, y + 18, 8.5, C["bg"] if act else C["amber"])
        tw2 = mono_sb(c, en, x + 27, y + 18, 9, C["bg"] if act else C["soft"], spacing=.3)
        gap("nav " + en, x + 27 + tw2, x + w - 4, 0)
    ruler(c, 55)
    # title row
    sl = slicer_boxes(pg["slicers"])
    right = (sl[0][0][0] - 16) if sl else 984
    ew = text(c, pg["title"], X0, 84, 21, C["text"], bold=True)
    aw = ar(c, pg["title_ar"], right, 84, 14, C["amber"], "sb")
    gap("title", X0 + ew, right - aw, 16)
    sw = text(c, pg["sub"], X0, 105, 11, C["soft"])
    gap("sub", X0 + sw, right, 0)
    for (x, y, w, h), (k, *_r) in sl:
        box(c, x, y, w, h, C["line"], .8, .9, fill=C["bg2"], fa=.75); corners(c, x, y, w, h, C["frame"], L=6, lw=1.3)
        mono_sb(c, k, x + 9, y + 13, 7.5, C["muted"], spacing=.4)
        ar(c, {"YEARS": "السنوات", "REGION": "المنطقة"}[k], x + w - 9, y + 13.5, 9.5, C["amber"])
    if not sl:
        box(c, 1000, TITLE_Y, X1 - 1000, TITLE_H, C["line"], .8, .9, fill=C["bg2"], fa=.75); corners(c, 1000, TITLE_Y, X1 - 1000, TITLE_H, C["frame"], L=6, lw=1.3)
        mono_sb(c, "PIPELINE", 1009, TITLE_Y + 13, 7.5, C["muted"], spacing=.4)
        pw = mono_sb(c, "25 files → clean.py → parquet", 1009, TITLE_Y + 32, 9, C["soft"])
        gap("pipeline", 1009 + pw, X1, 4)
        mono(c, "each step in cleaning_log.csv", 1009, TITLE_Y + 48, 8, C["muted"])
    # KPIs and figures
    for bx, spec in zip(kpi_boxes(len(pg["kpis"])), pg["kpis"]): kpi(c, bx, spec)
    boxes = split(X0, CH_Y, X1 - X0, CH_H, [ch["w"] for ch in pg["charts"]])
    for bx, spec in zip(boxes, pg["charts"]): figure(c, bx, spec)
    # notes
    nx, nw = X0, X1 - TB_W - 12 - X0
    box(c, nx, FOOT_Y, nw, FOOT_H, C["line"], .75, .9, fill=C["bg2"], fa=.55)
    mono_sb(c, "NOTES", nx + 12, FOOT_Y + 17, 8, C["amber"], spacing=.5)
    ar(c, "ملاحظات", nx + nw - 12, FOOT_Y + 17.5, 9.5, C["amber"])
    for k, n in enumerate(pg["notes"]):
        mono(c, f"{k + 1}.", nx + 12, FOOT_Y + 38 + k * 18, 8.6, C["amber"])
        ww = mono(c, n, nx + 30, FOOT_Y + 38 + k * 18, 8.6, C["soft"])
        gap(f"note {pi}.{k}", nx + 30 + ww, nx + nw, 8)
    # title block
    tx, ty, tw3, th = X1 - TB_W, FOOT_Y, TB_W, FOOT_H
    box(c, tx, ty, tw3, th, C["frame"], .9, 1.1, fill=C["bg2"], fa=.75)
    cx = tx + tw3 - 96
    line(c, cx, ty, cx, ty + th, C["frame"], .6, .7)
    for yy in (ty + 30, ty + 62): line(c, tx, yy, tx + tw3, yy, C["frame"], .6, .7)
    mono(c, "PROJECT", tx + 8, ty + 11, 6.5, C["muted"], spacing=.4)
    mono_sb(c, "Saudi real estate market 2020–26", tx + 8, ty + 24, 9, C["text"])
    mono(c, "SHEET", tx + 8, ty + 41, 6.5, C["muted"], spacing=.4)
    sw2 = mono_sb(c, NAV[pi][1], tx + 8, ty + 55, 10.5, C["amber"], spacing=.3)
    ar(c, NAV[pi][2], cx - 8, ty + 55, 11, C["soft"], "sb")
    mono(c, "SOURCE", tx + 8, ty + 73, 6.5, C["muted"], spacing=.4)
    mono(c, "MOJ open data · GASTAT HIES 2023", tx + 8, ty + 86, 8.2, C["soft"])
    north(c, cx + 48, ty + 19, 9)
    mono(c, "SHEET No.", cx + 8, ty + 41, 6.5, C["muted"], spacing=.4)
    mono_sb(c, f"{pi + 1:02d} / {len(PAGES):02d}", cx + 48, ty + 56, 12, C["text"], anchor="center")
    mono(c, "DRAWN BY", cx + 8, ty + 73, 6.5, C["muted"], spacing=.4)
    mono_sb(c, "A. ALOWAYYID", cx + 8, ty + 86, 8, C["soft"])
    os.makedirs(OUT, exist_ok=True)
    fn = f"bg_{pi + 1}_{pg['key']}.png"; surf.write_to_png(os.path.join(OUT, fn))
    if pg["key"] == "affordability": render_map(boxes[0])
    return fn

if __name__ == "__main__":
    if os.path.isdir(OUT):
        for f in os.listdir(OUT):
            if f.startswith(("bg_", "map_")): os.remove(os.path.join(OUT, f))
    print([render_page(i, p) for i, p in enumerate(PAGES)])
    if CHECK: print("TEXT OVERLAPS:", CHECK); sys.exit(1)
