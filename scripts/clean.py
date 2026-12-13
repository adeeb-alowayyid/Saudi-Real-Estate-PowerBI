"""
Cleans the Ministry of Justice real estate sales (2020 Q1 - 2026 Q1) and writes the model's data files.

Every step is logged with the rows it removed (data/cleaning_log.csv) so the report can show the cleaning funnel.
Source: Ministry of Justice open data via the Saudi Open Data Portal (KSA Open Data License), as consolidated in
github.com/civillizard/Saudi-Real-Estate-Data. Household income: GASTAT Household Income and Expenditure Survey 2023 (KAPSARC).
"""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from load_raw import load

ROOT = os.path.join(os.path.dirname(__file__), "..")
OUT = os.path.join(ROOT, "data")
RE = os.environ.get("RE_REPO", "/home/claude/re-data")
os.makedirs(OUT, exist_ok=True)

# ---- regions: key, names, capital, 2023 median monthly disposable household income (Saudi households) ----
REGIONS = [  # key, en, ar, capital, lon, lat, income-survey name, MOJ spellings
 ("R01", "Riyadh", "الرياض", "Riyadh", 46.72, 24.71, "Riyadh", ["منطقة الرياض"]),
 ("R02", "Makkah", "مكة المكرمة", "Makkah", 39.83, 21.42, "Makkah", ["منطقة مكة المكرمه", "منطقة مكة المكرمة"]),
 ("R03", "Eastern", "الشرقية", "Dammam", 50.10, 26.43, "Eastern Province", ["منطقة الشرقية", "المنطقة الشرقية"]),
 ("R04", "Madinah", "المدينة المنورة", "Madinah", 39.61, 24.47, "Madinah", ["منطقة المدينة المنوره", "منطقة المدينة المنورة"]),
 ("R05", "Asir", "عسير", "Abha", 42.50, 18.22, "Asir", ["منطقة عسير"]),
 ("R06", "Qassim", "القصيم", "Buraydah", 43.97, 26.33, "Qassim", ["منطقة القصيم"]),
 ("R07", "Jazan", "جازان", "Jazan", 42.55, 16.89, "Jazan", ["منطقة جازان"]),
 ("R08", "Tabuk", "تبوك", "Tabuk", 36.57, 28.38, "Tabuk", ["منطقة تبوك"]),
 ("R09", "Hail", "حائل", "Hail", 41.69, 27.52, "Hail", ["منطقة حائل"]),
 ("R10", "Najran", "نجران", "Najran", 44.13, 17.49, "Najran", ["منطقة نجران"]),
 ("R11", "Al Jouf", "الجوف", "Sakaka", 40.21, 29.97, "Al-Jouf", ["منطقة الجوف"]),
 ("R12", "Northern Borders", "الحدود الشمالية", "Arar", 41.04, 30.98, "Northern Border", ["منطقة الحدود الشمالية"]),
 ("R13", "Al Baha", "الباحة", "Al Baha", 41.47, 20.01, "Al-Baha", ["منطقة الباحة"]),
]
CITY_EN = {"الرياض": "Riyadh", "جده": "Jeddah", "بريده": "Buraydah", "مكة المكرمة": "Makkah", "المدينة المنورة": "Madinah",
 "حائل": "Hail", "الدمام": "Dammam", "الهفوف": "Al Hofuf", "الخبر": "Al Khobar", "حفر الباطن": "Hafar Al-Batin", "الطائف": "Taif",
 "الخرج": "Al Kharj", "تبوك": "Tabuk", "عرعر": "Arar", "ابها": "Abha", "خميس مشيط": "Khamis Mushait", "نجران": "Najran",
 "جيزان": "Jazan", "عنيزه": "Unaizah", "المزاحميه": "Al Muzahimiyah", "سكاكا": "Sakaka", "الجبيل": "Jubail",
 "الدوادمي": "Al Duwadimi", "بقعاء": "Baqaa", "القطيف": "Qatif", "الدرعيه": "Diriyah", "البكيريه": "Al Bukayriyah",
 "عفيف": "Afif", "شقراء": "Shaqra", "المجمعه": "Al Majmaah", "البدائع": "Al Badai", "الرس": "Ar Rass", "القريات": "Al Qurayyat",
 "الزلفي": "Az Zulfi", "الجفر": "Al Jafr", "ضرماء": "Dhurma", "ابو عريش": "Abu Arish", "تثليت": "Tathlith", "حريملاء": "Huraymila",
 "بيشه": "Bisha", "الخفجي": "Al Khafji", "النعيريه": "Al Nairyah", "رابغ": "Rabigh", "القويعيه": "Al Quwayiyah", "الافلاج": "Al Aflaj",
 "الباحة": "Al Baha", "صبيا": "Sabya", "ينبع": "Yanbu", "الظهران": "Dhahran", "الاحساء": "Al Ahsa"}
