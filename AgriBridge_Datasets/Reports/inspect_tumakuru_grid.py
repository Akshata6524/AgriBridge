import geopandas as gpd
import xarray as xr
from shapely.geometry import Point

boundary_path = r"AgriBridge_Datasets/Raw/IMD_Rainfall/Karnataka_District.gpkg"
rainfall_path = r"AgriBridge_Datasets/Raw/IMD_Rainfall/RF25_ind2022_rfp25.nc"

districts = gpd.read_file(boundary_path, layer="Karnataka_District")
tumakuru = districts[districts["KGISDist_1"].str.lower() == "tumakuru"]

if len(tumakuru) != 1:
    raise ValueError(f"Expected one Tumakuru polygon, found {len(tumakuru)}")

tumakuru = tumakuru.to_crs("EPSG:4326")
polygon = tumakuru.geometry.union_all()

ds = xr.open_dataset(rainfall_path)
rain = ds["RAINFALL"]

selected = []

for lat in ds["LATITUDE"].values:
    for lon in ds["LONGITUDE"].values:
        if polygon.covers(Point(float(lon), float(lat))):
            selected.append((float(lat), float(lon)))

print("DISTRICT:", tumakuru.iloc[0]["KGISDist_1"])
print("BOUNDARY CRS:", tumakuru.crs)
print("GRID RESOLUTION: 0.25 degrees")
print("GRID CELL CENTRES INSIDE DISTRICT:", len(selected))

print("\nSELECTED GRID CELLS:")
for lat, lon in selected:
    values = rain.sel(LATITUDE=lat, LONGITUDE=lon)
    print(f"Latitude={lat}, Longitude={lon}, Valid days={int(values.notnull().sum())}")

print("\nTOTAL VALID OBSERVATIONS:",
      sum(int(rain.sel(LATITUDE=lat, LONGITUDE=lon).notnull().sum())
          for lat, lon in selected))

ds.close()
