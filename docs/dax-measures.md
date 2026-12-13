# DAX measures

All measures live in the `_Measures` table, grouped by display folder. Price measures use residential deals only.


## 1. Market

### Deals
Number of cleaned sale deals.

```dax
COUNTROWS ( Sales )
```

### Deal Value
Total value of the deals in SAR.

```dax
SUM ( Sales[Price] )
```

### Deal Value (bn)
Total value of the deals in billions of SAR.

```dax
DIVIDE ( [Deal Value], 1e9 )
```

### Quarters with Data
Quarters in the selection that have deals (2025 Q2 is missing from the source).

```dax
COUNTROWS ( FILTER ( VALUES ( 'Date'[QuarterKey] ), [Deals] > 0 ) )
```

### Deals per Quarter
Average deals per quarter with data, so a missing quarter does not look like a slump.

```dax
DIVIDE ( [Deals], [Quarters with Data] )
```

### Deals per Quarter (Peak Year)
Highest yearly average of deals per quarter in the selection.

```dax
MAXX ( VALUES ( 'Date'[Year] ), [Deals per Quarter] )
```

### Deals per Quarter (Latest Full Year)
Deals per quarter in the latest full year of the selection.

```dax
VAR _y = CALCULATE ( MAX ( 'Date'[Year] ), 'Date'[Is Full Year] )
RETURN CALCULATE ( [Deals per Quarter], REMOVEFILTERS ( 'Date' ), 'Date'[Year] = _y )
```

### Deals Change vs Peak %
Deals per quarter in the latest full year against the peak year.

```dax
DIVIDE ( [Deals per Quarter (Latest Full Year)], [Deals per Quarter (Peak Year)] ) - 1
```

### Share of Kingdom Deals %
Share of all deals in the Kingdom.

```dax
DIVIDE ( [Deals], CALCULATE ( [Deals], REMOVEFILTERS ( Regions ) ) )
```

### Share of Kingdom Value %
Share of the Kingdom's total deal value.

```dax
DIVIDE ( [Deal Value], CALCULATE ( [Deal Value], REMOVEFILTERS ( Regions ) ) )
```


## 2. Prices

### Median Price per m²
Median price per square metre of residential deals (SAR).

```dax
CALCULATE ( MEDIAN ( Sales[PricePerM2] ), KEEPFILTERS ( Sales[Class] = "Residential" ) )
```

### Median Deal Price
Median price of a residential deal (SAR).

```dax
CALCULATE ( MEDIAN ( Sales[Price] ), KEEPFILTERS ( Sales[Class] = "Residential" ) )
```

### Price per m² (Start Year)
Median residential price per m² in the first selected year.

```dax
VAR _y = MIN ( 'Date'[Year] )
RETURN CALCULATE ( [Median Price per m²], REMOVEFILTERS ( 'Date' ), 'Date'[Year] = _y )
```

### Price per m² (Latest Full Year)
Median residential price per m² in the latest full year selected.

```dax
VAR _y = CALCULATE ( MAX ( 'Date'[Year] ), 'Date'[Is Full Year] )
RETURN CALCULATE ( [Median Price per m²], REMOVEFILTERS ( 'Date' ), 'Date'[Year] = _y )
```

### Price per m² Growth %
Change in median residential price per m², first year to latest full year.

```dax
DIVIDE ( [Price per m² (Latest Full Year)], [Price per m² (Start Year)] ) - 1
```

### Price Multiple
How many times the price per m² multiplied, first year to latest full year.

```dax
DIVIDE ( [Price per m² (Latest Full Year)], [Price per m² (Start Year)] )
```


## 3. Affordability

### Household Income (Monthly)
Median monthly disposable income of Saudi households, 2023 (GASTAT). Kingdom value 13,655 SAR when several regions are in view.

```dax
IF ( HASONEVALUE ( Regions[RegionKey] ), MAX ( Regions[IncomeSaudi] ), 13655 )
```

### Years of Income
Median residential deal price divided by a year of median Saudi household income (2023 income).

```dax
DIVIDE ( [Median Deal Price], [Household Income (Monthly)] * 12 )
```

### Years of Income (Start Year)
Years of income in the first selected year.

```dax
VAR _y = MIN ( 'Date'[Year] )
RETURN CALCULATE ( [Years of Income], REMOVEFILTERS ( 'Date' ), 'Date'[Year] = _y )
```

### Years of Income (Latest Full Year)
Years of income in the latest full year selected.

