import geopandas as gpd
import xarray as xr
import numpy as np
import pandas as pd
from shapely.geometry import box

boundary_path = r"AgriBridge_Datasets/Raw/IMD_Rainfall/Karnataka_District.gpkg"
rainfall_path = r"AgriBridge_Datasets/Raw/IMD_Rainfall/RF25_ind2022_rfp25.nc"
output_path = r"AgriBridge_Datasets/Processed/tumakuru_daily_rainfall_2022.csv"

# Read Tumakuru district boundary
districts = gpd.read_file(boundary_path, layer="Karnataka_District")
district = districts[
    districts["KGISDist_1"].str.lower() == "tumakuru"
].to_crs("EPSG:32643")

if len(district) != 1:
    raise ValueError("Tumakuru boundary not uniquely identified")

polygon = district.geometry.iloc[0]
district_area = polygon.area

# Read IMD rainfall data
ds = xr.open_dataset(rainfall_path)

grid_cells = []

for lat in ds["LATITUDE"].values:
    for lon in ds["LONGITUDE"].values:
        cell = gpd.GeoSeries(
            [box(lon - 0.125, lat - 0.125,
                 lon + 0.125, lat + 0.125)],
            crs="EPSG:4326"
        ).to_crs("EPSG:32643").iloc[0]

        if not cell.intersects(polygon):
            continue

        overlap_area = cell.intersection(polygon).area

        if overlap_area <= 0:
            continue

        rainfall = ds["RAINFALL"].sel(
            LATITUDE=lat, LONGITUDE=lon
        ).values

        grid_cells.append({
            "latitude": float(lat),
            "longitude": float(lon),
            "area": overlap_area,
            "rainfall": rainfall
        })

# Verify spatial and temporal coverage
if len(grid_cells) != 29:
    raise ValueError(f"Expected 29 grid cells, found {len(grid_cells)}")

if not all(np.isfinite(x["rainfall"]).sum() == 365 for x in grid_cells):
    raise ValueError("Some grid cells have missing daily observations")

total_overlap = sum(x["area"] for x in grid_cells)

if not np.isclose(total_overlap, district_area, rtol=0.001):
    raise ValueError("Grid overlap does not cover the district area")

# Calculate area-weighted daily district rainfall
weights = np.array([x["area"] for x in grid_cells]) / district_area
rainfall_matrix = np.column_stack(
    [x["rainfall"] for x in grid_cells]
)

if not np.isfinite(rainfall_matrix).all():
    raise ValueError("Missing rainfall values detected")

daily_rainfall = np.sum(rainfall_matrix * weights, axis=1)

if len(ds["TIME"]) != 365:
    raise ValueError("Expected 365 daily observations")

if np.any(daily_rainfall < 0):
    raise ValueError("Negative rainfall values detected")

result = pd.DataFrame({
    "date": pd.to_datetime(ds["TIME"].values),
    "district_average_rainfall_mm": daily_rainfall,
    "valid_area_percentage": 100.0
})

result.to_csv(output_path, index=False, float_format="%.4f")

# Summary
result["month"] = result["date"].dt.month

print("\nDATASET CREATED:", output_path)
print("Daily records:", len(result))
print("Grid cells used:", len(grid_cells))
print("District area (km2):", round(district_area / 1_000_000, 2))
print("Area coverage (%):", round(total_overlap / district_area * 100, 2))
print("Missing daily values:", result["district_average_rainfall_mm"].isna().sum())

print("\n2022 DISTRICT-AVERAGE ANNUAL RAINFALL:")
print(round(result["district_average_rainfall_mm"].sum(), 2), "mm")

print("\nMONTHLY RAINFALL (mm):")
print(
    result.groupby("month")["district_average_rainfall_mm"]
    .sum()
    .round(2)
    .to_string()
)

ds.close()
