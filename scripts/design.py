"""
"Blueprint" layout + page specs for the Saudi Real Estate Market report.
Each page is drawn like a sheet of technical drawings: grid paper, a framed border with zone marks,
numbered figures, a notes box and a title block. render_backgrounds.py draws it; build_report.py places the visuals.
"""
import math
W, H = 1280, 720
C = {"bg": "#0B2340", "bg2": "#0E2A4B", "grid": "#2E5A87", "line": "#5F8FC0", "frame": "#9CC3EA",
     "text": "#E8F1FA", "muted": "#8FA9C4", "soft": "#C5D7EA",
     "amber": "#F5A623", "cyan": "#4FC3F7", "coral": "#FF6B6B", "mint": "#7BD389", "lilac": "#B39DDB"}
DATA_COLORS = [C["cyan"], C["amber"], C["mint"], C["coral"], C["lilac"], "#FFD166", "#90A4AE", "#80DEEA"]
DEALS, PRICE = C["cyan"], C["amber"]

X0, X1 = 24, 1256
HEAD_Y, HEAD_H = 16, 36
TITLE_Y, TITLE_H = 60, 58
BODY_Y, BODY_Y1 = 128, 604
KPI_H = 78
CH_Y = BODY_Y + KPI_H + 12
CH_H = BODY_Y1 - CH_Y
FOOT_Y, FOOT_H = 614, 92
TB_W = 354
GAP = 12
FIG_HEAD = 34

def split(x, y, w, h, weights, gap=GAP):
    tot = w - gap * (len(weights) - 1); out = []
    for wt in weights:
        ww = tot * wt / sum(weights); out.append((x, y, ww, h)); x += ww + gap
    return out

def kpi_boxes(n):
    return split(X0, BODY_Y, X1 - X0, KPI_H, [1] * n, 10)

NAV = [("01", "OVERVIEW", "نظرة عامة"), ("02", "PRICES", "الأسعار"), ("03", "AFFORDABILITY", "القدرة على الشراء"),
       ("04", "RIYADH", "الرياض"), ("05", "DATA QUALITY", "جودة البيانات")]
NAV_W = [108, 96, 140, 92, 134]
NAV_Y, NAV_H = 20, 28
def nav_boxes():
    out, x = [], X1
    for w in reversed(NAV_W):
        x -= w; out.insert(0, (x, NAV_Y, w, NAV_H)); x -= 6
    return out

SLICERS = [("YEARS", "Date", "Year", 262, "Between"), ("REGION", "Regions", "Region", 170, "Dropdown")]
def slicer_boxes(keys):
    out, x = [], X1
    for k in reversed(keys):
        sl = [s for s in SLICERS if s[0] == k][0]
        x -= sl[3]; out.insert(0, ((x, TITLE_Y, sl[3], TITLE_H), sl)); x -= 10
    return out

YL = ("Date", "Year Label")
QL = ("Date", "Quarter")
RG = ("Regions", "Region")

# map: plate carree extent for the Affordability bubble map
def map_extent(box):
    x, y, w, h = box
    iw, ih = w - 16, h - FIG_HEAD - 8
    lon0, lon1 = 33.8, 56.2
    ppl = iw / (lon1 - lon0); ppa = ppl / math.cos(math.radians(24.2))
    span = ih / ppa; mid = 23.9
    return lon0, lon1, mid - span / 2, mid + span / 2, int(iw), int(ih)

