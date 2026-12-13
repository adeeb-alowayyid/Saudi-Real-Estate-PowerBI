"""Generates the TMDL semantic model (SaudiRealEstate.SemanticModel)."""
import os, sys, json, shutil
sys.path.insert(0, os.path.dirname(__file__))
import pbip_helpers as h
from pbip_helpers import T, tag, q, table_tmdl, csv_partition, SM, DEF

SALES_M = '''let
    Source = Parquet.Document(File.Contents(Text.TrimEnd(DataFolder, "\\") & "\\sales.parquet")),
    Typed = Table.TransformColumnTypes(
        Source,
        {
            {"Date", type date}, {"RegionKey", type text}, {"City", type text}, {"CityEn", type text},
            {"District", type text}, {"Class", type text}, {"Props", Int64.Type}, {"Price", Int64.Type},
            {"Area", type number}, {"PricePerM2", type number}
        }
    )
in
    Typed'''
SALES_COLS = [("Date", "date", {"hidden": 1}), ("RegionKey", "text", {"hidden": 1}), ("City", "text", {}),
              ("CityEn", "text", {}), ("District", "text", {}), ("Class", "text", {"hidden": 1}),
              ("Props", "int", {"fmt": "#,0"}), ("Price", "int", {"fmt": "#,0"}), ("Area", "num", {"fmt": "#,0.0"}),
              ("PricePerM2", "num", {"fmt": "#,0"})]

TABLES = {
 "Regions": dict(file="regions.csv", desc="The 13 administrative regions with capital coordinates and the 2023 median monthly disposable income of Saudi households (GASTAT).", cols=[
    ("RegionKey", "text", {"hidden": 1}), ("Region", "text", {}), ("RegionAr", "text", {}), ("Capital", "text", {"cat": "City"}),
    ("Longitude", "num", {"cat": "Longitude", "fmt": "0.00"}), ("Latitude", "num", {"cat": "Latitude", "fmt": "0.00"}),
    ("IncomeSaudi", "num", {"fmt": "#,0"}), ("IncomeAll", "num", {"fmt": "#,0"})]),
 "CleaningLog": dict(file="cleaning_log.csv", desc="Each cleaning step with the rows it removed (built by scripts/clean.py).", cols=[
    ("Step", "int", {}), ("StepName", "text", {"sortBy": "Step"}), ("StepNameAr", "text", {}), ("RowsBefore", "int", {"fmt": "#,0"}),
    ("RowsRemoved", "int", {"fmt": "#,0", "sum": 1}), ("RowsAfter", "int", {"fmt": "#,0"}), ("Reason", "text", {}), ("ReasonAr", "text", {})]),
 "QuarterCoverage": dict(file="quarter_coverage.csv", desc="Rows published per quarterly file versus rows kept after cleaning.", cols=[
    ("Quarter", "text", {"sortBy": "QuarterKey"}), ("QuarterKey", "int", {"hidden": 1}), ("RowsPublished", "int", {"fmt": "#,0", "sum": 1}),
    ("RowsUsed", "int", {"fmt": "#,0", "sum": 1}), ("Status", "text", {})]),
}

DATE_M = '''let
    Dates = List.Dates(#date(2020, 1, 1), Duration.Days(#date(2026, 3, 31) - #date(2020, 1, 1)) + 1, #duration(1, 0, 0, 0)),
    Source = Table.FromList(Dates, Splitter.SplitByNothing(), {"Date"}),
    Typed = Table.TransformColumnTypes(Source, {{"Date", type date}}),
    AddYear = Table.AddColumn(Typed, "Year", each Date.Year([Date]), Int64.Type),
    AddQKey = Table.AddColumn(AddYear, "QuarterKey", each Date.Year([Date]) * 10 + Date.QuarterOfYear([Date]), Int64.Type),
    AddQ = Table.AddColumn(AddQKey, "Quarter", each Text.From(Date.Year([Date])) & " Q" & Text.From(Date.QuarterOfYear([Date])), type text),
    AddYL = Table.AddColumn(AddQ, "Year Label", each Text.From([Year]), type text),
    // 2026 only has Q1, so it is left out of year-on-year comparisons
    AddFull = Table.AddColumn(AddYL, "Is Full Year", each [Year] <= 2025, type logical)
in
    AddFull'''
