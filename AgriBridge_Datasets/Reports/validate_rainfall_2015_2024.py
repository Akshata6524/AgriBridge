import pandas as pd
import numpy as np

path = "AgriBridge_Datasets/Processed/tumakuru_daily_rainfall_2015_2024.csv"
old_path = "AgriBridge_Datasets/Processed/tumakuru_daily_rainfall_2022_2024.csv"

df = pd.read_csv(path)
old = pd.read_csv(old_path)

df["date"] = pd.to_datetime(df["date"])
old["date"] = pd.to_datetime(old["date"])

print("TOTAL RECORDS:", len(df))
print("UNIQUE DATES:", df["date"].nunique())
print("DATE RANGE:", df["date"].min().date(), "to", df["date"].max().date())
print("DUPLICATE DATES:", df["date"].duplicated().sum())
print("MISSING RAINFALL:", df["district_average_rainfall_mm"].isna().sum())
print("NEGATIVE RAINFALL:", (df["district_average_rainfall_mm"] < 0).sum())
print("MINIMUM COVERAGE:", df["valid_area_percentage"].min())
print("MAXIMUM COVERAGE:", df["valid_area_percentage"].max())

print("\nYEARLY RECORD COUNTS:")
print(df.groupby(df["date"].dt.year).size())

print("\nYEARLY RAINFALL TOTALS:")
print(df.groupby(df["date"].dt.year)["district_average_rainfall_mm"].sum().round(2))

# Compare overlapping years.
new_overlap = df[df["date"].dt.year.isin([2022, 2023, 2024])]

comparison = old.merge(
    new_overlap,
    on="date",
    suffixes=("_old", "_new"),
    validate="one_to_one"
)

difference = (
    comparison["district_average_rainfall_mm_old"]
    - comparison["district_average_rainfall_mm_new"]
).abs()

print("\nOVERLAP COMPARISON:")
print("MATCHED DATES:", len(comparison))
print("MAXIMUM DAILY DIFFERENCE (mm):", difference.max())
print("MATCHES WITHIN 0.0001 mm:", np.allclose(
    comparison["district_average_rainfall_mm_old"],
    comparison["district_average_rainfall_mm_new"],
    atol=0.0001,
    rtol=0
))
