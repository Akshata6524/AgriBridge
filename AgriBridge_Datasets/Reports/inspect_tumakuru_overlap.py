import geopandas as gpd
import xarray as xr
from shapely.geometry import box

boundary_path = r"AgriBridge_Datasets/Raw/IMD_Rainfall/Karnataka_District.gpkg"
rainfall_path = r"AgriBridge_Datasets/Raw/IMD_Rainfall/RF25_ind2022_rfp25.nc"

districts = gpd.read_file(boundary_path, layer="Karnataka_District")
district = districts[districts["KGISDist_1"].str.lower() == "tumakuru"].to_crs("EPSG:32643")

if len(district) != 1:
    raise ValueError("Tumakuru district boundary not uniquely identified")

polygon = district.geometry.iloc[0]
district_area = polygon.area

ds = xr.open_dataset(rainfall_path)
lats = ds["LATITUDE"].values
lons = ds["LONGITUDE"].values

# Construct approximate grid-cell footprints using half the grid spacing.
grid = []
for lat in lats:
    for lon in lons:
        cell = gpd.GeoSeries(
            [box(lon - 0.125, lat - 0.125, lon + 0.125, lat + 0.125)],
            crs="EPSG:4326"
        ).to_crs("EPSG:32643").iloc[0]

        if not cell.intersects(polygon):
            continue

        overlap_area = cell.intersection(polygon).area
        if overlap_area <= 0:
            continue

        values = ds["RAINFALL"].sel(LATITUDE=lat, LONGITUDE=lon)
        valid_days = int(values.notnull().sum().item())

        grid.append({
            "latitude": float(lat),
            "longitude": float(lon),
            "overlap_km2": overlap_area / 1_000_000,
            "district_area_fraction": overlap_area / district_area,
            "valid_days": valid_days
        })

print("DISTRICT AREA (km2):", round(district_area / 1_000_000, 2))
print("GRID CELLS INTERSECTING DISTRICT:", len(grid))
print("GRID CELLS WITH ALL 365 DAYS:",
      sum(x["valid_days"] == 365 for x in grid))
print("TOTAL OVERLAP AREA (km2):",
      round(sum(x["overlap_km2"] for x in grid), 2))
print("AREA COVERAGE (%):",
      round(sum(x["overlap_km2"] for x in grid) / (district_area / 1_000_000) * 100, 2))

print("\nOVERLAPPING GRID CELLS:")
for x in sorted(grid, key=lambda x: (x["latitude"], x["longitude"])):
    print(
        f'Lat={x["latitude"]:.2f}, Lon={x["longitude"]:.2f}, '
        f'Overlap={x["overlap_km2"]:.2f} km2, '
        f'District fraction={x["district_area_fraction"]:.4f}, '
        f'Valid days={x["valid_days"]}'
    )

ds.close()
