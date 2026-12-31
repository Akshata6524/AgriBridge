import geopandas as gpd
import xarray as xr
import pandas as pd
import numpy as np
from shapely.geometry import box
from pathlib import Path

folder = Path("AgriBridge_Datasets/Raw/IMD_Rainfall")
output = Path("AgriBridge_Datasets/Processed/tumakuru_daily_rainfall_2015_2024.csv")

boundary_path = folder / "Karnataka_District.gpkg"
districts = gpd.read_file(boundary_path, layer="Karnataka_District")

district = districts[
    districts["KGISDist_1"].str.lower() == "tumakuru"
].to_crs("EPSG:32643")

if len(district) != 1:
    raise ValueError("Tumakuru boundary not uniquely identified")

polygon = district.geometry.iloc[0]
district_area = polygon.area

files = sorted(folder.glob("RF25_ind????_rfp25.nc"))

if not files:
    raise FileNotFoundError("No IMD yearly NetCDF files found")

# Calculate grid-cell overlap areas once.
weights = []

with xr.open_dataset(files[0]) as ds:
    lats = ds["LATITUDE"].values
    lons = ds["LONGITUDE"].values
    reference_lat = lats.copy()
    reference_lon = lons.copy()

    for lat in lats:
        for lon in lons:
            cell = gpd.GeoSeries(
                [box(lon - 0.125, lat - 0.125,
                     lon + 0.125, lat + 0.125)],
                crs="EPSG:4326"
            ).to_crs("EPSG:32643").iloc[0]

            if cell.intersects(polygon):
                area = cell.intersection(polygon).area
                if area > 0:
                    weights.append((float(lat), float(lon), area))

print("GRID CELLS USED:", len(weights))
print("DISTRICT AREA (km2):", round(district_area / 1e6, 2))
print("AREA COVERAGE (%):",
      round(sum(w[2] for w in weights) / district_area * 100, 4))

all_records = []

for path in files:
    print("\nPROCESSING:", path.name)

    with xr.open_dataset(path) as ds:
        if not np.array_equal(ds["LATITUDE"].values, reference_lat):
            raise ValueError("Latitude grid mismatch: " + path.name)

        if not np.array_equal(ds["LONGITUDE"].values, reference_lon):
            raise ValueError("Longitude grid mismatch: " + path.name)

        dates = pd.to_datetime(ds["TIME"].values)
        cell_values = []

        for lat, lon, area in weights:
            values = ds["RAINFALL"].sel(
                LATITUDE=lat, LONGITUDE=lon
            ).values
            cell_values.append(values)

        matrix = np.column_stack(cell_values)
        areas = np.array([w[2] for w in weights])

        for i, date in enumerate(dates):
            values = matrix[i]
            valid = np.isfinite(values)

            valid_area = areas[valid].sum()
            valid_pct = valid_area / district_area * 100

            # Only report a district average with complete spatial coverage.
            if valid_pct >= 99.9999:
                rainfall = np.sum(values[valid] * areas[valid]) / district_area
            else:
                rainfall = np.nan

            all_records.append({
                "date": date,
                "district_average_rainfall_mm": rainfall,
                "valid_area_percentage": valid_pct,
                "source_file": path.name
            })

        print("DAILY RECORDS:", len(dates))
        print("MISSING GRID OBSERVATIONS:", int(np.isnan(matrix).sum()))

df = pd.DataFrame(all_records).sort_values("date")

if df["date"].duplicated().any():
    raise ValueError("Duplicate dates found")

df.to_csv(output, index=False, date_format="%Y-%m-%d")

print("\nCOMBINED DATASET CREATED:", output)
print("TOTAL DAILY RECORDS:", len(df))
print("DATE RANGE:", df["date"].min().date(), "to", df["date"].max().date())
print("MISSING DISTRICT DAILY VALUES:",
      int(df["district_average_rainfall_mm"].isna().sum()))

print("\nYEARLY SUMMARY:")
print(
    df.groupby(df["date"].dt.year).agg(
        days=("date", "count"),
        annual_rainfall_mm=("district_average_rainfall_mm", "sum"),
        minimum_coverage_pct=("valid_area_percentage", "min")
    ).round(2)
)

