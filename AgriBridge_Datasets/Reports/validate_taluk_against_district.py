from pathlib import Path
import pandas as pd
import numpy as np

base = Path("AgriBridge_Datasets/Processed")

taluk_file = base / "tumakuru_taluk_daily_rainfall_2015_2024.csv"
district_file = base / "tumakuru_daily_rainfall_2015_2024.csv"

taluk = pd.read_csv(taluk_file, parse_dates=["date"])
district = pd.read_csv(district_file, parse_dates=["date"])

rain_col = "taluk_average_rainfall_mm"

# Check required columns
required = ["date", "taluk_code", "taluk_name",
            "taluk_area_km2", rain_col]

missing_columns = [c for c in required if c not in taluk.columns]
if missing_columns:
    raise ValueError(f"Missing taluk columns: {missing_columns}")

# Each taluk must have one consistent area
area_counts = taluk.groupby("taluk_name")["taluk_area_km2"].nunique()
if (area_counts != 1).any():
    raise ValueError("Taluk area changes between records.")

areas = (
    taluk[["taluk_name", "taluk_area_km2"]]
    .drop_duplicates()
    .set_index("taluk_name")["taluk_area_km2"]
)

# Calculate daily area-weighted district rainfall from taluk values
taluk["weighted_rainfall"] = (
    taluk[rain_col] * taluk["taluk_area_km2"]
)

reconstructed = (
    taluk.groupby("date")
    .agg(
        weighted_sum=("weighted_rainfall", "sum"),
        total_area=("taluk_area_km2", "sum")
    )
)

reconstructed["reconstructed_district_rainfall_mm"] = (
    reconstructed["weighted_sum"] / reconstructed["total_area"]
)

comparison = reconstructed[
    ["reconstructed_district_rainfall_mm"]
].join(
    district.set_index("date")["district_average_rainfall_mm"]
    .rename("original_district_rainfall_mm"),
    how="inner"
)

comparison["absolute_difference_mm"] = (
    comparison["reconstructed_district_rainfall_mm"]
    - comparison["original_district_rainfall_mm"]
).abs()

print("\nVALIDATION SUMMARY")
print("------------------")
print("Taluks:", taluk["taluk_name"].nunique())
print("Taluk records:", len(taluk))
print("District records:", len(district))
print("Matched dates:", len(comparison))
print("Total taluk area (km2):", round(areas.sum(), 6))
print("Maximum daily difference (mm):",
      comparison["absolute_difference_mm"].max())
print("Mean daily difference (mm):",
      comparison["absolute_difference_mm"].mean())
print("Dates with difference > 0.01 mm:",
      (comparison["absolute_difference_mm"] > 0.01).sum())

passed = (
    taluk["taluk_name"].nunique() == 10
    and len(taluk) == 36530
    and len(comparison) == 3653
    and comparison["absolute_difference_mm"].max() < 0.01
)

print("\nRESULT:", "PASS" if passed else "CHECK REQUIRED")

if not passed:
    print("\nLargest differences:")
    print(comparison.nlargest(10, "absolute_difference_mm").to_string())