CLASS = {"سكني": "Residential", "تجاري": "Commercial", "زراعي": "Agricultural", "صناعي": "Industrial", "سكني تجاري": "Commercial"}

log = []
def step(name_en, name_ar, before, after, why_en, why_ar):
    log.append(dict(Step=len(log), StepName=name_en, StepNameAr=name_ar, RowsBefore=before, RowsRemoved=before - after,
                    RowsAfter=after, Reason=why_en, ReasonAr=why_ar))
    print(f"{len(log)-1:>2}. {name_en:<38} -{before - after:>8,}  -> {after:>10,}")

d = load()
n0 = len(d)
log.append(dict(Step=0, StepName="Raw rows in 25 quarterly files", StepNameAr="السجلات الخام في 25 ملفًا ربع سنوي", RowsBefore=n0,
                RowsRemoved=0, RowsAfter=n0, Reason="As published by the Ministry of Justice, 2020 Q1 to 2026 Q1.",
                ReasonAr="كما نشرتها وزارة العدل، من الربع الأول 2020 إلى الربع الأول 2026."))
print(f" 0. raw {n0:,}")

b = len(d); d = d.dropna(subset=["ref", "price", "area", "region"])
step("Empty rows", "صفوف فارغة", b, len(d), "Blank lines at the end of files.", "أسطر فارغة في نهاية الملفات.")

b = len(d); d = d[d.file != "MOJ-Sales-2025-Q2"]
step("File labelled 2025 Q2 is a copy of 2024 Q2", "ملف 2025 Q2 نسخة من 2024 Q2", b, len(d),
     "Every deal in it is dated April-June 2024 and 94% repeat the 2024 Q2 file, so 2025 Q2 is missing from the open data.",
     "كل صفقاته مؤرخة أبريل-يونيو 2024 و94% منها مكررة من ملف 2024 Q2، فالربع الثاني من 2025 غير متوفر في البيانات المفتوحة.")

b = len(d); d = d.drop_duplicates(subset=["ref"])
step("Duplicate deal references", "أرقام صفقات مكررة", b, len(d), "Checked: once the copied file is gone, no reference number appears twice.", "تم التحقق: بعد حذف الملف المنسوخ لا يتكرر أي رقم مرجعي.")

num = lambda s: pd.to_numeric(s.astype(str).str.replace(",", "").str.strip(), errors="coerce")
d["Price"] = num(d.price); d["Area"] = num(d.area); d["Props"] = num(d.n_props).fillna(1).astype(int)
dt = pd.to_datetime(d.date, format="%Y/%m/%d", errors="coerce")
d["Date"] = dt.fillna(pd.to_datetime(d.date, format="%m/%d/%Y", errors="coerce"))

b = len(d); d = d[(d.Area > 0) & d.Price.notna() & d.Date.notna()]
step("Missing or zero area", "مساحة صفرية أو مفقودة", b, len(d), "Price per m² cannot be computed.", "لا يمكن حساب سعر المتر.")

b = len(d); d = d[d["class"].isin(CLASS)]
step("Unknown property class", "تصنيف عقار غير معروف", b, len(d), "Class recorded as 'other'.", "التصنيف مسجل كـ'أخرى'.")

b = len(d); d = d[d.Price > 5000]
step("Token prices (5,000 SAR or less)", "أسعار رمزية (5,000 ريال أو أقل)", b, len(d),
     "5,000 SAR is the lowest value the file allows; 15,000+ deals sit exactly on it, which points to gifts or nominal transfers, not market sales.",
     "5,000 ريال هو أقل قيمة في الملف، وأكثر من 15 ألف صفقة عندها بالضبط، وهذا يدل على هبات أو نقل ملكية رمزي وليس بيعًا بسعر السوق.")

# region names: 16 spellings -> 13 regions (no rows removed)
rmap = {v: r[0] for r in REGIONS for v in r[7]}
spellings = d.region.nunique()
d["RegionKey"] = d.region.map(rmap)
assert d.RegionKey.notna().all(), d.loc[d.RegionKey.isna(), "region"].unique()
d["Class"] = d["class"].map(CLASS)
d["PricePerM2"] = d.Price / d.Area
d["Year"] = d.Date.dt.year

