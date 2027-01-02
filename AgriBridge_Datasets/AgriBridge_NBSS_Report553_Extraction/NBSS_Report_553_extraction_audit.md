# AgriBridge — NBSS-LUP Report 553 extraction audit

## Scope and provenance
Source: ICAR–NBSS&LUP, *Soils of Tumkur District (Karnataka) for Land Use Planning*, Report No. 553.
This extraction is a transcription of the summary suitability tables:
- Ragi: Table 16, printed page 64
- Paddy: Table 19, printed page 69
- Groundnut: Table 22, printed page 73
- Coconut: Table 25, printed page 77

The report describes 37 soil series grouped into 30 soil mapping units. The mapping units may contain multiple soil-series components and 15–20% inclusions. Therefore, mapping-unit labels are not farm-level labels.

## Extracted record counts
- 120 crop × mapping-unit table entries in total (30 entries per crop).
- Four crops: ragi, paddy, groundnut and coconut.
- 30 mapping units are represented in the Ragi, Paddy and Coconut summary tables.
- Groundnut Table 22 has 30 entries but only 29 distinct mapping-unit numbers because mapping unit 4 is listed twice and mapping unit 24 is absent.
- Do not silently resolve the Groundnut conflict. It requires visual inspection of the original printed page/table.
- There are not 120 verified unique mapping-unit/crop labels until the Groundnut conflict is resolved.

## Features in the report
Table 13 (printed pages 60–61) gives mapping-unit/site descriptors, including topography/slope, groundwater-table depth, drainage, surface/subsoil stoniness, soil depth, surface and subsoil texture, pH (surface and subsoil), organic matter, CEC and base saturation. It also lists multiple soil-series components within some mapping units and uses cross-references such as “See unit X”.
Table 5 (printed pages 29–32) gives representative profile/horizon measurements including depth/horizons, gravel, sand, silt, clay, pH, organic carbon and CEC for selected soil series.

## Important feature limitations
- Table 13 is a mapping-unit summary, not a farm-level laboratory dataset.
- Several mapping units contain multiple soil series. Some component rows refer back to another mapping unit rather than repeating all values.
- Some Table 13 cells are blank, dash-coded, ambiguous OCR strings or mixed/unclear values (for example organic matter entries resembling “0/36” and “0/42”, and CEC strings such as “40/2”). These must be checked against the page image before numerical use.
- Table 5 profile values are horizon-specific and series-specific. They must not be joined to mapping-unit labels as if each mapping unit had one homogeneous profile.
- The report is historical (published 2001; value-added 2013) and its soil survey is not a current plot soil test.
- Suitability criteria and limitation tables (Tables 14–15, 17–18, 20–21, 23–24) should be retained as source evidence; a summary suitability label alone is not sufficient for an independent agronomic recommendation.

## ML readiness decision
This extraction is sufficient to create a source-traceable historical-label table for analysis. It is NOT yet a defensible supervised farm-level crop recommendation training set.
A small educational classifier might be built to reproduce historical mapping-unit suitability classes, but:
1. the sample size is only about 120 crop–mapping-unit entries;
2. labels are often ordinal/range classes (e.g. S2-S3), not a single class;
3. features are mixed across component soil series and mapping units;
4. spatial holdout by mapping unit is technically possible but will leave very small train/test groups;
5. a random row split would leak mapping-unit information across crops and overstate performance;
6. a classifier would emulate the report's evaluation rather than establish actual crop performance, water feasibility, yield or profitability.

## Recommended next action
Before any model training:
1. visually verify all four summary tables, especially Groundnut Table 22.
2. transcribe Table 13 into a mapping-unit-component table, preserving all components and “See unit” references.
3. extract Table 5 as soil-series × horizon records, preserving depth intervals.
4. keep exact source classes; do not collapse mixed classes into a single label.
5. if a demonstrator is needed today, use a transparent lookup of the published classes, clearly labelled “historical soil mapping-unit assessment”, rather than presenting an underpowered classifier as farm-level ML.
