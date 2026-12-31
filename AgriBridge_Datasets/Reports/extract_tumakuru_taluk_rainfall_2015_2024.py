from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import xarray as xr

from shapely.geometry import box
from shapely.ops import transform
from pyproj import Transformer

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "Raw" / "IMD_Rainfall"
PROCESSED = BASE / "Processed"
REPORTS = BASE / "Reports"

DISTRICT_FILE = RAW / "Karnataka_District.gpkg"
TALUK_FILE = RAW / "Karnataka_Taluk.gpkg"

OUTPUT = PROCESSED / "tumakuru_taluk_daily_rainfall_2015_2024.csv"
REPORT = REPORTS / "tumakuru_taluk_rainfall_extraction_report_2015_2024.txt"

# Read and select Tumakuru district
districts = gpd.read_file(DISTRICT_FILE)
taluks = gpd.read_file(TALUK_FILE)

district = districts[
    districts["KGISDist_1"].astype(str).str.strip().str.lower()
    == "tumakuru"
]

if len(district) != 1:
    raise ValueError("Tumakuru district was not uniquely identified.")

district_code = str(district.iloc[0]["KGISDistri"]).zfill(2)

selected = taluks[
    taluks["KGISDistri"].astype(str).str.strip().str.zfill(2)
    == district_code
].copy()

if len(selected) != 10:
    raise ValueError(f"Expected 10 taluks, found {len(selected)}.")

selected = selected.to_crs("EPSG:32643")
district_geom = district.to_crs("EPSG:32643").geometry.iloc[0]

# Verify geometries before extraction
if not district_geom.is_valid or not all(selected.geometry.is_valid):
    raise ValueError("Invalid boundary geometry found.")

transformer = Transformer.from_crs(
    "EPSG:4326", "EPSG:32643", always_xy=True
)

def project_geometry(geom):
    return transform(transformer.transform, geom)

# Discover all ten annual files
files = sorted(RAW.glob("RF25_ind????_rfp25.nc"))

expected_years = list(range(2015, 2025))
found_years = [
    int(path.name[8:12]) for path in files
]

if found_years != expected_years:
    raise ValueError(
        f"Expected files for {expected_years}, found {found_years}"
    )

# Read grid coordinates from first file
with xr.open_dataset(files[0]) as ds:
    latitudes = ds["LATITUDE"].values
    longitudes = ds["LONGITUDE"].values

# Build area-overlap weights separately for each taluk
taluk_weights = {}
grid_summary = []

for _, taluk in selected.iterrows():
    name = taluk["KGISTalukN"]
    code = str(taluk["KGISTalukC"])
    geom = taluk.geometry
    area = geom.area

    weights = []

    # Grid-cell centres within the taluk bounding box,
    # expanded by half a grid-cell in each direction.
    minx, miny, maxx, maxy = geom.bounds
    geographic_geom = gpd.GeoSeries(
        [geom], crs="EPSG:32643"
    ).to_crs("EPSG:4326").iloc[0]

    lon_min, lat_min, lon_max, lat_max = geographic_geom.bounds

    for i, lat in enumerate(latitudes):
        if lat < lat_min - 0.125 or lat > lat_max + 0.125:
            continue

        for j, lon in enumerate(longitudes):
            if lon < lon_min - 0.125 or lon > lon_max + 0.125:
                continue

            cell_geo = box(
                lon - 0.125, lat - 0.125,
                lon + 0.125, lat + 0.125
            )

            cell_projected = project_geometry(cell_geo)
            overlap = geom.intersection(cell_projected).area

            if overlap > 0:
                weights.append((i, j, overlap))

    if not weights:
        raise ValueError(f"No grid cells intersect {name}.")

    covered_area = sum(w[2] for w in weights)
    coverage = covered_area / area * 100

    if coverage < 99.9999:
        raise ValueError(
            f"{name} grid coverage is only {coverage:.8f}%."
        )

    taluk_weights[code] = {
        "name": name,
        "area_km2": area / 1_000_000,
        "weights": weights,
        "total_area": area
    }

    grid_summary.append({
        "taluk": name,
        "taluk_code": code,
        "grid_cells": len(weights),
        "taluk_area_km2": area / 1_000_000,
        "grid_coverage_pct": coverage
    })

print("TALUK GRID COVERAGE")
print(pd.DataFrame(grid_summary).to_string(index=False))

# Extract daily area-weighted rainfall
all_records = []
reference_latitudes = latitudes.copy()
reference_longitudes = longitudes.copy()

