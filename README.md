# Saudi Real Estate Market, 2020–2026 · سوق العقار السعودي

A Power BI report built on **1.44 million real property sales** published by the Saudi **Ministry of Justice**, cleaned down to **1.35 million** usable deals, and joined to **GASTAT household income** to measure how far housing has moved out of reach.

The report is saved in **PBIP** format (TMDL model + PBIR report), so every measure, table and visual is plain text and version-controlled.

![Overview](docs/screenshots/01-overview.jpg)

---

## The questions it answers

| # | Page | Question | Headline |
|---|------|----------|----------|
| 01 | **Overview** | What happened to property sales between 2020 and 2026? | 1.35M deals worth 1,158 bn SAR; Riyadh alone is 48.5% of the value |
| 02 | **Prices** | Did prices follow demand, or move away from it? | The residential price per m² rose **2.8x** (399 → 1,111 SAR) while deals per quarter fell **24%** from their 2021 peak |
| 03 | **Affordability** | How many years of a Saudi household's income does a typical residential deal cost? | **1.4 → 2.6 years** nationally; in Makkah and Madinah more than **3.5 years** |
| 04 | **Riyadh** | What changed after the March 2025 measures? | Deals fell to **5,442** in 2026 Q1 (−83% from the peak quarter) and the price per m² is **16%** below its 2025 Q1 peak |
| 05 | **Data quality** | What was wrong with the published files? | One quarter is missing, 15,277 token-price deals, 16 spellings of 13 region names |

## Key findings

- **Prices nearly tripled.** The median residential price per m² went from 399 SAR in 2020 to 1,111 SAR in 2025. Riyadh rose **3.4x** (464 → 1,574), Makkah **3.1x**.
- **Prices moved away from demand.** Deals per quarter peaked in 2021 (≈68,000) and fell to ≈44,600 in 2023, while the price per m² kept climbing.
- **Housing costs more years of income.** At 2023 income levels, a typical residential deal went from 1.4 to 2.6 years of a Saudi household's income. Riyadh doubled from 1.3 to 2.5 years.
- **Riyadh dominates, then resets.** Riyadh is 34% of the deals and 48.5% of the value. After the directives of 29 March 2025 (land released north of Riyadh at up to 1,500 SAR/m², a 10% white land fee) and the five-year rent freeze from 25 September 2025, its quarterly deals collapsed and its share of the Kingdom's deals fell to **17%**.

## Data quality: what the cleaning found

Every step is logged in [`data/cleaning_log.csv`](data/cleaning_log.csv) and shown on page 05.

| Step | Rows removed | Why |
|------|-------------:|-----|
| Empty rows | 13 | Blank lines at the end of files |
| **File labelled 2025 Q2 is a copy of 2024 Q2** | **47,518** | Every deal in it is dated April–June 2024 and 94% repeat the 2024 Q2 file, so **2025 Q2 is missing from the open data** |
| Duplicate references | 0 | Checked: once the copied file is gone, no reference repeats |
| Missing or zero area | 1 | Price per m² cannot be computed |
| Unknown class | 1 | Class recorded as "other" |
| **Token prices (≤ 5,000 SAR)** | **15,277** | 5,000 SAR is the file's floor; deals sitting exactly on it are gifts or nominal transfers |
| Extreme price per m² | 27,069 | Outside the 1st–99th percentile for the same region, class and year (e.g. a 31.8 bn SAR plot) |
| **Total** | **89,879 (6.2%)** | **1,444,719 → 1,354,840 rows** |

Other fixes that removed no rows: **16 spellings** of the 13 region names mapped to one key, three different file layouts (2023 Q1–Q3) read by column name, two date formats, comma-formatted numbers, and district names stripped of their city prefix.

Because 2025 Q2 is missing, deal counts are compared **per quarter with data**, and 2026 (Q1 only) is left out of year-on-year comparisons.

## Report pages

| | |
|---|---|
| ![Overview](docs/screenshots/01-overview.jpg) | ![Prices](docs/screenshots/02-prices.jpg) |
| ![Affordability](docs/screenshots/03-affordability.jpg) | ![Riyadh](docs/screenshots/04-riyadh.jpg) |
| ![Data quality](docs/screenshots/05-data-quality.jpg) | |

## Design: "Blueprint"

Each page is drawn like a sheet of architectural drawings: grid paper, a framed border with zone marks (1–8, A–D), a ruler under the header, numbered figures (FIG. 01–10), a notes box and a title block with a north arrow and sheet number. Cyan is used for deal counts and amber for prices, everywhere. The affordability map is the real outline of the 13 regions, rendered as a hatched blueprint and used as the scatter chart's plot-area background, so it needs no map service.

All artwork is generated in Python (`scripts/render_backgrounds.py`) from one layout file (`scripts/design.py`) that the report builder also reads, so every visual lands exactly on its painted frame.

## Data model

![Model](docs/model-diagram.png)

- **Sales** (fact, 1.35M rows): one row per deal, loaded from `sales.parquet`.
- **Date**, **Regions**, **Class**: dimensions. Regions carries capital coordinates and 2023 median household income.
- **CleaningLog**, **QuarterCoverage**: standalone tables for the data-quality page.
- **39 DAX measures** in six folders. See [docs/dax-measures.md](docs/dax-measures.md).

