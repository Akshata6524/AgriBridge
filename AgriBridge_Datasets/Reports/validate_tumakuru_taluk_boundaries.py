import geopandas as gpd
from shapely.ops import unary_union

folder = r"AgriBridge_Datasets\Raw\IMD_Rainfall"

districts = gpd.read_file(folder + r"\Karnataka_District.gpkg")
taluks = gpd.read_file(folder + r"\Karnataka_Taluk.gpkg")

district = districts[
    districts["KGISDist_1"].astype(str).str.strip().str.lower() == "tumakuru"
].copy()

selected = taluks[
    taluks["KGISDistri"].astype(str).str.strip().str.zfill(2) == "18"
].copy()

if len(district) != 1 or len(selected) != 10:
    raise ValueError("District or taluk selection is incorrect.")

selected = selected.to_crs(district.crs)

district_geom = district.geometry.iloc[0]
taluk_geometries = list(selected.geometry)
union_geom = unary_union(taluk_geometries)

district_area = district_geom.area / 1_000_000
taluk_sum_area = sum(g.area for g in taluk_geometries) / 1_000_000
union_area = union_geom.area / 1_000_000

missing_area = district_geom.difference(union_geom).area / 1_000_000
outside_area = union_geom.difference(district_geom).area / 1_000_000
overlap_area = taluk_sum_area - union_area

print("BOUNDARY VALIDATION")
print("===================")
print("District CRS:", district.crs)
print("Taluk count:", len(selected))
print("All taluk geometries valid:", all(g.is_valid for g in taluk_geometries))
print("District geometry valid:", district_geom.is_valid)

print("\nAREA COMPARISON (km2)")
print("District area:", round(district_area, 4))
print("Sum of taluk areas:", round(taluk_sum_area, 4))
print("Taluk union area:", round(union_area, 4))

print("\nSPATIAL DIFFERENCES (km2)")
print("District area not covered by taluks:", round(missing_area, 6))
print("Taluk area outside district:", round(outside_area, 6))
print("Possible overlapping area:", round(overlap_area, 6))

print("\nINDIVIDUAL TALUK AREAS")
selected["area_km2"] = selected.geometry.area / 1_000_000
print(
    selected[["KGISTalukN", "KGISTalukC", "area_km2"]]
    .sort_values("KGISTalukN")
    .to_string(index=False)
)