for file in files:
    year = int(file.name[8:12])
    print(f"\nPROCESSING: {file.name}")

    with xr.open_dataset(file) as ds:
        if not np.array_equal(ds["LATITUDE"].values, reference_latitudes):
            raise ValueError(f"Latitude grid mismatch: {file.name}")

        if not np.array_equal(ds["LONGITUDE"].values, reference_longitudes):
            raise ValueError(f"Longitude grid mismatch: {file.name}")

        dates = pd.to_datetime(ds["TIME"].values)
        rainfall = ds["RAINFALL"].values

        if rainfall.shape != (
            len(dates), len(latitudes), len(longitudes)
        ):
            raise ValueError(f"Unexpected rainfall dimensions: {file.name}")

        for code, info in taluk_weights.items():
            weights = info["weights"]
            ii = np.array([w[0] for w in weights])
            jj = np.array([w[1] for w in weights])
            areas = np.array([w[2] for w in weights])

            for day_index, date in enumerate(dates):
                values = rainfall[day_index, ii, jj]
                valid = np.isfinite(values)

                valid_area = areas[valid].sum()
                coverage = valid_area / info["total_area"] * 100

                if coverage >= 99.9999:
                    daily_rainfall = np.sum(
                        values[valid] * areas[valid]
                    ) / valid_area
                else:
                    daily_rainfall = np.nan

                all_records.append({
                    "date": pd.Timestamp(date).date(),
                    "taluk_code": code,
                    "taluk_name": info["name"],
                    "taluk_area_km2": info["area_km2"],
                    "taluk_average_rainfall_mm": daily_rainfall,
                    "valid_area_percentage": coverage,
                    "source_file": file.name
                })

        print("DAILY RECORDS:", len(dates))
        print(
            "MISSING GRID OBSERVATIONS:",
            int(np.count_nonzero(~np.isfinite(rainfall)))
        )

# Save combined dataset
result = pd.DataFrame(all_records)
result["date"] = pd.to_datetime(result["date"])
result = result.sort_values(["taluk_code", "date"])

if len(result) != 36530:
    raise ValueError(f"Expected 36530 rows, found {len(result)}.")

if result.duplicated(["date", "taluk_code"]).any():
    raise ValueError("Duplicate date/taluk records found.")

if result["taluk_average_rainfall_mm"].isna().any():
    raise ValueError("Missing taluk daily rainfall values found.")

if (result["taluk_average_rainfall_mm"] < 0).any():
    raise ValueError("Negative rainfall values found.")

result.to_csv(OUTPUT, index=False)

# Build extraction report
summary = (
    result.groupby("taluk_name")
    .agg(
        records=("date", "count"),
        first_date=("date", "min"),
        last_date=("date", "max"),
        annual_period_mean_daily_rainfall_mm=(
            "taluk_average_rainfall_mm", "mean"
        ),
        minimum_coverage_pct=("valid_area_percentage", "min")
    )
    .reset_index()
)

report_text = [
    "TUMAKURU TALUK-WISE IMD RAINFALL EXTRACTION REPORT",
    "=" * 55,
    "Source: IMD 0.25-degree daily gridded rainfall",
    "Period: 2015-01-01 to 2024-12-31",
    "Boundary: Karnataka_Taluk.gpkg",
    "District code: " + district_code,
    "Taluks extracted: 10",
    "Spatial method: area-weighted grid-cell intersection",
    "Area CRS: EPSG:32643",
    "Grid-cell footprint: approximate 0.25-degree cells",
    "",
    "GRID COVERAGE:",
    pd.DataFrame(grid_summary).to_string(index=False),
    "",
    "DATA SUMMARY:",
    summary.to_string(index=False),
    "",
    "Total records: " + str(len(result)),
    "Unique date/taluk combinations: " + str(
        result[["date", "taluk_code"]].drop_duplicates().shape[0]
    ),
    "Missing rainfall values: " + str(
        result["taluk_average_rainfall_mm"].isna().sum()
    ),
    "Negative rainfall values: " + str(
        (result["taluk_average_rainfall_mm"] < 0).sum()
    ),
    "",
    "Limitation: These are taluk-wide area-weighted averages,",
    "not farm-level or village-level rainfall measurements.",
    "Grid-cell footprints are approximate representations.",
]

REPORT.write_text("\n".join(report_text), encoding="utf-8")

print("\nCOMBINED DATASET CREATED:", OUTPUT)
print("TOTAL RECORDS:", len(result))
print("UNIQUE DATES:", result["date"].nunique())
print("MISSING RAINFALL:", result["taluk_average_rainfall_mm"].isna().sum())
print("\nTALUK SUMMARY:")
print(summary.to_string(index=False))
print("\nREPORT CREATED:", REPORT)