PAGES = [
 dict(key="overview", slicers=["YEARS", "REGION"],
      title="1.35 million deals, one clear trend", title_ar="١٫٣٥ مليون صفقة واتجاه واحد واضح",
      sub="What happened to Saudi property sales between 2020 and 2026?",
      kpis=[("Deals", "DEALS", "عدد الصفقات", "file-text", "cyan"),
            ("Deal Value (bn)", "VALUE · BN SAR", "قيمة الصفقات بالمليار", "banknote", "mint"),
            ("Price per m² (Latest Full Year)", "PRICE / M² · LATEST YEAR", "سعر المتر السكني", "ruler", "amber"),
            ("Price per m² Growth %", "PRICE / M² · CHANGE", "تغير سعر المتر", "trending-up", "amber"),
            ("Deals Change vs Peak %", "DEALS / QTR · VS PEAK", "الصفقات مقارنة بالذروة", "trending-down", "coral")],
      charts=[dict(w=0.62, fig="01", title="Deals per quarter and residential price per m²", ar="الصفقات وسعر المتر كل ربع",
                   icon="chart-column", type="lineClusteredColumnComboChart", cat=QL, cols=["Deals"], lines=["Median Price per m²"],
                   sort=("col", "Date", "Quarter", "Ascending")),
              dict(w=0.38, fig="02", title="Deal value by region, bn SAR", ar="قيمة الصفقات حسب المنطقة", icon="chart-bar",
                   type="clusteredBarChart", cat=RG, ys=["Deal Value (bn)"], sort=("measure", "Deal Value (bn)", "Descending"), fill=C["mint"])],
      notes=["Prices are the median SAR per m² of residential deals.",
             "2025 Q2 is missing from the open data; per-quarter averages skip it.",
             "2026 has Q1 only and is left out of year-on-year comparisons."]),
 dict(key="prices", slicers=["YEARS", "REGION"],
      title="Prices nearly tripled while deals fell", title_ar="الأسعار تضاعفت تقريبًا ثلاث مرات والصفقات نزلت",
      sub="Did prices follow demand, or move away from it?",
      kpis=[("Price per m² (Start Year)", "PRICE / M² · FIRST YEAR", "سعر المتر في أول سنة", "ruler", "muted"),
            ("Price per m² (Latest Full Year)", "PRICE / M² · LATEST YEAR", "سعر المتر في آخر سنة", "ruler", "amber"),
            ("Price Multiple", "TIMES HIGHER", "عدد مرات الارتفاع", "x", "amber"),
            ("Deals Change vs Peak %", "DEALS / QTR · VS PEAK", "الصفقات مقارنة بالذروة", "trending-down", "coral")],
      charts=[dict(w=0.56, fig="03", title="Deals per quarter fell as the price per m² climbed", ar="الصفقات تنزل والسعر يرتفع",
                   icon="chart-column", type="lineClusteredColumnComboChart", cat=YL, cols=["Deals per Quarter"], lines=["Median Price per m²"],
                   sort=("col", "Date", "Year Label", "Ascending"), vfilter=[("Date", "Is Full Year", ["true"], False)]),
              dict(w=0.44, fig="04", title="Change in price per m², first to latest year", ar="تغير سعر المتر حسب المنطقة",
                   icon="chart-bar", type="clusteredBarChart", cat=RG, ys=["Price per m² Growth %"], sort=("measure", "Price per m² Growth %", "Descending"),
                   fill=C["amber"])],
      notes=["Deals are averaged per quarter with data, so the missing 2025 Q2 does not look like a slump.",
             "Growth compares the first selected year with the latest full year (2026 has Q1 only).",
             "The deals mix plots of land and built homes; the open data does not split them after 2023 Q3."]),
 dict(key="affordability", slicers=["YEARS"],
      title="A home now costs more years of income", title_ar="البيت صار يكلّف سنوات أكثر من الدخل",
      sub="How many years of a Saudi household's income does a typical residential deal cost?",
      kpis=[("Household Income (Monthly)", "HOUSEHOLD INCOME · MONTHLY", "دخل الأسرة الشهري", "wallet", "mint"),
            ("Years of Income (Start Year)", "YEARS OF INCOME · FIRST YEAR", "سنوات الدخل في أول سنة", "hourglass", "muted"),
            ("Years of Income (Latest Full Year)", "YEARS OF INCOME · LATEST", "سنوات الدخل في آخر سنة", "hourglass", "amber"),
            ("Years of Income Change", "EXTRA YEARS NEEDED", "سنوات إضافية", "trending-up", "coral")],
      charts=[dict(w=0.47, fig="05", title="Years of income, latest full year", ar="سنوات الدخل حسب المنطقة", icon="map",
                   type="scatterChart"),
              dict(w=0.53, fig="06", title="Years of income: first year vs latest full year", ar="المقارنة بين أول سنة وآخر سنة",
                   icon="chart-bar", type="clusteredBarChart", cat=RG, ys=["Years of Income (Start Year)", "Years of Income (Latest Full Year)"],
                   sort=("measure", "Years of Income (Latest Full Year)", "Descending"),
                   colors={"Years of Income (Start Year)": C["muted"], "Years of Income (Latest Full Year)": C["amber"]})],
      notes=["Years of income = median residential deal price ÷ 12 months of median Saudi household income.",
             "Income is the 2023 GASTAT survey value for each region, held constant so only prices move.",
             "Most deals are plots of land, so a finished home costs more than these figures show."]),
 dict(key="riyadh", slicers=["YEARS"], filter=("Regions", "Region", "Riyadh"),
      title="Riyadh after the March 2025 measures", title_ar="الرياض بعد قرارات مارس 2025",
      sub="Land released north of Riyadh, a 10% white land fee and a five-year rent freeze. What changed?",
      kpis=[("Peak Quarter Deals", "DEALS · PEAK QUARTER", "الصفقات في ربع الذروة", "chart-no-axes-column-increasing", "cyan"),
            ("Latest Quarter Deals", "DEALS · LATEST QUARTER", "الصفقات في آخر ربع", "calendar", "cyan"),
            ("Deals Change from Peak Quarter %", "DEALS · VS PEAK", "تغير الصفقات", "trending-down", "coral"),
            ("Price Change from Peak Quarter %", "PRICE / M² · VS PEAK", "تغير سعر المتر", "trending-down", "amber"),
            ("Latest Quarter Share of Kingdom %", "SHARE OF KINGDOM DEALS", "حصة الرياض من الصفقات", "pie-chart", "mint")],
      charts=[dict(w=0.6, fig="07", title="Riyadh deals and price per m² by quarter", ar="صفقات الرياض وسعر المتر",
                   icon="chart-column", type="lineClusteredColumnComboChart", cat=QL, cols=["Deals"], lines=["Median Price per m²"],
                   sort=("col", "Date", "Quarter", "Ascending")),
              dict(w=0.4, fig="08", title="Busiest Riyadh districts", ar="أكثر أحياء الرياض صفقات", icon="table",
                   type="tableEx", cols=[(("Sales", "District"), "District · الحي")],
                   values=[("Deals", "Deals"), ("Median Price per m²", "Price / m²"), ("Price per m² Growth %", "Change")],
                   sort=("measure", "Deals", "Descending"), vfilter=[("Sales", "District", ["'غير محدد'"], True)])],
      notes=["Directives of 29 March 2025: plots at up to 1,500 SAR/m² north of Riyadh and a higher white land fee.",
             "The five-year Riyadh rent freeze took effect on 25 September 2025.",
             "This page is filtered to Riyadh region; the share card compares it with the whole Kingdom."]),
 dict(key="quality", slicers=[],
      title="Before any chart: cleaning the open data", title_ar="قبل أي رسم: تنظيف البيانات المفتوحة",
      sub="What was wrong with the published files, and what was done about it?",
      kpis=[("Raw Rows", "RAW ROWS", "السجلات الخام", "database", "muted"),
            ("Rows Removed", "ROWS REMOVED", "السجلات المحذوفة", "trash-2", "coral"),
            ("Clean Rows", "CLEAN ROWS", "السجلات النظيفة", "circle-check", "mint"),
            ("Missing Quarters", "QUARTERS MISSING", "أرباع ناقصة", "calendar-x", "amber"),
            ("Region Spellings", "REGION NAMES FIXED", "أسماء المناطق", "spell-check", "cyan")],
      charts=[dict(w=0.46, fig="09", title="Rows removed at each cleaning step", ar="السجلات المحذوفة في كل خطوة",
                   icon="filter", type="clusteredBarChart", cat=("CleaningLog", "StepName"), ys=["Rows Removed"],
                   sort=("col", "CleaningLog", "StepName", "Ascending"), fill=C["coral"]),
              dict(w=0.54, fig="10", title="Rows published vs rows used, by quarterly file", ar="المنشور مقابل المستخدم كل ربع",
                   icon="chart-column", type="clusteredColumnChart", cat=("QuarterCoverage", "Quarter"), ys=["Rows Published", "Rows Used"],
                   sort=("col", "QuarterCoverage", "Quarter", "Ascending"),
                   colors={"Rows Published": C["muted"], "Rows Used": C["cyan"]})],
      notes=["The file published as 2025 Q2 repeats 2024 Q2: every deal in it is dated April to June 2024.",
             "15,277 deals at exactly 5,000 SAR, the file's floor, were treated as nominal transfers.",
             "Price per m² outliers were trimmed at the 1st and 99th percentile within region, class and year."]),
]
TONES = {k: C[k] for k in ("cyan", "amber", "coral", "mint", "muted")}