# price-per-m² outliers: outside the 1st-99th percentile within each region, class and year
b = len(d)
g = d.groupby(["RegionKey", "Class", "Year"])["PricePerM2"]
lo, hi = g.transform(lambda s: s.quantile(0.01)), g.transform(lambda s: s.quantile(0.99))
d = d[(d.PricePerM2 >= lo) & (d.PricePerM2 <= hi)]
step("Extreme price per m²", "أسعار متر متطرفة", b, len(d),
     "Outside the 1st-99th percentile for the same region, class and year: typing errors such as a 31.8 billion SAR plot.",
     "خارج نطاق 1%-99% لنفس المنطقة والتصنيف والسنة، وهي أخطاء إدخال مثل أرض بـ31.8 مليار ريال.")

# districts: "الطائف/ طيبة " -> "طيبة"
dist = d.district.astype(str).str.split("/", n=1).str[-1].str.replace("حي ", "", regex=False).str.strip()
d["District"] = dist.where(~dist.isin(["", "أخرى", "nan", "حي/أخرى"]), "غير محدد")
d["City"] = d.city.str.strip()
d["CityEn"] = d.City.map(CITY_EN).fillna(d.City)

out = d[["Date", "RegionKey", "City", "CityEn", "District", "Class", "Props", "Price", "Area", "PricePerM2"]].copy()
out["Price"] = out.Price.round(0).astype("int64"); out["Area"] = out.Area.round(2); out["PricePerM2"] = out.PricePerM2.round(2)
out = out.sort_values("Date").reset_index(drop=True)
out["Date"] = out.Date.dt.date
out.to_parquet(os.path.join(OUT, "sales.parquet"), index=False, compression="snappy")

# regions dimension with 2023 household income
h = pd.read_csv(os.path.join(RE, "kapsarc/ods/household-income-and-consumption-expenditure-survey.csv.gz"))
blank = ["age_group", "educational_level", "marital_status", "type_of_dwelling", "type_of_ownership", "household_size", "income_sources"]
h = h[(h.indicator == "Median Household Monthly Disposable Income") & h.region.notna() & h[blank].isna().all(axis=1)]
inc = h.pivot_table(index="region", columns="nationality_of_household_head", values="value")
reg = pd.DataFrame([dict(RegionKey=r[0], Region=r[1], RegionAr=r[2], Capital=r[3], Longitude=r[4], Latitude=r[5],
                         IncomeSaudi=inc.loc[r[6], "Saudi"], IncomeAll=inc.loc[r[6], "Total"]) for r in REGIONS])
reg.to_csv(os.path.join(OUT, "regions.csv"), index=False, encoding="utf-8")

# quarter coverage: rows published per file vs rows kept per quarter (shows the missing 2025 Q2)
raw = load()
pub = raw.dropna(subset=["ref"]).groupby("file").size()
used = pd.to_datetime(out.Date).dt.to_period("Q").astype(str).value_counts()
qs = pd.period_range("2020Q1", "2026Q1", freq="Q")
cov = pd.DataFrame({"Quarter": [f"{q.year} Q{q.quarter}" for q in qs], "QuarterKey": [q.year * 10 + q.quarter for q in qs],
                    "RowsPublished": [int(pub.get(f"MOJ-Sales-{q.year}-Q{q.quarter}", 0)) for q in qs],
                    "RowsUsed": [int(used.get(str(q), 0)) for q in qs]})
cov["Status"] = np.where(cov.RowsUsed == 0, "Missing", "Available")
cov.to_csv(os.path.join(OUT, "quarter_coverage.csv"), index=False)

lg = pd.DataFrame(log); lg.to_csv(os.path.join(OUT, "cleaning_log.csv"), index=False, encoding="utf-8")
meta = dict(raw_rows=n0, clean_rows=len(out), region_spellings=int(spellings), regions=13,
            cities=int(out.City.nunique()), districts=int(out.District.nunique()),
            first=str(out.Date.min()), last=str(out.Date.max()), size_mb=round(os.path.getsize(os.path.join(OUT, "sales.parquet")) / 1e6, 1))
json.dump(meta, open(os.path.join(OUT, "meta.json"), "w"), indent=2, ensure_ascii=False)
print(meta)