Techniques worth noting:
- Medians, not averages: `MEDIAN` over 1.35M rows, filtered to residential with `KEEPFILTERS`.
- **Deals per quarter with data**, so the missing quarter does not read as a slump.
- First-year vs latest-full-year comparisons with `REMOVEFILTERS ( 'Date' )` and an `Is Full Year` flag.
- Latest-quarter and peak-quarter measures with `MAXX ( FILTER ( VALUES ( 'Date'[QuarterKey] ), [Deals] > 0 ), … )`.
- A page-level filter (Riyadh) with a share measure that removes it in the denominator.

## How to open

1. Install **Power BI Desktop** (2024 or later).
2. Copy the repository to `C:\Saudi-Real-Estate-PowerBI\`, or anywhere and update the path in step 4.
3. Open `SaudiRealEstate.pbip`.
4. If the data does not load: **Transform data → Edit parameters → DataFolder**, set it to your `data\` folder (keep the trailing `\`), then **Refresh**.

To rebuild everything from the source files:

```bash
git clone --depth 1 https://github.com/civillizard/Saudi-Real-Estate-Data.git re-data
RE_SRC=re-data/moj/sales RE_REPO=re-data python scripts/clean.py      # data/
python scripts/build_model.py                                          # semantic model
python scripts/render_backgrounds.py <lucide-static/icons>             # page artwork
python scripts/build_report.py                                         # report
```

## Repository

```
├── SaudiRealEstate.pbip
├── SaudiRealEstate.SemanticModel/   TMDL model (tables, relationships, measures)
├── SaudiRealEstate.Report/          PBIR report (pages, visuals, theme, artwork)
├── data/                            sales.parquet, regions, cleaning log, quarter coverage
├── scripts/                         load_raw, clean, build_model, design, render_backgrounds, build_report
└── docs/                            screenshots, model diagram, DAX catalogue
```

## Sources and licence

- **Sales:** Ministry of Justice (وزارة العدل), real estate sales open data, 2020 Q1 – 2026 Q1, via the Saudi National Open Data Portal, as consolidated in [civillizard/Saudi-Real-Estate-Data](https://github.com/civillizard/Saudi-Real-Estate-Data). Published under the **KSA Open Data License** (SDAIA / NDMO); redistribution and derivative works are allowed with attribution to the source organisation.
- **Income:** General Authority for Statistics (GASTAT), Household Income and Expenditure Survey 2023, via KAPSARC Data Portal.
- **Policy dates:** Crown Prince directives of 29 March 2025; Riyadh rent freeze effective 25 September 2025.
- **Boundaries:** Natural Earth (public domain). **Fonts:** IBM Plex Mono, IBM Plex Sans Arabic (SIL OFL). **Icons:** Lucide (ISC).
- Code: MIT. This is an independent analysis, not an official statistic and not investment advice.

---

## بالعربي

تقرير Power BI مبني على **1.44 مليون صفقة بيع عقاري** نشرتها **وزارة العدل**، بعد تنظيفها بقيت **1.35 مليون صفقة**، ومربوطة بـ**دخل الأسر من الهيئة العامة للإحصاء** لقياس صعوبة شراء السكن.

### أهم النتائج
- **سعر المتر السكني تضاعف تقريبًا 3 مرات**: من 399 ريال في 2020 إلى 1,111 ريال في 2025. وفي الرياض من 464 إلى 1,574.
- **الأسعار ابتعدت عن الطلب**: الصفقات كل ربع وصلت ذروتها في 2021 (حوالي 68 ألف) ونزلت إلى حوالي 44,600 في 2023، والسعر يواصل الارتفاع.
- **السكن صار يكلّف سنوات أكثر من الدخل**: الصفقة السكنية المتوسطة كانت تساوي 1.4 سنة من دخل الأسرة السعودية وصارت 2.6 سنة. وفي مكة والمدينة أكثر من 3.5 سنة.
- **الرياض بعد قرارات مارس 2025**: صفقاتها نزلت إلى 5,442 في الربع الأول 2026، وحصتها من صفقات المملكة نزلت إلى 17%، وسعر المتر أقل بـ16% من ذروته.

### جودة البيانات
- الملف المنشور باسم **الربع الثاني 2025 نسخة من الربع الثاني 2024**، فهذا الربع ناقص من البيانات المفتوحة.
- **15,277 صفقة** بسعر 5,000 ريال بالضبط، وهو أقل رقم في الملف، فاعتبرتها نقل ملكية رمزي.
- **16 طريقة كتابة** لأسماء الـ13 منطقة، وأخطاء إدخال مثل أرض بـ31.8 مليار ريال.
- كل خطوة تنظيف مسجلة بعدد السجلات اللي حذفتها، والمجموع 89,879 سجل (6.2%).

### التصميم
كل صفحة مرسومة مثل لوحة مخططات هندسية: ورق شبكي، إطار بعلامات المناطق، مسطرة، أشكال مرقّمة، مربع ملاحظات، وجدول عنوان فيه سهم الشمال ورقم اللوحة. الأزرق السماوي للصفقات والكهرماني للأسعار في كل الصفحات.