DATE_COLS = [("Date", "date", {"key": 1}), ("Year", "int", {"fmt": "0"}), ("QuarterKey", "int", {"hidden": 1}),
             ("Quarter", "text", {"sortBy": "QuarterKey"}), ("Year Label", "text", {"sortBy": "Year"}), ("Is Full Year", "bool", {})]

RES = 'KEEPFILTERS ( Sales[Class] = "Residential" )'
Y0 = "VAR _y = MIN ( 'Date'[Year] )"
Y1 = "VAR _y = CALCULATE ( MAX ( 'Date'[Year] ), 'Date'[Is Full Year] )"
NAT_INCOME = 13655  # GASTAT HIES 2023: median monthly disposable income of Saudi households, Kingdom level
LASTQ = "VAR _q = MAXX ( FILTER ( VALUES ( 'Date'[QuarterKey] ), [Deals] > 0 ), 'Date'[QuarterKey] )"

def at_year(measure, var):
    return f"{var}\nRETURN CALCULATE ( {measure}, REMOVEFILTERS ( 'Date' ), 'Date'[Year] = _y )"

MEASURES = [
 ("1. Market", "Deals", "#,0", "Number of cleaned sale deals.", "COUNTROWS ( Sales )"),
 ("1. Market", "Deal Value", "#,0", "Total value of the deals in SAR.", "SUM ( Sales[Price] )"),
 ("1. Market", "Deal Value (bn)", "#,0.0", "Total value of the deals in billions of SAR.", "DIVIDE ( [Deal Value], 1e9 )"),
 ("1. Market", "Quarters with Data", "0", "Quarters in the selection that have deals (2025 Q2 is missing from the source).", '''
COUNTROWS ( FILTER ( VALUES ( 'Date'[QuarterKey] ), [Deals] > 0 ) )'''),
 ("1. Market", "Deals per Quarter", "#,0", "Average deals per quarter with data, so a missing quarter does not look like a slump.", '''
DIVIDE ( [Deals], [Quarters with Data] )'''),
 ("1. Market", "Deals per Quarter (Peak Year)", "#,0", "Highest yearly average of deals per quarter in the selection.", '''
MAXX ( VALUES ( 'Date'[Year] ), [Deals per Quarter] )'''),
 ("1. Market", "Deals per Quarter (Latest Full Year)", "#,0", "Deals per quarter in the latest full year of the selection.", at_year("[Deals per Quarter]", Y1)),
 ("1. Market", "Deals Change vs Peak %", "+0%;-0%;0%", "Deals per quarter in the latest full year against the peak year.", '''
DIVIDE ( [Deals per Quarter (Latest Full Year)], [Deals per Quarter (Peak Year)] ) - 1'''),
 ("1. Market", "Share of Kingdom Deals %", "0.0%", "Share of all deals in the Kingdom.", '''
DIVIDE ( [Deals], CALCULATE ( [Deals], REMOVEFILTERS ( Regions ) ) )'''),
 ("1. Market", "Share of Kingdom Value %", "0.0%", "Share of the Kingdom's total deal value.", '''
DIVIDE ( [Deal Value], CALCULATE ( [Deal Value], REMOVEFILTERS ( Regions ) ) )'''),
 ("2. Prices", "Median Price per m²", "#,0", "Median price per square metre of residential deals (SAR).", f"CALCULATE ( MEDIAN ( Sales[PricePerM2] ), {RES} )"),
 ("2. Prices", "Median Deal Price", "#,0", "Median price of a residential deal (SAR).", f"CALCULATE ( MEDIAN ( Sales[Price] ), {RES} )"),
 ("2. Prices", "Price per m² (Start Year)", "#,0", "Median residential price per m² in the first selected year.", at_year("[Median Price per m²]", Y0)),
 ("2. Prices", "Price per m² (Latest Full Year)", "#,0", "Median residential price per m² in the latest full year selected.", at_year("[Median Price per m²]", Y1)),
 ("2. Prices", "Price per m² Growth %", "+0%;-0%;0%", "Change in median residential price per m², first year to latest full year.", '''
DIVIDE ( [Price per m² (Latest Full Year)], [Price per m² (Start Year)] ) - 1'''),
 ("2. Prices", "Price Multiple", "0.0", "How many times the price per m² multiplied, first year to latest full year.", '''
DIVIDE ( [Price per m² (Latest Full Year)], [Price per m² (Start Year)] )'''),
 ("3. Affordability", "Household Income (Monthly)", "#,0", f"Median monthly disposable income of Saudi households, 2023 (GASTAT). Kingdom value {NAT_INCOME:,} SAR when several regions are in view.", f'''
IF ( HASONEVALUE ( Regions[RegionKey] ), MAX ( Regions[IncomeSaudi] ), {NAT_INCOME} )'''),
 ("3. Affordability", "Years of Income", "0.0", "Median residential deal price divided by a year of median Saudi household income (2023 income).", '''
DIVIDE ( [Median Deal Price], [Household Income (Monthly)] * 12 )'''),
 ("3. Affordability", "Years of Income (Start Year)", "0.0", "Years of income in the first selected year.", at_year("[Years of Income]", Y0)),
 ("3. Affordability", "Years of Income (Latest Full Year)", "0.0", "Years of income in the latest full year selected.", at_year("[Years of Income]", Y1)),
 ("3. Affordability", "Years of Income Change", "+0.0;-0.0;0.0", "Extra years of income needed, first year to latest full year.", '''
[Years of Income (Latest Full Year)] - [Years of Income (Start Year)]'''),
 ("4. Quarters", "Latest Quarter", "", "Label of the latest quarter with deals.", f'''
{LASTQ}
RETURN CALCULATE ( MAX ( 'Date'[Quarter] ), REMOVEFILTERS ( 'Date' ), 'Date'[QuarterKey] = _q )'''),
 ("4. Quarters", "Peak Quarter Deals", "#,0", "Most deals in a single quarter of the selection.", "MAXX ( VALUES ( 'Date'[QuarterKey] ), [Deals] )"),
 ("4. Quarters", "Latest Quarter Deals", "#,0", "Deals in the latest quarter with data.", f'''
{LASTQ}
RETURN CALCULATE ( [Deals], REMOVEFILTERS ( 'Date' ), 'Date'[QuarterKey] = _q )'''),
 ("4. Quarters", "Deals Change from Peak Quarter %", "+0%;-0%;0%", "Latest quarter's deals against the peak quarter.", '''
DIVIDE ( [Latest Quarter Deals], [Peak Quarter Deals] ) - 1'''),
 ("4. Quarters", "Peak Quarter Price per m²", "#,0", "Highest quarterly median residential price per m².", "MAXX ( VALUES ( 'Date'[QuarterKey] ), [Median Price per m²] )"),
 ("4. Quarters", "Latest Quarter Price per m²", "#,0", "Median residential price per m² in the latest quarter with data.", f'''
{LASTQ}
RETURN CALCULATE ( [Median Price per m²], REMOVEFILTERS ( 'Date' ), 'Date'[QuarterKey] = _q )'''),
 ("4. Quarters", "Price Change from Peak Quarter %", "+0%;-0%;0%", "Latest quarter's median price per m² against the peak quarter.", '''
DIVIDE ( [Latest Quarter Price per m²], [Peak Quarter Price per m²] ) - 1'''),
 ("4. Quarters", "Latest Quarter Share of Kingdom %", "0.0%", "Share of the Kingdom's deals in the latest quarter with data.", f'''
{LASTQ}
RETURN CALCULATE ( [Share of Kingdom Deals %], REMOVEFILTERS ( 'Date' ), 'Date'[QuarterKey] = _q )'''),
 ("5. Data quality", "Raw Rows", "#,0", "Rows in the 25 published quarterly files.", "CALCULATE ( MAX ( CleaningLog[RowsBefore] ), CleaningLog[Step] = 0 )"),
 ("5. Data quality", "Rows Removed", "#,0", "Rows removed by the cleaning steps (blank for steps that removed nothing).", """
VAR _r = SUM ( CleaningLog[RowsRemoved] )
RETURN IF ( _r > 0, _r )"""),
 ("5. Data quality", "Clean Rows", "#,0", "Rows kept for analysis.", "[Raw Rows] - CALCULATE ( [Rows Removed], REMOVEFILTERS ( CleaningLog ) )"),
 ("5. Data quality", "Removed %", "0.0%", "Share of raw rows removed.", "DIVIDE ( CALCULATE ( [Rows Removed], REMOVEFILTERS ( CleaningLog ) ), [Raw Rows] )"),
 ("5. Data quality", "Missing Quarters", "0", "Quarters with no usable deals in the open data.", 'COUNTROWS ( FILTER ( QuarterCoverage, QuarterCoverage[Status] = "Missing" ) )'),
 ("5. Data quality", "Rows Published", "#,0", "Rows in the quarterly file as published.", "SUM ( QuarterCoverage[RowsPublished] )"),
 ("5. Data quality", "Rows Used", "#,0", "Rows kept for that quarter after cleaning.", "SUM ( QuarterCoverage[RowsUsed] )"),
 ("5. Data quality", "Region Spellings", "", "Spellings of region names fixed (16 variants mapped to the 13 regions).", '"16 → 13"'),
 ("6. Map", "Map Latitude", "0.00", "Latitude of the regional capital (for the bubble map).", "MAX ( Regions[Latitude] )"),
 ("6. Map", "Map Longitude", "0.00", "Longitude of the regional capital (for the bubble map).", "MAX ( Regions[Longitude] )"),
]