```dax
VAR _y = CALCULATE ( MAX ( 'Date'[Year] ), 'Date'[Is Full Year] )
RETURN CALCULATE ( [Years of Income], REMOVEFILTERS ( 'Date' ), 'Date'[Year] = _y )
```

### Years of Income Change
Extra years of income needed, first year to latest full year.

```dax
[Years of Income (Latest Full Year)] - [Years of Income (Start Year)]
```


## 4. Quarters

### Latest Quarter
Label of the latest quarter with deals.

```dax
VAR _q = MAXX ( FILTER ( VALUES ( 'Date'[QuarterKey] ), [Deals] > 0 ), 'Date'[QuarterKey] )
RETURN CALCULATE ( MAX ( 'Date'[Quarter] ), REMOVEFILTERS ( 'Date' ), 'Date'[QuarterKey] = _q )
```

### Peak Quarter Deals
Most deals in a single quarter of the selection.

```dax
MAXX ( VALUES ( 'Date'[QuarterKey] ), [Deals] )
```

### Latest Quarter Deals
Deals in the latest quarter with data.

```dax
VAR _q = MAXX ( FILTER ( VALUES ( 'Date'[QuarterKey] ), [Deals] > 0 ), 'Date'[QuarterKey] )
RETURN CALCULATE ( [Deals], REMOVEFILTERS ( 'Date' ), 'Date'[QuarterKey] = _q )
```

### Deals Change from Peak Quarter %
Latest quarter's deals against the peak quarter.

```dax
DIVIDE ( [Latest Quarter Deals], [Peak Quarter Deals] ) - 1
```

### Peak Quarter Price per m²
Highest quarterly median residential price per m².

```dax
MAXX ( VALUES ( 'Date'[QuarterKey] ), [Median Price per m²] )
```

### Latest Quarter Price per m²
Median residential price per m² in the latest quarter with data.

```dax
VAR _q = MAXX ( FILTER ( VALUES ( 'Date'[QuarterKey] ), [Deals] > 0 ), 'Date'[QuarterKey] )
RETURN CALCULATE ( [Median Price per m²], REMOVEFILTERS ( 'Date' ), 'Date'[QuarterKey] = _q )
```

### Price Change from Peak Quarter %
Latest quarter's median price per m² against the peak quarter.

```dax
DIVIDE ( [Latest Quarter Price per m²], [Peak Quarter Price per m²] ) - 1
```

### Latest Quarter Share of Kingdom %
Share of the Kingdom's deals in the latest quarter with data.

```dax
VAR _q = MAXX ( FILTER ( VALUES ( 'Date'[QuarterKey] ), [Deals] > 0 ), 'Date'[QuarterKey] )
RETURN CALCULATE ( [Share of Kingdom Deals %], REMOVEFILTERS ( 'Date' ), 'Date'[QuarterKey] = _q )
```


## 5. Data quality

### Raw Rows
Rows in the 25 published quarterly files.

```dax
CALCULATE ( MAX ( CleaningLog[RowsBefore] ), CleaningLog[Step] = 0 )
```

### Rows Removed
Rows removed by the cleaning steps (blank for steps that removed nothing).

```dax
VAR _r = SUM ( CleaningLog[RowsRemoved] )
RETURN IF ( _r > 0, _r )
```

### Clean Rows
Rows kept for analysis.

```dax
[Raw Rows] - CALCULATE ( [Rows Removed], REMOVEFILTERS ( CleaningLog ) )
```

### Removed %
Share of raw rows removed.

```dax
DIVIDE ( CALCULATE ( [Rows Removed], REMOVEFILTERS ( CleaningLog ) ), [Raw Rows] )
```

### Missing Quarters
Quarters with no usable deals in the open data.

```dax
COUNTROWS ( FILTER ( QuarterCoverage, QuarterCoverage[Status] = "Missing" ) )
```

### Rows Published
Rows in the quarterly file as published.

```dax
SUM ( QuarterCoverage[RowsPublished] )
```

### Rows Used
Rows kept for that quarter after cleaning.

```dax
SUM ( QuarterCoverage[RowsUsed] )
```

### Region Spellings
Spellings of region names fixed (16 variants mapped to the 13 regions).

```dax
"16 → 13"
```


## 6. Map

### Map Latitude
Latitude of the regional capital (for the bubble map).

```dax
MAX ( Regions[Latitude] )
```

### Map Longitude
Longitude of the regional capital (for the bubble map).

```dax
MAX ( Regions[Longitude] )
```