RELS = [("Sales", "Date", "Date", "Date"), ("Sales", "RegionKey", "Regions", "RegionKey"), ("Sales", "Class", "Class", "Class")]

def list_table(name, col, values, desc):
    vals = ", ".join(f'{{"{v}", {i}}}' for i, v in enumerate(values))
    m = f'let\n    Source = #table(type table [{col} = text, {col}Order = Int64.Type], {{{vals}}})\nin\n    Source'
    return table_tmdl(name, [(col, "text", {"sortBy": f"{col}Order", "key": 1}), (f"{col}Order", "int", {"hidden": 1})], m, desc)

def build():
    if os.path.exists(SM): shutil.rmtree(SM)
    os.makedirs(os.path.join(DEF, "tables"))
    w = lambda p, s: open(os.path.join(SM, p), "w", encoding="utf-8", newline="\n").write(s)
    w("definition.pbism", json.dumps({"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
                                      "version": "4.0", "settings": {}}, indent=2))
    w(".platform", json.dumps({"$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
                               "metadata": {"type": "SemanticModel", "displayName": "SaudiRealEstate"},
                               "config": {"version": "2.0", "logicalId": tag("sm-logical")}}, indent=2))
    w("definition/database.tmdl", "database\n\tcompatibilityLevel: 1601\n\n")
    tables = ["Date", "Class", "Sales"] + list(TABLES) + ["_Measures"]
    refs = "\n".join(f"ref table {q(t)}" for t in tables)
    w("definition/model.tmdl", f"""model Model
\tculture: en-US
\tdefaultPowerBIDataSourceVersion: powerBI_V3
\tdiscourageImplicitMeasures
\tsourceQueryCulture: en-US
\tdataAccessOptions
\t\tlegacyRedirects
\t\treturnErrorValuesAsNull

annotation __PBI_TimeIntelligenceEnabled = 0

annotation PBI_QueryOrder = {json.dumps(["DataFolder"] + tables)}

{refs}

""")
    w("definition/expressions.tmdl", f'''/// Folder that contains sales.parquet and the CSV files. Change it in Power BI: Transform data > Edit parameters.
expression DataFolder = "C:\\Saudi-Real-Estate-PowerBI\\data\\" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]
\tlineageTag: {tag("DataFolder")}

\tannotation PBI_ResultType = Text

''')
    w("definition/tables/Date.tmdl", table_tmdl("Date", DATE_COLS, DATE_M, "Calendar, 1 Jan 2020 to 31 Mar 2026.", f"{T}dataCategory: Time"))
    w("definition/tables/Class.tmdl", list_table("Class", "Class", ["Residential", "Commercial", "Agricultural", "Industrial"], "Property class as recorded by the Ministry of Justice."))
    w("definition/tables/Sales.tmdl", table_tmdl("Sales", SALES_COLS, SALES_M,
      "Cleaned Ministry of Justice sale deals, 2020 Q1 to 2026 Q1 (fact). One row per deal."))
    for name, spec in TABLES.items():
        w(f"definition/tables/{name}.tmdl", table_tmdl(name, spec["cols"], csv_partition(name, spec), spec["desc"]))
    h.MEASURES = MEASURES
    w("definition/tables/_Measures.tmdl", h.measures_tmdl())
    rel = []
    for ft, fc, tt, tc in RELS:
        rel += [f"relationship {tag(f'{ft}.{fc}->{tt}.{tc}')}", f"\tfromColumn: {q(ft)}.{q(fc)}", f"\ttoColumn: {q(tt)}.{q(tc)}", ""]
    w("definition/relationships.tmdl", "\n".join(rel) + "\n")
    print(f"Model written: {len(tables)} tables, {len(MEASURES)} measures, {len(RELS)} relationships")

if __name__ == "__main__":
    build()
